/*!
 * Ask AI widget v2: native chat window (no Streamlit inside). Talks to your backend (api.py).
 * <script src="ask-ai-widget.js" data-api="https://YOUR-API.onrender.com" defer></script>
 * Optional: data-accent, data-title, data-label, data-teaser, data-contact-url ("Book a Call" link)
 */
(function () {
  var s = document.currentScript;
  if (!s || window.__askAi2) return;
  var api = (s.getAttribute("data-api") || "").replace(/\/$/, "");
  if (!api) { console.warn("[ask-ai] missing data-api"); return; }
  window.__askAi2 = true;
  var A = s.getAttribute("data-accent") || "#2FB5AC",
      TITLE = s.getAttribute("data-title") || "Odoo docs assistant",
      LABEL = s.getAttribute("data-label") || "Ask AI",
      TEASER = s.getAttribute("data-teaser") || "",
      CONTACT = s.getAttribute("data-contact-url") || "";
  var SUGG = ["How do I add a discount on a quotation?", "How do I create a reordering rule?",
              "How do I set up delivery in two steps?", "How do I request time off?"];

  var host = document.createElement("div"); host.id = "ask-ai-host"; var root = host.attachShadow({ mode: "open" });
  root.innerHTML = '<style>' +
  ':host{all:initial}*{box-sizing:border-box;font-family:Inter,"Space Grotesk",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}' +
  '.fab{position:fixed;right:24px;bottom:24px;z-index:2147483000;display:flex;align-items:center;gap:9px;cursor:pointer;border:1px solid rgba(255,255,255,.18);' +
  'padding:12px 18px;border-radius:12px;color:#fff;font-size:15px;font-weight:600;background:#1E2A30;box-shadow:0 8px 28px rgba(0,0,0,.45);transition:transform .15s,background .15s}' +
  '.fab:hover{transform:translateY(-2px);background:#26363d}.fab svg{width:20px;height:20px;fill:#fff}' +
  '.teaser{position:fixed;right:24px;bottom:82px;z-index:2147483000;max-width:240px;padding:10px 14px;border-radius:12px;font-size:14px;color:#E8F1F1;background:#0E1A20;border:1px solid rgba(255,255,255,.14);display:none}' +
  '.ov{position:fixed;inset:0;z-index:2147483001;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;padding:16px}' +
  '.ov.open{display:flex}' +
  '.box{width:min(820px,100%);height:min(640px,100%);background:#fff;color:#1b2429;border-radius:16px;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,.55)}' +
  '.hd{display:flex;align-items:center;gap:10px;padding:14px 18px;border-bottom:1px solid #e6ebed}' +
  '.mk{width:30px;height:30px;border-radius:9px;background:' + A + ';display:flex;align-items:center;justify-content:center}.mk svg{width:17px;height:17px;fill:#fff}' +
  '.hd b{flex:1;font-size:17px}.ib{border:0;background:#eef2f3;width:34px;height:34px;border-radius:50%;cursor:pointer;font-size:19px;color:#333}.ib:hover{background:#dfe6e8}' +
  '.msgs{flex:1;overflow:auto;padding:16px 18px;display:flex;flex-direction:column;gap:14px;background:#fff}' +
  '.note{font-size:12.5px;line-height:1.5;color:#6b777c;background:#f5f7f8;border-radius:8px;padding:12px 14px}' +
  '.sg{display:flex;flex-direction:column;gap:8px}.sg button{text-align:left;border:1px solid #dbe3e6;background:#fff;border-radius:10px;padding:10px 14px;font-size:14px;cursor:pointer;color:#1b2429}' +
  '.sg button:hover{border-color:' + A + ';background:#f3fbfa}' +
  '.m{max-width:88%;padding:11px 14px;border-radius:14px;font-size:14.5px;line-height:1.55;word-wrap:break-word}' +
  '.u{align-self:flex-end;background:' + A + ';color:#fff;border-bottom-right-radius:4px}' +
  '.a{align-self:flex-start;background:#f1f4f5;border-bottom-left-radius:4px}.a p{margin:0 0 8px}.a p:last-child{margin:0}.a ul,.a ol{margin:4px 0 8px;padding-left:20px}' +
  '.a code{background:#e4eaec;padding:1px 5px;border-radius:4px;font-size:13px}.a sup{color:' + A + ';font-weight:700}' +
  '.src{margin-top:10px;padding-top:8px;border-top:1px solid #dde4e6;font-size:12.5px}.src b{display:block;margin-bottom:4px;color:#51606a}' +
  '.src a,.src span{display:block;color:#0d7a73;margin:2px 0;text-decoration:none}.src a:hover{text-decoration:underline}.src i{color:#9a6a00;font-style:normal}' +
  '.cta{display:inline-block;margin-top:8px;background:' + A + ';color:#fff!important;padding:7px 12px;border-radius:8px;font-size:13px;font-weight:600;text-decoration:none}' +
  '.dots span{display:inline-block;width:7px;height:7px;margin-right:4px;border-radius:50%;background:#9aa8ad;animation:b 1s infinite}.dots span:nth-child(2){animation-delay:.15s}.dots span:nth-child(3){animation-delay:.3s}' +
  '@keyframes b{0%,60%,100%{opacity:.3}30%{opacity:1}}' +
  '.in{padding:12px 16px 8px;border-top:1px solid #e6ebed}.row{display:flex;gap:8px;align-items:flex-end;border:1px solid #cfd9dc;border-radius:12px;padding:8px 8px 8px 12px}' +
  '.row:focus-within{border-color:' + A + '}textarea{flex:1;border:0;outline:0;resize:none;font-size:14.5px;max-height:100px;background:transparent;color:#1b2429}' +
  '.go{border:0;background:' + A + ';color:#fff;width:34px;height:34px;border-radius:9px;cursor:pointer;font-size:17px}.go:disabled{opacity:.4;cursor:default}' +
  '.ft{display:flex;justify-content:space-between;gap:10px;padding:2px 18px 12px;font-size:11.5px;color:#7b878c}' +
  '.fab:focus-visible,.ib:focus-visible,.go:focus-visible{outline:2px solid ' + A + ';outline-offset:2px}' +
  '@media(max-width:640px){.ov{padding:0}.box{height:100%;border-radius:0}.m{max-width:94%}.fab{right:16px;bottom:16px}}' +
  '</style>' +
  '<button class="fab" type="button" aria-haspopup="dialog"><svg viewBox="0 0 24 24"><path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4v-4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/></svg><span class="lb"></span></button>' +
  '<div class="teaser" role="status"></div>' +
  '<div class="ov" role="dialog" aria-modal="true"><div class="box">' +
  '<div class="hd"><div class="mk"><svg viewBox="0 0 24 24"><path d="M12 2l2.3 6.7L21 11l-6.7 2.3L12 20l-2.3-6.7L3 11l6.7-2.3z"/></svg></div><b class="tt"></b><button class="ib x" type="button" aria-label="Close">&times;</button></div>' +
  '<div class="msgs" aria-live="polite"></div>' +
  '<div class="in"><div class="row"><textarea rows="1" maxlength="500" placeholder="Ask me a question about Odoo 20.0..." aria-label="Your question"></textarea><button class="go" type="button" aria-label="Send">&#8593;</button></div></div>' +
  '<div class="ft"><span>Answers come from the official Odoo 20.0 documentation and can be wrong.</span><span>Unofficial. Not affiliated with Odoo S.A.</span></div>' +
  '</div></div>';

  var q = function (c) { return root.querySelector(c); };
  var fab = q(".fab"), ov = q(".ov"), msgs = q(".msgs"), ta = q("textarea"), go = q(".go"), teaser = q(".teaser");
  q(".lb").textContent = LABEL; q(".tt").textContent = TITLE; ov.setAttribute("aria-label", TITLE);

  function esc(t) { return t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function md(t) {                                   // tiny safe renderer: escape first, then allow a few patterns
    var h = esc(t).replace(/[\[【](\d+(?:\s*,\s*\d+)*)[\]】]/g, "<sup>[$1]</sup>")
      .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/`([^`]+)`/g, "<code>$1</code>");
    var out = [], list = null;
    h.split("\n").forEach(function (l) {
      var m = l.match(/^\s*(?:(\d+)[.)]|[-*•])\s+(.*)/);
      if (m) { var tag = m[1] ? "ol" : "ul"; if (list !== tag) { if (list) out.push("</" + list + ">"); out.push("<" + tag + ">"); list = tag; } out.push("<li>" + m[2] + "</li>"); }
      else { if (list) { out.push("</" + list + ">"); list = null; } if (l.trim()) out.push("<p>" + l + "</p>"); }
    });
    if (list) out.push("</" + list + ">");
    return out.join("");
  }
  function add(cls, html) { var d = document.createElement("div"); d.className = "m " + cls; d.innerHTML = html; msgs.appendChild(d); msgs.scrollTop = msgs.scrollHeight; return d; }
  function welcome() {
    msgs.innerHTML = "";
    var n = document.createElement("div"); n.className = "note";
    n.textContent = "This AI assistant answers from the public Odoo 20.0 documentation. Answers may be inaccurate. Do not enter private or sensitive data. Chats may be logged to improve the service.";
    var g = document.createElement("div"); g.className = "sg";
    SUGG.forEach(function (t) { var b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = function () { ask(t); }; g.appendChild(b); });
    msgs.appendChild(n); msgs.appendChild(g);
  }
  function safeUrl(u) { return /^https:\/\//.test(u || "") ? u : ""; }
  var busy = false;
  function ask(text) {
    text = (text || "").trim(); if (!text || busy) return;
    var sg = msgs.querySelector(".sg"); if (sg) sg.remove();
    add("u", esc(text)); ta.value = ""; ta.style.height = "auto";
    var w = add("a", '<span class="dots"><span></span><span></span><span></span></span>');
    busy = true; go.disabled = true;
    var ctl = new AbortController(), to = setTimeout(function () { ctl.abort(); }, 60000);
    fetch(api + "/ask", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question: text }), signal: ctl.signal })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (x) {
        if (!x.ok) { w.innerHTML = "<p>" + esc(x.j.message || "Something went wrong. Please try again.") + "</p>"; return; }
        var h = md(x.j.answer);
        if (x.j.sources && x.j.sources.length && !x.j.refused) {
          h += '<div class="src"><b>Sources</b>';
          x.j.sources.forEach(function (r) {
            var u = safeUrl(r.url), t = "[" + r.n + "] " + (r.title || "Documentation");
            h += (u ? '<a href="' + esc(u) + '" target="_blank" rel="noopener noreferrer">' + esc(t) + "</a>" : "<span>" + esc(t) + "</span>");
            if (r.changed) h += "<i>This page has changed in the current docs.</i>";
          });
          h += "</div>";
        }
        if (x.j.refused && CONTACT) h += '<a class="cta" href="' + esc(safeUrl(CONTACT)) + '" target="_blank" rel="noopener noreferrer">Talk to our Odoo team</a>';
        w.innerHTML = h; msgs.scrollTop = msgs.scrollHeight;
      })
      .catch(function () { w.innerHTML = "<p>Could not reach the assistant. Please try again in a moment.</p>"; })
      .then(function () { clearTimeout(to); busy = false; go.disabled = false; ta.focus(); });
  }
  function open() { ov.classList.add("open"); fab.style.display = "none"; teaser.style.display = "none"; if (!msgs.children.length) welcome(); ta.focus(); }
  function close() { ov.classList.remove("open"); fab.style.display = "flex"; fab.focus(); }
  fab.onclick = open; q(".x").onclick = close;
  ov.addEventListener("mousedown", function (e) { if (e.target === ov) close(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && ov.classList.contains("open")) close(); });
  go.onclick = function () { ask(ta.value); };
  ta.addEventListener("keydown", function (e) { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); ask(ta.value); } });
  ta.addEventListener("input", function () { ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight, 100) + "px"; });
  if (TEASER) { try { if (sessionStorage.getItem("askAi2")) TEASER = ""; } catch (e) {}
    if (TEASER) setTimeout(function () { if (ov.classList.contains("open")) return; teaser.textContent = TEASER; teaser.style.display = "block";
      try { sessionStorage.setItem("askAi2", "1"); } catch (e) {} setTimeout(function () { teaser.style.display = "none"; }, 7000); }, 4000); }
  function mount() { document.body.appendChild(host); }
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);
})();
