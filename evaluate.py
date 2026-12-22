"""Compare ungated rankings and the answers ultimately displayed to operators."""
import json
from pathlib import Path

import numpy as np

from engine import DATA, GUIDES, index, search
from replay import capture


def sample_rows(holdout):
    filename = "holdout.json" if holdout else "challenge.json"
    cases = json.loads((DATA / filename).read_text(encoding="utf8"))
    if not holdout:
        for code, error in capture().items():
            yield "exception", code, error
    for code, questions in cases.items():
        for question in questions:
            yield "unknown" if code == "unknown" else "paraphrase", code, question


def measure(rows):
    served = [row for row in rows if row["status"] == "Guide found"]
    return dict(
        n=len(rows),
        word_top1=sum(row["word"] == row["expected"] for row in rows),
        hybrid_top1=sum(row["rank"] == 1 for row in rows),
        top3=sum(row["rank"] <= 3 for row in rows),
        mrr=round(sum(1 / row["rank"] for row in rows) / len(rows), 4),
        served=len(served),
        correct_served=sum(row["rank"] == 1 for row in served),
    )


def run(holdout=False):
    details = []
    for group, expected, query in sample_rows(holdout):
        word, hybrid = index.scores(query)
        ranking = [GUIDES[i]["id"] for i in np.argsort(-hybrid, kind="stable")]
        details.append(dict(
            group=group, query=query, expected=expected,
            word=GUIDES[int(np.argmax(word))]["id"], top=ranking[0],
            rank=ranking.index(expected) + 1 if expected != "unknown" else None,
            status=search(query)["status"], score=round(float(max(hybrid)), 4),
        ))
    metrics = {}
    for name in ("exception", "paraphrase", "combined"):
        subset = [r for r in details if r["group"] == name or (name == "combined" and r["rank"])]
        if subset:
            metrics[name] = measure(subset)
    unknown = [r for r in details if r["group"] == "unknown"]
    metrics["unknown"] = dict(
        n=len(unknown), withheld=sum(r["status"] != "Guide found" for r in unknown)
    )
    return dict(metrics=metrics, details=details)


if __name__ == "__main__":
    results = run()
    results["holdout"] = run(holdout=True)
    Path(__file__).with_name("results.json").write_text(
        json.dumps(results, indent=2), encoding="utf8"
    )
    for label, part in [("Development", results), ("Holdout", results["holdout"])]:
        print(label, part["metrics"])
        for row in part["details"]:
            if row["rank"] != 1 and row["rank"] is not None:
                print("  Miss:", row["query"], "->", row["top"], "expected", row["expected"])
