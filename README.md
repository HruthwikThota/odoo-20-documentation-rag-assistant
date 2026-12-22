# Odoo 20.0 Documentation RAG Assistant

An AI-powered Retrieval-Augmented Generation (RAG) assistant for **Odoo 20.0 user documentation**.

Users can ask questions about Odoo applications such as Sales, CRM, Inventory, Accounting, Human Resources, Manufacturing, and more.

The assistant retrieves relevant information from official Odoo documentation and generates step-by-step answers with source citations. When the documentation does not contain sufficient information, the assistant communicates this instead of inventing an answer.

**Live Demo:** Coming soon.

**GitHub Repository:** https://github.com/HruthwikThota/odoo-20-documentation-rag-assistant

---

## 1. Project Overview

This project implements a documentation-based question-answering system using LangChain, embeddings, hybrid retrieval, query rewriting, CrossEncoder reranking, and Groq LLM integration.

### Key Features

- Retrieval-Augmented Generation using official Odoo 20.0 documentation.
- Documentation preprocessing using Docutils.
- Heading-aware document chunking.
- Semantic search using Sentence Transformers.
- Keyword retrieval using BM25.
- Hybrid retrieval using Reciprocal Rank Fusion.
- LLM-based query rewriting to improve retrieval.
- CrossEncoder-based reranking.
- Context-aware answer generation using Groq.
- Source citations linking answers to documentation pages.
- Refusal handling for unsupported questions.
- Streamlit-based interactive user interface.

---

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| LLM Framework | LangChain |
| LLM Provider | Groq |
| Language Model | openai/gpt-oss-120b |
| Embedding Model | all-MiniLM-L6-v2 |
| Keyword Retrieval | BM25 |
| Semantic Retrieval | NumPy cosine similarity |
| Reranking | CrossEncoder |
| Document Processing | Docutils |
| Frontend | Streamlit |
| Dataset Format | JSONL, NumPy |
| Evaluation | Python, CSV |

---

## 3. System Architecture

```text
             Odoo 20.0 Documentation
                       |
                       v
              Document Preprocessing
                       |
                       v
                 Document Splitting
                       |
                       v
                Text Embeddings
                       |
                       v
              Stored Knowledge Base
               /              \
              /                \
       Chunks JSONL        Embeddings NPY


              USER QUESTION
                    |
                    v
             Query Rewriting
                    |
                    v
          Hybrid Retrieval System
             /            \
            /              \
      Dense Search       BM25 Search
            \              /
             \            /
          Reciprocal Rank Fusion
                    |
                    v
           CrossEncoder Reranking
                    |
                    v
             Context Selection
                    |
                    v
             Prompt Construction
                    |
                    v
              Groq GPT-OSS 120B
                    |
                    v
          Answer with Source Citations
```

The system uses the original user question for answer generation. The rewritten query serves as an additional retrieval signal.

---

## 4. Document Processing and Knowledge Base

The knowledge base was prepared using the official Odoo 20.0 documentation repository.

**Dataset details:**

| Description | Details |
|---|---|
| Documentation source | Odoo 20.0 |
| Source files | 959 RST files |
| Processed chunks | 13,085 |
| Embedding dimensions | 384 |
| Embedding model | all-MiniLM-L6-v2 |
| Chunk storage | chunks.jsonl.gz |
| Embedding storage | embeddings.npy |

### Preprocessing Workflow

1. Load the official Odoo documentation files.
2. Parse RST documents using Docutils.
3. Preserve document structure, including headings, lists, tables, and code.
4. Split documents into heading-aware chunks.
5. Apply chunk size and token limits.
6. Generate embeddings using Sentence Transformers.
7. Store processed chunks and embeddings for retrieval.

---

## 5. Retrieval Pipeline

The assistant uses a hybrid retrieval architecture to improve document retrieval.

### A. Query Rewriting

The LLM converts the user's question into a concise Odoo documentation-style query.

This helps retrieve relevant documentation when users use informal wording or ambiguous expressions.

The original and rewritten queries contribute to retrieval.

### B. Dense Retrieval

- Uses Sentence Transformers embeddings.
- Calculates cosine similarity using NumPy.
- Retrieves semantically relevant documentation chunks.

### C. Keyword Retrieval

- Uses BM25.
- Identifies relevant documents based on keyword matching.
- Helps retrieve technical terms and exact Odoo terminology.

### D. Reciprocal Rank Fusion

Combines dense retrieval and BM25 rankings into a unified ranking.

### E. CrossEncoder Reranking

- Evaluates the relevance of retrieved question-document pairs.
- Reorders the retrieved chunks.
- Improves the ranking of relevant documentation.
- Preserves important top fusion results.

### F. Context Construction

Selects relevant chunks and neighbouring content to provide context to the LLM.

### G. Answer Generation

Groq GPT-OSS 120B generates an answer using the retrieved documentation context.

The prompt instructs the model to:
- Answer using the provided documentation.
- Include source citations.
- Avoid unsupported information.
- Indicate when sufficient documentation is unavailable.

---

## 6. Evaluation and Results

The retrieval pipeline was evaluated using a manually prepared set of 43 in-scope Odoo documentation questions.

The comparison measures whether the expected documentation page appears in the retrieved results.

### CrossEncoder Reranking Comparison

| Metric | Without Reranker | With CrossEncoder |
|---|---:|---:|
| Questions | 43 | 43 |
| Hit-rate@3 | 0.930 | **0.977** |
| Hit-rate@6 | 0.977 | **1.000** |
| MRR | 0.855 | **0.866** |

### Observations

- CrossEncoder reranking improved Hit-rate@3.
- Hit-rate@6 reached 100% on the evaluation set.
- MRR improved from 0.855 to 0.866.
- The reranker adds computational overhead, particularly on CPU.

**Evaluation limitation:** These metrics measure retrieval performance, not the factual correctness of generated answers. The test set is relatively small and manually labelled. The results should be treated as indicative rather than a general benchmark.

---

## 7. Project Structure

```text
odoo-rag-assistant/
│
├── app.py
├── rag_core.py
├── ab_test.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── assets/
│   ├── odoo-apps.webp
│   ├── odoo-developer.webp
│   └── odoo-logo.webp
│
├── data/
│   ├── chunks.jsonl.gz
│   └── embeddings.npy
│
├── eval/
│   ├── results/
│   │   └── retrieval_hybrid.csv
│   ├── ab_test.py
│   ├── compare_rerank.py
│   ├── diagnose.py
│   ├── eval_questions.csv
│   ├── evaluate.py
│   └── regression_questions.csv
│
├── notebooks/
│   ├── Odoo RAG Preprocessing.ipynb
│   └── current_20_0_reference.tsv
│
└── .streamlit/
    └── secrets.toml.example
```

---

## 8. Run the Project Locally

### Step 1: Clone the repository

```bash
git clone https://github.com/HruthwikThota/odoo-20-documentation-rag-assistant.git

cd odoo-20-documentation-rag-assistant
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Groq API key

Create a file named:

```text
.streamlit/secrets.toml
```

Add your Groq API key:

```toml
GROQ_API_KEY = "your-groq-api-key"
```

Never commit your real API key to GitHub.

### Step 5: Verify the dataset

Ensure these files exist inside the `data/` folder:

```text
data/
├── chunks.jsonl.gz
└── embeddings.npy
```

### Step 6: Run Streamlit

```bash
streamlit run app.py
```

Open the local application:

```text
http://localhost:8501
```

---

## 9. Deploy on Streamlit Community Cloud

1. Open https://share.streamlit.io/
2. Sign in using your GitHub account.
3. Select **New app**.
4. Choose this repository:
   `HruthwikThota/odoo-20-documentation-rag-assistant`
5. Select the `main` branch.
6. Set the main file path to `app.py`.
7. Open Advanced settings and configure the application secrets.

Add:

```toml
GROQ_API_KEY = "your-groq-api-key"
```

If memory usage becomes an issue, the reranker configuration supports disabling reranking:

```toml
USE_RERANKER = "0"
```

8. Deploy the application.

---

## 10. Known Limitations

- The knowledge base covers Odoo 20.0 user documentation.
- Developer documentation and private Odoo databases are not included.
- Documentation screenshots and images are not indexed.
- Questions requiring information from several distant documentation pages are more challenging.
- LLM responses depend on retrieved context and the quality of the underlying documentation.
- Groq API usage is subject to provider rate limits.
- CrossEncoder reranking increases retrieval latency.

---

## 11. Future Improvements

- Expand retrieval to additional Odoo documentation versions.
- Improve multi-document question answering.
- Add conversation memory.
- Explore advanced retrieval strategies.
- Integrate LangGraph for multi-step agent workflows.
- Add automated answer-quality evaluation.
- Improve deployment monitoring and performance.

---

## 12. Data Attribution and Licence

Documentation source:

https://github.com/odoo/documentation

The source documentation is licensed under **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**.

The derived documentation chunks retain the applicable source licence.

This is an independent educational project and is not affiliated with or endorsed by Odoo S.A.

---

## Author

**Hruthwik Thota**

GitHub: https://github.com/HruthwikThota

Project: [Odoo 20.0 Documentation RAG Assistant](https://github.com/HruthwikThota/odoo-20-documentation-rag-assistant)
