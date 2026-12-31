"""Demonstracao guiada. Carrega o modelo uma vez e espera Enter entre as etapas."""
import sys

from assistente import mostrar
from buscas import busca_lexical, busca_vetorial
from comum import conectar
from geracao import LLM, conferir_citacoes, gerar, montar_prompt

INEDITA = "Como remover um item de uma lista?"  # nao esta nas 12 perguntas da avaliacao
SEM_EVIDENCIA = "Como configurar replicação física no PostgreSQL?"


def etapa(titulo):
    if "--sem-pausa" not in sys.argv:
        input("\n[Enter para continuar]")
    print(f"\n{'=' * 70}\n{titulo}\n{'=' * 70}", flush=True)


def responder(banco, pergunta):
    chunks = busca_vetorial(banco, pergunta, 3)
    print(f"Pergunta: {pergunta}\nTrechos enviados: {', '.join(c['id'] for c in chunks)}")
    print(f"Consultando {LLM} (cerca de 1 minuto)...\n", flush=True)
    resposta = gerar(montar_prompt(pergunta, chunks), chunks)
    print(resposta)
    validas, _ = conferir_citacoes(resposta, chunks)
    for c in chunks:
        if c["id"] in validas:
            print(f"Fonte: [{c['id']}] {c['url']}")


def main():
    print("Carregando o modelo de embedding...", flush=True)
    with conectar() as banco:
        busca_vetorial(banco, "aquecimento", 3)

        etapa("1. INGESTAO: o que esta no banco")
        for linha in banco.execute("SELECT capitulo, titulo, count(*), max(tokens) FROM chunks "
                                   "GROUP BY 1, 2 ORDER BY 1"):
            print("cap. %d  %-38s %3d chunks (maior: %d tokens)" % linha)
        print("total:", banco.execute("SELECT count(*) FROM chunks").fetchone()[0])

        etapa(f"2. BUSCA LEXICAL (palavras): {INEDITA}")
        mostrar(busca_lexical(banco, INEDITA, 3), False)

        etapa(f"3. BUSCA VETORIAL (significado): {INEDITA}")
        mostrar(busca_vetorial(banco, INEDITA, 3), False)

        etapa("4. BUSCA COM FILTRO: a mesma pergunta, so na secao 5.2")
        mostrar(busca_vetorial(banco, INEDITA, 3, secao="5.2"), False)

        etapa("5. RESPOSTA COM CITACAO")
        responder(banco, INEDITA)

        etapa("6. PERGUNTA SEM EVIDENCIA NO TUTORIAL")
        responder(banco, SEM_EVIDENCIA)


if __name__ == "__main__":
    main()
