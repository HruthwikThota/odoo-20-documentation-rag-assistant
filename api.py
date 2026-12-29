"""Backend for the website 'Ask AI' widget. Runs next to rag_core.py and the data/ folder.
Start:  uvicorn api:app --host 0.0.0.0 --port 8000
Env:    GROQ_API_KEY (required), ALLOWED_ORIGINS (comma list, e.g. https://www.systemaops.com),
        RATE_LIMIT_PER_MIN (default 6), USE_RERANKER (default 1)
"""
import os, time, threading
from collections import defaultdict, deque, OrderedDict
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from rag_core import KnowledgeBase, make_llm, make_rewriter, answer_question

API_KEY = os.environ.get("GROQ_API_KEY")
if not API_KEY:
    raise RuntimeError("GROQ_API_KEY is not set (put it in the host's environment variables, never in code).")

ORIGINS = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()]
RATE = int(os.environ.get("RATE_LIMIT_PER_MIN", "6"))

kb = KnowledgeBase("data", use_reranker=os.environ.get("USE_RERANKER", "1") != "0")
llm, rewriter = make_llm(API_KEY), make_rewriter(API_KEY)
lock = threading.Lock()                      # one question at a time keeps memory and Groq usage predictable

app = FastAPI(title="Odoo Docs Assistant API", docs_url=None, redoc_url=None)
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=["POST", "GET"], allow_headers=["Content-Type"])

hits = defaultdict(deque)                    # ip -> request times (in memory; fine for one server)
cache = OrderedDict()                        # (question, group) -> response, repeated questions cost nothing


class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    group: str | None = Field(default=None, max_length=80)


@app.get("/health")
def health():
    return {"ok": True, "chunks": len(kb.meta)}


@app.get("/groups")
def groups():
    return {"groups": list(kb.groups) if not isinstance(kb.groups, dict) else list(kb.groups.keys())}


@app.post("/ask")
def ask(body: Ask, request: Request):
    ip = (request.headers.get("x-forwarded-for") or request.client.host or "?").split(",")[0].strip()
    now = time.time(); q = hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= RATE:
        return JSONResponse({"error": "rate_limited", "message": "Too many questions. Please wait a minute."}, status_code=429)
    q.append(now)

    key = (body.question.strip().lower(), body.group)
    if key in cache:
        return cache[key]
    with lock:
        res = answer_question(kb, llm, body.question.strip(), k=6, group=body.group, rewriter=rewriter)
    if res["answer"] is None:
        return JSONResponse({"error": "busy", "message": "The assistant is busy right now. Please try again in a minute."}, status_code=503)
    out = {"answer": res["answer"], "refused": res["refused"],
           "sources": [{"n": s["n"], "title": s["section"], "url": s["url"], "changed": s.get("current_content") == "changed"}
                       for s in res["sources"]]}
    cache[key] = out
    if len(cache) > 500:
        cache.popitem(last=False)
    return out
