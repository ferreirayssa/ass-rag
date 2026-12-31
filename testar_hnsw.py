"""Etapa C: compara a busca exata com o indice HNSW."""
import json
import statistics

from buscas import busca_vetorial, cronometrar
from comum import RAIZ, RESULTADOS, conectar, embedding_da_pergunta

REPETICOES = 30
EXPLICAR = ("EXPLAIN (ANALYZE, BUFFERS) SELECT id, conteudo, url, embedding <=> %s AS distancia "
            "FROM chunks ORDER BY embedding <=> %s LIMIT 5")


def medir(banco, vetores):
    """Mediana e top-5 de cada pergunta. A primeira rodada so aquece o cache e e descartada."""
    tempos, tops = [], []
    for v in vetores:
        busca_vetorial(banco, "", 5, vetor=v, exata=False)
    for _ in range(REPETICOES):
        for v in vetores:
            tempos.append(cronometrar(busca_vetorial, banco, "", 5, vetor=v, exata=False)[1])
    for v in vetores:
        tops.append([c["id"] for c in busca_vetorial(banco, "", 5, vetor=v, exata=False)])
    return statistics.median(tempos), tops


def plano(banco, vetor):
    # mostra o vetor resumido para o plano caber na pagina
    import re
    linhas = [l[0] for l in banco.execute(EXPLICAR, [vetor, vetor])]
    return re.sub(r"'\[[^\]]*\]'", "'[...384 numeros...]'", "\n".join(linhas))


def main():
    perguntas = json.loads((RAIZ / "perguntas.json").read_text(encoding="utf-8"))
    vetores = [embedding_da_pergunta(p["pergunta"]) for p in perguntas]
    RESULTADOS.mkdir(exist_ok=True)
    with conectar() as banco:
        total = banco.execute("SELECT count(*) FROM chunks").fetchone()[0]
        configuracoes = []

        banco.execute("DROP INDEX IF EXISTS chunks_embedding_hnsw")
        banco.execute("ANALYZE chunks")
        configuracoes.append(("1. Sem indice (exata)", plano(banco, vetores[0]), *medir(banco, vetores)))

        for comando in (RAIZ / "sql" / "02_hnsw.sql").read_text(encoding="utf-8").split(";"):
            if comando.strip():
                banco.execute(comando)
        configuracoes.append(("2. Com HNSW, PostgreSQL escolhe", plano(banco, vetores[0]), *medir(banco, vetores)))

        # So para estudo: proibe a busca sequencial e obriga o uso do indice
        banco.execute("SET enable_seqscan = off")
        configuracoes.append(("3. Com HNSW forcado", plano(banco, vetores[0]), *medir(banco, vetores)))
        ef = banco.execute("SHOW hnsw.ef_search").fetchone()[0]

    exato = configuracoes[0][3]
    texto = [f"# Busca exata x HNSW\n\n{total} chunks, {len(vetores)} perguntas, {REPETICOES} repeticoes "
             f"de cada, ef_search = {ef}. Latencia so da consulta SQL, sem gerar o embedding.\n",
             "| Configuracao | Usou o HNSW? | Latencia mediana | Top-5 exato recuperado |",
             "|---|---|---|---|"]
    for nome, explicacao, mediana, tops in configuracoes:
        usou = "sim" if "chunks_embedding_hnsw" in explicacao else "nao"
        fracao = statistics.mean(len(set(a) & set(b)) / 5 for a, b in zip(exato, tops))
        texto.append(f"| {nome} | {usou} | {mediana:.2f} ms | {fracao:.0%} |")
    texto += ["\n## Top-5 exato x aproximado por pergunta (HNSW forcado)\n",
              "| Pergunta | Fracao recuperada |", "|---|---|"]
    texto += [f"| {p['id']} | {len(set(a) & set(b)) / 5:.0%} |"
              for p, a, b in zip(perguntas, exato, configuracoes[2][3])]
    for nome, explicacao, *_ in configuracoes:
        texto.append(f"\n## Plano: {nome}\n\n```text\n{explicacao}\n```")
    (RESULTADOS / "hnsw.md").write_text("\n".join(texto) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
