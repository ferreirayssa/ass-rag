"""Configuracoes e funcoes usadas por todos os scripts."""
import ctypes
import os
import sys
from functools import lru_cache
from pathlib import Path

import psycopg
from pgvector.psycopg import register_vector

RAIZ = Path(__file__).parent
CORPUS = RAIZ / "corpus"
RESULTADOS = RAIZ / "resultados"

MODELO = "intfloat/multilingual-e5-small"
REVISAO = "614241f622f53c4eeff9890bdc4f31cfecc418b3"  # versao exata do modelo
MAX_TOKENS = 320
SOBREPOSICAO = 40

sys.stdout.reconfigure(encoding="utf-8")  # acentos no terminal do Windows

if (RAIZ / ".env").exists():
    for linha in (RAIZ / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in linha and not linha.startswith("#"):
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip())


def conectar():
    conexao = psycopg.connect(
        host="127.0.0.1", port=os.environ.get("DB_PORTA", "5433"),
        dbname="rag", user="rag", password=os.environ["DB_SENHA"], autocommit=True,
    )
    conexao.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conexao)
    return conexao


@lru_cache(maxsize=1)
def carregar_modelo():
    # O PyTorch precisa desta DLL, que falta em Windows com Visual C++ antigo.
    # Ela vem no pacote msvc-runtime e precisa ser carregada antes do PyTorch.
    dll = Path(sys.prefix) / "vcruntime140_threads.dll"
    if dll.exists():
        ctypes.WinDLL(str(dll))
    from sentence_transformers import SentenceTransformer
    opcoes = {"revision": REVISAO, "device": "cpu"}
    try:  # usa a copia ja baixada, sem acessar a internet
        return SentenceTransformer(MODELO, local_files_only=True, **opcoes)
    except OSError:  # primeira vez: baixa do Hugging Face
        return SentenceTransformer(MODELO, **opcoes)


def embedding_da_pergunta(pergunta):
    # O E5 foi treinado com "query: " nas perguntas e "passage: " nos documentos
    return carregar_modelo().encode("query: " + pergunta, normalize_embeddings=True)
