"""Light / dark themes for the Streamlit UI.

Every colour comes from a CSS variable, so switching theme only swaps the
`:root { --token: value }` block; the rules below stay the same.
"""
from __future__ import annotations

PALETTES = {
    "light": {
        "bg": "#F7F8FC", "surface": "#FFFFFF", "surface-2": "#F2F4F9", "surface-3": "#E9ECF4",
        "border": "#E3E6EE", "border-strong": "#CDD2DF",
        "text": "#0F172A", "text-2": "#334155", "muted": "#64748B",
        "accent": "#6366F1", "accent-2": "#EC4899", "accent-3": "#06B6D4",
        "accent-soft": "#EEF2FF", "accent-text": "#4338CA",
        "user-bubble": "#EEF1FF", "code-bg": "#F6F8FB",
        "shadow": "0 1px 2px rgba(15,23,42,.04), 0 8px 28px rgba(15,23,42,.06)",
        "shadow-lg": "0 20px 50px rgba(15,23,42,.10)",
        "blob-1": "#C7D2FE", "blob-2": "#FBCFE8", "blob-3": "#BAE6FD", "blob-opacity": ".45",
        "glass": "rgba(255,255,255,.78)",
        "panel-bg": "linear-gradient(135deg, #4F46E5 0%, #7C3AED 45%, #DB2777 100%)",
        "panel-shadow": "0 30px 70px -20px rgba(79,70,229,.55)", "panel-border": "rgba(255,255,255,.2)",
    },
    "dark": {
        "bg": "#0A0C13", "surface": "#11141E", "surface-2": "#171B28", "surface-3": "#1F2433",
        "border": "#232838", "border-strong": "#323A50",
        "text": "#E7EAF3", "text-2": "#BAC1D3", "muted": "#7F889E",
        "accent": "#818CF8", "accent-2": "#F472B6", "accent-3": "#22D3EE",
        "accent-soft": "rgba(129,140,248,.14)", "accent-text": "#C7D2FE",
        "user-bubble": "#1A2036", "code-bg": "#0D1018",
        "shadow": "0 1px 2px rgba(0,0,0,.3), 0 10px 30px rgba(0,0,0,.35)",
        "shadow-lg": "0 24px 60px rgba(0,0,0,.55)",
        "blob-1": "#3730A3", "blob-2": "#831843", "blob-3": "#155E75", "blob-opacity": ".28",
        "glass": "rgba(17,20,30,.72)",
        "panel-bg": "linear-gradient(135deg, #1E1B4B 0%, #312E81 40%, #4C1D95 70%, #831843 100%)",
        "panel-shadow": "0 30px 80px -20px rgba(0,0,0,.8), 0 0 0 1px rgba(129,140,248,.25), 0 0 60px -10px rgba(129,140,248,.35)",
        "panel-border": "rgba(129,140,248,.35)",
    },
}

_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&family=Noto+Sans+Devanagari:wght@500;700;800;900&display=swap');

/* ═════════════════════════ Base ═════════════════════════ */
html, body, .stApp, button, input, textarea, select, [data-testid="stMarkdownContainer"] {
  font-family: 'Inter', 'Noto Sans Devanagari', system-ui, sans-serif !important; }
.deva { font-family: 'Noto Sans Devanagari', 'Inter', sans-serif !important; }
code, pre, .stCode * { font-family: 'JetBrains Mono', ui-monospace, monospace !important; }
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stMainMenu"], [data-testid="stAppDeployButton"],
[data-testid="stToolbarActions"], [data-testid="stStatusWidget"] { display: none !important; }
/* keep the sidebar open/close buttons, styled as small pills */
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"] button {
  background: var(--surface) !important; border: 1px solid var(--border) !important; border-radius: 10px !important; box-shadow: var(--shadow); }
[data-testid="stExpandSidebarButton"] svg, [data-testid="stSidebarCollapseButton"] svg { color: var(--accent) !important; fill: var(--accent) !important; }

.stApp { background: var(--bg); color: var(--text); transition: background .35s ease, color .35s ease; }
[data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stBottom"],
[data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"] { background: transparent !important; }
[data-testid="stMain"] { position: relative; z-index: 1; }
.block-container { padding-top: 2rem !important; max-width: 860px; }

[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stWidgetLabel"] p, label, .stRadio label p, [data-testid="stHeading"] * { color: var(--text) !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p, small { color: var(--muted) !important; }
a, [data-testid="stMarkdownContainer"] a { color: var(--accent) !important; text-decoration: none; }
a:hover { text-decoration: underline; }
hr, [data-testid="stDivider"] { border-color: var(--border) !important; }
[data-testid="stMarkdownContainer"] code { background: var(--surface-3); color: var(--accent-text); padding: .1em .4em; border-radius: 6px; }
[data-testid="stMarkdownContainer"] table { border-color: var(--border); }
[data-testid="stMarkdownContainer"] th, [data-testid="stMarkdownContainer"] td { border-color: var(--border) !important; color: var(--text); }
[data-testid="stSpinner"], [data-testid="stSpinner"] p, [data-testid="stStatusWidget"] { color: var(--text-2) !important; }
::selection { background: var(--accent); color: white; }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 10px; border: 3px solid var(--bg); }
::-webkit-scrollbar-track { background: transparent; }

/* ═════════════════════════ Inputs ═════════════════════════ */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
  background: var(--surface-2) !important; border-color: var(--border) !important; border-radius: 12px !important;
  transition: border-color .2s ease, box-shadow .2s ease, background .35s ease; }
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within, [data-baseweb="textarea"]:focus-within {
  border-color: var(--accent) !important; box-shadow: 0 0 0 4px var(--accent-soft) !important; }
input, textarea, [data-baseweb="select"] div { color: var(--text) !important; -webkit-text-fill-color: var(--text) !important; caret-color: var(--accent); }
input::placeholder, textarea::placeholder { color: var(--muted) !important; -webkit-text-fill-color: var(--muted) !important; opacity: .8; }
[data-baseweb="input"] button, [data-baseweb="select"] svg { color: var(--muted) !important; fill: var(--muted) !important; background: transparent !important; }
[data-baseweb="popover"] > div, [data-baseweb="menu"], [data-baseweb="popover"] ul {
  background: var(--surface) !important; border: 1px solid var(--border) !important; border-radius: 12px !important; box-shadow: var(--shadow-lg) !important; }
[data-baseweb="popover"] li { color: var(--text) !important; background: transparent !important; }
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] { background: var(--accent-soft) !important; color: var(--accent-text) !important; }
[data-testid="stTooltipContent"], [data-baseweb="tooltip"] > div { background: var(--surface-3) !important; color: var(--text) !important; }

/* provider radio → segmented pills */
.stRadio [role="radiogroup"] { gap: 8px; flex-wrap: wrap; }
.stRadio [role="radiogroup"] > label { background: var(--surface-2); border: 1px solid var(--border); border-radius: 999px;
  padding: 6px 14px 6px 10px; margin: 0 !important; transition: all .2s ease; cursor: pointer; }
.stRadio [role="radiogroup"] > label:hover { border-color: var(--accent); transform: translateY(-1px); }
.stRadio [role="radiogroup"] > label:has(input:checked) { background: var(--accent-soft); border-color: var(--accent); }
.stRadio [role="radiogroup"] > label:has(input:checked) p { color: var(--accent-text) !important; font-weight: 600; }

/* ═════════════════════════ Buttons ═════════════════════════ */
.stButton button, .stDownloadButton > button { border-radius: 12px !important; font-weight: 500;
  transition: transform .15s ease, box-shadow .2s ease, border-color .2s ease, background .2s ease !important; }
.stButton button[kind="secondary"] { background: var(--surface) !important; color: var(--text-2) !important; border: 1px solid var(--border) !important; }
.stButton button[kind="secondary"]:hover { border-color: var(--accent) !important; color: var(--accent-text) !important;
  background: var(--accent-soft) !important; transform: translateY(-2px); box-shadow: var(--shadow); }
.stButton button[kind="secondary"] p { color: inherit !important; }
.stButton button[kind="primary"] { color: #fff !important; border: none !important; font-weight: 600 !important;
  background: linear-gradient(100deg, var(--accent), #8B5CF6, var(--accent-2), var(--accent)) !important;
  background-size: 300% 100% !important; animation: gradientShift 7s ease infinite; box-shadow: 0 6px 18px -6px var(--accent); }
.stButton button[kind="primary"] p { color: #fff !important; }
.stButton button[kind="primary"]:hover { transform: translateY(-2px); box-shadow: 0 12px 26px -8px var(--accent); }
.stButton button:active { transform: scale(.98) !important; }
.stButton button:disabled { opacity: .45; animation: none !important; transform: none !important; box-shadow: none !important; }

/* toggles */
[data-testid="stCheckbox"] label p, .stToggle label p { color: var(--text-2) !important; font-size: .9rem; }

/* ═════════════════════════ Cards / containers ═════════════════════════ */
.st-key-setup_card { background: var(--glass) !important; backdrop-filter: blur(16px) saturate(140%);
  border: 1px solid var(--border) !important; border-radius: 22px !important; box-shadow: var(--shadow-lg);
  padding: 1.4rem 1.4rem 1rem !important; animation: fadeUp .55s .15s ease both; }
[data-testid="stAlert"] { border-radius: 12px; }

/* expander / status */
[data-testid="stExpander"] details { background: var(--surface) !important; border: 1px solid var(--border) !important;
  border-radius: 14px !important; transition: box-shadow .2s ease, background .35s ease; overflow: hidden; }
[data-testid="stExpander"] details:hover { box-shadow: var(--shadow); }
[data-testid="stExpander"] summary { color: var(--text-2) !important; font-size: .88rem; }
[data-testid="stExpander"] summary:hover { color: var(--accent-text) !important; }
[data-testid="stExpander"] summary svg { color: var(--muted); fill: currentColor; }
[data-testid="stExpander"] details:not([open]) summary:has([data-testid="stExpanderIconSpinner"]),
[data-testid="stExpander"] summary:has([data-testid="stExpanderIconSpinner"]) {
  background: linear-gradient(90deg, transparent, var(--accent-soft), transparent); background-size: 600px 100%;
  animation: shimmer 1.5s linear infinite; }

/* code blocks */
[data-testid="stCode"], .stCode, .stCode pre, [data-testid="stCode"] pre { background: var(--code-bg) !important; border-radius: 10px !important; }
[data-testid="stCode"] pre { border: 1px solid var(--border); }
[data-testid="stCode"] code { color: var(--text-2) !important; font-size: .78rem !important; }

/* ═════════════════════════ Chat ═════════════════════════ */
[data-testid="stChatMessage"] { background: transparent !important; padding: .7rem .2rem; gap: .8rem; animation: fadeUp .45s ease both; }
[data-testid^="stChatMessageAvatar"] { width: 34px !important; height: 34px !important; border-radius: 11px !important;
  background: linear-gradient(135deg, var(--accent-soft), var(--surface-3)) !important; border: 1px solid var(--border); }
[data-testid="stChatInput"] { background: var(--surface) !important; border: 1px solid var(--border) !important; border-radius: 18px !important;
  box-shadow: var(--shadow); transition: box-shadow .25s ease, border-color .25s ease; }
[data-testid="stChatInput"]:focus-within { border-color: var(--accent) !important; box-shadow: 0 0 0 4px var(--accent-soft), var(--shadow); }
[data-testid="stChatInput"] textarea { color: var(--text) !important; }
[data-testid="stChatInput"] button { background: var(--accent) !important; border-radius: 12px !important; }
[data-testid="stChatInput"] button svg { color: #fff !important; fill: #fff !important; }
[data-testid="stAudioInput"] { background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: .4rem .6rem; }

.tool-head { font-size: .85rem; font-weight: 600; color: var(--text); display: flex; align-items: center; gap: 6px; margin-top: .3rem; animation: fadeUp .35s ease both; }
.tool-head .tname { font-family: 'JetBrains Mono', monospace; font-size: .8rem; background: var(--accent-soft); color: var(--accent-text); padding: 1px 8px; border-radius: 6px; }
.tool-ms { color: var(--muted); font-weight: 400; font-size: .76rem; }
.tool-out { font-size: .82rem; color: var(--text-2); background: var(--surface-2); border: 1px solid var(--border); border-left: 3px solid var(--accent);
  border-radius: 10px; padding: .6rem .8rem; white-space: pre-wrap; max-height: 230px; overflow: auto; margin: .25rem 0 .8rem; animation: fadeUp .4s ease both; }
.caret { display: inline-block; width: 7px; height: 1.05em; background: var(--accent); margin-left: 2px; vertical-align: -2px; border-radius: 2px; animation: blink 1s steps(1) infinite; }

/* ═════════════════════════ Sidebar ═════════════════════════ */
section[data-testid="stSidebar"] { background: var(--surface) !important; border-right: 1px solid var(--border); transition: background .35s ease; }
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] { padding-bottom: 0; }
[data-testid="stSidebarCollapseButton"] svg, [data-testid="stSidebarCollapsedControl"] svg, [data-testid="stExpandSidebarButton"] svg { color: var(--muted) !important; }
.profile { display: flex; align-items: center; gap: 12px; padding: .9rem; margin-bottom: .6rem; border-radius: 16px;
  background: var(--surface-2); border: 1px solid var(--border); animation: fadeUp .5s ease both; }
.avatar { width: 42px; height: 42px; border-radius: 13px; color: white; display: flex; align-items: center; justify-content: center; font-weight: 700;
  background: linear-gradient(135deg, var(--accent), #8B5CF6, var(--accent-2)); background-size: 200% 200%; animation: gradientShift 6s ease infinite;
  box-shadow: 0 6px 16px -6px var(--accent); flex-shrink: 0; }
.profile .name { font-weight: 600; color: var(--text); line-height: 1.2; }
.profile .model { font-size: .74rem; color: var(--muted); margin-top: 2px; display: flex; align-items: center; gap: 5px; }
.live-dot { width: 7px; height: 7px; border-radius: 50%; background: #22C55E; box-shadow: 0 0 0 0 rgba(34,197,94,.6); animation: livePulse 2s infinite; display: inline-block; }
.side-label { font-size: .7rem; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); font-weight: 700; margin: 1rem 0 .3rem; }
.cat-label { font-size: .78rem; color: var(--text-2); font-weight: 600; margin: .6rem 0 .1rem; }
section[data-testid="stSidebar"] .stToggle { transition: transform .15s ease; }
section[data-testid="stSidebar"] .stToggle:hover { transform: translateX(3px); }

/* ═════════════════════════ Custom blocks ═════════════════════════ */
.bg-blobs { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }
.bg-blobs span { position: absolute; border-radius: 50%; filter: blur(80px); opacity: var(--blob-opacity); animation: blob 20s ease-in-out infinite; }
.bg-blobs span:nth-child(1) { width: 460px; height: 460px; background: var(--blob-1); top: -140px; left: -120px; }
.bg-blobs span:nth-child(2) { width: 380px; height: 380px; background: var(--blob-2); top: 35%; right: -160px; animation-delay: -7s; }
.bg-blobs span:nth-child(3) { width: 320px; height: 320px; background: var(--blob-3); bottom: -140px; left: 30%; animation-delay: -14s; }
.grid-bg { position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background-image: linear-gradient(var(--border) 1px, transparent 1px), linear-gradient(90deg, var(--border) 1px, transparent 1px);
  background-size: 44px 44px; opacity: .35; mask-image: radial-gradient(ellipse at top, black 0%, transparent 65%);
  -webkit-mask-image: radial-gradient(ellipse at top, black 0%, transparent 65%); }

.hero { text-align: center; margin: .2rem 0 1.4rem; animation: fadeUp .7s ease both; }
.hero .logo { width: 64px; height: 64px; border-radius: 20px; margin: 0 auto 16px; display: flex; align-items: center; justify-content: center;
  font-size: 30px; color: white; background: linear-gradient(135deg, var(--accent), #8B5CF6, var(--accent-2)); background-size: 200% 200%;
  box-shadow: 0 14px 34px -10px var(--accent); animation: float 4s ease-in-out infinite, gradientShift 6s ease infinite; }
.hero h1 { font-size: 2.6rem; font-weight: 800; letter-spacing: -.04em; margin: 0; padding: 0;
  background: linear-gradient(90deg, var(--text) 0%, var(--accent) 35%, var(--accent-2) 65%, var(--text) 100%); background-size: 300% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent; animation: gradientShift 9s ease infinite; }
.hero p { color: var(--muted); margin: .45rem 0 0; font-size: 1.02rem; animation: fadeUp .7s .1s ease both; }
.features { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 1.2rem 0 0; }
.feature { background: var(--glass); backdrop-filter: blur(10px); border: 1px solid var(--border); border-radius: 14px; padding: .7rem .8rem;
  text-align: left; animation: fadeUp .6s ease both; transition: transform .2s ease, border-color .2s ease; }
.feature:hover { transform: translateY(-3px); border-color: var(--accent); }
.feature:nth-child(2) { animation-delay: .08s; } .feature:nth-child(3) { animation-delay: .16s; }
.feature .fi { font-size: 1.1rem; } .feature .ft { font-weight: 600; font-size: .86rem; color: var(--text); margin-top: 2px; }
.feature .fd { font-size: .76rem; color: var(--muted); }

.stepper { display: flex; gap: 6px; justify-content: center; align-items: center; margin: 1.4rem 0 1.2rem; animation: fadeUp .6s .2s ease both; }
.step { display: flex; align-items: center; gap: 8px; font-size: .84rem; color: var(--muted); font-weight: 500; }
.step .dot { width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: .78rem;
  border: 1.5px solid var(--border-strong); background: var(--surface); transition: all .3s ease; }
.step.active { color: var(--text); } .step.active .dot { border-color: var(--accent); color: var(--accent); animation: pulseRing 1.8s ease-out infinite; }
.step.done { color: var(--text-2); } .step.done .dot { background: var(--accent); border-color: var(--accent); color: white; animation: pop .4s ease both; }
.step .bar { width: 38px; height: 2px; border-radius: 2px; background: var(--border-strong); }
.step .bar.done { background: linear-gradient(90deg, var(--accent), var(--accent-2)); }

.card-title { font-weight: 700; font-size: 1.15rem; color: var(--text); margin-bottom: 2px; letter-spacing: -.01em; }
.card-sub { color: var(--muted); font-size: .9rem; margin-bottom: 1rem; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin: .4rem 0 .6rem; }
.chip { font-size: .75rem; padding: 4px 10px; border-radius: 999px; border: 1px solid var(--border); color: var(--muted);
  background: var(--surface-2); animation: pop .35s ease both; transition: all .25s ease; }
.chip.on { border-color: var(--accent); background: var(--accent-soft); color: var(--accent-text); }
.chip.off { opacity: .55; text-decoration: line-through; }
.secure { text-align: center; color: var(--muted); font-size: .8rem; margin-top: .9rem; }

.topbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; animation: fadeUp .4s ease both; }
.brand { display: flex; align-items: center; gap: 10px; font-weight: 800; font-size: 1.15rem; color: var(--text); letter-spacing: -.02em; }
.brand .mini { width: 30px; height: 30px; border-radius: 9px; display: flex; align-items: center; justify-content: center; color: white; font-size: 15px;
  background: linear-gradient(135deg, var(--accent), #8B5CF6, var(--accent-2)); background-size: 200% 200%; animation: gradientShift 6s ease infinite; }
.badge { font-size: .72rem; padding: 3px 10px; border-radius: 999px; background: var(--surface); border: 1px solid var(--border); color: var(--text-2); }

.welcome { text-align: center; margin: 2.2rem 0 1.4rem; animation: fadeUp .6s ease both; }
.welcome h2 { font-size: 2.1rem; font-weight: 800; letter-spacing: -.03em; margin-bottom: .3rem; color: var(--text); }
.welcome h2 .grad { background: linear-gradient(90deg, var(--accent), var(--accent-2)); -webkit-background-clip: text; background-clip: text; color: transparent; }
.welcome .hand { display: inline-block; transform-origin: 70% 70%; animation: wave 2.4s ease-in-out 2; }
.welcome p { color: var(--muted); margin-top: 0; }
.welcome .stats { display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; margin: .9rem 0 0; }
.welcome .stat { font-size: .76rem; padding: 4px 12px; border-radius: 999px; background: var(--surface); border: 1px solid var(--border); color: var(--text-2); animation: pop .45s ease both; }
.welcome .stat b { color: var(--accent); }
[class*="st-key-sug_"] { animation: fadeUp .5s ease both; }
[class*="st-key-sug_"] button { min-height: 76px; text-align: left !important; justify-content: flex-start !important; align-items: flex-start !important; padding: .8rem 1rem !important; }
[class*="st-key-sug_"] button p { text-align: left; font-size: .88rem; line-height: 1.45; }


/* ═════════════════════════ Login (two-panel) ═════════════════════════ */
.login-wide .block-container { max-width: 1180px !important; padding-top: 2.2rem !important; }
.brand-panel { position: relative; overflow: hidden; border-radius: 28px; padding: 2.4rem 2.2rem 1.6rem; min-height: 640px;
  color: #fff; background: var(--panel-bg); background-size: 220% 220%; animation: gradientShift 14s ease infinite, fadeUp .6s ease both;
  box-shadow: var(--panel-shadow); border: 1px solid var(--panel-border); display: flex; flex-direction: column; }
.brand-panel::before { content: ""; position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(circle at 85% 10%, rgba(255,255,255,.22), transparent 40%), radial-gradient(circle at 10% 95%, rgba(255,255,255,.12), transparent 45%); }
.brand-panel::after { content: ""; position: absolute; inset: 0; pointer-events: none; opacity: .14;
  background-image: radial-gradient(rgba(255,255,255,.9) 1px, transparent 1px); background-size: 22px 22px;
  mask-image: linear-gradient(180deg, black, transparent 70%); -webkit-mask-image: linear-gradient(180deg, black, transparent 70%); }
.brand-panel > * { position: relative; z-index: 1; }
.wheel-wrap { width: 84px; height: 84px; border-radius: 24px; display: flex; align-items: center; justify-content: center;
  background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.28); backdrop-filter: blur(8px); box-shadow: 0 10px 30px rgba(0,0,0,.18); }
.wheel-wrap svg { width: 56px; height: 56px; color: #fff; animation: spin 18s linear infinite; filter: drop-shadow(0 2px 6px rgba(0,0,0,.25)); }
.hi-name { font-family: 'Noto Sans Devanagari', sans-serif; font-weight: 900; font-size: 4.6rem; line-height: 1.15; margin: 1.4rem 0 0;
  letter-spacing: -.01em; text-shadow: 0 6px 30px rgba(0,0,0,.18); }
.en-name { font-weight: 800; font-size: 1rem; letter-spacing: .55em; opacity: .9; margin-top: .1rem; }
.en-name .dot { display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #FDE68A; margin: 0 .35em .15em 0; vertical-align: middle; animation: livePulse 2s infinite; }
.tag-hi { font-family: 'Noto Sans Devanagari', sans-serif; font-size: 1.12rem; font-weight: 600; margin: 1.3rem 0 .25rem; line-height: 1.6; }
.tag-en { font-size: .95rem; opacity: .85; line-height: 1.55; max-width: 430px; }
.feat-list { display: flex; flex-direction: column; gap: 10px; margin: 1.6rem 0 1.2rem; }
.feat { display: flex; align-items: center; gap: 12px; padding: .65rem .8rem; border-radius: 14px; background: rgba(255,255,255,.12);
  border: 1px solid rgba(255,255,255,.18); backdrop-filter: blur(6px); animation: fadeUp .6s ease both; transition: transform .2s ease, background .2s ease; }
.feat:hover { transform: translateX(6px); background: rgba(255,255,255,.2); }
.feat:nth-child(2) { animation-delay: .1s; } .feat:nth-child(3) { animation-delay: .2s; }
.feat .ic { width: 36px; height: 36px; border-radius: 10px; background: rgba(255,255,255,.2); display: flex; align-items: center; justify-content: center; font-size: 1.05rem; flex-shrink: 0; }
.feat .t { font-weight: 600; font-size: .9rem; } .feat .d { font-size: .78rem; opacity: .8; }
.marquee { margin-top: auto; overflow: hidden; mask-image: linear-gradient(90deg, transparent, black 12%, black 88%, transparent);
  -webkit-mask-image: linear-gradient(90deg, transparent, black 12%, black 88%, transparent); }
.marquee .track { display: flex; gap: 8px; width: max-content; animation: marquee 32s linear infinite; }
.marquee .mchip { font-size: .74rem; padding: 5px 11px; border-radius: 999px; background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.2); white-space: nowrap; }

.login-head { margin: .4rem 0 0; animation: fadeUp .5s ease both; }
.login-head .eyebrow { font-size: .74rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--accent); }
.login-head h2 { font-size: 2rem; font-weight: 800; letter-spacing: -.03em; color: var(--text); margin: .25rem 0 .2rem; padding: 0; line-height: 1.25; }
.login-head h2 .deva { background: linear-gradient(90deg, var(--accent), var(--accent-2)); -webkit-background-clip: text; background-clip: text; color: transparent; }
.login-head p { color: var(--muted); margin: 0; font-size: .95rem; }
.login-wide .stepper { justify-content: flex-start; margin: 1.3rem 0 1rem; }
.st-key-theme_row { animation: fadeUp .4s ease both; }
.st-key-theme_row [data-testid="stHorizontalBlock"] { align-items: center; }
.mode-pill { display: inline-flex; align-items: center; gap: 6px; font-size: .78rem; font-weight: 600; color: var(--text-2);
  padding: 5px 12px; border-radius: 999px; background: var(--surface); border: 1px solid var(--border); }


.login-head h2 .deva.hi { background: none; -webkit-background-clip: initial; background-clip: initial; color: var(--text); }
.preview { margin-top: 1.4rem; padding: 1rem 1.1rem; border-radius: 18px; background: var(--surface); border: 1px dashed var(--border-strong);
  animation: fadeUp .6s .35s ease both; }
.pv-label { font-size: .7rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); margin-bottom: .7rem; }
.pv-user { margin-left: auto; width: fit-content; max-width: 85%; padding: .5rem .85rem; border-radius: 14px 14px 4px 14px; font-size: .86rem;
  background: linear-gradient(135deg, var(--accent), #8B5CF6); color: #fff; animation: fadeUp .5s .6s ease both; }
.pv-tools { display: flex; gap: 6px; flex-wrap: wrap; margin: .6rem 0; }
.pv-tool { font-family: 'JetBrains Mono', monospace; font-size: .72rem; padding: 3px 9px; border-radius: 8px; background: var(--accent-soft);
  color: var(--accent-text); border: 1px solid var(--border); opacity: 0; animation: pop .4s ease forwards; }
.pv-tool:nth-child(1) { animation-delay: 1.1s; } .pv-tool:nth-child(2) { animation-delay: 1.4s; }
.pv-tool i { font-style: normal; color: var(--muted); margin-left: 4px; }
.pv-bot { display: flex; gap: 10px; align-items: flex-start; font-size: .86rem; color: var(--text-2); line-height: 1.55; opacity: 0; animation: fadeUp .5s 1.9s ease forwards; }
.pv-bot b { color: var(--text); }
.pv-av { width: 28px; height: 28px; border-radius: 9px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 14px;
  background: linear-gradient(135deg, var(--accent), var(--accent-2)); }
.pv-typing { display: flex; gap: 4px; margin: .7rem 0 0 38px; }
.pv-typing span { width: 6px; height: 6px; border-radius: 50%; background: var(--muted); animation: typing 1.2s infinite ease-in-out; }
.pv-typing span:nth-child(2) { animation-delay: .15s; } .pv-typing span:nth-child(3) { animation-delay: .3s; }
@keyframes typing { 0%,60%,100% { transform: translateY(0); opacity: .4; } 30% { transform: translateY(-5px); opacity: 1; } }


/* ═════════════════════════ Chat page ═════════════════════════ */
[data-testid="InputInstructions"] { display: none !important; }
.x { background: linear-gradient(135deg, #FDE68A, #F472B6 55%, #A78BFA); -webkit-background-clip: text; background-clip: text; color: transparent;
  font-family: 'Inter', sans-serif; font-weight: 900; }
.brand-panel .hi-name .x { background: linear-gradient(135deg, #FDE68A, #FBCFE8); -webkit-background-clip: text; background-clip: text; }
.topbar .brand .x, .sb-hi .x { background: linear-gradient(135deg, var(--accent), var(--accent-2)); -webkit-background-clip: text; background-clip: text; }

/* top bar */
.topbar { position: sticky; top: 0; z-index: 5; padding: .55rem .2rem; margin: -0.6rem 0 .6rem; backdrop-filter: blur(12px); border-bottom: 1px solid transparent; }
.topbar .brand { font-size: 1.35rem; font-family: 'Noto Sans Devanagari', 'Inter', sans-serif; }
.tb-right { display: flex; gap: 6px; align-items: center; }
.badge { display: inline-flex; align-items: center; gap: 6px; }

/* welcome hero */
.welcome { margin: 1.2rem 0 1.2rem; }
.orb { position: relative; width: 96px; height: 96px; margin: 0 auto 1.1rem; }
.orb .core { position: absolute; inset: 14px; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #fff;
  background: linear-gradient(135deg, var(--accent), #8B5CF6, var(--accent-2)); background-size: 200% 200%;
  animation: gradientShift 6s ease infinite; box-shadow: 0 16px 40px -12px var(--accent); }
.orb .core svg { width: 40px; height: 40px; animation: spin 16s linear infinite; }
.orb .ring { position: absolute; inset: 0; border-radius: 50%; border: 1.5px dashed var(--accent); opacity: .45; animation: spin 24s linear infinite; }
.orb .ring.r2 { inset: -10px; border-style: solid; border-color: var(--accent-2); opacity: .18; animation: spin 36s linear infinite reverse; }
.welcome h2 { font-size: 2.4rem; margin: .2rem 0 .1rem; }
.welcome h2 .deva { font-family: 'Noto Sans Devanagari', sans-serif; }
.welcome .sub-hi { font-size: 1.05rem; font-weight: 600; color: var(--text-2); margin: .2rem 0 .1rem; }
.sug-label { font-size: .72rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); margin: .6rem 0 .5rem; text-align: center; }
[class*="st-key-sug_"] button { background: var(--surface) !important; border-radius: 16px !important; }
[class*="st-key-sug_"] button:hover { background: var(--accent-soft) !important; }

/* user message → right-aligned gradient bubble */
[class*="st-key-msg_user"] [data-testid="stChatMessage"] { flex-direction: row-reverse; justify-content: flex-start !important;
  background: transparent !important; border: none !important; padding: .35rem 0 !important; width: 100%; }
[class*="st-key-msg_user"] [data-testid="stChatMessage"] > div:first-child { margin: 0 !important; }
[class*="st-key-msg_user"] [data-testid="stChatMessageContent"] { flex: 0 1 auto; width: fit-content; max-width: 78%; margin: 0 !important;
  background: linear-gradient(135deg, var(--accent), #8B5CF6); border-radius: 18px 18px 4px 18px; padding: .65rem 1rem;
  box-shadow: 0 8px 22px -10px var(--accent); }
[class*="st-key-msg_user"] [data-testid="stChatMessageContent"] p,
[class*="st-key-msg_user"] [data-testid="stChatMessageContent"] * { color: #fff !important; margin-bottom: 0; }

/* assistant message → soft card */
[class*="st-key-msg_assistant"] [data-testid="stChatMessageContent"], .st-key-live_reply [data-testid="stChatMessageContent"] {
  background: var(--surface); border: 1px solid var(--border); border-radius: 4px 18px 18px 18px; padding: .8rem 1.05rem; box-shadow: var(--shadow); }
[data-testid="stChatMessageContent"] [data-testid="stExpander"] details { background: var(--surface-2) !important; }

/* chat input: pill with glow ring, no white edge */
[data-testid="stChatInput"], [data-testid="stChatInput"] > div { background: var(--surface) !important; }
[data-testid="stChatInput"] > div { border: none !important; box-shadow: none !important; }
[data-testid="stChatInput"] [data-baseweb="textarea"], [data-testid="stChatInput"] [data-baseweb="base-input"] {
  background: transparent !important; border: none !important; box-shadow: none !important; }
[data-testid="stChatInputTextArea"], [data-testid="stChatInput"] textarea { background: transparent !important; color: var(--text) !important;
  -webkit-text-fill-color: var(--text) !important; caret-color: var(--accent); font-size: .95rem !important; }
[data-testid="stChatInput"] { border-radius: 20px !important; padding: 4px 6px !important; }
[data-testid="stBottom"] { background: linear-gradient(180deg, transparent 0%, var(--bg) 35%) !important; }
[data-testid="stBottomBlockContainer"] { padding-bottom: 1.4rem !important; }

/* sidebar */
.side-brand { display: flex; align-items: center; gap: 10px; margin: -1rem 0 1rem; }
.side-brand .mini { width: 34px; height: 34px; border-radius: 10px; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 17px;
  background: linear-gradient(135deg, var(--accent), #8B5CF6, var(--accent-2)); background-size: 200% 200%; animation: gradientShift 6s ease infinite; }
.sb-hi { font-family: 'Noto Sans Devanagari', sans-serif; font-weight: 800; font-size: 1.25rem; color: var(--text); line-height: 1.1; }
.sb-en { font-size: .7rem; color: var(--muted); letter-spacing: .04em; }
.profile .pmeta { min-width: 0; }
.profile .name, .profile .model { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.side-label { display: flex; justify-content: space-between; align-items: center; }
.side-label .count { font-size: .68rem; padding: 1px 8px; border-radius: 999px; background: var(--accent-soft); color: var(--accent-text); letter-spacing: 0; }
section[data-testid="stSidebar"] [data-testid="stExpander"] details { background: var(--surface-2) !important; border-radius: 12px !important; margin-bottom: 6px; }
section[data-testid="stSidebar"] [data-testid="stExpander"] summary p { font-size: .84rem; font-weight: 600; color: var(--text-2) !important; }
section[data-testid="stSidebar"] .stButton button[kind="primary"] { padding: .55rem .8rem; }
section[data-testid="stSidebar"] .stButton button[kind="secondary"] { font-size: .82rem; padding: .45rem .5rem; }
.side-spacer { height: .6rem; border-top: 1px solid var(--border); margin-top: .8rem; }

@keyframes spin { to { transform: rotate(360deg); } }
@keyframes marquee { to { transform: translateX(-50%); } }

/* ═════════════════════════ Keyframes ═════════════════════════ */
@keyframes fadeUp { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes pop { 0% { opacity: 0; transform: scale(.85); } 70% { transform: scale(1.04); } 100% { opacity: 1; transform: scale(1); } }
@keyframes float { 0%,100% { transform: translateY(0) rotate(0); } 50% { transform: translateY(-7px) rotate(6deg); } }
@keyframes gradientShift { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
@keyframes pulseRing { 0% { box-shadow: 0 0 0 0 var(--accent-soft), 0 0 0 0 var(--accent); } 100% { box-shadow: 0 0 0 10px transparent, 0 0 0 0 transparent; } }
@keyframes livePulse { 0% { box-shadow: 0 0 0 0 rgba(34,197,94,.55); } 100% { box-shadow: 0 0 0 8px rgba(34,197,94,0); } }
@keyframes wave { 0%,60%,100% { transform: rotate(0); } 10%,30% { transform: rotate(14deg); } 20% { transform: rotate(-8deg); } 40% { transform: rotate(-4deg); } 50% { transform: rotate(10deg); } }
@keyframes blob { 0%,100% { transform: translate(0,0) scale(1); } 33% { transform: translate(50px,-35px) scale(1.1); } 66% { transform: translate(-35px,30px) scale(.94); } }
@keyframes shimmer { 0% { background-position: -600px 0; } 100% { background-position: 600px 0; } }
@keyframes blink { 50% { opacity: 0; } }
/* ═════════════════════════ Responsive ═════════════════════════ */
/* Tablet */
@media (max-width: 1024px) {
  .block-container { padding-left: 1.4rem !important; padding-right: 1.4rem !important; }
  .brand-panel { min-height: auto; padding: 2rem 1.8rem 1.4rem; }
  .hi-name { font-size: 3.6rem; }
  .marquee { margin-top: 1.2rem; }
}

/* Large phone / small tablet: Streamlit stacks columns below ~640px */
@media (max-width: 768px) {
  .block-container { padding-top: 1rem !important; padding-left: 1rem !important; padding-right: 1rem !important; }
  [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: .6rem !important; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 100% !important; flex: 1 1 100% !important; }
  /* keep small button rows side by side */
  .st-key-setup_card [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  .st-key-theme_row [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; }

  /* login: brand panel becomes a compact banner above the form */
  .brand-panel { border-radius: 22px; padding: 1.4rem 1.3rem 1.1rem; margin-bottom: .4rem; }
  .wheel-wrap { width: 58px; height: 58px; border-radius: 17px; }
  .wheel-wrap svg { width: 38px; height: 38px; }
  .hi-name { font-size: 2.9rem; margin-top: .8rem; }
  .en-name { font-size: .82rem; letter-spacing: .4em; }
  .tag-hi { font-size: 1rem; margin-top: .9rem; }
  .tag-en { font-size: .88rem; }
  .feat-list { margin: 1rem 0 .8rem; gap: 8px; }
  .feat { padding: .55rem .7rem; }
  .feat .ic { width: 32px; height: 32px; }
  .login-head h2 { font-size: 1.6rem; }
  .stepper { flex-wrap: wrap; }
  .st-key-setup_card { padding: 1rem 1rem .8rem !important; border-radius: 18px !important; }
  .preview { display: none; }

  /* chat */
  .topbar { margin: -0.3rem 0 .4rem; }
  .topbar .brand { font-size: 1.15rem; }
  .tb-right .badge:nth-child(n+3) { display: none; }
  .welcome { margin: .4rem 0 1rem; }
  .orb { width: 76px; height: 76px; margin-bottom: .8rem; }
  .orb .core svg { width: 32px; height: 32px; }
  .welcome h2 { font-size: 1.8rem; }
  .welcome p { font-size: .9rem; }
  [class*="st-key-sug_"] button { min-height: 0; padding: .7rem .9rem !important; }
  [class*="st-key-msg_user"] [data-testid="stChatMessageContent"] { max-width: 88%; }
  [class*="st-key-msg_assistant"] [data-testid="stChatMessageContent"], .st-key-live_reply [data-testid="stChatMessageContent"] { padding: .7rem .8rem; }
  [data-testid="stChatMessage"] { gap: .5rem; }
  [data-testid^="stChatMessageAvatar"] { width: 28px !important; height: 28px !important; }
  .tool-out { max-height: 160px; }
  [data-testid="stBottomBlockContainer"] { padding: .6rem .8rem 1rem !important; }
  .bg-blobs span { filter: blur(60px); }
}

/* Phone */
@media (max-width: 480px) {
  .brand-panel { padding: 1.1rem 1.1rem 1rem; }
  .wheel-wrap, .tag-en, .feat-list { display: none; }
  .hi-name { font-size: 2.4rem; margin-top: 0; }
  .tag-hi { font-size: .92rem; margin: .6rem 0 0; }
  .topbar { padding-left: 2.6rem; }   /* room for the sidebar button */
  .feat-list .feat:nth-child(n+2) { display: none; }   /* keep the banner short */
  .marquee { display: none; }
  .step { font-size: 0; gap: 0; }                       /* dots only */
  .step .bar { width: 26px; }
  .login-head h2 { font-size: 1.4rem; }
  .login-head p { font-size: .85rem; }
  .welcome h2 { font-size: 1.55rem; }
  .welcome .stats .stat:nth-child(2) { display: none; }
  .tb-right .badge:nth-child(2) { display: none; }
  [class*="st-key-sug_"] button p { font-size: .84rem; }
  .grid-bg { background-size: 32px 32px; }
}
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }
"""


def theme_css(theme: str) -> str:
    palette = PALETTES.get(theme, PALETTES["light"])
    tokens = "\n".join(f"  --{k}: {v};" for k, v in palette.items())
    scheme = "dark" if theme == "dark" else "light"
    chips = "".join(f".chip:nth-child({i}) {{ animation-delay: {i * 0.025:.3f}s; }}" for i in range(1, 17))
    sugs = "".join(f".st-key-sug_{i} {{ animation-delay: {0.12 + i * 0.07:.2f}s; }}" for i in range(6))
    return (f"<style>:root {{\n{tokens}\n  color-scheme: {scheme};\n}}\n{_CSS}\n{chips}\n{sugs}</style>"
            '<div class="bg-blobs"><span></span><span></span><span></span></div><div class="grid-bg"></div>')
