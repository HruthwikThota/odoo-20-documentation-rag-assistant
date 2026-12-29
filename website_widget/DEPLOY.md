# Ask AI on your website: native chat window (no Streamlit inside)

Files
- api.py              backend (FastAPI). Put it in your repo next to rag_core.py and the data/ folder.
- requirements-api.txt  add these two lines to your existing requirements.
- ask-ai-widget.js    the floating "Ask AI" button + chat window. Upload to your website.
- demo.html           test page.

STEP 1  Test the backend on your own computer
  pip install -r requirements.txt -r requirements-api.txt
  set GROQ_API_KEY=your_key            (Windows: set / PowerShell: $env:GROQ_API_KEY="...")
  set ALLOWED_ORIGINS=http://localhost:8591
  uvicorn api:app --port 8000
  Open http://localhost:8000/health  ->  {"ok": true, "chunks": 13085}

STEP 2  Test the button on your computer
  In the folder with demo.html + ask-ai-widget.js run:  python -m http.server 8591
  Open http://localhost:8591/demo.html, click "Ask AI", ask a question.

STEP 3  Put the backend online (needs a host with about 2 GB RAM, because the embedding and re-ranker models load into memory)
  Options: Hugging Face Spaces (Docker), Railway, Fly.io, Google Cloud Run, a small VPS.
  Free tiers with 512 MB RAM (for example Render free) are too small.
  Set these as environment variables on the host (never in code or GitHub):
    GROQ_API_KEY, ALLOWED_ORIGINS=https://www.systemaops.com
  Start command: uvicorn api:app --host 0.0.0.0 --port $PORT

STEP 4  Add one line to the website, before </body>
  <script src="https://YOUR-SITE/ask-ai-widget.js"
          data-api="https://YOUR-BACKEND-URL"
          data-contact-url="https://www.systemaops.com/contact"
          data-teaser="Questions about Odoo? Ask our AI" defer></script>

Built-in protections: CORS only for your site, 6 questions per minute per visitor (RATE_LIMIT_PER_MIN),
repeat questions answered from cache, one question at a time, answers only from the docs.
Still needed for real traffic: Groq paid plan, and a privacy note if you log chats.
Keep the "Unofficial. Not affiliated with Odoo S.A." line and credit odoo/documentation (CC BY-SA 4.0).
