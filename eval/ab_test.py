# ab_test.py - A/B: with vs without the cross-encoder (read-only experiment)
import csv, rag_core
from rag_core import KnowledgeBase

kb = KnowledgeBase("data")
stem = lambda p: p.rsplit("/", 1)[-1][:-4]
rerank = kb.reranker

def rows(name):
    return [r for r in csv.DictReader(open(f"eval/{name}", encoding="utf-8")) if r["type"] != "out-of-scope"]

def rank(q, expected, k=6, mode=None):
    idxs = kb.retrieve(q, k=k, mode=mode)[:k]
    return next((n for n, i in enumerate(idxs, 1) if stem(kb.meta[i]["source_path"]) == expected), None)

def metrics(rs):
    n = len(rs); f = lambda c: sum(1 for r in rs if r and r <= c) / n
    return f"hit@3 {f(3):.3f} | hit@6 {f(6):.3f} | MRR {sum(1/r for r in rs if r)/n:.3f}"

for title, name in (("MAIN 43", "eval_questions.csv"), ("EMPLOYEE 2", "regression_questions.csv")):
    qs = rows(name)
    kb.reranker = rerank;  A = [rank(r["question"], r["expected_page"]) for r in qs]
    R = [rank(r["question"], r["expected_page"], mode="replace") for r in qs]
    kb.reranker = None;    B = [rank(r["question"], r["expected_page"]) for r in qs]
    kb.reranker = rerank
    print(f"\n{title}\n  A current (keep)    : {metrics(A)}\n  B no cross-encoder  : {metrics(B)}\n  ref replace (old)   : {metrics(R)}")
    for r, a, b in zip(qs, A, B):
        if a != b: print(f"   differs: A rank {a} | B rank {b} | {r['question']}")