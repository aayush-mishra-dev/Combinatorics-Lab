"""🔺 Pascal: the triangle with its hidden patterns, and the binomial theorem."""
from math import comb, log10

import plotly.graph_objects as go
import streamlit as st

from core import mathx as M
from core.settings import AMBER, INK, PLOTLY_CONFIG, ROSE, SERIES, TEAL, VIOLET, base_layout, play_button
from core.ui import answer, heading, note, stat

PATTERNS = {
    "numbers": "Numbers",
    "odd": "Odd and even",
    "mod": "Remainders",
    "hockey": "Hockey stick",
    "fib": "Fibonacci",
    "sym": "Mirror",
    "row": "Row sums",
}
LIGHT = "#E3E8EF"


NUM_SHADES = ["#E9EEF9", "#D3DDF4", "#B6C6EE", "#93A9E5", "#6E8ADA", "#4C6CCF", "#2F54C8", "#2443A3", "#1A3078"]


def _cell_value(mode, n, r, v, N, sel_n, sel_r, k_mod, stick):
    """Which colour each cell gets: an index into the mode's colour list."""
    if mode == "numbers":
        return round(8 * log10(v) / max(1.0, log10(comb(N, N // 2))))
    if mode == "odd":
        return v % 2
    if mode == "mod":
        return v % k_mod
    if mode == "hockey":
        return 2 if (n, r) == (sel_n, sel_r) else (1 if (n, r) in stick else 0)
    if mode == "fib":
        return (n + r) % 6
    if mode == "sym":
        return 2 if (n, r) == (sel_n, sel_r) else (1 if (n == sel_n and r == sel_n - sel_r) else 0)
    return 1 if n == sel_n else 0


def _colours(mode, k_mod):
    return {"numbers": NUM_SHADES, "odd": [LIGHT, VIOLET], "mod": [LIGHT] + SERIES[:k_mod - 1],
            "hockey": [LIGHT, AMBER, VIOLET], "sym": [LIGHT, AMBER, VIOLET],
            "fib": ["#C9D5F3", "#F6C6BD", "#F6DFA6", "#B9E0D3", "#DCC3D5", "#C3DDF0"]}.get(mode, [LIGHT, TEAL])


def _triangle(N, mode, sel_n, sel_r, k_mod):
    colours = _colours(mode, k_mod)
    dark = {"numbers": set(range(4, 9)), "odd": {1}, "mod": set(range(1, 8)), "hockey": {2}, "sym": {2}, "row": {1}}.get(mode, set())
    stick = {(i, sel_r - 1) for i in range(sel_r - 1, sel_n)} if mode == "hockey" and sel_r >= 1 else set()
    g = 0.07
    cells = []                        # (n, r, colour index, value) for every cell
    for n in range(N + 1):
        for r in range(n + 1):
            v = comb(n, r)
            cells.append((n, r, _cell_value(mode, n, r, v, N, sel_n, sel_r, k_mod, stick), v))
    font = dict(size=13 if N <= 9 else (11 if N <= 12 else 8), family="JetBrains Mono, ui-monospace, monospace")

    def traces(upto):
        """The triangle drawn down to row `upto`: one filled shape per colour, then the numbers."""
        polys = {i: ([], []) for i in range(len(colours))}
        xs, ys, txt, tcol, cd, hov = [], [], [], [], [], []
        for n, r, idx, v in cells:
            if n > upto:
                continue
            c = N - n + 2 * r
            px, py = polys[idx % len(colours)]
            x0, x1, y0, y1 = c - .5 + g, c + 1.5 - g, n - .5 + g, n + .5 - g
            px += [x0, x1, x1, x0, x0, None]
            py += [y0, y0, y1, y1, y0, None]
            xs.append(c + .5)
            ys.append(n)
            txt.append(M.fmt(v) if N <= 12 else (str(v) if N <= 16 and v < 1000 else ""))
            tcol.append("white" if idx in dark and colours[idx % len(colours)] != AMBER else INK)
            cd.append([n, r])
            hov.append(f"C({n}, {r}) = {M.fmt(v)}")
        out = [go.Scatter(x=px, y=py, mode="lines", fill="toself", fillcolor=colours[i],
                          line=dict(width=0, color=colours[i]), hoverinfo="skip") for i, (px, py) in polys.items()]
        # numbers on top; these points are also what you tap to pick a cell
        out.append(go.Scatter(x=xs, y=ys, mode="markers+text", text=txt, customdata=cd, hovertext=hov, hoverinfo="text",
                              textfont=dict(font, color=tcol), marker=dict(size=24 if N <= 12 else 12, color="rgba(0,0,0,0)")))
        # ring round the chosen cell (only once its row has been drawn)
        cx = N - sel_n + 2 * sel_r
        rx, ry = ([cx - .5, cx + 1.5, cx + 1.5, cx - .5, cx - .5], [sel_n - .5, sel_n - .5, sel_n + .5, sel_n + .5, sel_n - .5]) \
            if sel_n <= upto else ([], [])
        out.append(go.Scatter(x=rx, y=ry, mode="lines", line=dict(color=ROSE, width=3), hoverinfo="skip"))
        return out

    fig = go.Figure(data=traces(N))
    fig.frames = [go.Frame(data=traces(k), name=str(k)) for k in range(N + 1)]
    play_button(fig, "▶ Build it row by row", duration=max(140, 2600 // (N + 1)), transition=0, redraw=True)
    W = 2 * N + 2
    base_layout(fig, height=min(600, 130 + 34 * (N + 1)) if N <= 12 else min(640, 130 + 17 * (N + 1)))
    fig.update_yaxes(autorange="reversed", visible=False)
    fig.update_xaxes(visible=False, range=[-0.6, W - 0.4])
    fig.update_layout(margin=dict(l=0, r=0, t=44, b=0), clickmode="event+select")
    return fig


def _explain(mode, n, r, k_mod):
    v = comb(n, r)
    if mode == "numbers":
        st.latex(rf"\binom{{{n}}}{{{r}}}=\binom{{{n - 1}}}{{{r - 1}}}+\binom{{{n - 1}}}{{{r}}}" if 0 < r < n else rf"\binom{{{n}}}{{{r}}}=1")
        if 0 < r < n:
            st.latex(rf"{M.latex_num(v)}={M.latex_num(comb(n - 1, r - 1))}+{M.latex_num(comb(n - 1, r))}")
        st.caption("Every number is the sum of the two just above it. Row n, position r is ⁿCᵣ: the number of ways to choose r things from n.")
    elif mode == "odd":
        st.caption("Odd numbers are coloured. Add more rows: the triangle-of-triangles that appears is the Sierpiński triangle. "
                   "Rows 1, 3, 7, 15, 31 (one less than a power of 2) are all odd.")
    elif mode == "mod":
        st.caption(f"Cells are coloured by the remainder when divided by {k_mod}; light cells divide exactly. "
                   "When the divisor is prime, the same fractal pattern appears with a different number of copies.")
    elif mode == "hockey":
        if r == 0:
            note("Pick a cell that isn't on the left edge to see a hockey stick.")
        else:
            terms = " + ".join(f"C({i},{r - 1})" for i in range(r - 1, n)) if n - r + 1 <= 6 else \
                f"C({r - 1},{r - 1}) + … + C({n - 1},{r - 1})"
            st.markdown(f"**{terms} = C({n},{r}) = {M.fmt(v)}**")
            st.caption("Add down a diagonal (yellow) and the total sits just below and to the side (blue), like a hockey stick.")
    elif mode == "fib":
        sums = [sum(comb(m - j, j) for j in range(m // 2 + 1)) for m in range(10)]
        st.markdown("**Shallow diagonal sums:** " + ", ".join(map(str, sums)) + ", …")
        st.caption("Each colour band is a shallow diagonal. Adding the numbers along each one gives the Fibonacci numbers.")
    elif mode == "sym":
        st.latex(rf"\binom{{{n}}}{{{r}}}=\binom{{{n}}}{{{n - r}}}={M.latex_num(v)}")
        st.caption("Choosing which r to take is the same as choosing which n − r to leave behind, so every row reads the same both ways.")
    else:
        st.latex(rf"\binom{{{n}}}{{0}}+\binom{{{n}}}{{1}}+\cdots+\binom{{{n}}}{{{n}}}=2^{{{n}}}={M.latex_num(2 ** n)}")
        st.caption("Each row adds up to a power of 2: every item is either in or out, two choices each.")


def _triangle_view():
    # a tap on the chart arrives before the inputs are drawn, so copy it into them first
    sel = st.session_state.get("pas_chart")
    pts = (sel or {}).get("selection", {}).get("points", []) if sel else []
    if pts and pts[0].get("customdata") is not None:
        cn, cr = pts[0]["customdata"][:2]
        if (cn, cr) != st.session_state.get("pas_last_click"):
            st.session_state.pas_last_click = (cn, cr)
            st.session_state.pas_n, st.session_state.pas_r = int(cn), int(cr)

    mode = st.segmented_control("Pattern", list(PATTERNS), format_func=PATTERNS.get, default="numbers",
                                key="pas_mode", label_visibility="collapsed") or "numbers"
    c1, c2, c3, c4 = st.columns([1.3, 1, 1, 1])
    max_rows = 12 if mode in ("numbers", "hockey", "sym", "row") else 32
    N = c1.slider("Rows", 4, max_rows, min(10, max_rows) if mode in ("numbers", "hockey", "sym", "row") else 16, key=f"pas_N_{max_rows}")
    st.session_state.setdefault("pas_n", 6)
    st.session_state.setdefault("pas_r", 2)
    st.session_state.pas_n = min(st.session_state.pas_n, N)
    n = int(c2.number_input("Row n", 0, N, key="pas_n"))
    st.session_state.pas_r = min(st.session_state.pas_r, n)
    r = int(c3.number_input("Position r", 0, n, key="pas_r"))
    k_mod = int(c4.number_input("Divide by", 2, 7, 3, key="pas_k", disabled=mode != "mod"))
    fig = _triangle(N, mode, n, r, k_mod)
    st.plotly_chart(fig, config=PLOTLY_CONFIG, on_select="rerun", selection_mode="points", key="pas_chart")
    st.caption("Tap a cell to pick it.")
    a, b = st.columns([1, 1.4], gap="large")
    with a:
        answer(f"C({n}, {r})", comb(n, r), f"row {n}, position {r}")
    with b:
        _explain(mode, n, r, k_mod)


def _term_latex(coef, n, r, x="x", y="y"):
    def power(var, p):
        return "" if p == 0 else (var if p == 1 else f"{var}^{{{p}}}")
    body = power(x, n - r) + power(y, r)
    mag = abs(coef)
    c = "" if (mag == 1 and body) else M.latex_num(mag)
    return ("-" if coef < 0 else "+"), c + body


def _binomial_view():
    heading("Binomial theorem", "Expand (a·x + b·y)ⁿ. The coefficients come straight from row n of Pascal's triangle.")
    c1, c2, c3 = st.columns(3)
    a = int(c1.number_input("a (number in front of x)", -9, 9, 1, key="bi_a"))
    b = int(c2.number_input("b (number in front of y)", -9, 9, 2, key="bi_b"))
    n = int(c3.number_input("n (power)", 0, 15, 5, key="bi_n"))
    if a == 0 or b == 0:
        st.info("With a or b equal to 0 it's just a single term; try other numbers.")
        return
    coefs = M.binomial_terms(a, b, n)
    ax = "x" if a == 1 else ("-x" if a == -1 else f"{a}x")
    by = "y" if b == 1 else ("-y" if b == -1 else f"{b}y")
    sb = "+" if not by.startswith("-") else ""
    st.latex(rf"({ax}{sb}{by})^{{{n}}}=\sum_{{r=0}}^{{{n}}}\binom{{{n}}}{{r}}({ax})^{{{n}-r}}({by})^{{r}}")
    parts = []
    for r, c in enumerate(coefs):
        sign, body = _term_latex(c, n, r)
        parts.append((sign, body))
    lines, line = [], ""
    for i, (sign, body) in enumerate(parts):
        piece = (("-" if sign == "-" else "") + body) if i == 0 else f" {sign} {body}"
        line += piece
        if (i + 1) % 4 == 0:
            lines.append(line)
            line = ""
    if line:
        lines.append(line)
    with st.container(border=True, key="card_expand"):
        st.markdown("**Expanded**")
        for i, ln in enumerate(lines):
            st.latex(("=" if i == 0 else r"\quad ") + ln)

    s1, s2, s3 = st.columns(3)
    with s1:
        stat("Number of terms", n + 1)
    with s2:
        stat("Sum of coefficients", (a + b) ** n)
    with s3:
        mids = [n // 2] if n % 2 == 0 else [n // 2, n // 2 + 1]
        stat("Middle term" + ("s" if len(mids) > 1 else ""), ", ".join(f"T{m + 1}" for m in mids))

    st.write("")
    left, right = st.columns([1.2, 1], gap="large")
    with right:
        r = (st.slider("Look at term number", 1, n + 1, min(3, n + 1), key="bi_r") - 1) if n else 0
        st.latex(r"T_{r+1}=\binom{n}{r}a^{n-r}b^{r}\,x^{n-r}y^{r}")
        st.latex(rf"T_{{{r + 1}}}=\binom{{{n}}}{{{r}}}({a})^{{{n - r}}}({b})^{{{r}}}\,x^{{{n - r}}}y^{{{r}}}"
                 rf"={M.latex_num(coefs[r])}\,x^{{{n - r}}}y^{{{r}}}")
    with left:
        st.markdown(f"**Size of each coefficient**, with T{r + 1} in yellow")
        names = [f"T{i + 1}" for i in range(n + 1)]
        cols = [AMBER if i == r else (VIOLET if c >= 0 else ROSE) for i, c in enumerate(coefs)]
        fig = go.Figure(go.Bar(x=names, y=coefs, marker_color=cols, hovertemplate="%{x}: %{y:,}<extra></extra>"))
        # bars rise from zero, left to right
        steps = 14
        fig.frames = [go.Frame(data=[go.Bar(y=[c * min(1, max(0, (t / steps) * 1.6 - i / max(1, n + 1) * 0.6)) for i, c in enumerate(coefs)])],
                               name=str(t)) for t in range(steps + 1)]
        play_button(fig, "▶ Grow the bars", duration=70, transition=60)
        lo, hi = min(0, min(coefs)), max(0, max(coefs))
        base_layout(fig, height=300)
        fig.update_layout(margin=dict(l=10, r=10, t=44, b=10))
        fig.update_yaxes(range=[lo * 1.1, hi * 1.1 if hi else 1])
        st.plotly_chart(fig, config=PLOTLY_CONFIG, key="bi_bar")

    st.divider()
    heading("Find a term", "In (xᵖ + c/x^q)ⁿ, which term has x to a given power? Power 0 is the term independent of x.")
    d1, d2, d3, d4, d5 = st.columns(5)
    p = int(d1.number_input("p", 1, 6, 2, key="tf_p"))
    q = int(d2.number_input("q", 1, 6, 1, key="tf_q"))
    c = int(d3.number_input("c", -9, 9, 1, key="tf_c"))
    nn = int(d4.number_input("n", 1, 20, 6, key="tf_n"))
    k = int(d5.number_input("power of x", -60, 60, 0, key="tf_k"))
    st.latex(rf"T_{{r+1}}=\binom{{{nn}}}{{r}}(x^{{{p}}})^{{{nn}-r}}\left(\tfrac{{{c}}}{{x^{{{q}}}}}\right)^{{r}}"
             rf"\;\Rightarrow\;\text{{power of }}x={p}({nn}-r)-{q}r")
    st.latex(rf"{p}({nn}-r)-{q}r={k}\;\Rightarrow\;r=\dfrac{{{p * nn}-({k})}}{{{p + q}}}")
    res = M.term_with_power(p, q, c, nn, k)
    if res is None:
        note(f"r isn't a whole number from 0 to {nn}, so <b>no term has x<sup>{k}</sup></b>.", "bad")
    else:
        r0, coef = res
        note(f"r = {r0}, so it's <b>T<sub>{r0 + 1}</sub> = {M.fmt(coef)}·x<sup>{k}</sup></b> "
             f"&nbsp;(= C({nn},{r0}) × {c}<sup>{r0}</sup>)", "good")


@st.fragment
def pascal_tab():
    view = st.segmented_control("View", ["Triangle", "Binomial theorem"], default="Triangle",
                                key="pas_view", label_visibility="collapsed") or "Triangle"
    if view == "Triangle":
        heading("Pascal's triangle", "Each number is the sum of the two above it. Pick a pattern to see what's hiding in it.")
        _triangle_view()
    else:
        _binomial_view()
