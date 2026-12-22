# Odoo 20.0 Docs Assistant (RAG)

A question-answering assistant for **Odoo clients and entrepreneurs**. Ask how to do something in Odoo
(sales, inventory, accounting, HR, manufacturing, ...) and get a step-by-step answer **with citations to the
official documentation page it came from**. If the docs do not contain the answer, it says so instead of guessing.

**Live demo:** _add your Streamlit link here_

## How it works

```
Odoo 20.0 user docs (.rst, 959 pages, all applications)
   -> parsed with Docutils (tables, lists, admonitions, code kept intact)
   -> split by headings, then into ~700-character chunks, hard limit 256 model tokens
   -> each chunk carries source_path, filter_group, URL status and content status
   -> embedded with all-MiniLM-L6-v2 (384 dimensions)
   -> question: vector search + keyword (BM25) search, merged
   -> cross-encoder re-ranker, one chunk per section, plus neighbouring chunks
   -> prompt: "answer ONLY from the context, cite [n], or refuse"
   -> Groq GPT-OSS 120B
   -> answer + source pages
```

Built by following the structure of the Innomatics RAG case study (load, split, embed, store, retrieve, prompt,
generate, inspect, evaluate), then extended with hybrid retrieval and a re-ranker.

| Case-study step | Where it is here |
|---|---|
| Load documents (5) | Preprocessing notebook: 959 `.rst` files, Docutils-based converter |
| Split into chunks (6) | Heading-aware split, ~700 chars, 256-token hard limit, overlap 120 |
| Embedding model (7) | `all-MiniLM-L6-v2`, normalised, CPU |
| Vector database (8) | No separate database: embeddings are stored in `embeddings.npy` and searched with NumPy cosine similarity (dot product of normalised vectors), alongside BM25 keyword search and a cross-encoder re-ranker |
| Similarity search / retriever (9-10) | `KnowledgeBase.retrieve()` in `rag_core.py` |
| Groq GPT-OSS 120B (11) | `make_llm()` |
| Prompt template + context (12-13) | `PROMPT`, `format_context()` |
| Chain and sources (14-15) | `answer_question()` |
| Inspect retrieval, evaluate (17-18) | `eval/evaluate.py` + `eval/eval_questions.csv` (43 in-scope retrieval questions; the file also lists 7 out-of-scope questions for the pending answer-level check) |

## Results

Measured with `python eval/evaluate.py` on my local machine, using the real embedding model and re-ranker
(page-level: did the expected documentation page appear in the top 6 retrieved chunks?).
Test set: 43 in-scope questions (`eval/eval_questions.csv`), written and labelled by me.

| Retrieval metric | Vector only | Hybrid + re-ranker |
|---|---|---|
| Questions | 43 | 43 |
| Hit-rate@3 | 0.953 | **0.977** |
| Hit-rate@6 | 0.977 | **1.000** |
| MRR | 0.843 | **0.866** |
| Avg retrieval time | 0.009 s | 1.257 s |
| Misses | 1 | **0** |

The hybrid retriever (vector + keyword search, cross-encoder re-ranker) found the expected page for all 43 questions.
The gain over vector-only search is small on this set, and it costs about 1.2 s more per question on CPU.

The 7 out-of-scope questions are used only for answer-level checks (`python eval/evaluate.py --llm`: refusal accuracy,
false refusals, citations). Those results have not been measured yet.

Limits of this evaluation: the set is small and hand-labelled, it checks only whether the right page was retrieved
(not whether the final answer is correct), and the retriever was tuned while debugging individual questions
(a keyword-search stopword list and keeping the top 2 merged hits ahead of the re-ranker),
so these numbers are indicative, not a benchmark.

## Data and links

- Source: the official Odoo 20.0 user documentation (`odoo/documentation`, `content/applications`), a 959-file snapshot.
  Licence CC BY-SA 4.0. This project is not affiliated with Odoo S.A.
- A source link is shown only when the page URL was checked and exists. Otherwise the section name is shown without a link.
- Pages that differ from the current docs are flagged in the sources list.

## Known limitations

- Covers the **user documentation** only. Not the developer docs, the administration docs, pricing or your own database.
- Screenshots are not indexed, only text.
- Questions that need several pages combined are weaker than single-page how-to questions.
- The model can occasionally over-refuse or skip a step; every answer shows its sources so it can be checked.
- Uses Groq's free tier, so it can be rate-limited at busy times.

## Run it locally

```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then put your Groq key inside
streamlit run app.py
```

Put `chunks.jsonl.gz` and `embeddings.npy` (exported from the notebook) in the `data/` folder first.
**Never commit your API key.** `.streamlit/secrets.toml` is already in `.gitignore`.

## Deploy on Streamlit Community Cloud (free)

1. Push this folder to a public GitHub repository.
2. On share.streamlit.io choose **New app**, pick the repo, main file `app.py`.
3. Open **Advanced settings > Secrets** and add `GROQ_API_KEY = "..."`.
4. If the app runs out of memory, add `USE_RERANKER = "0"` to the secrets (a bit less accurate, much lighter).

## Attribution

The documentation text comes from [odoo/documentation](https://github.com/odoo/documentation) (branch 20.0),
licensed **CC BY-SA 4.0**. The derived chunk files in `data/` carry the same license.
This project is independent and not affiliated with Odoo S.A.