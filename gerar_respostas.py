"""Secao 5: gera as respostas de 6 perguntas (ao menos uma de cada categoria) para conferencia humana."""
import json
import time

from buscas import busca_vetorial
from comum import RAIZ, RESULTADOS, conectar
from geracao import LLM, SISTEMA, conferir_citacoes, gerar, montar_prompt

ESCOLHIDAS = ["P03", "P06", "P08", "P10", "P11", "P12"]
K = 3


def main():
    perguntas = {p["id"]: p for p in json.loads((RAIZ / "perguntas.json").read_text(encoding="utf-8"))}
    (RESULTADOS / "prompts").mkdir(parents=True, exist_ok=True)
    texto = [f"# Respostas geradas\n\nModelo: {LLM}. Busca vetorial, top-{K}, temperatura 0.\n"]
    with conectar() as banco:
        buscas = {i: busca_vetorial(banco, perguntas[i]["pergunta"], K) for i in ESCOLHIDAS}
    for i in ESCOLHIDAS:
        chunks, prompt = buscas[i], montar_prompt(perguntas[i]["pergunta"], buscas[i])
        (RESULTADOS / "prompts" / f"{i}.txt").write_text(
            f"[SISTEMA]\n{SISTEMA}\n\n[USUARIO]\n{prompt}\n", encoding="utf-8", newline="\n")
        inicio = time.perf_counter()
        resposta = gerar(prompt, chunks)
        validas, falsas = conferir_citacoes(resposta, chunks)
        texto.append(f"## {i}. {perguntas[i]['pergunta']}\n\nCategoria: {perguntas[i]['categoria']}  \n"
                     f"Evidencias enviadas: {', '.join(c['id'] for c in chunks)}  \n"
                     f"Tempo: {time.perf_counter() - inicio:.0f} s\n\n{resposta}\n\n"
                     f"Citacoes que existem: {', '.join(validas) or 'nenhuma'}  \n"
                     f"Citacoes inventadas: {', '.join(falsas) or 'nenhuma'}\n")
        print(texto[-1], flush=True)
        (RESULTADOS / "respostas.md").write_text("\n".join(texto), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
