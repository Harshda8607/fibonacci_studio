"""
app.py - Fibonacci Studio (Streamlit graphical interface)

Run with:  streamlit run app.py

All maths lives in fibonacci.py and all timing lives in benchmark.py;
this file only builds the interface and connects every control to them.
"""

import platform
import re
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from benchmark import (DEFAULT_SIZES, SIZE_OPTIONS, format_time, run_benchmark,
                       time_generation)
from fibonacci import (GOLDEN_RATIO, MAX_INDEX, build_result, consecutive_ratios,
                       generate_fibonacci, parse_index)

st.set_page_config(
    page_title="Fibonacci Studio",
    page_icon="🌀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

PAGES = [
    ("Generator", "🧮"),
    ("Visualization", "🌀"),
    ("Analytics", "⚡"),
    ("History", "🕘"),
]
EXAMPLES = [5, 10, 20, 30, 50]
HISTORY_LIMIT = 30          # newest entries kept in "Previous Generations"
FULL_CHIP_LIMIT = 60        # above this many numbers the chip list is shortened

# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&family=Sora:wght@600;700;800&display=swap');

:root{
  --navy:#0a0f2c; --indigo:#141c58; --violet:#6d4aff; --blue:#3b82f6;
  --gold:#f7b733; --ink:#1b2250; --mist:#f3f4ff; --line:#dfe3ff; --soft:#8089c4;
}
.stApp, .stApp button, .stApp input, .stApp label, .stApp p, .stApp li{
  font-family:'DM Sans',system-ui,sans-serif;
}
.stApp{
  background:
    radial-gradient(1100px 520px at 8% -8%, rgba(109,74,255,.42), transparent 60%),
    radial-gradient(900px 480px at 100% 4%, rgba(59,130,246,.28), transparent 55%),
    linear-gradient(165deg,#0a0f2c 0%,#111a4a 52%,#251a6b 100%);
  background-attachment:fixed;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"]{background:transparent;}
[data-testid="stHeader"]{background:transparent;}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stAppDeployButton"], .stAppDeployButton{visibility:hidden; display:none;}
.block-container{max-width:1160px; padding-top:1.6rem; padding-bottom:3rem;}

/* ---------- hero ---------- */
.hero{
  display:flex; align-items:center; justify-content:space-between; gap:2rem;
  padding:1.6rem 2rem; border-radius:26px;
  background:linear-gradient(135deg,rgba(255,255,255,.10),rgba(255,255,255,.03));
  border:1px solid rgba(255,255,255,.16);
  box-shadow:0 20px 50px rgba(3,6,30,.45);
}
.hero-left{display:flex; align-items:center; gap:1.2rem; min-width:0;}
.logo{
  flex:none; width:64px; height:64px; border-radius:18px; display:grid; place-items:center;
  background:linear-gradient(145deg,#6d4aff,#3b82f6); box-shadow:0 10px 26px rgba(109,74,255,.55);
}
.stApp .hero h1.brand{
  font-family:'Sora',sans-serif; font-weight:800; font-size:2.15rem; line-height:1.1;
  letter-spacing:.02em; color:#fff; margin:0; padding:0;
}
.stApp .hero .tagline{color:#c9d0ff; font-size:1.05rem; font-weight:500; margin-top:.35rem;}
.stApp .hero .welcome{color:#9fa9e6; font-size:.95rem; margin-top:.7rem; max-width:560px; line-height:1.5;}
.hero-art{flex:none; width:150px;}
.hero-art svg{width:100%; height:auto; display:block;}
.spiral-path{stroke-dasharray:19; stroke-dashoffset:0; animation:draw 2.6s cubic-bezier(.65,0,.35,1) both;}
@keyframes draw{from{stroke-dashoffset:19}to{stroke-dashoffset:0}}

/* ---------- navigation ---------- */
.stApp .st-key-nav [data-testid^="stBaseButton"]{
  border-radius:999px; font-weight:600; padding:.55rem 1rem; transition:all .18s ease;
}
.stApp .st-key-nav [data-testid="stBaseButton-secondary"]{
  background:rgba(255,255,255,.07); color:#dbe0ff; border:1px solid rgba(255,255,255,.18); box-shadow:none;
}
.stApp .st-key-nav [data-testid="stBaseButton-secondary"]:hover{
  background:rgba(255,255,255,.18); color:#fff; transform:translateY(-2px);
}
.stApp .st-key-nav [data-testid="stBaseButton-primary"]{
  background:linear-gradient(90deg,#6d4aff,#3b82f6); color:#fff; border:0;
  box-shadow:0 8px 22px rgba(109,74,255,.55);
}
.st-key-nav{margin:.9rem 0 .4rem;}
.st-key-nav [data-testid="stHorizontalBlock"]{flex-wrap:wrap; gap:.6rem;}
.st-key-nav [data-testid="stColumn"], .st-key-nav [data-testid="column"]{min-width:calc(50% - .6rem) !important; flex:1 1 0;}
@media (min-width:900px){
  .st-key-nav [data-testid="stColumn"], .st-key-nav [data-testid="column"]{min-width:0 !important;}
}

/* ---------- white cards ---------- */
div[class*="st-key-card"]{
  background:#fff; border-radius:22px; padding:1.5rem 1.6rem;
  box-shadow:0 14px 34px rgba(4,8,34,.38); border:1px solid rgba(255,255,255,.7);
  margin-top:1rem;
}
div[class*="st-key-card"]:has(> [data-testid="stElementContainer"]:last-child [data-testid="stMarkdownContainer"]){padding-bottom:2.5rem;}
.card-title{font-family:'Sora',sans-serif; font-weight:700; font-size:1.2rem; color:var(--ink); margin:0 0 .2rem;}
.card-sub{color:var(--soft); font-size:.93rem; margin:0 0 .8rem; line-height:1.5;}
.stApp [data-testid="stWidgetLabel"] p{font-weight:600; color:var(--ink);}

/* ---------- buttons inside cards ---------- */
.stApp [data-testid="stElementContainer"]:has(.stButton),
.stApp [data-testid="stElementContainer"]:has([data-testid="stFormSubmitButton"]),
.stApp [data-testid="stElementContainer"]:has(.stDownloadButton){width:100% !important;}
.stApp .stButton, .stApp [data-testid="stFormSubmitButton"], .stApp .stDownloadButton{width:100%;}
.stApp [data-testid^="stBaseButton"]{width:100%;}
.stApp [data-testid^="stBaseButton"] p{color:inherit !important;}
.stApp [data-testid^="stBaseButton-primary"]{
  background:linear-gradient(135deg,#6d4aff,#3b82f6); color:#fff; border:0; border-radius:12px;
  font-weight:700; padding:.65rem 1rem; box-shadow:0 8px 20px rgba(109,74,255,.35);
  transition:transform .15s ease, box-shadow .15s ease, filter .15s ease;
}
.stApp [data-testid^="stBaseButton-primary"]:hover{
  transform:translateY(-2px); box-shadow:0 14px 28px rgba(109,74,255,.5); filter:brightness(1.07); color:#fff;
}
.stApp [data-testid^="stBaseButton-primary"]:active{transform:translateY(0) scale(.98);}
.stApp [data-testid^="stBaseButton-secondary"]{
  background:var(--mist); color:#3a2fc0; border:1px solid var(--line); border-radius:12px;
  font-weight:600; padding:.65rem 1rem; transition:transform .15s ease, background .15s ease;
}
.stApp [data-testid^="stBaseButton-secondary"]:hover{background:#e6e8ff; transform:translateY(-2px); color:#2a20a6; border-color:#c7ccff;}
.stApp [data-testid^="stBaseButton-secondary"]:active{transform:scale(.97);}
.stApp button:focus-visible{outline:3px solid var(--gold); outline-offset:2px;}

/* example chips stay on one row, even on phones */
.st-key-examples [data-testid="stHorizontalBlock"]{flex-wrap:nowrap !important; gap:.5rem;}
.st-key-examples [data-testid="stColumn"], .st-key-examples [data-testid="column"]{min-width:0 !important; flex:1 1 0 !important; width:auto !important;}
.st-key-examples [data-testid^="stBaseButton"]{padding:.45rem .2rem; font-family:'DM Mono',monospace;}

/* ---------- text input ---------- */
.stApp div[data-baseweb="input"]{border-radius:12px; border:1.5px solid var(--line); background:#fbfbff;}
.stApp div[data-baseweb="input"]:focus-within{border-color:var(--violet); box-shadow:0 0 0 3px rgba(109,74,255,.2);}
.stApp div[data-baseweb="input"] input{font-size:1.15rem; padding:.7rem .9rem; font-family:'DM Mono',monospace; color:var(--ink);}
.alert{
  margin-top:.7rem; padding:.7rem .95rem; border-radius:12px; font-weight:600; font-size:.95rem;
  background:#fff1f1; color:#b42323; border:1px solid #ffd0d0;
}
.hint{color:var(--soft); font-size:.85rem; margin-top:.5rem;}

/* ---------- number chips ---------- */
.seq-wrap{display:flex; flex-wrap:wrap; gap:10px; margin-top:.5rem;}
.chip{
  min-width:58px; padding:7px 12px 8px; border-radius:14px; text-align:center;
  background:var(--mist); border:1px solid var(--line); color:var(--ink);
  font-family:'DM Mono',monospace; font-weight:500; font-size:1rem;
  animation:pop .5s cubic-bezier(.2,.9,.3,1.2) both;
  transition:transform .15s ease, box-shadow .15s ease;
}
.chip:hover{transform:translateY(-4px) scale(1.06); box-shadow:0 10px 20px rgba(60,70,160,.25);}
.chip small{display:block; font-family:'DM Sans',sans-serif; font-size:.62rem; font-weight:600; color:var(--soft); margin-bottom:1px;}
.chip.final{
  background:linear-gradient(135deg,#ffd36b,#f7a233); border:0; color:#2a1a00; font-weight:500;
  box-shadow:0 10px 24px rgba(247,162,51,.5);
}
.chip.final small{color:#7a4a00;}
.chip.gap{background:transparent; border:1.5px dashed #b9c0ee; color:var(--soft); display:grid; place-items:center;}
.chip.a{background:#dfeaff; border-color:#9dbcff;}
.chip.b{background:#e8e0ff; border-color:#b7a2ff;}
.chip.c{background:linear-gradient(135deg,#ffd36b,#f7a233); border:0; color:#2a1a00; box-shadow:0 8px 20px rgba(247,162,51,.45);}
.chip.c small{color:#7a4a00;}
@keyframes pop{from{opacity:0; transform:translateY(10px) scale(.8)} to{opacity:1; transform:none}}
@keyframes pop2{from{opacity:0; transform:translateY(10px) scale(.8)} to{opacity:1; transform:none}}

/* ---------- stat cards ---------- */
.stat{
  background:#fff; border-radius:20px; padding:1.1rem 1.3rem; margin-top:1rem; height:100%;
  box-shadow:0 14px 34px rgba(4,8,34,.38); border-left:6px solid var(--violet);
  transition:transform .18s ease;
}
.stat:hover{transform:translateY(-3px);}
.stat.gold{border-left-color:var(--gold);}
.stat.blue{border-left-color:var(--blue);}
.stat-label{color:var(--soft); font-size:.88rem; font-weight:600;}
.stat-value{font-family:'Sora',sans-serif; font-weight:700; font-size:1.9rem; color:var(--ink); line-height:1.25; word-break:break-all;}
.stat-note{color:var(--soft); font-size:.82rem; margin-top:.15rem;}

/* ---------- equation explorer ---------- */
.eq{display:flex; align-items:center; flex-wrap:wrap; gap:.7rem; margin:.4rem 0 .6rem;}
.eq .op{font-family:'Sora',sans-serif; font-size:1.6rem; color:var(--soft); font-weight:700;}
.term{padding:.6rem 1rem; border-radius:16px; font-family:'DM Mono',monospace; font-size:1.15rem; color:var(--ink); text-align:center; word-break:break-all;}
.term small{display:block; font-family:'DM Sans',sans-serif; font-size:.72rem; font-weight:700; color:var(--soft);}
.term.a{background:#dfeaff;} .term.b{background:#e8e0ff;}
.term.c{background:linear-gradient(135deg,#ffd36b,#f7a233); color:#2a1a00;}
.term.c small{color:#7a4a00;}
.ratio{color:var(--ink); font-size:1rem; line-height:1.6;}
.ratio b{font-family:'DM Mono',monospace;}
.legend{display:flex; gap:1rem; flex-wrap:wrap; color:var(--soft); font-size:.85rem; font-weight:600; margin:.2rem 0 .4rem;}
.legend i{display:inline-block; width:12px; height:12px; border-radius:4px; margin-right:6px; vertical-align:-1px;}

.hist-meta{color:var(--soft); font-size:.85rem; margin-bottom:.4rem;}
.hist-title{font-family:'Sora',sans-serif; font-weight:700; color:var(--ink); font-size:1.1rem;}
.empty{color:var(--soft); text-align:center; padding:1.6rem .5rem; line-height:1.6;}
.empty b{color:var(--ink);}
.foot{color:#8c96d8; text-align:center; font-size:.85rem; margin-top:2.2rem;}

@media (max-width:640px){
  .stApp .hero h1.brand{font-size:1.45rem;}
  .block-container{padding:1rem .8rem 3rem;}
  .hero{padding:1.1rem 1.1rem;}
  .hero-left{flex-direction:column; align-items:flex-start; gap:.8rem;}
  .hero-art{display:none;}
  .tagline{font-size:.95rem;}
  div[class*="st-key-card"]{padding:1.1rem 1rem;}
  .chip{min-width:48px; padding:5px 8px 6px; font-size:.88rem;}
  .stat-value{font-size:1.5rem;}
}
@media (prefers-reduced-motion:reduce){
  .chip, .spiral-path{animation:none !important;}
  .stat, .chip, .stApp [data-testid^="stBaseButton"]{transition:none !important;}
}
</style>
"""


def html(markup):
    """Collapse an HTML snippet into one line so Markdown never mangles it."""
    return re.sub(r">\s+<", "><", " ".join(markup.split()))


def show(markup):
    st.markdown(html(markup), unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Small display helpers
# --------------------------------------------------------------------------
def short_number(value):
    """Compact text for a chip: plain up to 12 digits, else 2.189e19 style."""
    text = str(value)
    if len(text) <= 12:
        return text
    return f"{text[0]}.{text[1:4]}e{len(text) - 1}"


def long_number(value):
    """Readable text for a stat card: grouped digits, or head...tail if huge."""
    text = str(value)
    if len(text) <= 20:
        return f"{value:,}"
    return f"{text[:9]}…{text[-6:]}"


def chip(k, value, cls="", delay=0.0, anim="pop"):
    title = f' title="F({k}) = {value}"' if len(str(value)) <= 60 else ""
    return (f'<div class="chip {cls}"{title} style="animation-name:{anim};'
            f'animation-delay:{delay:.2f}s"><small>F({k})</small>{short_number(value)}</div>')


GAP_CHIP = '<div class="chip gap">⋯</div>'

SPIRAL_PATH = "M0,-1 A1,1 0 0 0 1,0 A1,1 0 0 0 2,-1 A2,2 0 0 0 0,-3 A3,3 0 0 0 -3,0 A5,5 0 0 0 2,5"
SPIRAL_SQUARES = [(0, -1, 1, "1"), (1, -1, 1, "1"), (0, -3, 2, "2"), (-3, -3, 3, "3"), (-3, 0, 5, "5")]


def spiral_svg(stroke_width, labels, animate):
    """The logo: Fibonacci squares 1,1,2,3,5 with the golden spiral through them."""
    squares = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="{w}" rx="0.08" fill="rgba(255,255,255,.07)" '
        f'stroke="rgba(255,255,255,.35)" stroke-width="{stroke_width * 0.35}"/>'
        for x, y, w, _ in SPIRAL_SQUARES)
    numbers = ""
    if labels:
        numbers = "".join(
            f'<text x="{x + w / 2}" y="{y + w / 2}" font-size="{w * 0.5}" fill="rgba(255,255,255,.5)" '
            f'text-anchor="middle" dominant-baseline="central" font-family="Sora,sans-serif" '
            f'font-weight="700">{label}</text>'
            for x, y, w, label in SPIRAL_SQUARES)
    cls = ' class="spiral-path"' if animate else ""
    return (f'<svg viewBox="-3.3 -3.3 5.6 8.6" xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-label="Fibonacci spiral"><defs><linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#ffe08a"/><stop offset="1" stop-color="#f7a233"/></linearGradient></defs>'
            f'{squares}{numbers}<path{cls} d="{SPIRAL_PATH}" fill="none" stroke="url(#gold)" '
            f'stroke-width="{stroke_width}" stroke-linecap="round"/></svg>')


# --------------------------------------------------------------------------
# Session state and callbacks
# --------------------------------------------------------------------------
def init_state():
    defaults = {
        "page": "Generator",
        "index_input": "",
        "result": None,
        "error": None,
        "history": [],
        "history_counter": 0,
        "bench": None,
        "bench_error": None,
        "anim": 0,
        "viz_n": 12,
        "viz_step": 7,
        "viz_scale": "Linear",
        "bench_sizes": list(DEFAULT_SIZES),
        "bench_number": 200,
        "bench_repeat": 5,
        "bench_log": False,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def keep(*keys):
    """Streamlit forgets a widget's value when its page is not drawn.
    Re-assigning the value on every run keeps it while the user browses."""
    for key in keys:
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]


def go_to(page):
    st.session_state.page = page


def run_generation(raw, record=True):
    """Validate the text, generate the sequence and store the outcome."""
    st.session_state.error = None
    try:
        n = parse_index(raw)
    except ValueError as exc:
        st.session_state.error = str(exc)
        st.session_state.result = None
        return

    result = build_result(n)
    result["seconds"] = time_generation(n, number=10, repeat=3)   # real timeit measurement
    st.session_state.result = result
    st.session_state.viz_n = min(max(n, 3), 100)

    if record:
        st.session_state.history_counter += 1
        sequence = result["sequence"]
        entry = {
            "id": st.session_state.history_counter,
            "n": n,
            "count": result["count"],
            "final": result["final_number"],
            "head": sequence[:12],
            "tail": sequence[-1] if len(sequence) > 12 else None,
            "stamp": datetime.now().strftime("%d %b %Y, %H:%M:%S"),
        }
        st.session_state.history = ([entry] + st.session_state.history)[:HISTORY_LIMIT]


def on_generate():
    run_generation(st.session_state.index_input)


def on_reset():
    st.session_state.index_input = ""
    st.session_state.result = None
    st.session_state.error = None


def on_example(value):
    st.session_state.index_input = str(value)
    run_generation(str(value))


def on_regenerate(n):
    st.session_state.index_input = str(n)
    run_generation(str(n), record=False)
    st.session_state.page = "Generator"


def on_clear_history():
    st.session_state.history = []


def on_replay():
    st.session_state.anim += 1


# --------------------------------------------------------------------------
# Header and navigation
# --------------------------------------------------------------------------
def render_hero():
    show(f"""
    <div class="hero">
      <div class="hero-left">
        <div class="logo">
          <svg viewBox="-3.3 -3.3 5.6 8.6" width="30" height="42" xmlns="http://www.w3.org/2000/svg">
            <path d="{SPIRAL_PATH}" fill="none" stroke="#ffd36b" stroke-width="0.5" stroke-linecap="round"/>
          </svg>
        </div>
        <div>
          <h1 class="brand">FIBONACCI STUDIO</h1>
          <div class="tagline">Explore Numbers. Generate Sequences. Analyze Performance.</div>
          <div class="welcome">Welcome! Type an index, press Generate and watch the sequence unfold.
          Then open Visualization to see how the numbers relate, or Analytics to measure how fast they are made.</div>
        </div>
      </div>
      <div class="hero-art">{spiral_svg(0.14, True, True)}</div>
    </div>
    """)


def render_nav():
    with st.container(key="nav"):
        columns = st.columns(len(PAGES))
        for column, (name, icon) in zip(columns, PAGES):
            with column:
                st.button(
                    f"{icon}  {name}",
                    key=f"nav_{name}",
                    type="primary" if st.session_state.page == name else "secondary",
                    on_click=go_to,
                    args=(name,),
                )


# --------------------------------------------------------------------------
# Page 1 - Generator
# --------------------------------------------------------------------------
def render_input_card():
    with st.container(key="card_input"):
        show("""<div class="card-title">Generate a sequence</div>
                <div class="card-sub">The index n is the position of the last number.
                F(0) to F(n) are generated, so you always get n + 1 numbers.</div>""")
        with st.form("generator_form", border=False):
            st.text_input("Enter Fibonacci Index", key="index_input", placeholder="Example: 10")
            generate_col, reset_col = st.columns([3, 1])
            with generate_col:
                st.form_submit_button("✨ Generate Sequence", type="primary", on_click=on_generate)
            with reset_col:
                st.form_submit_button("↺ Reset", on_click=on_reset)

        if st.session_state.error:
            show(f'<div class="alert" role="alert">⚠️ {st.session_state.error}</div>')
        else:
            show(f'<div class="hint">Whole numbers from 0 to {MAX_INDEX:,}. Press Enter or tap Generate.</div>')

        show('<div class="hint">Try an example:</div>')
        with st.container(key="examples"):
            columns = st.columns(len(EXAMPLES))
            for column, value in zip(columns, EXAMPLES):
                with column:
                    st.button(str(value), key=f"example_{value}", on_click=on_example, args=(value,))


def render_sequence_card(result):
    sequence, n = result["sequence"], result["input"]
    if len(sequence) <= FULL_CHIP_LIMIT:
        pieces = [chip(k, v, "final" if k == n else "", min(k * 0.035, 1.6)) for k, v in enumerate(sequence)]
        note = f"F(0) to F({n}), {result['count']} numbers"
    else:
        head = [chip(k, sequence[k], "", k * 0.03) for k in range(40)]
        tail_start = len(sequence) - 10
        tail = [chip(k, sequence[k], "final" if k == n else "", 1.3 + (k - tail_start) * 0.03)
                for k in range(tail_start, len(sequence))]
        pieces = head + [GAP_CHIP] + tail
        note = (f"F(0) to F({n}), {result['count']:,} numbers. The first 40 and last 10 are shown, "
                "the complete list is in the table below.")
    with st.container(key="card_sequence"):
        show(f'<div class="card-title">Generated Sequence</div><div class="card-sub">{note}</div>')
        show(f'<div class="seq-wrap">{"".join(pieces)}</div>')
        show(f'<div class="hint">Measured with timeit: {format_time(result["seconds"])} per call '
             f'(best of 3 runs). The golden chip is F({n}), the final number.</div>')


def render_stat_cards(result):
    final_text = str(result["final_number"])
    final_note = "the final Fibonacci number" if len(final_text) <= 20 else f"{len(final_text):,} digits long"
    cards = [
        ("", "Total Elements", f"{result['count']:,}", f"n + 1 = {result['input']:,} + 1"),
        ("gold", f"Final Fibonacci Value, F({result['input']})", long_number(result["final_number"]), final_note),
        ("blue", "Input Index", f"{result['input']:,}", "the n you entered"),
    ]
    for column, (tone, label, value, note) in zip(st.columns(3), cards):
        with column:
            show(f'<div class="stat {tone}"><div class="stat-label">{label}</div>'
                 f'<div class="stat-value">{value}</div><div class="stat-note">{note}</div></div>')


def render_full_table(result):
    sequence = result["sequence"]
    frame = pd.DataFrame({"Index k": range(len(sequence)), "F(k)": [str(v) for v in sequence]})
    with st.container(key="card_table"):
        with st.expander("📋 View the complete sequence as a table"):
            st.dataframe(frame, hide_index=True, height=300)
            st.download_button("⬇️ Download as CSV", frame.to_csv(index=False),
                               file_name=f"fibonacci_{result['input']}.csv", mime="text/csv",
                               key="download_csv")
        if len(str(result["final_number"])) > 20:
            with st.expander("🔍 Show the full final value (use the copy icon)"):
                st.code(str(result["final_number"]), language=None, wrap_lines=True)


def page_generator():
    keep("index_input")
    render_input_card()
    result = st.session_state.result
    if result is None:
        with st.container(key="card_empty"):
            show("""<div class="empty"><b>No sequence yet.</b><br>
                    Enter an index above or tap one of the examples to see your first Fibonacci sequence.</div>""")
        return
    render_sequence_card(result)
    render_stat_cards(result)
    render_full_table(result)


# --------------------------------------------------------------------------
# Page 2 - Visualization
# --------------------------------------------------------------------------
def style_figure(figure, height=340):
    figure.update_layout(
        height=height, margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color="#1b2250"),
        hoverlabel=dict(font_family="DM Mono, monospace"),
    )
    figure.update_xaxes(gridcolor="#eceeff", zeroline=False)
    figure.update_yaxes(gridcolor="#eceeff", zeroline=False)
    return figure


def render_math_card(n, sequence):
    total = sum(sequence)
    plus_two = generate_fibonacci(n + 2)[-1]
    with st.container(key="card_math"):
        show('<div class="card-title">The mathematics, in plain words</div>'
             '<div class="card-sub">Every number is the sum of the two numbers before it.</div>')
        st.latex(r"F(0)=0,\qquad F(1)=1,\qquad F(n)=F(n-1)+F(n-2)")
        show(f"""<div class="ratio">For example, F({n}) = F({n - 2}) + F({n - 1}).
                 Dividing a number by the one before it gives about 1.618, the golden ratio:</div>""")
        st.latex(r"\varphi=\frac{1+\sqrt5}{2}\approx 1.6180339887,\qquad \frac{F(n)}{F(n-1)}\to\varphi")
        show(f"""<div class="ratio">A hidden pattern: the sum of F(0) to F({n}) always equals F({n + 2}) − 1.
                 Check with your numbers: <b>{total:,} = {plus_two:,} − 1</b> {'✅' if total == plus_two - 1 else '❌'}</div>""")
        show("""<div class="ratio">Binet's closed formula also exists, but it uses decimals and becomes wrong for
                 large n. Fibonacci Studio adds whole numbers instead, so every value stays exact.</div>""")


def page_visualization():
    keep("viz_n", "viz_step", "viz_scale")

    with st.container(key="card_viz_controls"):
        show('<div class="card-title">Fibonacci explorer</div>'
             '<div class="card-sub">Choose how many terms to draw, then pick a step to see how it is built '
             'from the two numbers before it.</div>')
        slider_col, replay_col = st.columns([4, 1])
        with slider_col:
            n = st.slider("Highest index n", 3, 100, key="viz_n")
        with replay_col:
            show('<div style="height:1.7rem"></div>')
            st.button("▶ Replay", key="replay", on_click=on_replay)
        if st.session_state.viz_step > n:
            st.session_state.viz_step = n
        if st.session_state.viz_step < 2:
            st.session_state.viz_step = 2
        step = st.slider("Explore step k (see F(k) = F(k−1) + F(k−2))", 2, n, key="viz_step")

    sequence = generate_fibonacci(n)
    animation = "pop" if st.session_state.anim % 2 == 0 else "pop2"

    with st.container(key="card_viz_chips"):
        show('<div class="card-title">The sequence, number by number</div>')
        show('<div class="legend"><span><i style="background:#dfeaff"></i>F(k−2)</span>'
             '<span><i style="background:#e8e0ff"></i>F(k−1)</span>'
             '<span><i style="background:#f7a233"></i>F(k), their sum</span></div>')
        cls = {step - 2: "a", step - 1: "b", step: "c"}
        pieces = [chip(k, v, cls.get(k, ""), min(k * 0.03, 2.4), animation) for k, v in enumerate(sequence)]
        show(f'<div class="seq-wrap">{"".join(pieces)}</div>')

    ratio = sequence[step] / sequence[step - 1]
    with st.container(key="card_viz_step"):
        show(f"""<div class="card-title">How F({step}) is built</div>
        <div class="eq">
          <div class="term a"><small>F({step - 2})</small>{short_number(sequence[step - 2])}</div><span class="op">+</span>
          <div class="term b"><small>F({step - 1})</small>{short_number(sequence[step - 1])}</div><span class="op">=</span>
          <div class="term c"><small>F({step})</small>{short_number(sequence[step])}</div>
        </div>
        <div class="ratio">Ratio F({step}) / F({step - 1}) = <b>{ratio:.10f}</b>.
        The golden ratio is <b>{GOLDEN_RATIO:.10f}</b>, a difference of {abs(ratio - GOLDEN_RATIO):.2e}.</div>""")

    with st.container(key="card_viz_charts"):
        growth_tab, ratio_tab = st.tabs(["📈 Growth chart", "🎯 Golden ratio"])
        with growth_tab:
            st.radio("Scale", ["Linear", "Logarithmic"], horizontal=True, key="viz_scale")
            values = [float(v) for v in sequence]
            figure = go.Figure()
            figure.add_trace(go.Scatter(
                x=list(range(len(values))), y=values, mode="lines+markers", name="F(k)",
                line=dict(color="#6d4aff", width=3), marker=dict(size=6, color="#6d4aff"),
                fill="tozeroy", fillcolor="rgba(109,74,255,.12)",
                hovertemplate="F(%{x}) = %{y:,.0f}<extra></extra>"))
            figure.add_trace(go.Scatter(
                x=[step], y=[values[step]], mode="markers", name=f"F({step})",
                marker=dict(size=14, color="#f7a233", line=dict(color="#fff", width=2)),
                hovertemplate="F(%{x}) = %{y:,.0f}<extra></extra>"))
            figure.update_layout(showlegend=False, xaxis_title="Index k", yaxis_title="F(k)")
            if st.session_state.viz_scale == "Logarithmic":
                figure.update_yaxes(type="log")
            st.plotly_chart(style_figure(figure), key="growth_chart", config={"displayModeBar": False})
            st.caption("The numbers grow exponentially. On the logarithmic scale the curve turns into a "
                       "near-straight line.")
        with ratio_tab:
            ratios = consecutive_ratios(sequence)
            ks = list(range(2, len(sequence)))
            figure = go.Figure()
            figure.add_trace(go.Scatter(
                x=ks, y=ratios, mode="lines+markers", name="F(k) / F(k−1)",
                line=dict(color="#3b82f6", width=3), marker=dict(size=6),
                hovertemplate="F(%{x}) / F(%{x}−1) = %{y:.8f}<extra></extra>"))
            figure.add_hline(y=GOLDEN_RATIO, line=dict(color="#f7a233", dash="dash", width=2),
                             annotation_text="φ ≈ 1.6180", annotation_position="bottom right")
            figure.update_layout(showlegend=False, xaxis_title="Index k", yaxis_title="F(k) / F(k−1)")
            st.plotly_chart(style_figure(figure), key="ratio_chart", config={"displayModeBar": False})
            st.caption("The ratio of neighbours settles on the golden ratio after only a few steps.")

    render_math_card(n, sequence)


# --------------------------------------------------------------------------
# Page 3 - Performance analytics
# --------------------------------------------------------------------------
def run_performance_test():
    sizes = st.session_state.bench_sizes
    if not sizes:
        st.session_state.bench_error = "Select at least one input size to test."
        return
    st.session_state.bench_error = None
    with st.spinner("Measuring with timeit, this can take a few seconds..."):
        rows = run_benchmark(sizes, st.session_state.bench_number, st.session_state.bench_repeat)
    st.session_state.bench = {
        "rows": rows,
        "number": st.session_state.bench_number,
        "repeat": st.session_state.bench_repeat,
        "stamp": datetime.now().strftime("%d %b %Y, %H:%M:%S"),
        "python": platform.python_version(),
    }


def render_bench_results(bench):
    rows = bench["rows"]
    first, last = rows[0], rows[-1]

    cards = [
        ("", f"Fastest, n = {first['n']:,}", format_time(first["seconds"]), f"{first['elements']:,} elements"),
        ("gold", f"Slowest, n = {last['n']:,}", format_time(last["seconds"]), f"{last['elements']:,} elements"),
        ("blue", "Input grew", f"{last['n'] / first['n']:,.0f}×" if first["n"] else "-", f"n = {first['n']:,} to {last['n']:,}"),
        ("", "Time grew", f"{last['relative']:,.0f}×", "measured, not estimated"),
    ]
    for column, (tone, label, value, note) in zip(st.columns(4), cards):
        with column:
            show(f'<div class="stat {tone}"><div class="stat-label">{label}</div>'
                 f'<div class="stat-value">{value}</div><div class="stat-note">{note}</div></div>')

    frame = pd.DataFrame({
        "Input n": [r["n"] for r in rows],
        "Elements (n + 1)": [r["elements"] for r in rows],
        "Time (ms)": [r["milliseconds"] for r in rows],
        "Time (µs)": [r["microseconds"] for r in rows],
        "ns per element": [r["ns_per_element"] for r in rows],
        "× slower than smallest": [r["relative"] for r in rows],
    })

    with st.container(key="card_bench_table"):
        show('<div class="card-title">Results table</div>'
             f'<div class="card-sub">Each time is for one call of generate_fibonacci(n): the best of '
             f'{bench["repeat"]} timeit runs of {bench["number"]} calls each.</div>')
        st.dataframe(frame, hide_index=True, column_config={
            "Input n": st.column_config.NumberColumn(format="%d"),
            "Elements (n + 1)": st.column_config.NumberColumn(format="%d"),
            "Time (ms)": st.column_config.NumberColumn(format="%.6f"),
            "Time (µs)": st.column_config.NumberColumn(format="%.3f"),
            "ns per element": st.column_config.NumberColumn(format="%.1f"),
            "× slower than smallest": st.column_config.NumberColumn(format="%.1f"),
        })
        st.caption(f"Measured on this computer with Python {bench['python']} at {bench['stamp']}. "
                   "Values change a little from run to run, which is normal.")

    with st.container(key="card_bench_charts"):
        show('<div class="card-title">Execution time by input size</div>')
        log_axes = st.toggle("Logarithmic axes", key="bench_log")
        line_tab, bar_tab = st.tabs(["📈 Line chart", "📊 Bar chart"])
        sizes = [r["n"] for r in rows]
        millis = [r["milliseconds"] for r in rows]
        with line_tab:
            figure = go.Figure(go.Scatter(
                x=sizes, y=millis, mode="lines+markers", line=dict(color="#6d4aff", width=3),
                marker=dict(size=10, color="#f7a233", line=dict(color="#6d4aff", width=2)),
                customdata=[[r["elements"], format_time(r["seconds"])] for r in rows],
                hovertemplate="n = %{x:,}<br>elements = %{customdata[0]:,}<br>time = %{customdata[1]}<extra></extra>"))
            figure.update_layout(xaxis_title="Input index n", yaxis_title="Time per call (ms)")
            if log_axes:
                figure.update_xaxes(type="log")
                figure.update_yaxes(type="log")
            st.plotly_chart(style_figure(figure, 360), key="bench_line", config={"displayModeBar": False})
        with bar_tab:
            figure = go.Figure(go.Bar(
                x=[f"{n:,}" for n in sizes], y=millis, marker_color="#6d4aff",
                text=[format_time(r["seconds"]) for r in rows], textposition="outside",
                hovertemplate="n = %{x}<br>%{y:.6f} ms<extra></extra>"))
            figure.update_layout(xaxis_title="Input index n", yaxis_title="Time per call (ms)")
            if log_axes:
                figure.update_yaxes(type="log")
            st.plotly_chart(style_figure(figure, 360), key="bench_bar", config={"displayModeBar": False})

        if len(rows) > 1:
            input_growth = last["n"] / first["n"]
            if last["relative"] > input_growth * 1.3:
                reason = ("The time grew faster than the input. Each of the n additions handles a number with "
                          "about 0.21 × n digits, so for large n the total work grows closer to n² than to n.")
            else:
                reason = ("The time grew roughly in proportion to the input: n additions, each cheap "
                          "for numbers of this size.")
            st.info(f"What this shows: the input grew {input_growth:,.0f}× (n = {first['n']:,} to "
                    f"{last['n']:,}) and the measured time grew {last['relative']:,.0f}×. {reason}")


def page_analytics():
    keep("bench_sizes", "bench_number", "bench_repeat", "bench_log")

    with st.container(key="card_bench"):
        show('<div class="card-title">Performance Analytics</div>'
             '<div class="card-sub">Pick the input sizes to compare and press the button. The numbers come '
             "from Python's timeit running generate_fibonacci() on this computer.</div>")
        st.multiselect("Input sizes (index n)", SIZE_OPTIONS, key="bench_sizes")
        number_col, repeat_col = st.columns(2)
        with number_col:
            st.select_slider("Calls per timing run", options=[50, 100, 200, 500], key="bench_number")
        with repeat_col:
            st.select_slider("Timing runs (best one is kept)", options=[3, 5, 7, 10], key="bench_repeat")
        if st.button("🚀 Run Performance Test", type="primary", key="run_bench"):
            run_performance_test()
        if st.session_state.bench_error:
            show(f'<div class="alert" role="alert">⚠️ {st.session_state.bench_error}</div>')

    bench = st.session_state.bench
    if bench is None:
        with st.container(key="card_bench_empty"):
            show("""<div class="empty"><b>No measurements yet.</b><br>
                    Press “Run Performance Test” to measure the real execution time.</div>""")
        return
    render_bench_results(bench)


# --------------------------------------------------------------------------
# Page 4 - History
# --------------------------------------------------------------------------
def page_history():
    history = st.session_state.history
    with st.container(key="card_history_head"):
        head_col, clear_col = st.columns([4, 1])
        with head_col:
            show(f'<div class="card-title">Previous Generations</div>'
                 f'<div class="card-sub">{len(history)} saved in this browser session '
                 f'(newest first, up to {HISTORY_LIMIT}).</div>')
        with clear_col:
            st.button("🗑 Clear History", key="clear_history", on_click=on_clear_history,
                      disabled=not history)

    if not history:
        with st.container(key="card_history_empty"):
            show("""<div class="empty"><b>Nothing here yet.</b><br>
                    Every sequence you generate is saved here so you can bring it back with one tap.</div>""")
        return

    for entry in history:
        pieces = [chip(k, v, "", 0.0) for k, v in enumerate(entry["head"])]
        if entry["tail"] is not None:
            pieces += [GAP_CHIP, chip(entry["n"], entry["tail"], "final", 0.0)]
        else:
            pieces[-1] = chip(entry["n"], entry["head"][-1], "final", 0.0)
        with st.container(key=f"card_history_{entry['id']}"):
            text_col, button_col = st.columns([4, 1])
            with text_col:
                show(f'<div class="hist-title">Index n = {entry["n"]:,}</div>'
                     f'<div class="hist-meta">{entry["count"]:,} elements, final value {long_number(entry["final"])}, '
                     f'generated {entry["stamp"]}</div>'
                     f'<div class="seq-wrap">{"".join(pieces)}</div>')
            with button_col:
                st.button("🔁 Regenerate", key=f"regen_{entry['id']}", on_click=on_regenerate, args=(entry["n"],))


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    init_state()
    st.markdown(CSS, unsafe_allow_html=True)
    render_hero()
    render_nav()

    page = st.session_state.page
    if page == "Generator":
        page_generator()
    elif page == "Visualization":
        page_visualization()
    elif page == "Analytics":
        page_analytics()
    else:
        page_history()

    show('<div class="foot">Fibonacci Studio, built with Python, Streamlit and Plotly.</div>')


main()
