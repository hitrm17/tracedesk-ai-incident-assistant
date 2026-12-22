"""Build a self-contained GitHub Pages demo from the Python index."""
import json
from pathlib import Path

import engine

ROOT = Path(__file__).parent


def vectorizer(v):
    return {"vocab": {k: int(i) for k, i in v.vocabulary_.items()}, "idf": v.idf_.tolist()}


def sparse(matrix):
    return [{str(i): float(x) for i, x in enumerate(row) if x} for row in matrix]


def export():
    ix = engine.index
    state = dict(
        word=vectorizer(ix.word), char=vectorizer(ix.char), stop=engine.WORDS,
        docs=ix.docs, tf=sparse(ix.tf), norm=ix.norm.ravel().tolist(), idf=ix.idf.tolist(),
        margin=engine.MARGIN, threshold=engine.CUTOFF, weights=engine.WEIGHTS,
        w=sparse(ix.w.toarray()), c=sparse(ix.c.toarray()),
        terms={d["id"]: sorted(ix.terms[i]) for i, d in enumerate(ix.docs)},
    )
    data = json.dumps(state, separators=(",", ":")).replace("<", r"\u003c")
    scripts = [f"const M={data}"]
    scripts.extend((ROOT / "web" / name).read_text(encoding="utf8")
                   for name in ("vector.js", "local.js"))
    html = (ROOT / "index.html").read_text(encoding="utf8")
    marker = "/* offline index */"
    if html.count(marker) != 1:
        raise ValueError("Missing or duplicate index marker")
    html = html.replace(marker, ";\n".join(scripts))
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(html, encoding="utf8")


if __name__ == "__main__":
    export()
