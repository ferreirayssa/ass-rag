"""Etapa B: busca lexical (palavras) e vetorial (significado)."""
import re
import time
import unicodedata

from comum import embedding_da_pergunta

# Palavras comuns demais para ajudar a distinguir um trecho de outro
STOPWORDS = set("""a ao aos as com como da das de do dos e em entre essa esse esta este eu faco fazer
for foi ha isso isto ja la mais mas me meu minha na nao nas no nos o os ou para pela pelo por posso
qual quais quando que quem se sem ser seu sua so sao tem ter um uma umas uns the of to in is""".split())
STOPWORDS.discard("for")  # "for" e uma palavra-chave do Python


def termos(texto):
    """Normaliza: minusculas, sem acentos, so palavras, sem stopwords, sem repeticao."""
    sem_acento = unicodedata.normalize("NFKD", texto.lower())
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return {p for p in re.findall(r"\w+", sem_acento) if p not in STOPWORDS}


def _filtro(capitulo, secao):
    # Os valores vao separados do SQL (%s): a entrada do usuario nunca vira comando
    condicoes, valores = [], []
    if capitulo is not None:
        condicoes.append("capitulo = %s")
        valores.append(capitulo)
    if secao is not None:
        condicoes.append("secao = %s")
        valores.append(secao)
    return (" WHERE " + " AND ".join(condicoes) if condicoes else ""), valores


def busca_lexical(banco, pergunta, k=5, capitulo=None, secao=None):
    onde, valores = _filtro(capitulo, secao)
    procurados = termos(pergunta)
    achados = []
    for id_, conteudo, url in banco.execute("SELECT id, conteudo, url FROM chunks" + onde, valores):
        pontos = len(procurados & termos(conteudo))
        if pontos:
            achados.append({"id": id_, "conteudo": conteudo, "url": url, "pontos": pontos})
    # Mais termos em comum primeiro; no empate, ordem alfabetica do ID (sempre igual)
    return sorted(achados, key=lambda c: (-c["pontos"], c["id"]))[:k]


SQL_VETORIAL = ("SELECT id, conteudo, url, embedding <=> %s AS distancia FROM chunks{onde} "
                "ORDER BY embedding <=> %s LIMIT %s")


def busca_vetorial(banco, pergunta, k=5, capitulo=None, secao=None, vetor=None, exata=True):
    vetor = embedding_da_pergunta(pergunta) if vetor is None else vetor
    onde, valores = _filtro(capitulo, secao)
    with banco.transaction():
        if exata:  # compara com todos os chunks, mesmo que o indice HNSW exista
            banco.execute("SET LOCAL enable_indexscan = off")
        linhas = banco.execute(SQL_VETORIAL.format(onde=onde), [vetor, *valores, vetor, k]).fetchall()
    return [{"id": i, "conteudo": c, "url": u, "distancia": d, "similaridade": 1 - d}
            for i, c, u, d in linhas]


def cronometrar(funcao, *args, **kwargs):
    inicio = time.perf_counter()
    resultado = funcao(*args, **kwargs)
    return resultado, (time.perf_counter() - inicio) * 1000
