"""Etapa A (1/2): baixa os capitulos 3 a 9, limpa o HTML e salva por secao."""
import hashlib
import json
import re
import urllib.request
from datetime import datetime, timezone

from bs4 import BeautifulSoup

from comum import CORPUS

BASE = "https://docs.python.org/pt-br/3.12/tutorial/"
LICENCA = "https://docs.python.org/pt-br/3.12/license.html"
PAGINAS = ["introduction", "controlflow", "datastructures", "modules",
           "inputoutput", "errors", "classes"]


def baixar(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": "assistente-rag/1.0"})
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        return resposta.read().decode("utf-8")


def limpo(elemento):
    return re.sub(r"\s+", " ", elemento.get_text()).strip()


def blocos(elemento):
    """Transforma o HTML em blocos de texto, sem entrar nas subsecoes."""
    saida = []
    for filho in elemento.find_all(recursive=False):
        classes = " ".join(filho.get("class", []))
        if filho.name in ("section", "h1", "h2", "h3", "h4"):
            continue
        if filho.name == "p":
            saida.append(limpo(filho))
        elif filho.name == "pre" or "highlight" in classes:
            codigo = (filho if filho.name == "pre" else filho.find("pre")).get_text()
            saida.append("```\n" + codigo.strip("\n") + "\n```")
        elif filho.name in ("ul", "ol"):
            for item in filho.find_all("li", recursive=False):
                partes = blocos(item) or [limpo(item)]
                saida.append("- " + "\n".join(partes))
        elif filho.name == "table":
            for linha in filho.find_all("tr"):
                saida.append(" | ".join(limpo(c) for c in linha.find_all(["th", "td"])))
        elif filho.name == "dt":
            saida.append(limpo(filho))
        elif filho.name in ("div", "dl", "dd", "aside", "blockquote"):
            saida.extend(blocos(filho))
    return [b for b in saida if b]


def secoes(html):
    sopa = BeautifulSoup(html, "html.parser")
    corpo = sopa.find("div", class_="body")  # ignora menus, rodape e barra lateral
    for link in corpo.select("a.headerlink"):
        link.decompose()
    for secao in corpo.find_all("section"):
        cabecalho = secao.find(["h1", "h2", "h3", "h4"], recursive=False)
        numero = cabecalho.find("span", class_="section-number")
        codigo = numero.get_text().strip().rstrip(".") if numero else ""
        if numero:
            numero.decompose()
        texto = "\n\n".join(blocos(secao))
        if texto:
            yield {"secao": codigo, "secao_titulo": limpo(cabecalho),
                   "ancora": secao["id"], "texto": texto}


def main():
    CORPUS.mkdir(exist_ok=True)
    manifesto = {"licenca_url": LICENCA,
                 "licenca": "Documentacao sob a PSF License Version 2; exemplos de codigo "
                            "tambem sob a Zero-Clause BSD License.",
                 "autoria": "Python Software Foundation e tradutores", "documentos": []}
    for pagina in PAGINAS:
        url = f"{BASE}{pagina}.html"
        html = baixar(url)
        versao = re.search(r"Python (3\.12\.\d+)", html).group(1)
        lista = list(secoes(html))
        documento = {"documento": pagina, "capitulo": int(lista[0]["secao"].split(".")[0]),
                     "titulo": lista[0]["secao_titulo"], "url": url, "versao": versao,
                     "coletado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                     "secoes": lista}
        texto = json.dumps(documento, ensure_ascii=False, indent=1)
        (CORPUS / f"{pagina}.json").write_text(texto, encoding="utf-8", newline="\n")
        manifesto["documentos"].append(
            {k: documento[k] for k in ("documento", "capitulo", "titulo", "url", "versao", "coletado_em")}
            | {"secoes": len(lista), "sha256": hashlib.sha256(texto.encode()).hexdigest()})
        print(f"cap. {documento['capitulo']} {documento['titulo']}: {len(lista)} secoes")
    (CORPUS / "manifesto.json").write_text(
        json.dumps(manifesto, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
