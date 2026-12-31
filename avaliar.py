"""Secao 5: compara as buscas lexical e vetorial usando os rotulos humanos de perguntas.json."""
import csv
import json
import statistics

from buscas import busca_lexical, busca_vetorial, cronometrar
from comum import RAIZ, RESULTADOS, conectar

REPETICOES = 10


def main():
    perguntas = json.loads((RAIZ / "perguntas.json").read_text(encoding="utf-8"))
    linhas = []
    with conectar() as banco:
        existentes = {i for (i,) in banco.execute("SELECT id FROM chunks")}
        for p in perguntas:
            faltando = set(p["esperados"]) - existentes
            assert not faltando, f"{p['id']}: IDs que nao existem no banco: {faltando}"
            assert p["categoria"] == "fora" or p["esperados"], f"{p['id']}: faltam os IDs esperados"
        busca_vetorial(banco, "aquecimento")  # carrega o modelo antes de medir

        for p in perguntas:
            esperados = set(p["esperados"])
            for metodo, buscar in (("lexical", busca_lexical), ("vetorial", busca_vetorial)):
                for k in (3, 5):
                    medidas = [cronometrar(buscar, banco, p["pergunta"], k) for _ in range(REPETICOES)]
                    achados = medidas[0][0]
                    ids = [c["id"] for c in achados]
                    linha = {
                        "pergunta": p["id"], "categoria": p["categoria"],
                        "ids_esperados": " ".join(p["esperados"]), "metodo": metodo, "k": k,
                        "ids_retornados": " ".join(ids),
                        "relevancia_humana": " ".join("S" if i in esperados else "N" for i in ids),
                        "distancias": " ".join(f"{c['distancia']:.4f}" for c in achados if "distancia" in c),
                        "recall": "", "primeiro_relevante": "", "rr": "",
                        "latencia_ms": round(statistics.median(m[1] for m in medidas), 2)}
                    if p["categoria"] != "fora":  # fora da cobertura nao entra em Recall e MRR
                        posicao = next((n for n, i in enumerate(ids, 1) if i in esperados), 0)
                        linha["recall"] = round(len(esperados & set(ids)) / len(esperados), 4)
                        linha["primeiro_relevante"] = posicao or "ausente"
                        linha["rr"] = round(1 / posicao, 4) if posicao else 0
                    linhas.append(linha)

    RESULTADOS.mkdir(exist_ok=True)
    with open(RESULTADOS / "avaliacao.csv", "w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, linhas[0], delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)

    texto = ["# Resumo da avaliacao\n", "| Metodo | k | Recall@k medio | MRR | Latencia mediana |",
             "|---|---|---|---|---|"]
    for metodo in ("lexical", "vetorial"):
        for k in (3, 5):
            grupo = [l for l in linhas if l["metodo"] == metodo and l["k"] == k and l["rr"] != ""]
            texto.append(f"| {metodo} | {k} | {statistics.mean(l['recall'] for l in grupo):.3f} | "
                         f"{statistics.mean(l['rr'] for l in grupo):.3f} | "
                         f"{statistics.median(l['latencia_ms'] for l in grupo):.1f} ms |")
    texto += ["\nA latencia vetorial inclui gerar o embedding da pergunta.\n",
              "| Pergunta | Categoria | Metodo | k | IDs retornados | Relevante? | Recall | 1o relevante |",
              "|---|---|---|---|---|---|---|---|"]
    texto += ["| " + " | ".join(str(l[c]) for c in ("pergunta", "categoria", "metodo", "k", "ids_retornados",
              "relevancia_humana", "recall", "primeiro_relevante")) + " |" for l in linhas]
    (RESULTADOS / "avaliacao.md").write_text("\n".join(texto) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(texto[:7]))


if __name__ == "__main__":
    main()
