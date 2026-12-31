# Ingestao e persistencia

Contagem antes e depois de `docker compose restart`: 228 e 228 chunks.

```text
 capitulo |   documento    | chunks | maior_em_tokens 
----------+----------------+--------+-----------------
        3 | introduction   |     23 |             317
        4 | controlflow    |     49 |             316
        5 | datastructures |     31 |             318
        6 | modules        |     30 |             318
        7 | inputoutput    |     27 |             318
        8 | errors         |     25 |             319
        9 | classes        |     43 |             319
(7 rows)

 total | distintos | dimensoes | menor_norma 
-------+-----------+-----------+-------------
   228 |       228 |       384 |      1.0000
(1 row)

             modelo             |                 revisao                  | max_tokens | sobreposicao 
--------------------------------+------------------------------------------+------------+--------------
 intfloat/multilingual-e5-small | 614241f622f53c4eeff9890bdc4f31cfecc418b3 |        320 |           40
(1 row)

```
