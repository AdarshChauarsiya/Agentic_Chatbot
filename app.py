"""KarmaX (कर्मX) — an agentic chatbot (LangGraph + tool calling) with a Streamlit UI.

Run:  streamlit run app.py
Flow: Setup wizard (name → LLM key → optional tool keys)  ─►  Chat with live tool trace.
API keys live only in this browser session's memory; they are never written to disk.
"""
from __future__ import annotations

import html
import os
import re
import time

import streamlit as st
from dotenv import dotenv_values
from langchain_core.messages import HumanMessage

from core.agent import build_agent, pretty_args, run_agent, system_message
from core.providers import PROVIDERS, make_llm, validate_llm
from core.theme import theme_css
from core.tools import SPEC_BY_KEY, TOOL_SPECS, build_tools, tool_available
from core.voice import speech_to_text, text_to_speech


# ───────────────────────────────── Session state ──────────────────────────────
DEFAULT_CFG = {
    "user_name": "", "provider": "groq", "llm_key": "", "model": PROVIDERS["groq"].models[0],
    "keys": {"tavily": "", "openweather": "", "sarvam": "", "loan_api_url": ""},
}
ss = st.session_state
ss.setdefault("stage", "setup")
st.set_page_config(page_title="कर्मX · KarmaX — Agentic AI", page_icon="☸️",
                   layout="wide" if ss.stage == "setup" else "centered")
ss.setdefault("step", 1)
ss.setdefault("cfg", {**DEFAULT_CFG, "keys": dict(DEFAULT_CFG["keys"])})
ss.setdefault("chat", [])         # what the UI renders
ss.setdefault("history", [])      # LangChain messages sent to the model
ss.setdefault("enabled", {s.key for s in TOOL_SPECS})
ss.setdefault("show_trace", True)
ss.setdefault("speak", False)
ss.setdefault("last_audio", None)
if "theme" not in ss:
    ss.theme = "dark" if st.query_params.get("theme") == "dark" else "light"
cfg = ss.cfg

# ──────────────────────────────────── Theme ───────────────────────────────────
st.markdown(theme_css(ss.theme), unsafe_allow_html=True)


def theme_switch(where: str):
    """A dark-mode toggle. Each screen has its own widget key; ss.theme is the source of truth."""
    key = f"theme_{where}"

    def _apply():
        ss.theme = "dark" if ss[key] else "light"
        st.query_params["theme"] = ss.theme  # survives a page refresh

    st.toggle("🌙 Dark mode", value=ss.theme == "dark", key=key, on_change=_apply)

SUGGESTIONS = [
    ("🌤️", "What's the weather in Bengaluru right now, and the forecast for the next 3 days?"),
    ("🧾", "What's the EMI on a ₹5,00,000 loan at 9.5% for 24 months?"),
    ("💱", "Convert 250 USD to INR and tell me the price of bitcoin in INR"),
    ("📄", "Find recent arXiv papers on retrieval-augmented generation"),
    ("🌫️", "How is the air quality in Delhi today, and what are the next US public holidays?"),
    ("🏦", "What is Adarsh's loan amount and what would its EMI be?"),
]


def initials(name: str) -> str:
    parts = [p for p in name.split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "U"


# ─────────────────────────────────── Setup ────────────────────────────────────
ENV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")


def load_from_env():
    """Read keys from the local .env file only (never from server env vars / hosted secrets)."""
    values = dotenv_values(ENV_FILE) if os.path.isfile(ENV_FILE) else {}
    env = lambda k, default=None: values.get(k) or default
    if env("GROQ_API_KEY"):
        cfg.update(provider="groq", llm_key=env("GROQ_API_KEY"))
    elif env("OPENAI_API_KEY"):
        cfg.update(provider="openai", llm_key=env("OPENAI_API_KEY"), model=PROVIDERS["openai"].models[0])
    elif env("ANTHROPIC_API_KEY"):
        cfg.update(provider="anthropic", llm_key=env("ANTHROPIC_API_KEY"), model=PROVIDERS["anthropic"].models[0])
    elif env("GOOGLE_API_KEY"):
        cfg.update(provider="google", llm_key=env("GOOGLE_API_KEY"), model=PROVIDERS["google"].models[0])
    cfg["keys"].update({
        "tavily": env("TAVILY_API_KEY", cfg["keys"]["tavily"]),
        "openweather": env("WEATHER_API_KEY", cfg["keys"]["openweather"]),
        "sarvam": env("SARVAM_API_KEY", cfg["keys"]["sarvam"]),
        "loan_api_url": env("LOAN_API_URL", cfg["keys"]["loan_api_url"]),
    })
    # Reset widget state so inputs show the loaded values.
    for k in list(ss.keys()):
        if k.startswith("w_"):
            del ss[k]


def stepper(current: int):
    labels = ["You", "AI model", "Tools & voice"]
    parts = []
    for i, label in enumerate(labels, start=1):
        cls = "done" if i < current else "active" if i == current else ""
        dot = "✓" if i < current else str(i)
        parts.append(f'<div class="step {cls}"><div class="dot">{dot}</div>{label}</div>')
        if i < len(labels):
            parts.append(f'<div class="step"><div class="bar {"done" if i < current else ""}"></div></div>')
    st.markdown(f'<div class="stepper">{"".join(parts)}</div>', unsafe_allow_html=True)


def tool_chips(keys: dict) -> str:
    chips = []
    for spec in TOOL_SPECS:
        on = tool_available(spec, keys)
        chips.append(f'<span class="chip {"on" if on else "off"}">{spec.icon} {spec.label}</span>')
    return f'<div class="chips">{"".join(chips)}</div>'


WHEEL_SVG = '<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"><circle cx="50" cy="50" r="42"/><circle cx="50" cy="50" r="9" fill="currentColor"/><line x1="50" y1="50" x2="88.0" y2="50.0"/><line x1="50" y1="50" x2="76.9" y2="76.9"/><line x1="50" y1="50" x2="50.0" y2="88.0"/><line x1="50" y1="50" x2="23.1" y2="76.9"/><line x1="50" y1="50" x2="12.0" y2="50.0"/><line x1="50" y1="50" x2="23.1" y2="23.1"/><line x1="50" y1="50" x2="50.0" y2="12.0"/><line x1="50" y1="50" x2="76.9" y2="23.1"/></svg>'


def brand_panel():
    chips = "".join(f'<span class="mchip">{sp.icon} {sp.label}</span>' for sp in TOOL_SPECS)
    st.markdown(f"""
    <div class="brand-panel">
      <div class="wheel-wrap">{WHEEL_SVG}</div>
      <div class="hi-name">कर्म<span class="x">X</span></div>
      <div class="en-name"><span class="dot"></span>KARMA X</div>
      <div class="tag-hi">कर्म करो, बाकी कर्मX पर छोड़ो। सोचता है, सही टूल चुनता है, और काम पूरा करता है।</div>
      <div class="tag-en">Your AI agent of action. It thinks, picks the right tools, and gets work done.</div>
      <div class="feat-list">
        <div class="feat"><div class="ic">🧠</div><div><div class="t">सोच-समझकर · Reasons step by step</div><div class="d">LangGraph ReAct agent loop</div></div></div>
        <div class="feat"><div class="ic">🧰</div><div><div class="t">16 live tools</div><div class="d">Weather, finance, loans, search, maths…</div></div></div>
        <div class="feat"><div class="ic">🎙️</div><div><div class="t">बोलकर पूछें · Voice in &amp; out</div><div class="d">Any Indian language via Sarvam AI</div></div></div>
      </div>
      <div class="marquee"><div class="track">{chips}{chips}</div></div>
    </div>""", unsafe_allow_html=True)


def setup_screen():
    st.markdown("<style>.block-container{max-width:1180px !important;padding-top:2.2rem !important}"
                ".stepper{justify-content:flex-start !important;margin:1.3rem 0 1rem !important}</style>",
                unsafe_allow_html=True)
    left, gap, right = st.columns([1.05, 0.08, 1])
    with left:
        brand_panel()
    with right:
        setup_form()


def setup_form():
    with st.container(key="theme_row"):
        c1, c2 = st.columns([1.3, 1])
        c1.markdown(f'<span class="mode-pill">{"🌙 Dark" if ss.theme == "dark" else "☀️ Light"} theme</span>',
                    unsafe_allow_html=True)
        with c2:
            theme_switch("setup")
    st.markdown("""
    <div class="login-head">
      <div class="eyebrow">Get started · शुरू करें</div>
      <h2><span class="deva hi">स्वागत है</span>, <span class="deva">welcome!</span></h2>
      <p>Three quick steps and your agent is ready.</p>
    </div>""", unsafe_allow_html=True)
    stepper(ss.step)
    if ss.get("flash"):
        st.success(ss.pop("flash"))

    with st.container(border=True, key="setup_card"):
        # Step 1 — who are you
        if ss.step == 1:
            st.markdown('<div class="card-title">👋 Let\'s get you set up</div>'
                        '<div class="card-sub">KarmaX should call you… · आपका नाम?</div>', unsafe_allow_html=True)
            name = st.text_input("Your name", value=cfg["user_name"], key="w_name",
                                 placeholder="e.g. Adarsh", label_visibility="collapsed")
            c1, c2 = st.columns([1, 1])
            if os.path.isfile(ENV_FILE) and c1.button("↺ Load from .env", help="Reads GROQ_API_KEY, TAVILY_API_KEY, WEATHER_API_KEY, SARVAM_API_KEY, LOAN_API_URL"):
                load_from_env()
                ss.flash = "Loaded the keys found in .env — review them in the next steps."
                st.rerun()
            if c2.button("Continue →", type="primary", use_container_width=True, disabled=not name.strip()):
                cfg["user_name"] = name.strip()
                ss.step = 2
                st.rerun()

        # Step 2 — LLM provider + key
        elif ss.step == 2:
            st.markdown('<div class="card-title">🧠 Choose KarmaX\'s brain</div>'
                        '<div class="card-sub">Pick an LLM provider and paste its API key. This is the only required key.</div>',
                        unsafe_allow_html=True)
            keys = list(PROVIDERS)
            provider = st.radio("Provider", keys, index=keys.index(cfg["provider"]), horizontal=True,
                                format_func=lambda k: PROVIDERS[k].label, key="w_provider")
            p = PROVIDERS[provider]
            models = p.models
            model_index = models.index(cfg["model"]) if cfg["model"] in models else 0
            model = st.selectbox("Model", models, index=model_index, key=f"w_model_{provider}",
                                 accept_new_options=True)
            llm_key = st.text_input(f"{p.label} API key", type="password", placeholder=p.key_hint,
                                    value=cfg["llm_key"] if cfg["provider"] == provider else "",
                                    key=f"w_llmkey_{provider}")
            st.caption(f"Don't have one? [Get a {p.label} key ↗]({p.key_url})")
            c1, c2 = st.columns([1, 2])
            if c1.button("← Back", use_container_width=True):
                ss.step = 1
                st.rerun()
            if c2.button("Verify & continue →", type="primary", use_container_width=True, disabled=not llm_key):
                with st.spinner(f"Checking your key with {p.label}…"):
                    err = validate_llm(provider, llm_key.strip(), model)
                if err:
                    st.error(f"That didn't work: {err}")
                else:
                    cfg.update(provider=provider, model=model, llm_key=llm_key.strip())
                    ss.step = 3
                    st.rerun()

        # Step 3 — optional tool keys
        elif ss.step == 3:
            st.markdown('<div class="card-title">🧰 Power up the tools</div>'
                        '<div class="card-sub">All optional. 13 tools work with no key; these unlock the rest.</div>',
                        unsafe_allow_html=True)
            k = cfg["keys"]
            tavily = st.text_input("🔎 Tavily key — live web search", type="password", value=k["tavily"],
                                   key="w_tavily", placeholder="tvly-…", help="https://app.tavily.com")
            ow = st.text_input("🌤️ OpenWeatherMap key — optional, weather works without it via Open-Meteo",
                               type="password", value=k["openweather"], key="w_ow")
            sarvam = st.text_input("🎙️ Sarvam AI key — voice input & spoken replies", type="password",
                                   value=k["sarvam"], key="w_sarvam", help="https://dashboard.sarvam.ai")
            loan = st.text_input("🏦 Loan API URL — your Flask + MongoDB service (python loan.py)",
                                 value=k["loan_api_url"], key="w_loan", placeholder="http://127.0.0.1:5000")
            preview = {"tavily": tavily, "openweather": ow, "sarvam": sarvam, "loan_api_url": loan}
            st.markdown(tool_chips(preview), unsafe_allow_html=True)
            c1, c2 = st.columns([1, 2])
            if c1.button("← Back", use_container_width=True):
                ss.step = 2
                st.rerun()
            if c2.button("🚀 Launch KarmaX · चलें", type="primary", use_container_width=True):
                cfg["keys"] = {kk: v.strip() for kk, v in preview.items()}
                ss.stage = "chat"
                ss.speak = bool(cfg["keys"]["sarvam"])
                st.rerun()

    st.markdown('<div class="secure" style="text-align:left">🔒 Keys stay in this browser session\'s memory only. Nothing is saved to disk.</div>',
                unsafe_allow_html=True)
    st.markdown("""
    <div class="preview">
      <div class="pv-label">Preview · ऐसे काम करता है</div>
      <div class="pv-user deva">Delhi ka mausam kaisa hai aur AQI kitna hai?</div>
      <div class="pv-tools"><span class="pv-tool">🌤️ get_current_weather <i>412 ms</i></span>
        <span class="pv-tool">🌫️ air_quality <i>380 ms</i></span></div>
      <div class="pv-bot"><span class="pv-av">☸</span><div>Delhi mein abhi <b>18°C</b> hai, halki dhundh ke saath. AQI <b>160</b> (unhealthy): bahar jaate waqt mask pehnein. 😷</div></div>
      <div class="pv-typing"><span></span><span></span><span></span></div>
    </div>""", unsafe_allow_html=True)


# ──────────────────────────────────── Chat ────────────────────────────────────
def get_graph():
    enabled = tuple(sorted(ss.enabled))
    sig = (cfg["provider"], cfg["model"], cfg["llm_key"], tuple(sorted(cfg["keys"].items())), enabled)
    if ss.get("graph_sig") != sig:
        llm = make_llm(cfg["provider"], cfg["llm_key"], cfg["model"])
        ss.graph = build_agent(llm, build_tools(cfg["keys"], set(enabled)))
        ss.graph_sig = sig
    return ss.graph


def sidebar():
    with st.sidebar:
        st.markdown(f"""
        <div class="side-brand"><div class="mini">☸</div>
          <div><div class="sb-hi deva">कर्म<span class="x">X</span></div><div class="sb-en">KarmaX · Agentic AI</div></div></div>
        <div class="profile"><div class="avatar">{html.escape(initials(cfg['user_name']))}</div>
          <div class="pmeta"><div class="name">{html.escape(cfg['user_name'])}</div>
          <div class="model"><span class="live-dot"></span>{PROVIDERS[cfg['provider']].label} · {html.escape(cfg['model'])}</div></div></div>
        """, unsafe_allow_html=True)
        if st.button("＋  New chat · नई बातचीत", type="primary", use_container_width=True):
            ss.chat, ss.history = [], []
            st.rerun()

        st.markdown('<div class="side-label">Preferences</div>', unsafe_allow_html=True)
        theme_switch("sidebar")
        ss.show_trace = st.toggle("🛠️ Show tool calls", value=ss.show_trace)
        ss.speak = st.toggle("🔊 Speak replies", value=ss.speak and bool(cfg["keys"]["sarvam"]),
                             disabled=not cfg["keys"]["sarvam"],
                             help=None if cfg["keys"]["sarvam"] else "Add a Sarvam key to enable")

        available = {s.key for s in TOOL_SPECS if tool_available(s, cfg["keys"])}
        st.markdown(f'<div class="side-label">Tools <span class="count">{len(ss.enabled & available)}/{len(TOOL_SPECS)}</span></div>',
                    unsafe_allow_html=True)
        categories = list(dict.fromkeys(sp.category for sp in TOOL_SPECS))
        for cat in categories:
            specs = [sp for sp in TOOL_SPECS if sp.category == cat]
            on_count = sum(1 for sp in specs if sp.key in ss.enabled and sp.key in available)
            icon = specs[0].icon
            with st.expander(f"{icon} {cat} · {on_count}/{len(specs)}"):
                for spec in specs:
                    ok = spec.key in available
                    label = f"{spec.icon} {spec.label}" + ("" if ok else " 🔒")
                    on = st.toggle(label, value=ok and spec.key in ss.enabled, disabled=not ok, key=f"t_{spec.key}",
                                   help=None if ok else f"Needs {spec.requires.replace('_', ' ')}. Add it under API keys.")
                    if ok:
                        (ss.enabled.add if on else ss.enabled.discard)(spec.key)

        st.markdown('<div class="side-spacer"></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        if c1.button("🔑 Keys", use_container_width=True):
            ss.stage, ss.step = "setup", 2
            st.rerun()
        if c2.button("↩ Log out", use_container_width=True):
            for k in list(ss.keys()):
                if k != "theme":
                    del ss[k]
            st.rerun()


def render_steps(steps):
    for s in steps:
        spec = SPEC_BY_KEY.get(s["name"])
        icon = spec.icon if spec else "🔧"
        ms = f' <span class="tool-ms">· {s["ms"]} ms</span>' if s.get("ms") is not None else ""
        st.markdown(f'<div class="tool-head">{icon} <span class="tname">{html.escape(s["name"])}</span>{ms}</div>',
                    unsafe_allow_html=True)
        st.code(pretty_args(s["args"]), language="json")
        if s.get("output") is not None:
            out = s["output"]
            out = out if len(out) < 1500 else out[:1500] + " …"
            st.markdown(f'<div class="tool-out">{html.escape(out)}</div>', unsafe_allow_html=True)


def render_message(m):
    avatar = "🙂" if m["role"] == "user" else "☸️"
    with st.container(key=f"msg_{m['role']}_{id(m)}"), st.chat_message(m["role"], avatar=avatar):
        if m.get("steps") and ss.show_trace:
            names = " → ".join(dict.fromkeys(s["name"] for s in m["steps"]))
            with st.expander(f"🛠️ {len(m['steps'])} tool call(s) · {names}"):
                render_steps(m["steps"])
        st.markdown(m["content"])
        if m.get("audio"):
            st.audio(m["audio"], format="audio/wav")


def typewriter(text: str):
    """Reveal the answer word by word with a blinking caret, then show clean Markdown."""
    box = st.empty()
    words = re.split(r"(\s+)", text)
    step = max(1, len(words) // 120)  # long answers type faster
    shown = ""
    for i in range(0, len(words), step):
        shown += "".join(words[i:i + step])
        box.markdown(shown + ' <span class="caret"></span>', unsafe_allow_html=True)
        time.sleep(0.018)
    box.markdown(text)


def handle_turn(prompt: str):
    user_msg = {"role": "user", "content": prompt}
    ss.chat.append(user_msg)
    render_message(user_msg)
    ss.history.append(HumanMessage(content=prompt))

    with st.container(key="live_reply"), st.chat_message("assistant", avatar="☸️"):
        steps, final, error = [], None, None
        status = st.status("सोच रहा हूँ · Thinking…", expanded=ss.show_trace)
        try:
            graph = get_graph()
            events = run_agent(graph, [system_message(cfg["user_name"])] + ss.history)
        except Exception as e:
            events, error = [], f"Could not start the agent: {e}"
        for ev in events:
            if ev["type"] == "tool_call":
                steps.append({"id": ev["id"], "name": ev["name"], "args": ev["args"], "output": None, "ms": None})
                spec = SPEC_BY_KEY.get(ev["name"])
                status.update(label=f"Calling {spec.label if spec else ev['name']}…")
                status.markdown(f"{spec.icon if spec else '🔧'} **{ev['name']}** `{pretty_args(ev['args']).replace(chr(10), ' ')}`")
            elif ev["type"] == "tool_result":
                for s in steps:
                    if s["id"] == ev["id"]:
                        s.update(output=ev["output"], ms=ev["ms"])
                preview = ev["output"].replace("\n", " ")[:160]
                status.caption(f"↳ {ev['ms']} ms · {preview}{'…' if len(ev['output']) > 160 else ''}")
                status.update(label="Thinking about the results…")
            elif ev["type"] == "final":
                final = ev["content"]
                ss.history.extend(ev["messages"])
            elif ev["type"] == "error":
                error = ev["message"]

        if error:
            status.update(label="Something went wrong", state="error", expanded=False)
            ss.history.pop()  # drop the unanswered human turn so history stays valid
            final = f"⚠️ {error}"
        elif steps:
            status.update(label=f"Used {len(steps)} tool call(s)", state="complete", expanded=False)
        else:
            status.update(label="Answered directly — no tools needed", state="complete", expanded=False)

        typewriter(final)
        audio = None
        if ss.speak and not error and cfg["keys"]["sarvam"]:
            with st.spinner("Generating voice…"):
                audio, tts_err = text_to_speech(cfg["keys"]["sarvam"], final)
            if audio:
                st.audio(audio, format="audio/wav", autoplay=True)
            else:
                st.caption(tts_err)

    ss.chat.append({"role": "assistant", "content": final, "steps": steps, "audio": audio})


def welcome(first: str, n_tools: int):
    voice = "on" if cfg["keys"]["sarvam"] else "off"
    st.markdown(f"""
    <div class="welcome">
      <div class="orb"><div class="ring r1"></div><div class="ring r2"></div><div class="core">{WHEEL_SVG}</div></div>
      <h2><span class="deva">नमस्ते</span>, <span class="grad">{html.escape(first)}</span> <span class="hand">🙏</span></h2>
      <p class="deva sub-hi">आज क्या काम करना है?</p>
      <p>Ask anything. KarmaX picks the right tools and shows every step.</p>
      <div class="stats"><span class="stat">🧰 <b>{n_tools}</b> tools ready</span>
        <span class="stat">🧠 {html.escape(cfg["model"])}</span><span class="stat">🎙️ voice {voice}</span></div>
    </div>""", unsafe_allow_html=True)
    st.markdown('<div class="sug-label">Try one of these · इनमें से कुछ पूछें</div>', unsafe_allow_html=True)
    cols = st.columns(2)
    for i, (icon, text) in enumerate(SUGGESTIONS):
        if cols[i % 2].button(f"{icon}  {text}", key=f"sug_{i}", use_container_width=True):
            ss.pending = text
            st.rerun()


def chat_screen():
    sidebar()
    first = cfg["user_name"].split()[0] if cfg["user_name"] else "there"
    n_tools = len(build_tools(cfg["keys"], ss.enabled))

    top = st.container()      # top bar + welcome (filled once we know whether a prompt is coming)
    thread = st.container()   # the conversation

    prompt = None
    if cfg["keys"]["sarvam"]:
        audio = st.audio_input("🎙️ बोलकर पूछें · Ask with your voice", key="mic")
        if audio is not None:
            data = audio.getvalue()
            sig = hash(data)
            if sig != ss.last_audio:
                ss.last_audio = sig
                with st.spinner("Transcribing…"):
                    text, err = speech_to_text(cfg["keys"]["sarvam"], data)
                if err:
                    st.error(err)
                elif text:
                    prompt = text
                else:
                    st.warning("I couldn't hear anything. Try again?")

    typed = st.chat_input(f"KarmaX से पूछें… Ask anything, {first}")  # always pinned to the bottom
    prompt = typed or prompt or ss.pop("pending", None)

    with top:
        st.markdown(f'<div class="topbar"><div class="brand"><div class="mini">☸</div>'
                    f'<span class="deva">कर्म<span class="x">X</span></span></div>'
                    f'<div class="tb-right"><span class="badge"><span class="live-dot"></span> Online</span>'
                    f'<span class="badge">🧰 {n_tools} tools</span>'
                    f'<span class="badge">{html.escape(PROVIDERS[cfg["provider"]].label)}</span></div></div>',
                    unsafe_allow_html=True)
        if not ss.chat and not prompt:
            welcome(first, n_tools)

    with thread:
        for m in ss.chat:
            render_message(m)
        if prompt:
            handle_turn(prompt)


# ──────────────────────────────────── Router ──────────────────────────────────
if ss.stage == "setup" or not cfg["llm_key"]:
    setup_screen()
else:
    chat_screen()
