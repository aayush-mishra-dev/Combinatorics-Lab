"""The look of the app. The CSS lives here as Python text, so there are no separate style files."""
import random

import streamlit as st

from core import mathx as M
from core.settings import TILE_INK, tile_colour

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&display=swap');

:root {
  --paper: #EEF1F4; --panel: #FFFFFF; --ink: #1B2433; --ink-2: #4A5568; --muted: #6B7686;
  --rule: #CDD5DF; --rule-soft: #DFE5EC; --cobalt: #2F54C8; --cobalt-soft: #E4EAF9;
  --tomato: #E0482F; --mustard: #E8A317; --green: #1F8A70;
  --display: 'Bricolage Grotesque', 'Segoe UI', system-ui, sans-serif;
  --body: 'Atkinson Hyperlegible', 'Segoe UI', system-ui, sans-serif;
}
html, body, .stApp, .stMarkdown, button, input, textarea, select, label, p, li {
  font-family: var(--body) !important;
}
.stApp { background: var(--paper); color: var(--ink); }
header[data-testid="stHeader"] { background: transparent; height: 0; }
[data-testid="stToolbar"] { right: .6rem; top: .4rem; }
.block-container { padding-top: 1.4rem !important; padding-bottom: 4rem; max-width: 1120px; }
footer { visibility: hidden; }
h1, h2, h3, h4 { font-family: var(--display) !important; color: var(--ink); letter-spacing: -0.01em; }
h4 { font-size: 1.15rem !important; font-weight: 700 !important; margin-top: .4rem !important; }

/* ---------- hero: the title is a row of letter tiles ---------- */
.hero { position: relative; padding: 26px 0 10px; margin-bottom: 6px; }
.hero::before { content: ""; position: absolute; inset: 0 -40px; z-index: 0; pointer-events: none;
  background-image: linear-gradient(var(--rule-soft) 1px, transparent 1px), linear-gradient(90deg, var(--rule-soft) 1px, transparent 1px);
  background-size: 28px 28px; background-position: -1px -1px;
  mask-image: linear-gradient(180deg, #000 30%, transparent 100%); -webkit-mask-image: linear-gradient(180deg, #000 30%, transparent 100%); }
.hero > * { position: relative; z-index: 1; }
.hero-word { display: flex; flex-wrap: wrap; align-items: flex-end; gap: .12em .5em; font-size: clamp(22px, 5.6vw, 64px); }
.hero-tiles { display: flex; gap: .1em; }
.htile { width: 1.02em; height: 1.18em; border-radius: .14em; display: inline-flex; align-items: center; justify-content: center;
  font: 800 .78em/1 var(--display); color: #fff; box-shadow: inset 0 -.07em 0 rgba(0,0,0,.18); }
.htile.intro { animation: htile-drop .5s cubic-bezier(.2,.8,.3,1.15) both; }
.htile.move { animation: htile-slide .7s cubic-bezier(.45,.05,.25,1) both; }
@keyframes htile-drop { from { opacity: 0; transform: translateY(-.7em) rotate(-8deg); } to { opacity: 1; transform: none; } }
@keyframes htile-slide {
  from { transform: translateX(calc(var(--dx) * 1.12em)); }
  50%  { transform: translate(calc(var(--dx) * .56em), calc(var(--lift) * -1em)); }
  to   { transform: none; } }
.hero-lab { font: 700 .86em/1 var(--display); color: var(--ink); letter-spacing: -.02em; padding-bottom: .1em; }
.hero-lede { font-size: 1.12rem; line-height: 1.55; color: var(--ink-2); max-width: 36em; margin: 26px 0 6px !important; }
.hero-rank { font-size: 1rem; color: var(--ink-2); margin: 4px 0 0; max-width: 40em; }
.hero-rank b { font-family: var(--display); font-variant-numeric: tabular-nums; color: var(--ink); }
.hero-fact { font-size: .92rem; color: var(--muted); font-style: italic; margin: 6px 0 14px; max-width: 44em; }

/* ---------- tabs: plain words, a cobalt square marks where you are ---------- */
.stTabs [role="tablist"], .stTabs [data-baseweb="tab-list"] {
  position: sticky; top: 0; z-index: 50; gap: 2px; padding: 4px 0 0; background: var(--paper);
  border-bottom: 1px solid var(--rule); overflow-x: auto; scrollbar-width: none; display: flex; flex-wrap: nowrap; }
.stTabs [role="tablist"]::-webkit-scrollbar { display: none; }
.stTabs [role="tab"] { height: 44px; padding: 0 14px !important; white-space: nowrap; flex: 0 0 auto; display: flex; align-items: center;
  gap: 8px; color: var(--muted); background: transparent; border: none !important; border-bottom: 3px solid transparent !important;
  border-radius: 0; margin-bottom: -1px; }
.stTabs [role="tab"]:hover { color: var(--ink); }
.stTabs [role="tab"] p { font: 600 1rem var(--display) !important; margin: 0; color: inherit; }
.stTabs [role="tab"][aria-selected="true"] { color: var(--ink) !important; border-bottom-color: var(--ink) !important; }
.stTabs [role="tab"][aria-selected="true"]::before { content: ""; width: 9px; height: 9px; border-radius: 2px; background: var(--cobalt); }
.stTabs .react-aria-SelectionIndicator, .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }
.stTabs [role="tabpanel"] { padding-top: 22px; border: none !important; }

/* ---------- controls ---------- */
button[data-variant="segmented_control"] { font-weight: 700; background: var(--panel); }
button[data-variant="segmented_control"][aria-checked="true"] { background: var(--ink) !important; color: #fff !important; border-color: var(--ink) !important; }
button[data-variant="segmented_control"][aria-checked="true"] p { color: #fff !important; }
div[data-testid="stNumberInput"] input, div[data-baseweb="select"] > div, .stTextInput input { border-radius: 8px !important; background: var(--panel) !important; }
.stButton > button, .stFormSubmitButton > button { border-radius: 8px; font-weight: 700; border: 1px solid var(--rule); background: var(--panel); color: var(--ink); }
.stButton > button:hover { border-color: var(--ink); color: var(--ink); }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] { background: var(--cobalt); border-color: var(--cobalt); color: #fff; }
.stButton > button:focus-visible, button:focus-visible, [role="tab"]:focus-visible { outline: 3px solid var(--cobalt) !important; outline-offset: 2px; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 10px; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"]) { background: var(--panel); border-color: var(--rule) !important; }
[data-testid="stMetricValue"] { font-family: var(--display) !important; font-variant-numeric: tabular-nums; }
[data-testid="stMetricLabel"] p { color: var(--muted) !important; }
.katex { font-size: 1.1em; }
.katex-display { overflow-x: auto; overflow-y: hidden; padding: 4px 0; }
code { background: var(--cobalt-soft) !important; color: var(--ink) !important; border-radius: 4px; }

/* ---------- headings and answers ---------- */
.cl-h { font: 700 1.7rem/1.15 var(--display); letter-spacing: -.02em; margin: 2px 0 6px; color: var(--ink); }
.cl-sub { color: var(--ink-2); margin: 0 0 16px; font-size: 1.02rem; line-height: 1.5; max-width: 40em; }
.cl-answer { background: var(--panel); border: 1px solid var(--rule); border-left: 5px solid var(--cobalt); border-radius: 10px;
  padding: 14px 20px 14px; margin: 4px 0 14px; animation: cl-settle .25s ease-out; }
.cl-answer .lbl { font-size: .95rem; color: var(--ink-2); }
.cl-answer .num { font: 750 2.7rem/1.1 var(--display); color: var(--ink); font-variant-numeric: tabular-nums; letter-spacing: -.02em; word-break: break-all; }
.cl-answer .sub { color: var(--muted); font-size: .93rem; margin-top: 2px; }
@keyframes cl-settle { from { opacity: .3; transform: translateY(3px); } to { opacity: 1; transform: none; } }
.cl-stat { border-left: 3px solid var(--rule); padding: 2px 0 2px 14px; height: 100%; }
.cl-stat .v { font: 700 1.6rem/1.2 var(--display); color: var(--ink); font-variant-numeric: tabular-nums; word-break: break-all; }
.cl-stat .k { font-size: .9rem; color: var(--muted); }
.cl-note, .cl-good, .cl-bad { border-radius: 8px; padding: 10px 14px; margin: 6px 0 12px; font-size: .97rem; line-height: 1.5; }
.cl-note { background: #FBF1DC; color: #5C3D00; }
.cl-good { background: #DDF1EA; color: #0D4A3B; }
.cl-bad  { background: #FBE3DE; color: #7A1E0E; }

/* ---------- arrangement tiles ---------- */
.cl-tiles { display: flex; flex-wrap: wrap; gap: 10px 12px; margin: 8px 0 4px; }
.cl-tile { display: inline-flex; gap: 3px; animation: cl-tile .25s ease-out both; }
.cl-tile span { width: 24px; height: 28px; border-radius: 4px; display: inline-flex; align-items: center; justify-content: center;
  font: 800 14px var(--display); color: #fff; box-shadow: inset 0 -2px 0 rgba(0,0,0,.18); }
@keyframes cl-tile { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }
.cl-more { align-self: center; color: var(--muted); font-size: .92rem; }

/* ---------- formula guide grid ---------- */
.cl-grid2 { display: grid; grid-template-columns: 110px 1fr 1fr; gap: 6px; font-size: .94rem; line-height: 1.45; }
.cl-grid2 div { padding: 10px 12px; border-radius: 8px; background: var(--panel); border: 1px solid var(--rule); }
.cl-grid2 .h { background: transparent; border: none; font-weight: 700; color: var(--muted); padding: 6px 2px; }
.cl-grid2 .on { background: var(--cobalt); color: #fff; border-color: var(--cobalt); }

/* ---------- history timeline ---------- */
.tl { position: relative; margin: 8px 0 0; padding: 0; }
.tl::before { content: ""; position: absolute; left: 50%; top: 0; bottom: 0; width: 2px; margin-left: -1px; background: var(--ink); opacity: .8; }
.tl-item { position: relative; width: 50%; padding: 0 34px 22px 0; box-sizing: border-box; }
.tl-item:nth-child(even) { margin-left: 50%; padding: 0 0 22px 34px; }
.tl-item + .tl-item { margin-top: -96px; }
.tl-item .dot { position: absolute; top: 16px; right: -8px; width: 16px; height: 16px; border-radius: 3px; background: var(--c, var(--cobalt)); }
.tl-item:nth-child(even) .dot { left: -8px; right: auto; }
.tl-card { background: var(--panel); border: 1px solid var(--rule); border-radius: 10px; padding: 14px 18px; }
.tl-year { font: 700 1.05rem var(--display); color: var(--ink); font-variant-numeric: tabular-nums; }
.tl-title { font: 700 1.12rem/1.25 var(--display); margin: 2px 0 2px; color: var(--ink); }
.tl-who { font-size: .9rem; color: var(--muted); margin-bottom: 6px; }
.tl-text { font-size: .97rem; color: var(--ink-2); line-height: 1.55; }
.tl-tag { margin-top: 8px; font-size: .88rem; font-weight: 700; color: var(--green); }

/* ---------- learn page ---------- */
.cl-formula { border-left: 3px solid var(--tomato); padding: 4px 0 4px 14px; margin-bottom: 14px; }
.cl-formula .t { font: 700 1.02rem var(--display); margin-bottom: 2px; }
.cl-formula .d { color: var(--ink-2); font-size: .96rem; line-height: 1.5; }
.cl-steps { background: var(--panel); border: 1px solid var(--rule); border-radius: 10px; padding: 14px 18px; line-height: 1.9; margin-bottom: 18px; }

/* the room of people in the birthday problem */
.cl-room { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 6px; }
.cl-person { font-size: .84rem; padding: 4px 8px; border-radius: 6px; background: var(--panel); border: 1px solid var(--rule);
  color: var(--ink-2); font-variant-numeric: tabular-nums; animation: cl-tile .25s ease-out both; }
.cl-person.hit { background: var(--mustard); border-color: var(--mustard); color: var(--ink); font-weight: 700; }

.cl-kicker { font-size: .92rem; color: var(--muted); }
.cl-foot { color: var(--muted); font-size: .9rem; margin-top: 36px; padding-top: 14px; border-top: 1px solid var(--rule); }


/* ================= colour ================= */
/* each tab has its own accent, taken from the tile colours */
.stTabs { --accent: #2F54C8; }
.stTabs:has([role="tab"]:nth-child(2)[aria-selected="true"]) { --accent: #E0482F; }
.stTabs:has([role="tab"]:nth-child(3)[aria-selected="true"]) { --accent: #1F8A70; }
.stTabs:has([role="tab"]:nth-child(4)[aria-selected="true"]) { --accent: #C98A0A; }
.stTabs:has([role="tab"]:nth-child(5)[aria-selected="true"]) { --accent: #7A3B69; }
.stTabs:has([role="tab"]:nth-child(6)[aria-selected="true"]) { --accent: #3B8FCF; }
.stTabs:has([role="tab"]:nth-child(7)[aria-selected="true"]) { --accent: #C2577B; }
.stTabs:has([role="tab"]:nth-child(8)[aria-selected="true"]) { --accent: #6B7A2E; }
.stTabs { --accent-soft: color-mix(in srgb, var(--accent) 9%, white); }

/* hero: a deep blue panel on graph paper, with the buttons on it */
.st-key-hero { background: #16213A; border-radius: 22px; padding: 26px 32px 22px; margin-bottom: 16px; position: relative; overflow: hidden;
  background-image: linear-gradient(rgba(255,255,255,.055) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.055) 1px, transparent 1px);
  background-size: 28px 28px; box-shadow: 0 14px 30px -18px rgba(22,33,58,.6); gap: .7rem; }
.st-key-hero::after { content: ""; position: absolute; right: -60px; bottom: -80px; width: 260px; height: 260px; border-radius: 40px;
  transform: rotate(18deg); background: #2F54C8; opacity: .35; pointer-events: none; }
.st-key-hero::before { content: ""; position: absolute; right: 120px; top: -50px; width: 120px; height: 120px; border-radius: 24px;
  transform: rotate(-14deg); background: #E8A317; opacity: .22; pointer-events: none; }
.st-key-hero .hero { padding: 0; margin: 0; }
.st-key-hero .hero::before { display: none; }
.st-key-hero .hero-lab { color: #fff; }
.st-key-hero .hero-lede { color: #C9D4EA; margin-top: 20px !important; }
.st-key-hero .hero-rank { color: #C9D4EA; }
.st-key-hero .hero-rank b { color: #fff; }
.st-key-hero .hero-fact { color: #93A3C2; margin-bottom: 0; }
.st-key-hero .stButton > button { background: transparent; color: #fff; border-color: rgba(255,255,255,.35); }
.st-key-hero .stButton > button:hover { border-color: #fff; color: #fff; }
.st-key-hero .stButton > button:disabled { color: rgba(255,255,255,.35); border-color: rgba(255,255,255,.15); }
.st-key-hero .stButton > button[kind="primary"] { background: #E8A317; border-color: #E8A317; color: #1B2433; }
.st-key-hero .stButton > button[kind="primary"]:hover { background: #F2B22E; }
.st-key-hero > div { position: relative; z-index: 1; }

/* tab bar: a white strip, the open tab filled with its colour */
.stTabs [role="tablist"] { background: rgba(255,255,255,.9); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  border: 1px solid var(--rule); border-radius: 14px; padding: 6px !important; gap: 4px; top: 6px; }
.stTabs [role="tab"] { height: 40px; border-radius: 10px; border-bottom: none !important; margin-bottom: 0; }
.stTabs [role="tab"]:hover { background: var(--accent-soft); }
.stTabs [role="tab"][aria-selected="true"] { background: var(--accent) !important; color: #fff !important; }
.stTabs [role="tab"][aria-selected="true"]::before { background: #fff; }

/* accent colour flows through the open tab */
.cl-h { display: flex; align-items: center; gap: 12px; }
.cl-h::before { content: ""; flex: 0 0 auto; width: 16px; height: 16px; border-radius: 4px; background: var(--accent); }
.cl-answer { background: var(--accent-soft); border-color: color-mix(in srgb, var(--accent) 25%, white); border-left-color: var(--accent); }
.cl-answer .lbl { color: var(--accent); font-weight: 700; }
.cl-stat { background: var(--accent-soft); border-left: 4px solid var(--accent); border-radius: 10px; padding: 10px 14px; }
[class*="st-key-card"] { background: #fff; border: 1px solid var(--rule) !important; border-top: 4px solid var(--accent) !important;
  border-radius: 14px; box-shadow: 0 1px 2px rgba(27,36,51,.04), 0 8px 22px -14px rgba(27,36,51,.25); }
button[data-variant="segmented_control"][aria-checked="true"] { background: var(--accent) !important; border-color: var(--accent) !important; }
.stTabs .stButton > button[kind="primary"], .stTabs .stFormSubmitButton > button[kind="primary"] { background: var(--accent); border-color: var(--accent); }
.stTabs .cl-grid2 .on { background: var(--accent); border-color: var(--accent); }
.stTabs [data-testid="stProgress"] div[role="progressbar"] > div > div { background: var(--accent) !important; }
.tl-card { border-top: 4px solid var(--c, var(--accent)); }
.cl-steps { border-top: 4px solid var(--accent); }
.cl-foot { border-top-color: var(--rule); }

/* ---------- phones ---------- */
@media (max-width: 700px) {
  .block-container { padding-left: .9rem !important; padding-right: .9rem !important; padding-top: .8rem !important; }
  .hero { padding-top: 14px; }
  .st-key-hero { padding: 20px 18px 18px; border-radius: 18px; }
  .st-key-hero::before { display: none; }
  .hero-word { font-size: 28px !important; }
  .st-key-hero .hero-tiles { gap: 2px; }
  .hero-lab { font-size: 1.15em; }
  .hero-lede { font-size: 1.02rem; }
  .cl-h { font-size: 1.45rem; }
  .cl-answer .num { font-size: 2rem; }
  .stTabs [role="tab"] { padding: 0 10px !important; height: 40px; }
  .stTabs [role="tab"] p { font-size: .95rem !important; }
  .cl-grid2 { grid-template-columns: 78px 1fr 1fr; font-size: .85rem; }
  .tl::before { left: 7px; }
  .tl-item, .tl-item:nth-child(even) { width: 100%; margin-left: 0; padding: 0 0 16px 30px; }
  .tl-item + .tl-item { margin-top: 0; }
  .tl-item .dot, .tl-item:nth-child(even) .dot { left: 0; right: auto; }
}
@media (max-width: 370px) { .hero-word { font-size: 25px !important; } }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
</style>
"""

TRIVIA = [
    "A shuffled deck of 52 cards has 52! orders, about 8 × 10⁶⁷. Every good shuffle is almost certainly one nobody has ever made before.",
    "A Rubik's Cube has 43,252,003,274,489,856,000 positions, yet any of them can be solved in 20 moves or fewer.",
    "There are 6,670,903,752,021,072,936,960 completed Sudoku grids.",
    "In a room of just 23 people, there's a better than even chance that two share a birthday.",
    "If n people draw names for Secret Santa, the chance nobody gets themselves gets closer and closer to 1/e ≈ 36.8%.",
    "Pascal's triangle was drawn in India, Persia and China centuries before Pascal was born.",
    "Colour the odd numbers in Pascal's triangle and a Sierpiński triangle appears.",
    "The number of ways to climb n stairs taking 1 or 2 steps at a time is a Fibonacci number.",
    "Eight queens can be placed on a chessboard without attacking each other in exactly 92 ways.",
    "Riffle-shuffling a deck about 7 times is enough to mix it well.",
    "Bhāskara II's Līlāvatī (1150) asked how many numbers can be made by rearranging given digits, a permutation puzzle.",
    "C(52, 5) = 2,598,960 different 5-card poker hands exist.",
]

HERO_WORD = "COMBINATORICS"


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)


def _tiles_html(order, prev, intro):
    """order: which original letter sits in each place. Tiles slide from their old place to the new one."""
    out = []
    old_pos = {tid: i for i, tid in enumerate(prev)} if prev else {}
    for pos, tid in enumerate(order):
        ch = HERO_WORD[tid]
        bg = tile_colour(ch)
        if intro:
            style, cls = f"animation-delay:{pos * 45}ms", "intro"
        elif prev and old_pos[tid] != pos:
            dx = old_pos[tid] - pos
            style, cls = f"--dx:{dx};--lift:{0.25 + 0.06 * min(abs(dx), 8)}", "move"
        else:
            style, cls = "", ""
        out.append(f'<span class="htile {cls}" style="background:{bg};color:{TILE_INK.get(bg, "#fff")};{style}">{ch}</span>')
    return "".join(out)


@st.fragment
def banner():
    S = st.session_state
    n = len(HERO_WORD)
    S.setdefault("hero_order", list(range(n)))
    S.setdefault("hero_prev", None)
    S.setdefault("hero_intro", True)
    S.setdefault("trivia", random.choice(TRIVIA))
    total = M.word_arrangements(HERO_WORD)
    word = "".join(HERO_WORD[i] for i in S.hero_order)
    rank = M.dictionary_rank(word)[0]
    in_order = S.hero_order == list(range(n))
    box = st.container(key="hero")
    box.markdown(
        f"""<div class="hero">
  <div class="hero-word" role="img" aria-label="Combinatorics Lab"><div class="hero-tiles">{_tiles_html(S.hero_order, S.hero_prev, S.hero_intro)}</div><span class="hero-lab">Lab</span></div>
  <span class="hero-lab">Lab</span></div>
  <p class="hero-lede">Initiative by Aayush Mishra Count anything and see why the answer is right: permutations, combinations, Pascal's triangle
  <p class="hero-lede">Count anything and see why the answer is right: permutations, combinations, Pascal's triangle
  and the binomial theorem, worked out one step at a time.</p>
</div>""", unsafe_allow_html=True)
    S.hero_intro = False
    row = box.container(horizontal=True, gap="small")
    if row.button("Shuffle the letters", key="hero_shuffle", type="primary"):
        new = S.hero_order[:]
        while new == S.hero_order:
            random.shuffle(new)
        S.hero_prev, S.hero_order = S.hero_order, new
        st.rerun(scope="fragment")
    if row.button("Put them back", key="hero_reset", disabled=in_order):
        S.hero_prev, S.hero_order = S.hero_order, list(range(n))
        st.rerun(scope="fragment")
    if in_order:
        msg = (f"These 13 letters can be arranged in <b>{M.fmt(total)}</b> different ways. "
               f"Listed alphabetically, COMBINATORICS is number <b>{M.fmt(rank)}</b>.")
    else:
        msg = f"{word} is arrangement number <b>{M.fmt(rank)}</b> of <b>{M.fmt(total)}</b>, in dictionary order."
    box.markdown(f'<p class="hero-rank">{msg}</p>', unsafe_allow_html=True)
    box.markdown(f'<p class="hero-fact">{S.trivia}</p>', unsafe_allow_html=True)
