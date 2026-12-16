"""Small building blocks reused by every tab."""
import html

import streamlit as st

from core.mathx import fmt, short
from core.settings import TILE_INK, tile_colour


def md(s):
    st.markdown(s, unsafe_allow_html=True)


def heading(title, sub=None):
    md(f'<div class="cl-h">{title}</div>' + (f'<p class="cl-sub">{sub}</p>' if sub else ""))


def answer(label, n, sub=""):
    big = fmt(n) if len(str(n)) <= 22 else short(n)
    extra = f" ({len(str(n))} digits)" if len(str(n)) > 22 else ""
    md(f'<div class="cl-answer"><div class="lbl">{label}</div><div class="num">{big}</div>'
       f'<div class="sub">{sub}{extra}</div></div>')


def stat(k, v):
    v = fmt(v) if isinstance(v, int) else v
    md(f'<div class="cl-stat"><div class="k">{k}</div><div class="v">{v}</div></div>')


def note(s, kind="note"):
    md(f'<div class="cl-{kind}">{s}</div>')


def tiles(items, total=None, cap=60):
    """Show arrangements like ABC, ACB... as coloured tiles; each letter keeps its colour."""
    parts = []
    for i, it in enumerate(items[:cap]):
        cells = "".join(
            f'<span style="background:{tile_colour(ch)};color:{TILE_INK.get(tile_colour(ch), "#fff")}">{html.escape(ch)}</span>'
            for ch in it)
        parts.append(f'<div class="cl-tile" style="animation-delay:{min(i * 18, 700)}ms">{cells}</div>')
    if total is not None and total > len(items[:cap]):
        parts.append(f'<div class="cl-more">+ {fmt(total - len(items[:cap]))} more</div>')
    md('<div class="cl-tiles">' + "".join(parts) + "</div>")
