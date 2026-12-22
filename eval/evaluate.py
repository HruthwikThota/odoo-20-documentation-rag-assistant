"""
Evaluate the retriever (and optionally the full answers) on eval/eval_questions.csv.

  python eval/evaluate.py                 # retrieval only: free and fast
  python eval/evaluate.py --llm           # also runs Groq answers (needs GROQ_API_KEY), slower

"expected_page" is the file name (without .rst) of the documentation page that should be retrieved.
The test set is small and hand-labelled: treat the numbers as indicative, not as a benchmark.
"""
import argparse, csv, os, re, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from rag_core import KnowledgeBase, make_llm, answer_question, REFUSAL

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data"); ap.add_argument("--k", type=int, default=6)
ap.add_argument("--questions", default=os.path.join(os.path.dirname(__file__), "eval_questions.csv"))
ap.add_argument("--llm", action="store_true"); ap.add_argument("--out", default="eval/results")
args = ap.parse_args()

rows = list(csv.DictReader(open(args.questions, encoding="utf-8")))
kb = KnowledgeBase(args.data)
stem = lambda path: path.rsplit("/", 1)[-1][:-4]

def vector_only(q, k):
    s = kb.emb @ kb.embedder.encode(q, normalize_embeddings=True)
    return list(np.argsort(-s)[:k])

def rank_of(idxs, expected):
    for r, i in enumerate(idxs, 1):
        if stem(kb.meta[i]["source_path"]) == expected: return r
    return None

known = {stem(m["source_path"]) for m in kb.meta}
missing = sorted({r["expected_page"] for r in rows if r["type"] != "out-of-scope"} - known)
if missing: print("WARNING: expected pages not in the data (they will count as misses):", missing)

def run(fn, k):
    res = []
    for r in rows:
        if r["type"] == "out-of-scope": continue
        t0 = time.time(); idxs = fn(r["question"], k)[:k]; dt = time.time() - t0
        rk = rank_of(idxs, r["expected_page"])
        res.append({"question": r["question"], "expected": r["expected_page"], "rank": rk, "sec": dt})
    return res

def summarize(res, k):
    n = len(res); hit = lambda c: sum(1 for x in res if x["rank"] and x["rank"] <= c) / n
    return {"n_questions": n, "hit@3": round(hit(3), 3), f"hit@{k}": round(hit(k), 3),
            "MRR": round(sum(1 / x["rank"] for x in res if x["rank"]) / n, 3), "avg_sec": round(sum(x["sec"] for x in res) / n, 3)}

base = run(vector_only, args.k); up = run(lambda q, k: kb.retrieve(q, k=k), args.k)
print("vector only      :", summarize(base, args.k)); print("hybrid + rerank  :", summarize(up, args.k))
for name, res in (("vector only", base), ("hybrid + rerank", up)):
    miss = [x for x in res if not x["rank"]]
    print(f"\n[{name}] misses ({len(miss)}):"); [print("  -", x["question"], "(expected:", x["expected"] + ")") for x in miss]

os.makedirs(args.out, exist_ok=True)
with open(f"{args.out}/retrieval_hybrid.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(up[0])); w.writeheader(); w.writerows(up)

if args.llm:
    key = os.environ.get("GROQ_API_KEY")
    if not key: sys.exit("Set GROQ_API_KEY to use --llm")
    llm, out = make_llm(key), []
    for r in rows:
        res = answer_question(kb, llm, r["question"], k=args.k)
        ans = res["answer"] or ""
        cited = {stem(s["source_path"]) for s in res["sources"]}
        out.append({"question": r["question"], "type": r["type"], "expected": r["expected_page"], "refused": res["refused"],
                    "has_citation": bool(res["sources"]), "cited_expected": r["expected_page"] in cited, "error": res["error"] or "", "answer": ans})
        print(f"{len(out)}/{len(rows)}", end="\r"); time.sleep(6)
    oos = [x for x in out if x["type"] == "out-of-scope"]; ins = [x for x in out if x["type"] != "out-of-scope"]
    ok = [x for x in ins if not x["refused"] and not x["error"]]
    print("\nrefusal accuracy (out-of-scope refused):", round(sum(x["refused"] for x in oos) / len(oos), 3))
    print("false-refusal rate (in-scope refused)  :", round(sum(x["refused"] for x in ins) / len(ins), 3))
    print("answers with a citation                :", round(sum(x["has_citation"] for x in ok) / max(1, len(ok)), 3))
    print("answers citing the expected page       :", round(sum(x["cited_expected"] for x in ins) / len(ins), 3))
    print("questions with an API error            :", sum(1 for x in out if x["error"]))
    with open(f"{args.out}/answers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
