import csv
from rag_core import KnowledgeBase

kb = KnowledgeBase("data")
stem = lambda p: p.rsplit("/", 1)[-1][:-4]
rerank = kb.reranker

def rows(name):
    with open(f"eval/{name}", encoding="utf-8") as file:
        return [
            r for r in csv.DictReader(file)
            if r["type"] != "out-of-scope"
        ]

def rank(q, expected, k=6, mode="keep"):
    idxs = kb.retrieve(q, k=k, pool=30, mode=mode)[:k]
    return next(
        (n for n, i in enumerate(idxs, 1)
         if stem(kb.meta[i]["source_path"]) == expected),
        None
    )

def metrics(rs):
    n = len(rs)

    def hit(c):
        return sum(1 for r in rs if r and r <= c) / n

    mrr = sum(1 / r for r in rs if r) / n

    return (
        f"Hit@3: {hit(3):.3f} | "
        f"Hit@6: {hit(6):.3f} | "
        f"MRR: {mrr:.3f}"
    )

for title, name in (
    ("MAIN 43", "eval_questions.csv"),
    ("EMPLOYEE 2", "regression_questions.csv")
):
    qs = rows(name)

    kb.reranker = rerank
    A = [rank(r["question"], r["expected_page"]) for r in qs]

    R = [
        rank(r["question"], r["expected_page"], mode="replace")
        for r in qs
    ]

    kb.reranker = None
    B = [rank(r["question"], r["expected_page"]) for r in qs]

    kb.reranker = rerank

    print(f"\n{title}")
    print(f"A Current pipeline : {metrics(A)}")
    print(f"B Without reranker: {metrics(B)}")
    print(f"Replace reference : {metrics(R)}")

    print("\nIndividual question results:")
    for r, a, b in zip(qs, A, B):
        print(f"Question: {r['question']}")
        print(f"With CrossEncoder: {a}")
        print(f"Without CrossEncoder: {b}")
        print()