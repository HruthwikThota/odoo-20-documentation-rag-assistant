"""
Read-only diagnosis of ONE question: where does the expected chunk rank at each retrieval stage?

  python eval/diagnose.py "How do I assign an employee to a department in Odoo 20?" \
         --path new_employee.rst --word department [--group hr] [--llm]

It changes nothing. It uses the same KnowledgeBase and the same steps as rag_core.retrieve().
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from rag_core import KnowledgeBase, bm25_tokens, format_context, REFUSAL

ap = argparse.ArgumentParser()
ap.add_argument("question"); ap.add_argument("--path", required=True, help="end of the expected source_path, e.g. new_employee.rst")
ap.add_argument("--word", required=True, help="a word the expected chunk must contain, e.g. department")
ap.add_argument("--group", default=None); ap.add_argument("--data", default="data"); ap.add_argument("--pool", type=int, default=30)
ap.add_argument("--llm", action="store_true", help="also ask Groq (needs GROQ_API_KEY) and print the answer")
a = ap.parse_args()

kb = KnowledgeBase(a.data)
target = [i for i, m in enumerate(kb.meta) if m["source_path"].endswith(a.path) and a.word.lower() in kb.texts[i].lower()]
print(f"\nchunks in the data: {len(kb.texts)} | filter groups: {len(kb.groups)}")
print(f"target chunks (path ends with {a.path!r} and contains {a.word!r}): {target}")
if not target:
    sys.exit("TARGET NOT IN LOADED DATA -> the problem is the data files, not retrieval. Check that data/chunks.jsonl.gz is the new one.")
for i in target:
    m = kb.meta[i]; print(f"  [{i}] chunk_id={m['chunk_id']} filter_group={m['filter_group']!r} section={m['section']!r}")

allowed = np.ones(len(kb.texts), bool)
if a.group: allowed = np.array([m["filter_group"] == a.group for m in kb.meta])
print("\nfilter:", a.group or "none (All apps)", "| target passes the filter:", [bool(allowed[i]) for i in target])

rank = lambda scores, i: int((scores > scores[i]).sum()) + 1
q = kb.embedder.encode(a.question, normalize_embeddings=True)
sims = np.where(allowed, kb.emb @ q, -1e9); kw = np.where(allowed, kb.bm25.get_scores(bm25_tokens(a.question)), -1e9)
print("query tokens used by BM25:", bm25_tokens(a.question))
print("\nSTAGE 1/2  rank among ALL chunks (pool keeps only the top %d of each)" % a.pool)
for i in target: print(f"  [{i}] dense rank {rank(sims, i)} (cos {sims[i]:.3f}) | BM25 rank {rank(kw, i)} (score {kw[i]:.2f})")

vec_top, kw_top = np.argsort(-sims)[:a.pool], np.argsort(-kw)[:a.pool]
fused = {}
for r in (vec_top, kw_top):
    for n, i in enumerate(r): fused[int(i)] = fused.get(int(i), 0) + 1 / (60 + n)
cands = sorted(fused, key=fused.get, reverse=True)[:a.pool]
print("\nFUSION TOP 10 BEFORE CROSS-ENCODER:")
for pos, i in enumerate(cands[:10], 1):
    print(
        f"{pos}. Chunk {i} | "
        f"{kb.meta[i]['source_path']} | "
        f"{kb.meta[i]['section']}"
    )
print("\nSTAGE 3  fusion candidates:", len(cands), "| target in candidates:", [i in cands for i in target],
      "| fused position:", [cands.index(i) + 1 if i in cands else None for i in target])
if not any(i in cands for i in target): print("  -> target never reached the re-ranker (lost in dense+BM25 retrieval)")

if kb.reranker is not None and cands:
    sc = kb.reranker.predict([(a.question, kb.texts[i]) for i in cands])
    order = [i for _, i in sorted(zip(sc, cands), key=lambda x: x[0], reverse=True)]
    smap = dict(zip(cands, sc))
    print("\nSTAGE 4  cross-encoder: top 10 (score | chunk | section)")
    for i in order[:10]: print(f"  {smap[i]:7.2f} | [{i}] {'<== TARGET' if i in target else ''} {kb.meta[i]['source_path'].split('applications/')[-1]} | {kb.meta[i]['section']}")
    for i in target:
        if i in smap: print(f"  target [{i}] re-ranker score {smap[i]:.2f}, position {order.index(i) + 1} of {len(order)}")
    cands = order

idxs = kb.retrieve(a.question, k=6, group=a.group)
print("\nFINAL context sent to the LLM (k=6 + neighbours):")
for n, i in enumerate(idxs, 1): print(f"  [{n}] {'<== TARGET' if i in target else ''} chunk {i} | {kb.meta[i]['source_path'].split('applications/')[-1]} | {kb.meta[i]['section']}")
print("target in final context:", [i in idxs for i in target])

if a.llm:
    from rag_core import make_llm, answer_question
    key = os.environ.get("GROQ_API_KEY") or sys.exit("set GROQ_API_KEY")
    r = answer_question(kb, make_llm(key), a.question, group=a.group)
    print("\nLLM answer:\n", r["answer"], "\nrefused:", r["refused"])