# Assistente RAG do tutorial do Python 3.12

Assistente que responde perguntas sobre Python usando só o tutorial oficial em português (capítulos 3 a 9) e indica de qual trecho veio cada afirmação. Funciona pelo terminal ou por uma página web local.

**Autoria:** Rayssa Ferreira da Silva (trabalho individual)

**Uso de IA:** o código e a documentação foram desenvolvidos com apoio do Claude (Anthropic). A declaração completa está em `relatorio.docx`.

## Como funciona

```mermaid
flowchart LR
    A[Tutorial do Python] --> B[Limpeza] --> C[Chunks de até 320 tokens] --> D[Embeddings E5] --> E[(PostgreSQL + pgvector)]
    P[Pergunta] --> Q[Embedding] --> E --> K[Top-k trechos] --> L[LLM local] --> R[Resposta com citações]
```

| Arquivo | O que faz |
|---|---|
| `coletar.py` | Baixa os capítulos e remove menus |
| `ingerir.py` | Corta em chunks, gera embeddings e grava no banco |
| `buscas.py` | Busca lexical e busca vetorial, com filtros |
| `geracao.py` | Monta o prompt, chama o LLM e confere as citações |
| `assistente.py` | Programa de terminal |
| `interface.py` e `web/index.html` | Página web local, com as mesmas buscas e o mesmo LLM |
| `avaliar.py` | Calcula Recall@k, MRR e latência |
| `testar_hnsw.py` | Compara a busca exata com o índice HNSW |
| `gerar_respostas.py` | Gera as respostas avaliadas no relatório |
| `demonstracao.py` | Demonstração guiada, passo a passo |
| `perguntas.json` | As 12 perguntas e os trechos esperados |

## Requisitos

- Windows com PowerShell
- Python 3.13
- Docker Desktop
- [Ollama](https://ollama.com/)
- Cerca de 8 GB de memória e 5 GB de disco

## Instalação

```powershell
# 1. Bibliotecas
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt

# 2. Senha do banco: copie o exemplo e troque a senha dentro do .env
copy .env.example .env

# 3. Banco de dados
docker compose up -d --wait

# 4. LLM
ollama pull qwen3:1.7b

# 5. Chunks e embeddings (a primeira vez baixa o modelo E5, cerca de 470 MB)
.\.venv\Scripts\python ingerir.py
```

O texto coletado já está em `corpus`. Para baixar de novo, rode `coletar.py` antes do `ingerir.py`. O site pode ter mudado desde a coleta, e nesse caso os IDs esperados em `perguntas.json` precisam ser revistos.

## Uso

### Página web

```powershell
.\.venv\Scripts\python interface.py
```

Abra http://localhost:8000 no navegador. O Docker Desktop e o Ollama precisam estar abertos. Para encerrar, use Ctrl+C no terminal. A página só pode ser acessada neste computador.

### Terminal

```powershell
# Buscar trechos (vetorial é o padrão)
.\.venv\Scripts\python assistente.py buscar "Como remover um item de uma lista?" --k 3
.\.venv\Scripts\python assistente.py buscar "Como remover um item de uma lista?" --metodo lexical

# Filtrar por capítulo ou seção
.\.venv\Scripts\python assistente.py buscar "Como remover um item de uma lista?" --capitulo 5
.\.venv\Scripts\python assistente.py buscar "Como remover um item de uma lista?" --secao 5.2

# Responder com o LLM (leva cerca de 1 minuto sem placa de vídeo)
.\.venv\Scripts\python assistente.py perguntar "Como remover um item de uma lista?" --k 3

# Ver o prompt sem chamar o LLM
.\.venv\Scripts\python assistente.py perguntar "Como remover um item de uma lista?" --so-prompt
```

Demonstração guiada, com Enter entre as etapas:

```powershell
.\.venv\Scripts\python demonstracao.py
```

## Repetir o experimento

```powershell
.\.venv\Scripts\python avaliar.py
.\.venv\Scripts\python testar_hnsw.py
.\.venv\Scripts\python gerar_respostas.py
```

Os resultados ficam na pasta `resultados`. As latências mudam conforme o computador.

## Fonte e licença do conteúdo

Tutorial do Python 3.12, da Python Software Foundation e seus tradutores: https://docs.python.org/pt-br/3.12/tutorial/. A documentação está sob a PSF License Version 2, e os exemplos de código também sob a Zero-Clause BSD: https://docs.python.org/pt-br/3.12/license.html. URLs, versão e data de coleta estão em `corpus/manifesto.json`.
