# Resumo da avaliacao

| Metodo | k | Recall@k medio | MRR | Latencia mediana |
|---|---|---|---|---|
| lexical | 3 | 0.283 | 0.333 | 53.6 ms |
| lexical | 5 | 0.467 | 0.358 | 66.1 ms |
| vetorial | 3 | 0.437 | 0.533 | 42.5 ms |
| vetorial | 5 | 0.557 | 0.558 | 43.5 ms |

A latencia vetorial inclui gerar o embedding da pergunta.

| Pergunta | Categoria | Metodo | k | IDs retornados | Relevante? | Recall | 1o relevante |
|---|---|---|---|---|---|---|---|
| P01 | direta | lexical | 3 | classes-9.10-p1 classes-9.3.1-p1 controlflow-4.2-p1 | N N N | 0.0 | ausente |
| P01 | direta | lexical | 5 | classes-9.10-p1 classes-9.3.1-p1 controlflow-4.2-p1 controlflow-4.5-p1 controlflow-4.5-p2 | N N N N N | 0.0 | ausente |
| P01 | direta | vetorial | 3 | datastructures-5.1.3-p2 datastructures-5.1.3-p1 datastructures-5.1.4-p1 | S N N | 0.5 | 1 |
| P01 | direta | vetorial | 5 | datastructures-5.1.3-p2 datastructures-5.1.3-p1 datastructures-5.1.4-p1 datastructures-5.1.4-p2 datastructures-5.1.3-p4 | S N N N N | 0.5 | 1 |
| P02 | direta | lexical | 3 | controlflow-4.9.1-p2 classes-9.2-p3 classes-9.3.1-p1 | N N N | 0.0 | ausente |
| P02 | direta | lexical | 5 | controlflow-4.9.1-p2 classes-9.2-p3 classes-9.3.1-p1 classes-9.3.2-p1 classes-9.3.3-p2 | N N N N N | 0.0 | ausente |
| P02 | direta | vetorial | 3 | controlflow-4.9.3.4-p1 controlflow-4.8-p3 controlflow-4.9.3-p1 | N N N | 0.0 | ausente |
| P02 | direta | vetorial | 5 | controlflow-4.9.3.4-p1 controlflow-4.8-p3 controlflow-4.9.3-p1 controlflow-4.9.2-p3 controlflow-4.9.3.4-p3 | N N N S N | 1.0 | 4 |
| P03 | direta | lexical | 3 | errors-8.3-p1 errors-8.3-p2 errors-8.7-p1 | N N S | 0.3333 | 3 |
| P03 | direta | lexical | 5 | errors-8.3-p1 errors-8.3-p2 errors-8.7-p1 errors-8.7-p2 controlflow-4.5-p2 | N N S S N | 0.6667 | 3 |
| P03 | direta | vetorial | 3 | errors-8.7-p1 errors-8.3-p2 errors-8.7-p3 | S N S | 0.6667 | 1 |
| P03 | direta | vetorial | 5 | errors-8.7-p1 errors-8.3-p2 errors-8.7-p3 errors-8.3-p1 controlflow-4.5-p2 | S N S N N | 0.6667 | 1 |
| P04 | direta | lexical | 3 | classes-9.9-p1 controlflow-4.6-p1 classes-9.2-p2 | S N N | 1.0 | 1 |
| P04 | direta | lexical | 5 | classes-9.9-p1 controlflow-4.6-p1 classes-9.2-p2 classes-9.2-p3 classes-9.2-p5 | S N N N N | 1.0 | 1 |
| P04 | direta | vetorial | 3 | classes-9.9-p1 classes-9.10-p1 classes-9.5-p2 | S N N | 1.0 | 1 |
| P04 | direta | vetorial | 5 | classes-9.9-p1 classes-9.10-p1 classes-9.5-p2 modules-6.1-p1 classes-9.2-p7 | S N N N N | 1.0 | 1 |
| P05 | parafrase | lexical | 3 | controlflow-4.5-p2 inputoutput-7.1-p1 classes-9.5.1-p1 | N N N | 0.0 | ausente |
| P05 | parafrase | lexical | 5 | controlflow-4.5-p2 inputoutput-7.1-p1 classes-9.5.1-p1 classes-9.7-p1 controlflow-4.6-p1 | N N N N N | 0.0 | ausente |
| P05 | parafrase | vetorial | 3 | controlflow-4.10-p2 controlflow-4.10-p1 controlflow-4.2-p1 | N N S | 0.2 | 3 |
| P05 | parafrase | vetorial | 5 | controlflow-4.10-p2 controlflow-4.10-p1 controlflow-4.2-p1 introduction-3.2-p2 errors-8.3-p6 | N N S S N | 0.4 | 3 |
| P06 | parafrase | lexical | 3 | classes-9.6-p2 controlflow-4.9.4-p1 controlflow-4.9.7-p1 | N N N | 0.0 | ausente |
| P06 | parafrase | lexical | 5 | classes-9.6-p2 controlflow-4.9.4-p1 controlflow-4.9.7-p1 errors-8.3-p1 inputoutput-7.1.2-p2 | N N N S N | 1.0 | 4 |
| P06 | parafrase | vetorial | 3 | datastructures-5.5-p2 controlflow-4.10-p2 inputoutput-7.1.2-p2 | N N N | 0.0 | ausente |
| P06 | parafrase | vetorial | 5 | datastructures-5.5-p2 controlflow-4.10-p2 inputoutput-7.1.2-p2 introduction-3-p1 controlflow-4.9.7-p3 | N N N N N | 0.0 | ausente |
| P07 | parafrase | lexical | 3 | introduction-3.1.3-p2 classes-9.3.2-p1 controlflow-4.7-p1 | N N N | 0.0 | ausente |
| P07 | parafrase | lexical | 5 | introduction-3.1.3-p2 classes-9.3.2-p1 controlflow-4.7-p1 controlflow-4.7-p2 controlflow-4.9.4-p1 | N N N N N | 0.0 | ausente |
| P07 | parafrase | vetorial | 3 | datastructures-5.6-p1 introduction-3.1.2-p4 classes-9.3.5-p1 | N N N | 0.0 | ausente |
| P07 | parafrase | vetorial | 5 | datastructures-5.6-p1 introduction-3.1.2-p4 classes-9.3.5-p1 classes-9.3.3-p1 introduction-3.1.1-p2 | N N N N N | 0.0 | ausente |
| P08 | parafrase | lexical | 3 | classes-9.2-p2 classes-9.2-p4 classes-9.3.5-p1 | N N N | 0.0 | ausente |
| P08 | parafrase | lexical | 5 | classes-9.2-p2 classes-9.2-p4 classes-9.3.5-p1 classes-9.3.5-p2 controlflow-4.7-p6 | N N N N N | 0.0 | ausente |
| P08 | parafrase | vetorial | 3 | controlflow-4.9.3.5-p1 inputoutput-7.1.2-p2 classes-9.10-p2 | N N N | 0.0 | ausente |
| P08 | parafrase | vetorial | 5 | controlflow-4.9.3.5-p1 inputoutput-7.1.2-p2 classes-9.10-p2 controlflow-4.10-p2 controlflow-4.9.3.3-p1 | N N N N N | 0.0 | ausente |
| P09 | contexto | lexical | 3 | controlflow-4.9.1-p1 classes-9.2-p3 controlflow-4.3-p2 | S N N | 1.0 | 1 |
| P09 | contexto | lexical | 5 | controlflow-4.9.1-p1 classes-9.2-p3 controlflow-4.3-p2 classes-9-p2 classes-9.1-p1 | S N N N N | 1.0 | 1 |
| P09 | contexto | vetorial | 3 | controlflow-4.9.1-p1 errors-8.10-p2 errors-8.9-p3 | S N N | 1.0 | 1 |
| P09 | contexto | vetorial | 5 | controlflow-4.9.1-p1 errors-8.10-p2 errors-8.9-p3 errors-8.3-p1 errors-8.2-p1 | S N N N N | 1.0 | 1 |
| P10 | contexto | lexical | 3 | classes-9.3.5-p1 controlflow-4.7-p3 classes-9.3.2-p1 | S N N | 0.5 | 1 |
| P10 | contexto | lexical | 5 | classes-9.3.5-p1 controlflow-4.7-p3 classes-9.3.2-p1 classes-9.3.5-p2 classes-9.5-p1 | S N N S N | 1.0 | 1 |
| P10 | contexto | vetorial | 3 | classes-9.3.5-p2 classes-9.3.5-p1 classes-9.3.5-p3 | S S N | 1.0 | 1 |
| P10 | contexto | vetorial | 5 | classes-9.3.5-p2 classes-9.3.5-p1 classes-9.3.5-p3 classes-9.3-p1 datastructures-5-p1 | S S N N N | 1.0 | 1 |
| P11 | fora | lexical | 3 | classes-9-p2 classes-9.2-p6 controlflow-4.1-p1 | N N N |  |  |
| P11 | fora | lexical | 5 | classes-9-p2 classes-9.2-p6 controlflow-4.1-p1 datastructures-5.1.4-p2 datastructures-5.6-p1 | N N N N N |  |  |
| P11 | fora | vetorial | 3 | modules-6.4-p2 errors-8.10-p2 controlflow-4.2-p2 | N N N |  |  |
| P11 | fora | vetorial | 5 | modules-6.4-p2 errors-8.10-p2 controlflow-4.2-p2 errors-8.9-p3 controlflow-4.10-p2 | N N N N N |  |  |
| P12 | fora | lexical | 3 | classes-9.3.2-p2 classes-9.4-p3 classes-9.4-p4 | N N N |  |  |
| P12 | fora | lexical | 5 | classes-9.3.2-p2 classes-9.4-p3 classes-9.4-p4 classes-9.9-p1 controlflow-4.10-p1 | N N N N N |  |  |
| P12 | fora | vetorial | 3 | datastructures-5.6-p3 controlflow-4.7-p4 datastructures-5.1.4-p2 | N N N |  |  |
| P12 | fora | vetorial | 5 | datastructures-5.6-p3 controlflow-4.7-p4 datastructures-5.1.4-p2 datastructures-5.1.3-p3 inputoutput-7.1.2-p4 | N N N N N |  |  |
