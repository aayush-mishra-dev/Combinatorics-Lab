"""🧮 Counter: pick a kind of counting problem, set the numbers, see the answer worked out."""
from itertools import permutations
from math import comb, factorial

import plotly.graph_objects as go
import streamlit as st

from core import mathx as M
from core.settings import FONT, INK, MUTED, PLOTLY_CONFIG, SERIES, base_layout, play_button
from core.ui import answer, heading, md, note, tiles

MODES = {
    "Arrange": "Arrange",
    "Choose": "Choose",
    "ArrangeRep": "Arrange, repeats allowed",
    "ChooseRep": "Choose, repeats allowed",
    "Circle": "Round table",
    "Identical": "Identical items",
    "Derange": "Nobody in own place",
    "Share": "Sharing out",
}

GUIDE_CELL = {"Arrange": (1, 0), "Choose": (0, 0), "ArrangeRep": (1, 1), "ChooseRep": (0, 1)}


def _guide(mode):
    on = GUIDE_CELL.get(mode)

    def cell(order, rep, text):
        cls = "on" if on == (order, rep) else ""
        return f'<div class="{cls}">{text}</div>'

    md('<div class="cl-grid2">'
       '<div class="h"></div><div class="h">No repeats</div><div class="h">Repeats allowed</div>'
       '<div class="h">Order matters</div>'
       + cell(1, 0, "<b>ⁿPᵣ = n!/(n−r)!</b><br>race podiums, passwords with no repeat")
       + cell(1, 1, "<b>nʳ</b><br>PIN codes, licence plates")
       + '<div class="h">Order doesn\'t</div>'
       + cell(0, 0, "<b>ⁿCᵣ = n!/(r!(n−r)!)</b><br>teams, committees, lottery tickets")
       + cell(0, 1, "<b>ⁿ⁺ʳ⁻¹Cᵣ</b><br>ice-cream scoops, buying fruit")
       + "</div>")


def _nr(n_max=30, n_def=7, r_def=3, r_label="r (how many you pick)"):
    c1, c2 = st.columns(2)
    n = c1.number_input("n (things to pick from)", 1, n_max, n_def, key="cnt_n")
    r = c2.number_input(r_label, 0, n_max, min(r_def, n_max), key="cnt_r")
    return int(n), int(r)


def _slot_animation(kind, n, r):
    """Fill the spots one at a time, showing how many choices each one has."""
    choices = [n] * r if kind == "rep" else list(range(n, n - r, -1))
    xs = list(range(r))

    def frame(k):
        txt = [f"{c}" if i < k else "?" for i, c in enumerate(choices)]
        col = [SERIES[i % len(SERIES)] if i < k else "#E3E8EF" for i in range(r)]
        tc = ["white" if i < k else MUTED for i in range(r)]
        run = M.prod_list(choices[:k]) if k else 1
        title = " × ".join(map(str, choices[:k])) + (f" = {M.fmt(run)}" if k else "")
        if kind == "comb" and k == r + 1:
            title = f"{M.fmt(M.prod_list(choices))} ÷ {r}! = {M.fmt(M.nCr(n, r))}  (order doesn't matter)"
        elif k == 0:
            title = "Fill each spot in turn"
        sc = go.Scatter(x=xs, y=[0] * r, mode="markers+text", text=txt,
                        marker=dict(symbol="square", size=46 if r <= 5 else 34, color=col, line=dict(color="white", width=2)),
                        textfont=dict(size=17 if r <= 5 else 13, color=tc, family=FONT), hoverinfo="skip")
        ann = [dict(x=(r - 1) / 2, y=0.62, text=f"<b>{title}</b>", showarrow=False, font=dict(size=14, color=INK, family=FONT))]
        ann += [dict(x=i, y=-0.55, text=f"spot {i + 1}", showarrow=False, font=dict(size=11, color=MUTED, family=FONT))
                for i in range(r)]
        return sc, ann

    first, ann = frame(r + (1 if kind == "comb" else 0))
    fig = go.Figure(data=[first])
    fig.update_layout(annotations=ann)
    last = r + 1 if kind == "comb" else r
    frames = []
    for k in range(last + 1):
        sc, an = frame(min(k, r) if not (kind == "comb" and k == r + 1) else k)
        if kind == "comb" and k == r + 1:
            sc = frame(r)[0]
        frames.append(go.Frame(data=[sc], layout=dict(annotations=an), name=str(k)))
    fig.frames = frames
    play_button(fig, "▶ Fill the spots", duration=650, transition=200, redraw=True)
    base_layout(fig, height=190)
    fig.update_layout(margin=dict(l=10, r=10, t=44, b=6))
    fig.update_xaxes(visible=False, range=[-0.7, max(r, 3) - 0.3])
    fig.update_yaxes(visible=False, range=[-0.85, 0.95])
    st.markdown("**Watch it:** the multiplication rule, one spot at a time")
    st.plotly_chart(fig, config=PLOTLY_CONFIG, key="cnt_slots")


def _steps(lines):
    for line in lines:
        st.latex(line)


@st.fragment
def counter_tab():
    heading("Counter", "Pick the kind of problem. Change the numbers and the answer, the working and real examples update.")
    mode = st.segmented_control("Kind of problem", list(MODES), format_func=MODES.get, default="Arrange",
                                key="cnt_mode", label_visibility="collapsed") or "Arrange"

    left, right = st.columns([1, 1.25], gap="large")
    st.session_state._slots = None
    with left:
        result = _inputs(mode)
        if mode in GUIDE_CELL:
            st.markdown("**Which formula?** Ask two questions: *does order matter?* and *can things repeat?*")
            _guide(mode)
    with right:
        label, value, sub, steps, preview = result
        answer(label, value, sub)
        with st.container(border=True, key="card_steps"):
            st.markdown("**How it's worked out**")
            _steps(steps)
        slots = st.session_state.get("_slots")
        if slots and 1 <= slots[2] <= 8:
            _slot_animation(*slots)
        if preview:
            items, total, caption = preview
            st.markdown(f"**See them:** {caption}")
            tiles(items, total)


def _inputs(mode):
    """Shows the inputs for a mode and returns (label, value, subtitle, latex steps, preview)."""
    if mode == "Arrange":
        st.caption("Example: 7 runners, how many ways can gold, silver and bronze be given out?")
        n, r = _nr(1000)
        if r > n:
            st.warning("r can't be bigger than n here. Turn on repeats if things can be reused.")
            r = n
        v = M.nPr(n, r)
        steps = [rf"^{{{n}}}P_{{{r}}}=\dfrac{{{n}!}}{{({n}-{r})!}}=\dfrac{{{n}!}}{{{n - r}!}}",
                 rf"={M.falling_product(n, r)}" if r else r"=1",
                 rf"={M.latex_num(v)}"]
        prev = (M.sample_list("perm", n, r), v, "each order counts as different.") if n <= 8 and r else None
        st.session_state._slots = ("perm", n, r)
        return "Arrangements", v, f"order matters, {r} of {n}", steps, prev

    if mode == "Choose":
        st.caption("Example: a class of 7, how many different 3-person teams?")
        n, r = _nr(1000)
        if r > n:
            st.warning("r can't be bigger than n.")
            r = n
        v = M.nCr(n, r)
        k = min(r, n - r)
        steps = [rf"^{{{n}}}C_{{{r}}}=\dfrac{{{n}!}}{{{r}!\,({n}-{r})!}}=\dfrac{{^{{{n}}}P_{{{r}}}}}{{{r}!}}"]
        if k != r:
            steps.append(rf"\text{{Same as }}\;^{{{n}}}C_{{{k}}}\;\text{{(choosing {k} to leave out)}}")
        if k <= 8:
            steps.append(rf"=\dfrac{{{M.falling_product(n, k) if k else 1}}}{{{M.falling_product(k, k) if k else 1}}}")
        steps.append(rf"={M.latex_num(v)}")
        prev = (M.sample_list("comb", n, r), v, "ABC and CBA are the same team, so it's listed once.") if n <= 10 and r else None
        st.session_state._slots = ("comb", n, r)
        sub = f"order doesn't matter, {r} of {n}: {M.fmt(M.nPr(n, r))} ÷ {r}! = {M.short(v)}" if r <= 12 else f"order doesn't matter, {r} of {n}"
        return "Selections", v, sub, steps, prev

    if mode == "ArrangeRep":
        st.caption("Example: a 4-digit PIN uses the digits 0–9 and digits can repeat.")
        c1, c2 = st.columns(2)
        n = int(c1.number_input("n (choices for each spot)", 1, 100, 10, key="ar_n"))
        r = int(c2.number_input("r (number of spots)", 0, 100, 4, key="ar_r"))
        v = n ** r
        steps = [rf"\underbrace{{{n}\times {n}\times\cdots\times {n}}}_{{{r}\text{{ spots}}}}={n}^{{{r}}}",
                 rf"={M.latex_num(v)}"]
        prev = (M.sample_list("perm_rep", n, r), v, "every spot has all choices again.") if n <= 6 and 0 < r <= 6 else None
        st.session_state._slots = ("rep", n, r)
        return "Arrangements", v, f"repeats allowed, {r} spots with {n} choices each", steps, prev

    if mode == "ChooseRep":
        st.caption("Example: 3 scoops of ice cream from 5 flavours, and you can pick a flavour twice.")
        c1, c2 = st.columns(2)
        n = int(c1.number_input("n (kinds)", 1, 200, 5, key="cr_n"))
        r = int(c2.number_input("r (how many you take)", 0, 200, 3, key="cr_r"))
        v = comb(n + r - 1, r)
        steps = [r"\text{Stars and bars: } r \text{ stars (items) and } n-1 \text{ bars (dividers)}",
                 rf"^{{n+r-1}}C_{{r}}=\;^{{{n + r - 1}}}C_{{{r}}}", rf"={M.latex_num(v)}"]
        prev = (M.sample_list("comb_rep", n, r), v, "AAB means two of A and one of B.") if n <= 8 and 0 < r <= 6 else None
        return "Selections", v, f"repeats allowed, take {r} from {n} kinds", steps, prev

    if mode == "Circle":
        st.caption("Example: seat 6 friends around a round table. Turning everyone one seat round changes nothing.")
        c1, c2 = st.columns(2)
        n = int(c1.number_input("People / beads", 1, 200, 6, key="ci_n"))
        flip = c2.toggle("It's a necklace (can flip over)", key="ci_flip")
        if n < 3:
            v = 1
            steps = [r"\text{With 1 or 2 there's only one way to sit in a circle.}", "=1"]
        else:
            base = factorial(n - 1)
            v = base // 2 if flip else base
            steps = [rf"\text{{Fix one person, arrange the rest: }}({n}-1)!={n - 1}!={M.latex_num(base)}"]
            if flip:
                steps.append(rf"\text{{Clockwise and anticlockwise look the same: }}\dfrac{{{n - 1}!}}{{2}}={M.latex_num(v)}")
        prev = None
        if 3 <= n <= 6:
            seen, out = set(), []
            for p in permutations(M.LABELS[:n]):
                if p[0] != "A":
                    continue
                key = min("".join(p), "".join((p[0],) + p[:0:-1])) if flip else "".join(p)
                if key not in seen:
                    seen.add(key)
                    out.append("".join(p))
            prev = (out, v, "read each one round the table, starting with A in the fixed seat.")
        return "Circular arrangements", v, "necklace" if flip else "round table", steps, prev

    if mode == "Identical":
        st.caption("Example: arrange 3 red, 2 blue and 1 green ball in a row. Balls of the same colour look the same.")
        txt = st.text_input("How many of each kind? (separate with commas)", "3, 2, 1", key="id_counts")
        try:
            counts = [int(x) for x in txt.replace(" ", "").split(",") if x]
            assert counts and all(0 < c <= 60 for c in counts) and len(counts) <= 12
        except (ValueError, AssertionError):
            st.error("Type whole numbers between 1 and 60, like 3, 2, 1.")
            counts = [3, 2, 1]
        total = sum(counts)
        v = M.multinomial(counts)
        bottom = r"\,".join(f"{c}!" for c in counts)
        steps = [rf"\dfrac{{({'+'.join(map(str, counts))})!}}{{{bottom}}}=\dfrac{{{total}!}}{{{bottom}}}",
                 rf"={M.latex_num(v)}"]
        prev = None
        if total <= 8:
            word = "".join(M.LABELS[i] * c for i, c in enumerate(counts))
            prev = (sorted({"".join(p) for p in permutations(word)})[:60], v, "swapping two identical letters gives nothing new.")
        return "Arrangements", v, f"{total} items, {len(counts)} kinds", steps, prev

    if mode == "Derange":
        st.caption("Example: n people put their hats in a pile and each takes one back at random. How many ways can nobody get their own?")
        n = int(st.number_input("n (people)", 1, 200, 4, key="de_n"))
        v = M.derangement(n)
        steps = [r"D_n = n!\left(1-\tfrac{1}{1!}+\tfrac{1}{2!}-\tfrac{1}{3!}+\cdots+\tfrac{(-1)^n}{n!}\right)",
                 r"\text{or step by step: } D_n=(n-1)\,(D_{n-1}+D_{n-2}),\; D_1=0,\;D_2=1",
                 rf"D_{{{n}}}={M.latex_num(v)}"]
        if n >= 1:
            steps.append(rf"\text{{Chance by luck}}=\dfrac{{D_{{{n}}}}}{{{n}!}}\approx {v / factorial(n):.4f}\;\;(\to 1/e\approx 0.3679)")
        prev = None
        if 2 <= n <= 5:
            out = ["".join(p) for p in permutations(M.LABELS[:n]) if all(p[i] != M.LABELS[i] for i in range(n))]
            prev = (out, v, "A isn't first, B isn't second, and so on.")
        return "Derangements", v, f"{n} people, nobody gets their own", steps, prev

    # ---------- Sharing out: the "balls into boxes" family ----------
    st.caption("Example: share 5 sweets between 3 children. Are the sweets different? Are the children? Can someone get none?")
    c1, c2 = st.columns(2)
    n = int(c1.number_input("Balls (things)", 0, 60, 5, key="sh_n"))
    k = int(c2.number_input("Boxes (people)", 1, 60, 3, key="sh_k"))
    c3, c4 = st.columns(2)
    balls_diff = c3.radio("Balls are", ["different", "identical"], horizontal=True, key="sh_b") == "different"
    boxes_diff = c4.radio("Boxes are", ["different", "identical"], horizontal=True, key="sh_x") == "different"
    empty_ok = st.toggle("Boxes can be left empty", True, key="sh_e")
    if balls_diff and boxes_diff:
        if empty_ok:
            v = k ** n
            steps = [rf"\text{{Each ball picks a box: }}{k}^{{{n}}}", rf"={M.latex_num(v)}"]
        else:
            v = factorial(k) * M.stirling2(n, k)
            steps = [rf"k!\,S(n,k)={k}!\times S({n},{k})", rf"={k}!\times {M.latex_num(M.stirling2(n, k))}={M.latex_num(v)}",
                     r"S(n,k)\text{ splits the balls into } k \text{ groups; } k! \text{ hands the groups to boxes.}"]
    elif not balls_diff and boxes_diff:
        if empty_ok:
            v = comb(n + k - 1, k - 1)
            steps = [rf"\text{{Stars and bars: }}^{{n+k-1}}C_{{k-1}}=\;^{{{n + k - 1}}}C_{{{k - 1}}}", rf"={M.latex_num(v)}"]
        else:
            v = comb(n - 1, k - 1) if n >= k else 0
            steps = [rf"\text{{Give everyone 1 first, then share the rest: }}^{{n-1}}C_{{k-1}}=\;^{{{max(n - 1, 0)}}}C_{{{k - 1}}}",
                     rf"={M.latex_num(v)}"]
    elif balls_diff and not boxes_diff:
        if empty_ok:
            v = sum(M.stirling2(n, j) for j in range(0, k + 1))
            steps = [rf"\sum_{{j=0}}^{{{k}}} S({n},j)\;\text{{(groups, up to {k} of them)}}", rf"={M.latex_num(v)}"]
        else:
            v = M.stirling2(n, k)
            steps = [rf"S({n},{k})\;\text{{(Stirling number: split {n} things into {k} groups)}}", rf"={M.latex_num(v)}"]
    else:
        if empty_ok:
            v = M.partitions_at_most(n, k)
            steps = [rf"\text{{Ways to write {n} as a sum of at most {k} parts}}", rf"={M.latex_num(v)}"]
        else:
            v = M.partitions_exactly(n, k)
            steps = [rf"\text{{Ways to write {n} as a sum of exactly {k} parts}}", rf"={M.latex_num(v)}"]
    sub = f"{n} {'different' if balls_diff else 'identical'} balls → {k} {'different' if boxes_diff else 'identical'} boxes, " \
          f"{'empty allowed' if empty_ok else 'none empty'}"
    if not balls_diff and boxes_diff and k <= 4 and 0 < n <= 8:
        out = []

        def gen(left, boxes, cur):
            if boxes == 1:
                out.append(cur + [left])
                return
            for i in range(left + 1):
                gen(left - i, boxes - 1, cur + [i])
        gen(n, k, [])
        out = [o for o in out if empty_ok or min(o) > 0]
        note("Each line shows how many balls go in each box: " + " &nbsp; ".join("(" + ", ".join(map(str, o)) + ")" for o in out[:40])
             + (f" … and {len(out) - 40} more" if len(out) > 40 else ""))
    return "Ways to share", v, sub, steps, None
