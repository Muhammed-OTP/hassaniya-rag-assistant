"""Step 3: measure the search.

Leave-one-out: each question is taken out of the index, then searched.
The search is right when it finds the same situation through the other questions.
A situation with only one question cannot be tested this way and is skipped.

    python -m src.evaluate --methods bm25_words bm25_letters
"""
import argparse
import csv
import os
from collections import Counter, defaultdict

from .corpus import load_corpus
from .search import METHODS, rank_answers


def evaluate(questions, make_method):
    group_size = Counter(q.answer_id for q in questions)
    rows = []
    for i, q in enumerate(questions):
        if group_size[q.answer_id] < 2:
            continue
        others = questions[:i] + questions[i + 1:]
        method = make_method().fit([o.text for o in others])
        scores = method.scores(q.text)
        ranking = rank_answers(scores, [o.answer_id for o in others])
        target = dict(ranking)[q.answer_id]
        # Ties count against the method: no shared unit at all is a failure
        rank = sum(score >= target for _, score in ranking)
        rows.append({"question_id": q.id, "language": q.language, "origin": q.origin, "expected": q.answer_id,
                     "found": ranking[0][0], "rank": rank})
    return rows


def summary(rows):
    n = len(rows)
    return {"questions": n,
            "recall@1": sum(r["rank"] <= 1 for r in rows) / n,
            "recall@3": sum(r["rank"] <= 3 for r in rows) / n,
            "mrr": sum(1 / r["rank"] for r in rows) / n}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", default="data/corpus.xlsx")
    parser.add_argument("--methods", nargs="+", default=list(METHODS), choices=list(METHODS))
    parser.add_argument("--out", default="results/scores.csv")
    args = parser.parse_args()

    questions, _ = load_corpus(args.corpus)
    table = []
    for name in args.methods:
        rows = evaluate(questions, METHODS[name])
        groups = defaultdict(list)
        for row in rows:
            # Real and constructed questions are never mixed in one score
            groups[row["origin"], "all"].append(row)
            groups[row["origin"], row["language"]].append(row)
        for (origin, language), part in sorted(groups.items(), reverse=True):
            table.append({"method": name, "origin": origin, "language": language, **summary(part)})

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(table[0]))
        writer.writeheader()
        for row in table:
            writer.writerow({k: f"{v:.3f}" if isinstance(v, float) else v for k, v in row.items()})
    for r in table:
        print(f"{r['method']:<14}{r['origin']:<13}{r['language']:<11}n={r['questions']:<5}"
              f"R@1={r['recall@1']:.2f}  R@3={r['recall@3']:.2f}  MRR={r['mrr']:.2f}")


if __name__ == "__main__":
    main()
