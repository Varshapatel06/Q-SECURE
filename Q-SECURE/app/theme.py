"""Q-SECURE visual theme: clean research-dashboard style (no decorative animation)."""
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

BLUE, TEAL, AMBER, RED, VIOLET, GREEN, SLATE = "#3b82f6", "#14b8a6", "#f59e0b", "#ef4444", "#8b5cf6", "#22c55e", "#64748b"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');
html, body, .stApp, .stMarkdown, p, li, label, input, textarea, button, h1, h2, h3, h4 { font-family:'IBM Plex Sans', system-ui, sans-serif !important; }
code, pre, .mono { font-family:'IBM Plex Mono', ui-monospace, monospace !important; }
.stApp { background:#0b1120 !important; }
[data-testid="stHeader"] { background: transparent !important; }
.block-container { padding-top: 1.4rem !important; max-width: 1320px; }
[data-testid="stSidebar"] { background:#0f172a !important; border-right:1px solid #1e293b; }
[data-testid="stSidebar"] h2 { font-size:.95rem !important; text-transform:uppercase; letter-spacing:.08em; color:#94a3b8; }

/* top bar */
.topbar { display:flex; justify-content:space-between; align-items:flex-end; border-bottom:1px solid #1e293b; padding-bottom:14px; margin-bottom:14px; }
.topbar h1 { margin:0; font-size:1.65rem; font-weight:700; color:#f1f5f9; letter-spacing:-.01em; }
.topbar h1 span { color:#60a5fa; }
.topbar .sub { color:#94a3b8; font-size:.95rem; margin-top:4px; }
.badge { display:inline-block; font-size:.72rem; font-weight:600; letter-spacing:.04em; padding:3px 9px; border-radius:4px;
   border:1px solid #334155; color:#cbd5e1; background:#111827; margin-left:6px; }
.badge.sim { border-color:#78350f; color:#fbbf24; background:#1c1405; }
.overview { background:#0f172a; border:1px solid #1e293b; border-radius:8px; padding:12px 16px; margin-bottom:16px; }
.overview svg { width:100%; height:auto; display:block; }

/* tabs: plain underline */
.stTabs [role="tablist"], .stTabs [data-baseweb="tab-list"] { gap:1.6rem !important; border-bottom:1px solid #1e293b; flex-wrap:wrap; }
.stTabs button[role="tab"], .stTabs [data-baseweb="tab"] { padding:.6rem .2rem !important; margin-right:.2rem; color:#94a3b8 !important; border-radius:0 !important; }
.stTabs button[role="tab"] p { font-weight:500 !important; font-size:.92rem !important; }
.stTabs button[role="tab"][aria-selected="true"] { color:#f1f5f9 !important; }
.stTabs [data-baseweb="tab-highlight"] { background-color:#3b82f6 !important; height:2px !important; }

/* cards */
[data-testid="stMetric"] { background:#0f172a; border:1px solid #1e293b; border-radius:8px; padding:12px 14px; }
[data-testid="stMetricLabel"] p { color:#94a3b8 !important; font-size:.78rem !important; }
[data-testid="stMetricValue"] { font-weight:600 !important; color:#f1f5f9 !important; }
.stButton > button, .stDownloadButton > button { border-radius:6px !important; font-weight:600 !important; }
.stButton > button[kind="primary"] { background:#2563eb !important; border:1px solid #2563eb !important; }
.stButton > button[kind="primary"]:hover { background:#1d4ed8 !important; }
[data-testid="stAlert"], [data-testid="stExpander"], [data-testid="stDataFrame"], [data-testid="stCodeBlock"], pre {
   border-radius:8px !important; }
[data-testid="stPlotlyChart"] { border:1px solid #1e293b; border-radius:8px; padding:4px; background:#0f172a; }

/* section header + explanation */
.sec-title { font-size:1.3rem; font-weight:700; color:#f1f5f9; margin:6px 0 2px; }
.sec-purpose { color:#cbd5e1; margin:0 0 12px; font-size:.97rem; }
.flow { display:flex; flex-wrap:nowrap; align-items:stretch; gap:0; margin:4px 0 14px; overflow-x:auto; }
.flow .step { flex:1 1 0; min-width:0; background:#0f172a; border:1px solid #1e293b; border-radius:6px; padding:9px 10px; }
.flow .step .n { font:500 .7rem 'IBM Plex Mono', monospace; color:#60a5fa; }
.flow .step .t { font-size:.86rem; font-weight:600; color:#e2e8f0; line-height:1.25; margin-top:2px; }
.flow .arrow { align-self:center; color:#475569; padding:0 4px; font-size:.9rem; flex:0 0 auto; }
.explain { display:grid; grid-template-columns: repeat(3, 1fr); gap:12px; margin-bottom:12px; }
.explain .col { background:#0f172a; border:1px solid #1e293b; border-radius:8px; padding:12px 14px; }
.explain h4 { margin:0 0 6px; font-size:.78rem !important; text-transform:uppercase; letter-spacing:.08em; color:#60a5fa; }
.explain p, .explain li { color:#cbd5e1; font-size:.9rem; line-height:1.5; margin:0 0 4px; }
.explain ul { padding-left:18px; margin:0; }
@media (max-width: 900px) { .explain { grid-template-columns: 1fr; } }

/* interactive step walkthrough */
div[role="radiogroup"] { gap:.4rem !important; flex-wrap:wrap; }
div[role="radiogroup"] > label { background:#0f172a; border:1px solid #1e293b; border-radius:8px; padding:7px 12px !important;
   margin:0 !important; transition: border-color .15s, background .15s; cursor:pointer; }
div[role="radiogroup"] > label:hover { border-color:#3b82f6; }
div[role="radiogroup"] > label:has(input:checked) { background:#172554; border-color:#3b82f6; box-shadow:0 0 0 1px #3b82f6 inset; }
div[role="radiogroup"] > label > div:first-child { display:none; }
div[role="radiogroup"] p { font-size:.86rem !important; font-weight:500; }
.stepcard { border:1px solid #1e3a8a; border-left:4px solid #3b82f6; background:#0d1631; border-radius:8px; padding:12px 16px; margin:8px 0 12px;
   animation: fadein .25s ease; }
.stepcard .n { font:600 .74rem 'IBM Plex Mono', monospace; letter-spacing:.08em; color:#60a5fa; margin-bottom:4px; }
.stepcard p { color:#e2e8f0; margin:.2rem 0; font-size:.96rem; line-height:1.55; }
.stepcard p.live { color:#4ade80; font-family:'IBM Plex Mono', monospace; font-size:.85rem; }
@keyframes fadein { from { opacity:0; transform: translateY(4px); } to { opacity:1; transform:none; } }

/* result interpretation + verdict */
.interp { border:1px solid #1e293b; border-left:4px solid #3b82f6; background:#0f172a; border-radius:8px; padding:12px 16px; margin:10px 0; }
.interp h4 { margin:0 0 6px; font-size:.8rem !important; text-transform:uppercase; letter-spacing:.08em; color:#60a5fa; }
.interp p, .interp li { color:#e2e8f0; font-size:.93rem; line-height:1.55; margin:0 0 4px; }
.interp .next { color:#94a3b8; margin-top:6px; }
.verdict { border:1px solid; border-left-width:4px; border-radius:8px; padding:10px 14px; margin:10px 0; color:#e2e8f0; font-size:.95rem; }
.verdict b.v { letter-spacing:.06em; margin-right:8px; }
.verdict.safe { border-color:#14532d; border-left-color:#22c55e; background:#07140d; } .verdict.safe b.v { color:#4ade80; }
.verdict.warn { border-color:#713f12; border-left-color:#f59e0b; background:#160f04; } .verdict.warn b.v { color:#fbbf24; }
.verdict.attack { border-color:#7f1d1d; border-left-color:#ef4444; background:#170707; } .verdict.attack b.v { color:#f87171; }
.engine { font-size:.75rem; color:#64748b; margin:2px 0 8px; }

/* ===== animated hero (top section only) ===== */
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@700;900&family=JetBrains+Mono:wght@400;600&display=swap');
.hero { position:relative; border-radius:20px; padding:30px 34px 16px; margin-bottom:16px; overflow:hidden;
   background: radial-gradient(700px 300px at 0% 0%, rgba(34,211,238,.16), transparent 60%),
               radial-gradient(700px 300px at 100% 0%, rgba(167,139,250,.18), transparent 60%),
               radial-gradient(600px 300px at 50% 120%, rgba(244,114,182,.12), transparent 60%), #0a1024;
   border:1px solid rgba(148,163,255,.25); box-shadow: 0 24px 70px rgba(0,0,0,.45), inset 0 0 50px rgba(34,211,238,.05); }
.hero::before { content:""; position:absolute; inset:-50%; pointer-events:none;
   background-image: radial-gradient(1.2px 1.2px at 20px 30px, rgba(255,255,255,.6), transparent 50%),
     radial-gradient(1px 1px at 120px 80px, rgba(34,211,238,.8), transparent 50%),
     radial-gradient(1.4px 1.4px at 220px 160px, rgba(167,139,250,.7), transparent 50%),
     radial-gradient(1px 1px at 310px 40px, rgba(255,255,255,.45), transparent 50%);
   background-size: 340px 220px; animation: drift 80s linear infinite; opacity:.6; }
@keyframes drift { to { transform: translate3d(340px,220px,0); } }
.hero > * { position:relative; }
.hero .kicker { font:600 .78rem 'JetBrains Mono', monospace; letter-spacing:.22em; color:#67e8f9; text-transform:uppercase; }
.hero h1 { font-family:'Orbitron', sans-serif !important; font-weight:900; font-size:3.4rem; line-height:1; margin:.35rem 0 .2rem;
   letter-spacing:.08em; background: linear-gradient(90deg, #67e8f9, #a78bfa 45%, #f472b6, #67e8f9); background-size:300% 100%;
   -webkit-background-clip:text; -webkit-text-fill-color:transparent; animation: sheen 8s linear infinite;
   filter: drop-shadow(0 0 22px rgba(34,211,238,.35)); }
@keyframes sheen { to { background-position: 300% 0; } }
.hero .tag { color:#e2e8f0; font-size:1.18rem; font-weight:500; margin:.3rem 0 .2rem; }
.hero .tag b { color:#f472b6; }
.hero .stats { display:flex; flex-wrap:wrap; gap:10px; margin:14px 0 6px; }
.hero .stat { padding:8px 14px; border-radius:12px; background: rgba(5,8,22,.55); border:1px solid rgba(148,163,255,.22); }
.hero .stat b { display:block; font:900 1.35rem 'Orbitron', sans-serif; color:#f1f5f9; }
.hero .stat span { font-size:.75rem; color:#94a3b8; letter-spacing:.06em; text-transform:uppercase; }
.hero .stat.warn b { color:#fbbf24; font-size:1rem; padding-top:4px; }
.hero svg.anim { width:100%; height:auto; display:block; margin-top:6px; }
.node-label { font: 700 14px 'IBM Plex Sans', sans-serif; fill:#f1f5f9; text-anchor:middle; }
.node-sub { font: 11px 'JetBrains Mono', monospace; fill:#94a3b8; text-anchor:middle; }
.bitstream { font: 12px 'JetBrains Mono', monospace; fill: rgba(103,232,249,.7); }
@media (prefers-reduced-motion: reduce) { .hero *, .hero::before { animation:none !important; } }
</style>
"""

OVERVIEW = """
<div class="overview">
<svg viewBox="0 0 1200 120" role="img" aria-label="QKD workflow: Alice, quantum channel with possible eavesdropper, Bob, basis comparison, sifting, QBER check, error correction and privacy amplification, shared key, encrypted message">
 <defs><marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#475569"/></marker></defs>
 <style>.b{fill:#111827;stroke:#334155;rx:6} .t{font:600 13px 'IBM Plex Sans',sans-serif;fill:#e2e8f0;text-anchor:middle}
  .s{font:11px 'IBM Plex Sans',sans-serif;fill:#94a3b8;text-anchor:middle} .l{stroke:#475569;stroke-width:1.5;marker-end:url(#ar)}
  .q{stroke:#3b82f6;stroke-width:2;stroke-dasharray:6 4;marker-end:url(#ar)} .e{fill:#1a0b0b;stroke:#7f1d1d}</style>
 <rect class="b" x="5" y="30" width="110" height="56"/><text class="t" x="60" y="54">Alice</text><text class="s" x="60" y="72">random bits + bases</text>
 <line class="q" x1="117" y1="58" x2="268" y2="58"/><text class="s" x="192" y="48">quantum channel</text>
 <rect class="b e" x="150" y="76" width="84" height="34"/><text class="s" x="192" y="97" style="fill:#f87171">Eve? (optional)</text>
 <rect class="b" x="272" y="30" width="110" height="56"/><text class="t" x="327" y="54">Bob</text><text class="s" x="327" y="72">random bases</text>
 <line class="l" x1="384" y1="58" x2="414" y2="58"/>
 <rect class="b" x="418" y="30" width="120" height="56"/><text class="t" x="478" y="54">Compare bases</text><text class="s" x="478" y="72">public channel</text>
 <line class="l" x1="540" y1="58" x2="570" y2="58"/>
 <rect class="b" x="574" y="30" width="100" height="56"/><text class="t" x="624" y="54">Sifting</text><text class="s" x="624" y="72">keep matches</text>
 <line class="l" x1="676" y1="58" x2="706" y2="58"/>
 <rect class="b" x="710" y="30" width="110" height="56"/><text class="t" x="765" y="54">QBER check</text><text class="s" x="765" y="72">abort if &gt; 11%</text>
 <line class="l" x1="822" y1="58" x2="852" y2="58"/>
 <rect class="b" x="856" y="30" width="150" height="56"/><text class="t" x="931" y="50">Error correction</text><text class="t" x="931" y="66">+ privacy amp.</text><text class="s" x="931" y="80">Cascade · hashing</text>
 <line class="l" x1="1008" y1="58" x2="1038" y2="58"/>
 <rect class="b" x="1042" y="30" width="150" height="56" style="stroke:#1d4ed8"/><text class="t" x="1117" y="54">Shared secret key</text><text class="s" x="1117" y="72">→ encrypt messages</text>
</svg></div>
"""

HERO = """
<div class="hero">
  <div class="kicker">Quantum key distribution lab</div>
  <h1>Q-SECURE</h1>
  <div class="tag">Build an unbreakable key with quantum physics, and <b>catch the eavesdropper</b> the moment she listens.</div>
  <div class="stats">
    <div class="stat"><b>5</b><span>protocols</span></div>
    <div class="stat"><b>25%</b><span>errors when Eve listens</span></div>
    <div class="stat"><b>2.83</b><span>Bell value, entangled</span></div>
    <div class="stat"><b>39</b><span>verified tests</span></div>
    <div class="stat warn"><b>SIMULATION</b><span>not quantum hardware</span></div>
  </div>
  <svg class="anim" viewBox="0 0 1000 185" role="img" aria-label="Animation: photons travel from Alice to Bob while Eve tries to intercept">
    <defs>
      <linearGradient id="ch" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset=".5" stop-color="#a78bfa"/><stop offset="1" stop-color="#f472b6"/></linearGradient>
      <filter id="glow"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <path id="fiber" d="M110,100 C330,45 670,155 890,100"/>
    </defs>
    <text class="bitstream" x="140" y="14">0 1 1 0 1 0 0 1 1 1 0 1 0 1 1 0 0 1 0 1 1 0 1 0 0 1 1 1 0 1 0 0 1 0 1 1 0 0 1 1 0 1 0 1 0 0 1 1 0 1
      <animate attributeName="x" from="140" to="-260" dur="14s" repeatCount="indefinite"/></text>
    <use href="#fiber" stroke="url(#ch)" stroke-width="3" fill="none" opacity=".6" filter="url(#glow)"/>
    <use href="#fiber" stroke="#ffffff" stroke-width="1" fill="none" stroke-dasharray="4 14" opacity=".35">
      <animate attributeName="stroke-dashoffset" from="0" to="-180" dur="3s" repeatCount="indefinite"/></use>
    <g filter="url(#glow)">
      <g><circle r="9" fill="#22d3ee"/><text y="4" text-anchor="middle" font-size="11" fill="#04121a" font-weight="700">↕</text>
        <animateMotion dur="3.6s" repeatCount="indefinite" begin="0s"><mpath href="#fiber"/></animateMotion></g>
      <g><circle r="9" fill="#a78bfa"/><text y="4" text-anchor="middle" font-size="11" fill="#140b2e" font-weight="700">⤢</text>
        <animateMotion dur="3.6s" repeatCount="indefinite" begin="0.9s"><mpath href="#fiber"/></animateMotion></g>
      <g><circle r="9" fill="#f472b6"/><text y="4" text-anchor="middle" font-size="11" fill="#2a0717" font-weight="700">↔</text>
        <animateMotion dur="3.6s" repeatCount="indefinite" begin="1.8s"><mpath href="#fiber"/></animateMotion></g>
      <g><circle r="9" fill="#fbbf24"/><text y="4" text-anchor="middle" font-size="11" fill="#2a1a02" font-weight="700">⤡</text>
        <animateMotion dur="3.6s" repeatCount="indefinite" begin="2.7s"><mpath href="#fiber"/></animateMotion></g>
    </g>
    <g transform="translate(70,100)"><circle r="34" fill="rgba(34,211,238,.12)" stroke="#22d3ee" stroke-width="2">
      <animate attributeName="r" values="34;38;34" dur="2.4s" repeatCount="indefinite"/></circle>
      <text y="8" text-anchor="middle" font-size="24">👩‍🔬</text>
      <text class="node-label" y="56">Alice</text><text class="node-sub" y="71">sends qubits</text></g>
    <g transform="translate(500,60)"><circle r="26" fill="rgba(251,113,133,.12)" stroke="#fb7185" stroke-width="2" stroke-dasharray="5 4">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="12s" repeatCount="indefinite"/></circle>
      <text y="7" text-anchor="middle" font-size="20">🕵️</text>
      <text class="node-label" x="44" y="5" style="fill:#fb7185;text-anchor:start">Eve?</text>
      <circle r="40" fill="none" stroke="#fb7185" stroke-width="1" opacity="0">
        <animate attributeName="r" values="26;58" dur="2.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values=".7;0" dur="2.2s" repeatCount="indefinite"/></circle></g>
    <g transform="translate(930,100)"><circle r="34" fill="rgba(167,139,250,.12)" stroke="#a78bfa" stroke-width="2">
      <animate attributeName="r" values="34;38;34" dur="2.4s" begin="1.2s" repeatCount="indefinite"/></circle>
      <text y="8" text-anchor="middle" font-size="24">👨‍💻</text>
      <text class="node-label" y="56">Bob</text><text class="node-sub" y="71">measures</text></g>
    <text class="node-sub" x="500" y="178">any disturbance from Eve shows up as errors (QBER) → the key is rejected</text>
  </svg>
</div>
"""


def apply():
    st.markdown(CSS, unsafe_allow_html=True)
    tpl = go.layout.Template(pio.templates["plotly_dark"])
    tpl.layout.update(
        paper_bgcolor="#0f172a", plot_bgcolor="#0f172a",
        font=dict(family="IBM Plex Sans, sans-serif", color="#cbd5e1", size=13),
        colorway=[BLUE, TEAL, AMBER, VIOLET, RED, GREEN, SLATE],
        title=dict(font=dict(size=14, color="#e2e8f0")),
        xaxis=dict(gridcolor="#1e293b", zerolinecolor="#334155", linecolor="#334155"),
        yaxis=dict(gridcolor="#1e293b", zerolinecolor="#334155", linecolor="#334155"),
        legend=dict(bgcolor="rgba(0,0,0,0)"), hoverlabel=dict(bgcolor="#111827"),
        margin=dict(t=50, b=40, l=50, r=20),
    )
    pio.templates["qsecure"] = tpl
    pio.templates.default = "qsecure"


def hero():
    st.markdown(HERO, unsafe_allow_html=True)
    st.markdown("<div style='font:600 .78rem IBM Plex Mono, monospace; letter-spacing:.18em; color:#60a5fa; "
                "text-transform:uppercase; margin:2px 0 6px'>The full workflow</div>", unsafe_allow_html=True)
    st.markdown(OVERVIEW, unsafe_allow_html=True)
