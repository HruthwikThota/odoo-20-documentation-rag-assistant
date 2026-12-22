"""
rag_core.py  -  the RAG pipeline in one small file.

It follows the same steps as the Innomatics case study (Upender Muthyala):
  load documents -> chunks -> embeddings -> vector search -> retriever
  -> prompt template -> Groq GPT-OSS 120B -> grounded answer + sources

Two things differ from the classroom version, on purpose:
- the chunks and embeddings are built once in Colab and loaded from files here
- the retriever is better: vector search + keyword search + re-ranker
"""
import gzip, json, re, time
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"      # Step 7 of the PDF
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
LLM_MODEL = "openai/gpt-oss-120b"                            # Step 11 of the PDF
FUSION_KEEP = 2      # the best N hits of the dense + keyword merge always reach the context, whatever the re-ranker says
RERANK_MODE = "keep"  # how the re-ranker is combined with the dense + keyword merge:
                      #   "keep"  : top FUSION_KEEP merge hits first, then the re-ranker order (current behaviour)
                      #   "blend" : rank-blend of merge rank and re-ranker rank (the re-ranker can no longer veto a chunk alone)
                      #   "page"  : "blend" plus a bonus for chunks whose page has several hits in the candidate pool
                      # Pick the winner with: python eval/compare_rerank.py
PAGE_WEIGHT = 0.5    # strength of the page bonus in "page" mode
REWRITE_WEIGHT = 0.5

REWRITE_PROMPT = ChatPromptTemplate.from_template("""
Convert the user's question into a short search query matching the
language used in official Odoo documentation.

Rules:
- Identify the relevant Odoo field, menu, tab or setting.
- Convert general actions such as change, modify or update into
  the specific UI operation described in documentation.
- Prefer terms such as select, enter, click, configure and choose.
- Preserve the user's original intent.
- Do not invent menu names or steps.
- Return only one search query.

Example:
User: How do I change an employee's manager?
Search query: Select the employee's manager using the drop-down menu.

Question: {question}
Search query:
""")

_rewrite_cache = {}
REFUSAL = "The supplied Odoo documentation does not contain this information."

# Step 12 of the PDF: the prompt template
PROMPT = ChatPromptTemplate.from_template("""You are an Odoo 20.0 documentation assistant.
Answer ONLY from the numbered context below.
- If the context covers the question even partly, answer with what it covers.
- Use exactly this sentence only if nothing in the context is relevant:
  "The supplied Odoo documentation does not contain this information."
- Include EVERY step in the context that is needed to complete the task, in order,
  including prerequisite settings that must be enabled first.
- Write short steps. End every step with its source number in plain brackets like [2].
- Do not add a separate source list.

Context:
{context}

Question: {question}

Answer:""")


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


# Filler words carry no meaning for keyword search. Without this list, a question such as
# "How do I assign an employee to a department in Odoo 20?" is scored mostly on "how do i an to a in",
# which pushed the page that holds the Department field out of the keyword top 30.
STOPWORDS = frozenset("""a an and are as at be by can could do does for from how i if in into is it my of on or our
so that the their then there these this to us we what when where which who why will with would you your should about via""".split())


def bm25_tokens(text):
    """Tokens for the keyword (BM25) index and query: same as tokenize(), minus filler words."""
    words = [w for w in tokenize(text) if w not in STOPWORDS]
    return words or tokenize(text)          # never return an empty query


class KnowledgeBase:
    """Steps 5-10: documents, chunks, embeddings, vector store, retriever."""

    def __init__(self, data_dir="data", use_reranker=True):
        # chunks (already split) and their embeddings (already computed in Colab)
        with gzip.open(f"{data_dir}/chunks.jsonl.gz", "rt", encoding="utf-8") as f:
            rows = [json.loads(line) for line in f]
        self.texts = [r["text"] for r in rows]
        self.meta = [r["meta"] for r in rows]
        self.emb = np.load(f"{data_dir}/embeddings.npy").astype("float32")
        assert len(self.texts) == len(self.emb), "chunks and embeddings must match"

        self.embedder = SentenceTransformer(EMBED_MODEL, device="cpu")
        self.reranker = CrossEncoder(RERANK_MODEL, device="cpu") if use_reranker else None
        self.bm25 = BM25Okapi([bm25_tokens(t) for t in self.texts])
        missing = [f for f in ("source_path", "chunk_id", "filter_group", "section", "h1") if not all(f in m for m in self.meta)]
        if missing:
            raise ValueError(f"chunks.jsonl.gz metadata is missing required fields: {missing}")

        # (id, label) pairs for the application filter in the sidebar
        labels = {m["filter_group"]: m.get("filter_label") or m["filter_group"] for m in self.meta}
        self.groups = sorted(labels.items(), key=lambda kv: kv[1].lower())

        # lets us find the chunk just before / after another chunk on the same page (pages are identified by source_path)
        self.by_id = {}
        for i, m in enumerate(self.meta):
            try:
                self.by_id[(m["source_path"], int(m["chunk_id"]))] = i
            except (TypeError, ValueError):
                pass

    def _section(self, i):
        m = self.meta[i]
        return (m.get("source_path"), m.get("h1"), m.get("h2"), m.get("h3"))

    def retrieve(self, question, k=6, group=None, pool=30, mode=None, extra_queries=None):
        """Return chunk indices: vector + keyword search, merged, re-ranked, de-duplicated."""
        allowed = np.ones(len(self.texts), dtype=bool)
        if group:
            allowed = np.array([m.get("filter_group") == group for m in self.meta])

        # 1) vector search (cosine similarity; vectors are normalised)
        q = self.embedder.encode(question, normalize_embeddings=True)
        sims = np.where(allowed, self.emb @ q, -1e9)
        vec_top = np.argsort(-sims)[:pool]

        # 2) keyword search
        kw = np.where(allowed, self.bm25.get_scores(bm25_tokens(question)), -1e9)
        kw_top = np.argsort(-kw)[:pool]

        # 3) merge rankings using weighted reciprocal rank fusion
        rankings = [(vec_top, 1.0), (kw_top, 1.0)]

        for xq in (extra_queries or []):
            xq_emb = self.embedder.encode(xq, normalize_embeddings=True)
            xs = np.where(allowed, self.emb @ xq_emb, -1e9)
            xk = np.where(allowed, self.bm25.get_scores(bm25_tokens(xq)), -1e9)

            rankings.append((np.argsort(-xs)[:pool], REWRITE_WEIGHT))
            rankings.append((np.argsort(-xk)[:pool], REWRITE_WEIGHT))

        fused = {}
        for ranking, weight in rankings:
            for rank, i in enumerate(ranking):
                fused[int(i)] = fused.get(int(i), 0) + weight / (60 + rank)
        cands = [i for i in sorted(fused, key=fused.get, reverse=True) if allowed[i]][:pool]
        if not cands:
            return []

        # 4) re-rank with a cross-encoder. The re-ranker (trained on web search passages) can wrongly demote short,
        #    field-list style chunks that the dense + keyword merge ranked well, so it is not allowed to decide alone.
        if self.reranker is not None:
            mode = mode or RERANK_MODE
            scores = self.reranker.predict([(question, self.texts[i]) for i in cands])
            ranked = [i for _, i in sorted(zip(scores, cands), key=lambda x: x[0], reverse=True)]
            if mode == "replace":                         # classroom behaviour: re-ranker order only
                cands = ranked
            elif mode == "keep":
                keep = cands[:FUSION_KEEP]
                cands = keep + [i for i in ranked if i not in keep]
            else:                                         # "blend" / "page"
                fpos = {i: n for n, i in enumerate(cands, 1)}
                cpos = {i: n for n, i in enumerate(ranked, 1)}
                page_sum = {}
                if mode == "page":
                    for i in cands:
                        p = self.meta[i].get("source_path")
                        page_sum[p] = page_sum.get(p, 0.0) + fused[i]
                key = {i: 1 / (60 + fpos[i]) + 1 / (60 + cpos[i])
                          + (PAGE_WEIGHT * page_sum[self.meta[i].get("source_path")] if mode == "page" else 0.0)
                       for i in cands}
                cands = sorted(cands, key=lambda i: (-key[i], fpos[i]))

        # 5) at most one chunk per page section, so one section cannot fill every slot
        picked, seen = [], set()
        for i in cands:
            if self._section(i) not in seen:
                seen.add(self._section(i)); picked.append(i)
            if len(picked) == k:
                break
        for i in cands:
            if len(picked) == k:
                break
            if i not in picked:
                picked.append(i)

        # 6) add the neighbouring chunks, because a section may be split across chunks
        out = list(picked)
        for i in picked:
            try:
                cid = int(self.meta[i].get("chunk_id"))
            except (TypeError, ValueError):
                continue
            for nid in (cid - 1, cid + 1):
                j = self.by_id.get((self.meta[i].get("source_path"), nid))
                if j is not None and j not in out and (not group or allowed[j]):
                    out.append(j)
        return out[: k + 6]


def format_context(kb, idxs):
    """Step 13: combine the retrieved chunks into one numbered context string."""
    return "\n\n".join(f"[{n}] {kb.texts[i]}" for n, i in enumerate(idxs, 1))


def make_llm(api_key):
    """Step 11: Groq-hosted GPT-OSS 120B."""
    return ChatGroq(model=LLM_MODEL, temperature=0, max_tokens=1500,
                    reasoning_effort="medium", api_key=api_key)


def make_rewriter(api_key):
    """Create a separate LLM instance for documentation-style query rewriting."""
    return ChatGroq(
        model=LLM_MODEL,
        temperature=0,
        max_tokens=150,
        reasoning_effort="low",
        api_key=api_key
    )


def rewrite_query(rewriter, question):
    """Rewrite a user question for retrieval without changing the original question."""
    if rewriter is None:
        return None

    if question in _rewrite_cache:
        return _rewrite_cache[question]

    try:
        chain = REWRITE_PROMPT | rewriter | StrOutputParser()
        rewritten = chain.invoke({"question": question}).strip().strip('"')

        if 3 <= len(rewritten) <= 300 and rewritten.lower() != question.lower():
            _rewrite_cache[question] = rewritten
            return rewritten

    except Exception as e:
        print(f"Query rewriting failed: {e}")

    return None


def answer_question(kb, llm, question, k=6, group=None, rewriter=None):
    """Retrieve using original + rewritten query, then generate answer using original question."""
    xq = rewrite_query(rewriter, question)

    idxs = kb.retrieve(
        question,
        k=k,
        group=group,
        extra_queries=[xq] if xq else None
    )
    chain = PROMPT | llm | StrOutputParser()
    text, error = None, None
    for attempt in range(3):
        try:
            text = chain.invoke({"context": format_context(kb, idxs), "question": question})
            break
        except Exception as e:                      # rate limit etc.
            error = str(e)
            time.sleep(5 * (attempt + 1))
    if text is None:
        return {"answer": None, "error": error, "sources": [], "refused": False}

    nums = {int(n) for g in re.findall(r"[\[【]([\d,\s]+)[\]】]", text)
            for n in re.findall(r"\d+", g)}
    sources = []                                     # every cited number is listed
    for n in sorted(nums):
        if 1 <= n <= len(idxs):
            m = kb.meta[idxs[n - 1]]
            url = m.get("source_url") if m.get("url_status") == "verified" else ""     # a link only when it was verified
            sources.append({"n": n, "section": m.get("section"), "url": url or "", "source_path": m.get("source_path"),
                            "current_content": m.get("current_content", "")})
    return {"answer": text, "error": None, "sources": sources, "refused": REFUSAL in text}