# ☸️ कर्मX · KarmaX — Agentic Chatbot

A tool-calling AI agent built with **LangGraph** (ReAct pattern) and a clean **Streamlit** UI.
KarmaX reads your question, decides which of its **16 tools** to call (possibly several, in a chain),
reads the results, and answers. Every tool call is shown live in the chat. It also has voice
input and spoken replies (Sarvam AI).

---

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501. A 3-step setup wizard asks for:

| Step | What | Required? |
|------|------|-----------|
| 1. You | Your name | ✅ |
| 2. AI model | Provider (Groq / OpenAI / Anthropic / Gemini), model, API key. The key is **verified with a real call** before you can continue | ✅ |
| 3. Tools & voice | Tavily (web search), OpenWeatherMap (optional), Sarvam (voice), Loan API URL | optional |

Keys are held **only in your browser session's memory**. They are never written to disk.
If you already have a `.env` (see `.env.example`), click **"Prefill keys from .env"** on step 1.

### Optional: the loan service

```bash
# put MONGO_URI=... in .env
python loan.py --seed   # insert demo customers (Adarsh, Charlie, Riley)
python loan.py          # serves http://127.0.0.1:5000
```
Then enter `http://127.0.0.1:5000` as the Loan API URL in setup step 3.

---

## Deploy on Render (free)

The repo includes a `render.yaml` blueprint.

1. Open **https://render.com/deploy?repo=https://github.com/AdarshChauarsiya/Agentic_Chatbot** and sign in (GitHub login works).
2. Render reads `render.yaml`. Click **Deploy Blueprint**. Don't add any API keys.
3. Wait for the build (about 3 to 5 minutes). Your link will be `https://karmax.onrender.com`, or similar if that name is taken.

Free-plan services sleep after 15 minutes with no visitors. The next visit takes about a minute to wake the app up.

## Deploy (Streamlit Community Cloud, free)

1. Go to **https://share.streamlit.io**, sign in with GitHub, click **Create app → Deploy a public app from GitHub**.
2. Repository `AdarshChauarsiya/Agentic_Chatbot`, branch `main`, main file `app.py`.
3. **Advanced settings → Python 3.12**. Leave **Secrets empty**: every visitor enters their own keys on the setup screen.
4. Click **Deploy**. The first build takes a few minutes.

Notes for the hosted version:
- The "Load from .env" button only appears when a local `.env` file exists, so it never shows online.
- The **Customer loan** tool needs a loan API reachable from the internet; `http://127.0.0.1:5000` only works locally.

## Tools

| | Tool | Category | Needs |
|---|------|----------|-------|
| 🔎 | `web_search` | Search & knowledge | Tavily key |
| 📚 | `wikipedia_search` | Search & knowledge | — |
| 📄 | `arxiv_search` | Search & knowledge | — |
| 📖 | `dictionary_lookup` | Search & knowledge | — |
| 🔗 | `read_webpage` | Search & knowledge | — |
| 🌤️ | `get_current_weather` | Weather | — (uses OpenWeatherMap if key given, else Open-Meteo) |
| 📅 | `weather_forecast` | Weather | — |
| 🌫️ | `air_quality` | Weather | — |
| 🏦 | `get_customer_loan` | Finance | Loan API URL |
| 🧾 | `emi_calculator` | Finance | — |
| 💱 | `currency_convert` | Finance | — |
| 🪙 | `crypto_price` | Finance | — |
| 🧮 | `calculator` | Utilities | — (safe AST evaluator, no `eval`) |
| 🕒 | `current_datetime` | Utilities | — |
| 📏 | `unit_converter` | Utilities | — |
| 🎉 | `public_holidays` | Utilities | — |

14 of the 16 work with **no extra key**. Each tool can be switched on or off from the sidebar.

---

## The flow

### 1. App flow (UI)

```mermaid
flowchart TD
    A[Open app] --> B[Step 1 · Your name]
    B --> C[Step 2 · Pick LLM provider + model + key]
    C -->|test call to the provider| D{Key valid?}
    D -- no --> C
    D -- yes --> E[Step 3 · Optional tool keys<br/>Tavily · OpenWeather · Sarvam · Loan URL]
    E --> F[🚀 Launch → Chat screen]
    F --> G{Input}
    G -->|typed / suggestion card| H[Agent turn]
    G -->|🎙️ mic| V[Sarvam speech-to-text] --> H
    H --> I[Live status: each tool call + result + ms]
    I --> J[Final answer in Markdown]
    J -->|Speak replies ON| K[Sarvam text-to-speech → autoplay]
    F -.sidebar.-> S[Toggle tools · show/hide trace · New chat · ⚙ Keys · Log out]
```

### 2. Agent flow (LangGraph ReAct loop): how tool calling works

```mermaid
flowchart LR
    START((START)) --> AG[agent node<br/>LLM.bind_tools]
    AG -->|AIMessage has tool_calls| TN[tools node<br/>ToolNode runs each call]
    TN -->|ToolMessage results| AG
    AG -->|no tool_calls| END((END))
```

Step by step for *"What's the weather in Pune and the EMI on ₹3L at 10% for 12 months?"*:

1. **Build**: `build_tools(keys, enabled)` creates only the tools whose keys exist and that are switched on.
   `llm.bind_tools(tools)` sends each tool's **JSON schema** (from its type hints and docstring) to the model.
2. **Reason**: the history (system prompt + past turns + new question) goes to the `agent` node.
   The model replies with an `AIMessage` containing structured `tool_calls`, e.g.
   `get_current_weather({"city": "Pune"})` and `emi_calculator({"principal": 300000, ...})`.
3. **Route**: `tools_condition` sees the tool calls and routes to the `tools` node.
4. **Act**: `ToolNode` executes each call and returns one `ToolMessage` per call. Errors,
   including an unknown tool, come back to the model as text instead of crashing.
5. **Loop**: results go back to the `agent` node. The model can call more tools (a chain), or answer.
6. **Finish**: when the reply has no tool calls, the graph ends. The UI streams each step
   (`graph.stream(stream_mode="updates")`), so you see every call, its arguments, its output and its time.
7. **Memory**: all messages from the turn (AI, tool, final) are added to the session history, so
   follow-up questions have context. `recursion_limit=16` stops runaway loops.

---

## Project structure

```
app.py               Streamlit UI: setup wizard, chat, sidebar, voice
core/
  agent.py           LangGraph graph, system prompt, streaming runner (UI events)
  tools.py           16 tools + registry (icons, categories, key requirements)
  providers.py       Groq / OpenAI / Anthropic / Gemini factory + key validation
  voice.py           Sarvam speech-to-text and text-to-speech
loan.py              Flask + MongoDB loan API (used by get_customer_loan)
.streamlit/config.toml   Light theme
.env.example         Optional key names for the "Prefill from .env" button
```


## Adding a new tool

1. Write a function with type hints and a clear docstring in `core/tools.py`, decorated with `@tool`.
2. Add a `ToolSpec(...)` line to `TOOL_SPECS` (icon, category, and the key it needs, if any).

That's all. It shows up in the sidebar, and the model can call it.
