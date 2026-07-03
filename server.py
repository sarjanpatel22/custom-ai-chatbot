#!/usr/bin/env python3
"""Custom AI chatbot demo — Northern Threads Co.

A small, self-contained customer-support chatbot that answers ONLY from a business's own
knowledge base (business.md). Powered by Claude if ANTHROPIC_API_KEY is set, otherwise a free
local Ollama model — so it runs for anyone.

To adapt for a real client: replace business.md with their info and change BUSINESS_NAME below.
Run:  python3 server.py   →  open http://localhost:8000
"""

from __future__ import annotations

import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BUSINESS_NAME = "Northern Threads Co."
HERE = Path(__file__).parent
KB = (HERE / "business.md").read_text(encoding="utf-8")

SYSTEM_PROMPT = f"""You are the friendly customer-support assistant for {BUSINESS_NAME}.
Answer customer questions using ONLY the business information below. Be warm, concise, and helpful
(2-4 sentences). If the answer isn't in the info, say you're not sure and offer to connect them
with the team at the support email — and invite them to leave their email so the team can follow
up. Never invent policies, prices, or details that aren't stated.

=== {BUSINESS_NAME} — BUSINESS INFORMATION ===
{KB}
=== END BUSINESS INFORMATION ==="""

ANTHROPIC_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-4-5-20251001")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")


def _claude(messages: list[dict]) -> str:
    body = json.dumps({
        "model": CLAUDE_MODEL, "max_tokens": 400, "system": SYSTEM_PROMPT, "messages": messages,
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=body,
        headers={"x-api-key": ANTHROPIC_KEY, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = json.loads(r.read())
    return "".join(b.get("text", "") for b in data.get("content", [])).strip()


def _ollama(messages: list[dict]) -> str:
    body = json.dumps({
        "model": OLLAMA_MODEL, "stream": False,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *messages],
    }).encode()
    req = urllib.request.Request("http://localhost:11434/api/chat", data=body,
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read()).get("message", {}).get("content", "").strip()


def answer(messages: list[dict]) -> str:
    """Try Claude (best quality) then fall back to local Ollama (free), so the demo always works."""
    if ANTHROPIC_KEY:
        try:
            return _claude(messages)
        except Exception as e:  # noqa: BLE001 — fall back rather than break the demo
            print("Claude unavailable, falling back to Ollama:", str(e)[:120])
    try:
        return _ollama(messages)
    except Exception as e:  # noqa: BLE001
        return ("Sorry — the assistant is offline right now. (Set ANTHROPIC_API_KEY for Claude, "
                "or run Ollama locally.)  [" + str(e)[:80] + "]")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # quiet
        pass

    def do_GET(self):  # noqa: N802
        if self.path in ("/", "/index.html"):
            html = (HERE / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        else:
            self.send_error(404)

    def do_POST(self):  # noqa: N802
        if self.path != "/chat":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or "{}")
            messages = payload.get("messages", [])[-10:]  # keep last few turns
            reply = answer(messages)
        except Exception as e:  # noqa: BLE001
            reply = "Sorry, something went wrong. [" + str(e)[:80] + "]"
        out = json.dumps({"reply": reply}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)


if __name__ == "__main__":
    backend = "Claude (" + CLAUDE_MODEL + ")" if ANTHROPIC_KEY else "Ollama (" + OLLAMA_MODEL + ")"
    print(f"🤖 {BUSINESS_NAME} chatbot — backend: {backend}")
    print("→ open http://localhost:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
