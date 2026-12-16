"""🎨 Visualiser: counting you can watch, with grid paths, trees, Catalan paths, birthdays and Secret Santa."""
import random
from math import comb, e, factorial

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from core import mathx as M
from core.settings import AMBER, GRID, INK, MUTED, PLOTLY_CONFIG, ROSE, SERIES, TEAL, VIOLET, base_layout, label, play_button, FONT
from core.ui import answer, heading, md, note, stat

VIEWS = ["Grid paths", "Counting tree", "Catalan", "Birthdays", "Secret Santa"]


# ------------------------------------------------------------- grid paths
def _ways_grid(m, n, block):
    w = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        for j in range(n + 1):
            if block and (i, j) == block:
                w[i][j] = 0
            elif i == 0 and j == 0:
                w[i][j] = 1
            else:
                w[i][j] = (w[i - 1][j] if i else 0) + (w[i][j - 1] if j else 0)
    return w


def _random_path(m, n, w, rng):
    """Walk backwards from the corner, choosing each step in proportion to the paths behind it,
    so every valid path is equally likely."""
    i, j, pts = m, n, [(m, n)]
    while (i, j) != (0, 0):
        a = w[i - 1][j] if i else 0
        b = w[i][j - 1] if j else 0
        if rng.random() * (a + b) < a:
            i -= 1
        else:
            j -= 1
        pts.append((i, j))
    return pts[::-1]


def _all_paths(m, n, block, limit=300):
    out = []

    def go_(i, j, path):
        if len(out) >= limit:
            return
        if block and (i, j) == block:
            return
        if (i, j) == (m, n):
            out.append(path)
            return
        if i < m:
            go_(i + 1, j, path + [(i + 1, j)])
        if j < n:
            go_(i, j + 1, path + [(i, j + 1)])
    go_(0, 0, [(0, 0)])
    return out


def _grid_view():
    heading("Grid paths", "Walk from the bottom-left to the top-right, only ever going → or ↑. How many routes are there?")
    c1, c2, c3 = st.columns(3)
    m = int(c1.slider("Width (steps →)", 1, 8, 4, key="gp_m"))
    n = int(c2.slider("Height (steps ↑)", 1, 8, 3, key="gp_n"))
    blocked = c3.toggle("Block a crossing", key="gp_block")
    block = None
    if blocked:
        b1, b2 = st.columns(2)
        bx = int(b1.number_input("Blocked point: across", 0, m, min(2, m), key="gp_bx"))
        by = int(b2.number_input("Blocked point: up", 0, n, min(1, n), key="gp_by"))
        if (bx, by) in ((0, 0), (m, n)):
            st.warning("Blocking the start or the end leaves no routes at all, so pick a point in between.")
        block = (bx, by)
    show_counts = st.toggle("Show how many routes reach each crossing", True, key="gp_counts")

    w = _ways_grid(m, n, block)
    total = w[m][n]
    st.session_state.setdefault("gp_seed", 1)

    left, right = st.columns([1.5, 1], gap="large")
    with left:
        fig = go.Figure()
        for i in range(m + 1):
            fig.add_trace(go.Scatter(x=[i, i], y=[0, n], mode="lines", line=dict(color=GRID, width=2), hoverinfo="skip"))
        for j in range(n + 1):
            fig.add_trace(go.Scatter(x=[0, m], y=[j, j], mode="lines", line=dict(color=GRID, width=2), hoverinfo="skip"))
        if total and total <= 300:
            for p in _all_paths(m, n, block):
                xs, ys = zip(*p)
                fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="rgba(47,84,200,.10)", width=6),
                                         hoverinfo="skip"))
        if show_counts:
            xs = [i for i in range(m + 1) for j in range(n + 1)]
            ys = [j for i in range(m + 1) for j in range(n + 1)]
            fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers", marker=dict(size=7, color="#AFC0EA"), hoverinfo="skip"))
            small = m + n > 11
            for i, j in zip(xs, ys):
                if (i, j) not in ((0, 0), (m, n)):
                    label(fig, i, j, M.fmt(w[i][j]), xshift=9, yshift=9, size=9 if small else 11, xanchor="left",
                          bg="rgba(238,241,244,.95)")
        if block:
            fig.add_trace(go.Scatter(x=[block[0]], y=[block[1]], mode="markers", hoverinfo="skip",
                                     marker=dict(size=22, color=ROSE, symbol="x-thin", line=dict(width=5, color=ROSE))))
        fig.add_trace(go.Scatter(x=[0, m], y=[0, n], mode="markers", marker=dict(size=14, color=[TEAL, VIOLET],
                                 line=dict(color="white", width=2)), hoverinfo="skip"))
        label(fig, 0, 0, "Start", yshift=-20, size=12, color=INK, bg="rgba(0,0,0,0)", bold=True)
        label(fig, m, n, f"End ({M.fmt(total)})", yshift=20, size=12, color=VIOLET, bg="rgba(0,0,0,0)", bold=True)
        frames = []
        if total:
            path = _random_path(m, n, w, random.Random(st.session_state.gp_seed))
            fig.add_trace(go.Scatter(x=[0], y=[0], mode="lines+markers", line=dict(color=AMBER, width=6),
                                     marker=dict(size=9, color=AMBER), hoverinfo="skip"))
            idx = len(fig.data) - 1
            for k in range(1, len(path) + 1):
                xs, ys = zip(*path[:k])
                frames.append(go.Frame(data=[go.Scatter(x=list(xs), y=list(ys))], traces=[idx], name=str(k)))
            fig.frames = frames
            play_button(fig, "▶ Walk a random route", duration=260, transition=120)
        base_layout(fig, height=min(470, 170 + 50 * n))
        fig.update_xaxes(visible=False, range=[-0.6, m + 0.9], constrain="domain")
        fig.update_yaxes(visible=False, range=[-0.9, n + 0.8], scaleanchor="x", constrain="domain")
        fig.update_layout(margin=dict(l=0, r=0, t=44, b=6))
        st.plotly_chart(fig, config=PLOTLY_CONFIG, key=f"gp_fig_{st.session_state.gp_seed}")
        if st.button("Pick another route", key="gp_new"):
            st.session_state.gp_seed += 1
            st.rerun(scope="fragment")
    with right:
        answer("Routes", total, f"{m} → steps and {n} ↑ steps")
        st.latex(rf"\binom{{{m}+{n}}}{{{n}}}=\binom{{{m + n}}}{{{n}}}={M.latex_num(comb(m + n, n))}")
        st.caption(f"Every route is {m + n} steps long. Choose which {n} of them go up; the rest go right.")
        if block and total != comb(m + n, n):
            bx, by = block
            through = comb(bx + by, by) * comb(m - bx + n - by, n - by)
            st.latex(rf"\text{{Avoiding }}({bx},{by}):\;{M.latex_num(comb(m + n, n))}-\underbrace{{{M.latex_num(comb(bx + by, by))}\times "
                     rf"{M.latex_num(comb(m - bx + n - by, n - by))}}}_{{\text{{through it}}}}={M.latex_num(comb(m + n, n) - through)}")
        if show_counts:
            note("Each number is the sum of the one to its left and the one below it. Tilt the grid 45° and it's Pascal's triangle.")
        if total > 300:
            st.caption("Too many routes to draw them all, so only the random one is shown.")


# ---------------------------------------------------------- counting tree
def _tree_view():
    heading("Counting tree", "The multiplication rule: if one choice can be made in a ways and the next in b ways, together it's a × b.")
    st.caption("Name up to four choices and how many options each has.")
    defaults = [("Shirt", 3), ("Trousers", 2), ("Shoes", 2), ("", 0)]
    stages = []
    cols = st.columns(4)
    for i, (nm, k) in enumerate(defaults):
        with cols[i]:
            name = st.text_input(f"Choice {i + 1}", nm, key=f"tr_name{i}", placeholder="(none)")
            cnt = int(st.number_input("options", 0, 9, k, key=f"tr_cnt{i}", label_visibility="collapsed"))
            if name.strip() and cnt:
                stages.append((name.strip()[:14], cnt))
    if not stages:
        st.info("Add at least one choice.")
        return
    total = M.prod_list([c for _, c in stages])
    answer("Outfits / outcomes", total, " × ".join(f"{c} {nm.lower()}" for nm, c in stages))
    if total > 54:
        note("That tree would have more than 54 leaves, which is too many to draw neatly. Lower a number to see it.")
        return
    # lay the tree out left to right; leaves spaced evenly, parents centred over their children
    leaves = total
    L = len(stages)
    level_nodes = [[(0.0, (leaves - 1) / 2, "Start")]]
    level_edges = [([], [])]
    for depth, (nm, cnt) in enumerate(stages, start=1):
        span = M.prod_list([c for _, c in stages[depth:]])
        nodes, ex, ey = [], [], []
        for p_idx, (px, py, _) in enumerate(level_nodes[-1]):
            for k in range(cnt):
                y = (p_idx * cnt + k) * span + (span - 1) / 2
                nodes.append((float(depth), y, f"{nm} {k + 1}"))
                ex += [px, depth, None]
                ey += [py, y, None]
        level_nodes.append(nodes)
        level_edges.append((ex, ey))

    def colour(d):
        return INK if d == 0 else SERIES[(d - 1) % len(SERIES)]

    def traces(upto):
        out = []
        for d in range(1, L + 1):
            ex, ey = level_edges[d] if d <= upto else ([], [])
            out.append(go.Scatter(x=ex, y=ey, mode="lines", line=dict(color=colour(d), width=2), hoverinfo="skip"))
        for d in range(L + 1):
            nodes = level_nodes[d] if d <= upto else []
            xs = [n_[0] for n_ in nodes]
            ys = [n_[1] for n_ in nodes]
            tx = [n_[2] for n_ in nodes]
            leaf = d == L and len(level_nodes[L]) <= 27
            out.append(go.Scatter(x=xs, y=ys, mode="markers+text" if leaf else "markers", text=tx if leaf else None,
                                  textposition="middle right", hovertext=tx, hoverinfo="text",
                                  textfont=dict(size=11 if leaves > 12 else 12, color=INK),
                                  marker=dict(size=10 if d else 14, color=colour(d), line=dict(color="white", width=2))))
        return out

    def notes(upto):
        """Labels for the start and the middle levels sit in small white boxes above their dots."""
        out = []
        for d in range(0, L):
            for x, y, t in level_nodes[d]:
                out.append(dict(x=x, y=y, text=t, showarrow=False, yshift=-14, xshift=0, bgcolor="rgba(255,255,255,.95)",
                                visible=d <= upto,
                                font=dict(size=11, color=colour(d), family=FONT), borderpad=2))
        return out

    fig = go.Figure(data=traces(L))
    fig.update_layout(annotations=notes(L))
    fig.frames = [go.Frame(data=traces(k), layout=dict(annotations=notes(k)), name=str(k)) for k in range(L + 1)]
    play_button(fig, "▶ Grow the tree", duration=700, transition=300, redraw=True)
    base_layout(fig, height=max(300, min(900, 22 * leaves + 90)))
    fig.update_layout(margin=dict(l=10, r=10, t=44, b=10))
    fig.update_xaxes(visible=False, range=[-0.3, L + 0.95])
    fig.update_yaxes(visible=False, autorange="reversed")
    st.plotly_chart(fig, config=PLOTLY_CONFIG, key="tree_fig")
    st.caption(f"Count the dots on the far right: {total} of them, one for each complete set of choices.")


# --------------------------------------------------------------- catalan
def _dyck(n):
    out = []

    def go_(s, up, down):
        if up == down == n:
            out.append(s)
            return
        if up < n:
            go_(s + "U", up + 1, down)
        if down < up:
            go_(s + "D", up, down + 1)
    go_("", 0, 0)
    return out


def _catalan_view():
    heading("Catalan numbers", "Mountain ranges made of ↗ and ↘ strokes that never dip below the ground. They turn up all over maths.")
    n = st.slider("Number of ↗ strokes (n)", 1, 4, 3, key="cat_n")
    paths = _dyck(n)
    answer("Mountain ranges", len(paths), f"Catalan number C{n} = (1/{n + 1})·C({2 * n},{n})")
    st.latex(rf"C_{{{n}}}=\dfrac{{1}}{{{n}+1}}\binom{{{2 * n}}}{{{n}}}=\dfrac{{{comb(2 * n, n)}}}{{{n + 1}}}={M.catalan(n)}")
    cols = 4 if len(paths) > 4 else len(paths)
    rows = -(-len(paths) // cols)
    fig = make_subplots(rows=rows, cols=cols, horizontal_spacing=0.03, vertical_spacing=0.06)
    heights = []
    for idx, p in enumerate(paths):
        y, ys = 0, [0]
        for ch in p:
            y += 1 if ch == "U" else -1
            ys.append(y)
        heights.append(ys)
        r_, c_ = idx // cols + 1, idx % cols + 1
        fig.add_trace(go.Scatter(x=list(range(2 * n + 1)), y=ys, mode="lines", fill="tozeroy",
                                 line=dict(color=SERIES[idx % len(SERIES)], width=3, shape="linear"),
                                 fillcolor="rgba(47,84,200,.08)", hoverinfo="skip"), row=r_, col=c_)
    # draw every mountain range stroke by stroke, all at once
    fig.frames = [go.Frame(data=[go.Scatter(x=list(range(k + 1)), y=ys[:k + 1]) for ys in heights], name=str(k))
                  for k in range(0, 2 * n + 1)]
    play_button(fig, "▶ Draw the mountains", duration=380, transition=200)
    base_layout(fig, height=130 * rows + 60)
    fig.update_layout(margin=dict(l=10, r=10, t=44, b=10))
    fig.update_xaxes(visible=False, range=[-0.2, 2 * n + 0.2])
    fig.update_yaxes(visible=False, range=[-0.2, n + 0.4])
    st.plotly_chart(fig, config=PLOTLY_CONFIG, key="cat_fig")
    brackets = ["".join("(" if ch == "U" else ")" for ch in p) for p in paths]
    md("**Same count, different costume.** Read ↗ as ( and ↘ as ): every mountain range is a correctly closed set of brackets: "
       + " &nbsp; ".join(f"<code>{b}</code>" for b in brackets))
    seq = [M.catalan(k) for k in range(11)]
    st.caption("Catalan numbers also count ways to cut a polygon into triangles, shapes of binary trees and handshakes "
               "across a round table without crossing arms. The sequence starts: " + ", ".join(map(str, seq)) + ", …")


# --------------------------------------------------------------- birthday
def _birthday_view():
    heading("The birthday problem", "How many people must be in a room before two probably share a birthday? Fewer than you'd think.")
    k = st.slider("People in the room", 2, 80, 23, key="bd_k")
    p_none = 1.0
    curve = []
    for i in range(1, 81):
        p_none *= (365 - i + 1) / 365
        curve.append(1 - p_none)
    p = curve[k - 1]
    left, right = st.columns([1.4, 1], gap="large")
    with left:
        xs = list(range(1, 81))
        fig = go.Figure(go.Scatter(x=xs, y=curve, mode="lines", line=dict(color=VIOLET, width=4),
                                   fill="tozeroy", fillcolor="rgba(47,84,200,.08)", hovertemplate="%{x} people: %{y:.1%}<extra></extra>"))
        fig.add_trace(go.Scatter(x=[k], y=[p], mode="markers+text", text=[f"{p:.0%}"], textposition="top left",
                                 textfont=dict(size=13, color=INK, family=FONT),
                                 marker=dict(size=14, color=AMBER, line=dict(color="white", width=3)), hoverinfo="skip"))
        fig.add_hline(y=0.5, line=dict(color=MUTED, dash="dot"))
        steps = sorted(set(list(range(1, k + 1, max(1, k // 30))) + [k]))
        fig.frames = [go.Frame(data=[go.Scatter(x=xs[:i], y=curve[:i]),
                                     go.Scatter(x=[i], y=[curve[i - 1]], text=[f"{curve[i - 1]:.0%}"])], name=str(i))
                      for i in steps]
        play_button(fig, "▶ Let people in", duration=90, transition=60)
        base_layout(fig, height=340)
        fig.update_layout(margin=dict(l=10, r=10, t=44, b=10))
        fig.update_yaxes(tickformat=".0%", range=[0, 1.08], title="chance")
        fig.update_xaxes(title="people in the room", range=[0, 82])
        st.plotly_chart(fig, config=PLOTLY_CONFIG, key="bd_fig")
    with right:
        md(f'<div class="cl-answer"><div class="lbl">Chance two share a birthday</div><div class="num">{p:.1%}</div>'
           f'<div class="sub">with {k} people</div></div>')
        st.latex(rf"1-\dfrac{{^{{365}}P_{{{k}}}}}{{365^{{{k}}}}}")
        st.caption(f"Count the ways for everyone to have different birthdays (³⁶⁵P{k}), divide by all possibilities "
                   f"(365^{k}), and take that from 1. It's high because there are C({k},2) = {comb(k, 2)} pairs to check.")
    if st.button("Fill a room at random", key="bd_go"):
        days = np.random.randint(0, 365, size=k)
        vals, counts = np.unique(days, return_counts=True)
        shared = vals[counts > 1]
        import datetime as dt
        def name(d):
            return (dt.date(2025, 1, 1) + dt.timedelta(days=int(d))).strftime("%d %b")
        hit = set(int(d) for d in shared)
        chips = "".join(
            f'<span class="cl-person{" hit" if int(d) in hit else ""}" style="animation-delay:{min(i * 25, 1500)}ms">'
            f'{name(d)}</span>' for i, d in enumerate(sorted(days)))
        md(f'<div class="cl-room">{chips}</div>')
        if len(shared):
            note("Shared birthdays: " + ", ".join(f"<b>{name(d)}</b> ({int(c)} people)" for d, c in zip(vals, counts) if c > 1), "good")
        else:
            note("No shared birthdays this time. Try again, or add people.", "bad")


# ----------------------------------------------------------- secret santa
def _santa_view():
    heading("Secret Santa", "Everyone puts their name in a hat and draws one. What's the chance that nobody draws themselves?")
    n = st.slider("People", 2, 30, 8, key="ss_n")
    d = M.derangement(n)
    p = d / factorial(n)
    s1, s2, s3 = st.columns(3)
    with s1:
        stat("Good draws (Dₙ)", d)
    with s2:
        stat("All draws (n!)", factorial(n))
    with s3:
        stat("Chance it works", f"{p:.2%}")
    st.caption("The chance settles at 1/e ≈ 36.79% almost straight away, so with 8 people or 800 it's about the same.")
    trials = st.select_slider("Draws to simulate", [100, 500, 1000, 5000], 1000, key="ss_t")
    if st.button("Draw names again", type="primary", key="ss_go") or "ss_res" not in st.session_state or st.session_state.get("ss_key") != (n, trials):
        rng = np.random.default_rng()
        perms = np.argsort(rng.random((trials, n)), axis=1)
        fixed = (perms == np.arange(n)).sum(axis=1)
        st.session_state.ss_res = fixed
        st.session_state.ss_key = (n, trials)
    fixed = st.session_state.ss_res
    T = len(fixed)
    cuts = np.unique(np.linspace(max(1, T // 40), T, 40).astype(int))
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**Share of draws where nobody got themselves**")
        ok = (fixed == 0).astype(float)
        running = np.cumsum(ok) / np.arange(1, T + 1)
        xs = np.arange(1, T + 1)
        fig = go.Figure(go.Scatter(x=xs, y=running, mode="lines", line=dict(color=VIOLET, width=3),
                                   hovertemplate="after %{x}: %{y:.1%}<extra></extra>"))
        fig.add_hline(y=1 / e, line=dict(color=AMBER, dash="dash"), annotation_text="1/e ≈ 36.8%",
                      annotation_position="bottom right", annotation_font=dict(color="#92400E", size=12))
        fig.frames = [go.Frame(data=[go.Scatter(x=xs[:c], y=running[:c])], name=str(c)) for c in cuts]
        play_button(fig, "▶ Replay the draws", duration=60, transition=0)
        base_layout(fig, height=300)
        fig.update_layout(margin=dict(l=10, r=10, t=44, b=10))
        fig.update_yaxes(tickformat=".0%", range=[0, 1])
        fig.update_xaxes(range=[0, T])
        st.plotly_chart(fig, config=PLOTLY_CONFIG, key="ss_run")
    with right:
        st.markdown("**How many drew their own name**")
        top = int(fixed.max())
        vals = np.arange(0, top + 1)
        counts = np.array([(fixed == v).sum() for v in vals])
        fig = go.Figure(go.Bar(x=vals, y=counts, marker_color=[TEAL if v == 0 else "#AFC0EA" for v in vals],
                               hovertemplate="%{x} drew themselves: %{y} times<extra></extra>"))
        fig.frames = [go.Frame(data=[go.Bar(y=[(fixed[:c] == v).sum() for v in vals])], name=str(c)) for c in cuts]
        play_button(fig, "▶ Replay", duration=60, transition=40)
        base_layout(fig, height=300)
        fig.update_layout(margin=dict(l=10, r=10, t=44, b=10))
        fig.update_xaxes(dtick=1, title="people who drew themselves")
        fig.update_yaxes(range=[0, counts.max() * 1.1])
        st.plotly_chart(fig, config=PLOTLY_CONFIG, key="ss_bar")
    note(f"In this run, <b>{(fixed == 0).mean():.1%}</b> of {trials} draws worked first time. "
         "On average exactly one person draws themselves, whatever the group size.")


@st.fragment
def visual_tab():
    view = st.segmented_control("View", VIEWS, default=VIEWS[0], key="vis_view", label_visibility="collapsed") or VIEWS[0]
    {VIEWS[0]: _grid_view, VIEWS[1]: _tree_view, VIEWS[2]: _catalan_view,
     VIEWS[3]: _birthday_view, VIEWS[4]: _santa_view}[view]()
