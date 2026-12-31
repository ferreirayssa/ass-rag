"""Exporta todos os chunks para leitura humana. Use para escolher os IDs esperados, sem usar as buscas."""
from comum import RAIZ, conectar

with conectar() as banco:
    linhas = banco.execute("SELECT id, conteudo FROM chunks "
                           "ORDER BY string_to_array(secao, '.')::int[], parte").fetchall()
texto = "\n\n---\n\n".join(f"## {i}\n\n{c}" for i, c in linhas)
(RAIZ / "corpus" / "chunks.md").write_text(texto + "\n", encoding="utf-8", newline="\n")
print(f"{len(linhas)} chunks em corpus/chunks.md")
