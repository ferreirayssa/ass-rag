# Busca exata x HNSW

228 chunks, 12 perguntas, 30 repeticoes de cada, ef_search = 40. Latencia so da consulta SQL, sem gerar o embedding.

| Configuracao | Usou o HNSW? | Latencia mediana | Top-5 exato recuperado |
|---|---|---|---|
| 1. Sem indice (exata) | nao | 8.11 ms | 100% |
| 2. Com HNSW, PostgreSQL escolhe | nao | 8.33 ms | 100% |
| 3. Com HNSW forcado | sim | 6.04 ms | 100% |

## Top-5 exato x aproximado por pergunta (HNSW forcado)

| Pergunta | Fracao recuperada |
|---|---|
| P01 | 100% |
| P02 | 100% |
| P03 | 100% |
| P04 | 100% |
| P05 | 100% |
| P06 | 100% |
| P07 | 100% |
| P08 | 100% |
| P09 | 100% |
| P10 | 100% |
| P11 | 100% |
| P12 | 100% |

## Plano: 1. Sem indice (exata)

```text
Limit  (cost=39.21..39.22 rows=5 width=842) (actual time=4.334..4.338 rows=5 loops=1)
  Buffers: shared hit=954
  ->  Sort  (cost=39.21..39.78 rows=228 width=842) (actual time=4.331..4.333 rows=5 loops=1)
        Sort Key: ((embedding <=> '[...384 numeros...]'::vector))
        Sort Method: top-N heapsort  Memory: 34kB
        Buffers: shared hit=954
        ->  Seq Scan on chunks  (cost=0.00..35.42 rows=228 width=842) (actual time=0.287..3.889 rows=228 loops=1)
              Buffers: shared hit=951
Planning:
  Buffers: shared hit=54
Planning Time: 0.702 ms
Execution Time: 4.410 ms
```

## Plano: 2. Com HNSW, PostgreSQL escolhe

```text
Limit  (cost=39.21..39.22 rows=5 width=842) (actual time=1.861..1.865 rows=5 loops=1)
  Buffers: shared hit=928
  ->  Sort  (cost=39.21..39.78 rows=228 width=842) (actual time=1.858..1.861 rows=5 loops=1)
        Sort Key: ((embedding <=> '[...384 numeros...]'::vector))
        Sort Method: top-N heapsort  Memory: 34kB
        Buffers: shared hit=928
        ->  Seq Scan on chunks  (cost=0.00..35.42 rows=228 width=842) (actual time=0.062..1.703 rows=228 loops=1)
              Buffers: shared hit=928
Planning:
  Buffers: shared hit=25 read=1 dirtied=1
Planning Time: 2.722 ms
Execution Time: 1.914 ms
```

## Plano: 3. Com HNSW forcado

```text
Limit  (cost=233.71..236.59 rows=5 width=842) (actual time=1.381..1.413 rows=5 loops=1)
  Buffers: shared hit=288
  ->  Index Scan using chunks_embedding_hnsw on chunks  (cost=233.71..365.13 rows=228 width=842) (actual time=1.378..1.409 rows=5 loops=1)
        Order By: (embedding <=> '[...384 numeros...]'::vector)
        Buffers: shared hit=288
Planning:
  Buffers: shared hit=1
Planning Time: 0.121 ms
Execution Time: 1.442 ms
```
