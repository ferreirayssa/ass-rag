"""Interface web local. Rode e abra http://localhost:8000"""
import json
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from buscas import busca_lexical, busca_vetorial, cronometrar
from comum import RAIZ, conectar
from geracao import INSUFICIENTE, LLM, conferir_citacoes, gerar, montar_prompt

PORTA = 8000


def buscar(dados):
    pergunta = str(dados.get("pergunta", "")).strip()[:500]
    k = int(dados.get("k", 3))
    capitulo = int(dados["capitulo"]) if dados.get("capitulo") else None
    if not pergunta or k not in (3, 5):
        raise ValueError("Escreva uma pergunta e escolha 3 ou 5 trechos.")
    metodo = busca_lexical if dados.get("metodo") == "lexical" else busca_vetorial
    with conectar() as banco:
        chunks, tempo = cronometrar(metodo, banco, pergunta, k, capitulo)
    return pergunta, chunks, tempo


def rota_buscar(dados):
    _, chunks, tempo = buscar(dados)
    return {"trechos": chunks, "tempo_ms": round(tempo)}


def rota_responder(dados):
    pergunta, chunks, _ = buscar(dados)
    if not chunks:  # sem evidencia, nem chama o LLM
        return {"resposta": INSUFICIENTE, "suficiente": False, "citados": [], "modelo": LLM}
    resposta, tempo = cronometrar(gerar, montar_prompt(pergunta, chunks), chunks)
    return {"resposta": resposta, "suficiente": resposta != INSUFICIENTE,
            "citados": conferir_citacoes(resposta, chunks)[0], "modelo": LLM,
            "tempo_s": round(tempo / 1000)}


ROTAS = {"/api/buscar": rota_buscar, "/api/responder": rota_responder}


class Pagina(BaseHTTPRequestHandler):
    def enviar(self, codigo, corpo, tipo="application/json"):
        self.send_response(codigo)
        self.send_header("Content-Type", f"{tipo}; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path.split("?")[0] == "/":
            return self.enviar(200, (RAIZ / "web" / "index.html").read_bytes(), "text/html")
        self.enviar(404, b"{}")

    def do_POST(self):
        rota = ROTAS.get(self.path)
        if not rota:
            return self.enviar(404, b"{}")
        try:
            tamanho = min(int(self.headers.get("Content-Length", 0)), 10_000)
            codigo, saida = 200, rota(json.loads(self.rfile.read(tamanho)))
        except (ValueError, TypeError) as erro:
            codigo, saida = 400, {"erro": str(erro)}
        except urllib.error.URLError:
            codigo, saida = 503, {"erro": "O Ollama não respondeu. Abra o Ollama e tente de novo."}
        except Exception as erro:  # o detalhe fica no terminal, nao na pagina
            print("ERRO:", repr(erro))
            codigo, saida = 500, {"erro": "Algo falhou. Veja se o banco está no ar (docker compose up -d)."}
        self.enviar(codigo, json.dumps(saida, ensure_ascii=False).encode("utf-8"))

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Carregando o modelo de embedding...", flush=True)
    with conectar() as banco:
        busca_vetorial(banco, "aquecimento", 3)
    print(f"Pronto: abra http://localhost:{PORTA} (Ctrl+C encerra)", flush=True)
    # 127.0.0.1: so este computador acessa
    ThreadingHTTPServer(("127.0.0.1", PORTA), Pagina).serve_forever()
