CREATE EXTENSION IF NOT EXISTS vector;

-- Como os embeddings foram gerados. A busca precisa usar o mesmo modelo e revisao.
CREATE TABLE IF NOT EXISTS ingestoes (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    modelo          text NOT NULL,
    revisao         text NOT NULL,
    max_tokens      int  NOT NULL,
    sobreposicao    int  NOT NULL,
    executada_em    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS chunks (
    id              text PRIMARY KEY,          -- ex.: errors-8.3-p1
    ingestao_id     bigint NOT NULL REFERENCES ingestoes(id),
    documento       text NOT NULL,
    capitulo        int  NOT NULL,
    titulo          text NOT NULL,
    secao           text NOT NULL,             -- ex.: 8.3
    secao_titulo    text NOT NULL,
    parte           int  NOT NULL,
    url             text NOT NULL,
    versao          text NOT NULL,
    coletado_em     timestamptz NOT NULL,
    conteudo        text NOT NULL,
    tokens          int  NOT NULL CHECK (tokens <= 320),
    sha256          char(64) NOT NULL UNIQUE,  -- impede chunks duplicados
    embedding       vector(384) NOT NULL
);
CREATE INDEX IF NOT EXISTS chunks_capitulo_idx ON chunks (capitulo);
