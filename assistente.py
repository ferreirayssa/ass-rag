"""Assistente de terminal.

  python assistente.py buscar "sua pergunta" --metodo vetorial --k 3 --capitulo 8
  python assistente.py perguntar "sua pergunta" --k 5
  python assistente.py perguntar "sua pergunta" --so-prompt
"""
import argparse

from buscas import busca_lexical, busca_vetorial
from comum import conectar
from geracao import INSUFICIENTE, LLM, SISTEMA, conferir_citacoes, gerar, montar_prompt


def mostrar(chunks, completo):
    for posicao, c in enumerate(chunks, 1):
        nota = (f"distancia {c['distancia']:.4f} | similaridade {c['similaridade']:.4f}"
                if "distancia" in c else f"{c['pontos']} termo(s) em comum")
        print(f"\n{posicao}. [{c['id']}] {nota}\n   {c['url']}")
        texto = c["conteudo"] if completo else c["conteudo"][:300] + "..."
        print("   " + texto.replace("\n", "\n   "))
    if not chunks:
        print("Nenhum trecho encontrado.")


def main():
    p = argparse.ArgumentParser(description="Assistente RAG do tutorial do Python 3.12")
    p.add_argument("acao", choices=["buscar", "perguntar"])
    p.add_argument("pergunta")
    p.add_argument("--metodo", choices=["vetorial", "lexical"], default="vetorial")
    p.add_argument("--k", type=int, choices=[3, 5], default=5)
    p.add_argument("--capitulo", type=int, help="ex.: 8")
    p.add_argument("--secao", help="ex.: 8.3")
    p.add_argument("--completo", action="store_true", help="mostra o texto inteiro dos trechos")
    p.add_argument("--so-prompt", action="store_true", help="mostra o prompt sem chamar o LLM")
    a = p.parse_args()

    buscar = busca_vetorial if a.metodo == "vetorial" else busca_lexical
    with conectar() as banco:
        chunks = buscar(banco, a.pergunta, a.k, a.capitulo, a.secao)

    if a.acao == "buscar":
        return mostrar(chunks, a.completo)
    prompt = montar_prompt(a.pergunta, chunks)
    if a.so_prompt:
        return print(f"[SISTEMA]\n{SISTEMA}\n\n[USUARIO]\n{prompt}")
    if not chunks:  # sem evidencia, nem chama o LLM
        return print(INSUFICIENTE)
    print(f"Consultando {LLM}...\n")
    resposta = gerar(prompt, chunks)
    print(resposta)
    validas, falsas = conferir_citacoes(resposta, chunks)
    print("\nFontes citadas:")
    for c in chunks:
        if c["id"] in validas:
            print(f"  [{c['id']}] {c['url']}")
    if not validas:
        print("  nenhuma")
    if falsas:
        print("  ATENCAO, citacoes que nao existem nas evidencias:", ", ".join(falsas))


if __name__ == "__main__":
    main()
