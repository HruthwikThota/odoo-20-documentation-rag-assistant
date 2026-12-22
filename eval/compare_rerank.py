"""
Compare the re-ranking strategies on your real data and models, so the choice is made by numbers.

  python eval/compare_rerank.py

Prints hit@3 / hit@6 / MRR for each mode on eval_questions.csv (in-scope only) and on regression_questions.csv
(questions that failed in testing: add new failures there, they are kept apart so the main test set stays unchanged).
Then set RERANK_MODE in rag_core.py to the mode with the best results on BOTH files.
"""
import csv, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from rag_core import KnowledgeBase

here = os.path.dirname(os.path.abspath(__file__))
kb = KnowledgeBase(sys.argv[1] if len(sys.argv) > 1 else "data")
stem = lambda p: p.rsplit("/", 1)[-1][:-4]

def load(name):
    return [r for r in csv.DictReader(open(os.path.join(here, name), encoding="utf-8")) if r["type"] != "out-of-scope"]

def run(rows, mode, k=6):
    h3 = h6 = mrr = 0; misses = []
    for r in rows:
        idxs = kb.retrieve(r["question"], k=k, mode=mode)[:k]
        rk = next((n for n, i in enumerate(idxs, 1) if stem(kb.meta[i]["source_path"]) == r["expected_page"]), None)
        if rk: h3 += rk <= 3; h6 += rk <= k; mrr += 1 / rk
        else: misses.append(r["question"])
    n = len(rows); return round(h3 / n, 3), round(h6 / n, 3), round(mrr / n, 3), misses

sets = {"main (eval_questions.csv)": load("eval_questions.csv"), "regression (regression_questions.csv)": load("regression_questions.csv")}
for title, rows in sets.items():
    print(f"\n{title}: {len(rows)} questions")
    for mode in ("replace", "keep", "blend", "page"):
        t = time.time(); a, b, c, miss = run(rows, mode)
        print(f"  {mode:8s} hit@3 {a:.3f} | hit@6 {b:.3f} | MRR {c:.3f} | {len(miss)} misses | {(time.time()-t)/len(rows):.2f}s/question")
        for q in miss[:5]: print("       miss:", q)