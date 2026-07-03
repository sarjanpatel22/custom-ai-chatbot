# 🤖 Custom AI Chatbot — trained on a business's own data

A self-contained AI customer-support chatbot that answers **only** from a business's own knowledge
base — no generic-ChatGPT wandering, no invented policies. Ask it about shipping, returns, sizing,
or discounts and it answers accurately from `business.md`; ask it something off-topic and it
politely stays on-brand.

Built with plain **Python** (standard-library HTTP server — no heavy framework) and grounded via a
system prompt, so it's small, portable, and **model-agnostic**: runs on **Claude**, or a **local
Ollama** model with zero code changes.

## ▶ Demo

[![Watch the 30-second demo](demo-thumbnail.jpg)](https://github.com/sarjanpatel22/custom-ai-chatbot/blob/main/chatbot-demo.mp4)

*Click to play.* The bot answers shipping / returns / discount questions from the business data —
then stays on-brand when asked "what's the capital of France?" (the "trained on your data"
guarantee in action).

## What it does
- **Grounded answers** — responds only from the business's knowledge base (`business.md`), so it
  never makes up policies.
- **Stays on-brand** — declines off-topic questions instead of behaving like a generic chatbot.
- **Model-agnostic** — uses Claude when an API key is set, and automatically falls back to a local
  Ollama model when it isn't, so it always runs.
- **Drop-in widget** — a clean, embeddable chat UI (`index.html`), vanilla JS, no build step.

## Run it
```bash
git clone https://github.com/sarjanpatel22/custom-ai-chatbot
cd custom-ai-chatbot

# Best quality — Claude:
export ANTHROPIC_API_KEY=sk-ant-...      # your key
python3 server.py

# Or free / offline — local Ollama (no key needed):
python3 server.py

# then open http://localhost:8000
```

## How it works
| File | Role |
|---|---|
| `server.py` | stdlib `http.server` — serves the widget + a `/chat` endpoint; builds a system prompt from `business.md` and calls the model (Claude API, or Ollama fallback). |
| `business.md` | the knowledge base. **Swap this one file** to re-point the bot at a different business. |
| `index.html` | the chat widget (vanilla JS). |

The whole "training" is retrieval-grounding: the business's content is injected into the system
prompt and the model is instructed to answer only from it — cheap, transparent, and easy to update.

## Tech
Python · Anthropic Claude API · Ollama (local LLM) · vanilla JS · **zero external Python
dependencies**.

---
Built by **Sarjan Patel** — AI & security engineer.
More projects → [github.com/sarjanpatel22](https://github.com/sarjanpatel22)
