"""Etapa A (2/2): corta em chunks, gera embeddings e grava no PostgreSQL."""
import hashlib
import json

from comum import (CORPUS, MAX_TOKENS, MODELO, RAIZ, REVISAO, SOBREPOSICAO,
                   carregar_modelo, conectar)


def cortar(texto, cabecalho, tokenizer):
    """Divide UMA secao em partes de ate 320 tokens, contando o cabecalho.

    Quando nao cabe, termina na ultima quebra de linha possivel, e a parte
    seguinte repete os ultimos 40 tokens para nao perder o contexto.
    """
    def contar(t):
        return len(tokenizer(t, add_special_tokens=False)["input_ids"])

    # posicoes[i] = (inicio, fim) do token i dentro do texto original
    posicoes = tokenizer(texto, add_special_tokens=False,
                         return_offsets_mapping=True)["offset_mapping"]
    espaco = MAX_TOKENS - contar(cabecalho) - 2
    partes, inicio = [], 0
    while True:
        fim = min(inicio + espaco, len(posicoes))
        if fim < len(posicoes):
            for i in range(fim, inicio + espaco // 2, -1):  # recua ate uma quebra de linha
                if "\n" in texto[posicoes[i - 1][1]:posicoes[i][1]]:
                    fim = i
                    break
        trecho = texto[posicoes[inicio][0]:posicoes[fim - 1][1]].strip()
        conteudo = f"{cabecalho}\n\n{trecho}"
        partes.append((conteudo, contar(conteudo)))
        if fim == len(posicoes):
            return partes
        inicio = fim - SOBREPOSICAO


def main():
    modelo = carregar_modelo()
    chunks, vistos = [], set()
    for arquivo in sorted(CORPUS.glob("*.json")):
        if arquivo.name == "manifesto.json":
            continue
        doc = json.loads(arquivo.read_text(encoding="utf-8"))
        for secao in doc["secoes"]:
            cabecalho = f"{doc['titulo']} > {secao['secao']} {secao['secao_titulo']}"
            for parte, (conteudo, tokens) in enumerate(cortar(secao["texto"], cabecalho, modelo.tokenizer), 1):
                sha = hashlib.sha256(conteudo.encode("utf-8")).hexdigest()
                if sha in vistos:
                    continue
                vistos.add(sha)
                chunks.append((f"{doc['documento']}-{secao['secao']}-p{parte}", doc["documento"],
                               doc["capitulo"], doc["titulo"], secao["secao"], secao["secao_titulo"],
                               parte, f"{doc['url']}#{secao['ancora']}", doc["versao"],
                               doc["coletado_em"], conteudo, tokens, sha))

    vetores = modelo.encode(["passage: " + c[10] for c in chunks],
                            normalize_embeddings=True, batch_size=16, show_progress_bar=True)

    with conectar() as banco:
        banco.execute((RAIZ / "sql" / "01_tabelas.sql").read_text(encoding="utf-8"))
        with banco.transaction():  # ou grava tudo, ou nao grava nada
            banco.execute("TRUNCATE chunks, ingestoes RESTART IDENTITY")
            ingestao = banco.execute(
                "INSERT INTO ingestoes (modelo, revisao, max_tokens, sobreposicao) "
                "VALUES (%s, %s, %s, %s) RETURNING id",
                (MODELO, REVISAO, MAX_TOKENS, SOBREPOSICAO)).fetchone()[0]
            with banco.cursor() as cursor:
                cursor.executemany(
                    "INSERT INTO chunks (ingestao_id, id, documento, capitulo, titulo, secao, "
                    "secao_titulo, parte, url, versao, coletado_em, conteudo, tokens, sha256, embedding) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    [(ingestao, *c, v) for c, v in zip(chunks, vetores)])
        banco.execute("ANALYZE chunks")
        print("\nChunks por documento:")
        for linha in banco.execute("SELECT capitulo, documento, count(*), max(tokens) FROM chunks "
                                   "GROUP BY 1, 2 ORDER BY 1"):
            print("  cap. %d %-16s %3d chunks (maior: %d tokens)" % linha)
        print("  total:", banco.execute("SELECT count(*) FROM chunks").fetchone()[0])


if __name__ == "__main__":
    main()
