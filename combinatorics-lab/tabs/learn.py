"""📘 Learn: the formulas, when to use each one, and the classic traps."""
import streamlit as st

from core.settings import SERIES
from core.ui import heading, md

FORMULAS = [
    ("Multiplication rule", r"m \times n", "Two choices made one after another: multiply. (Either-or choices: add.)"),
    ("Factorial", r"n! = n\times(n-1)\times\cdots\times 2\times 1,\quad 0!=1", "Ways to line up n different things."),
    ("Permutations", r"^nP_r=\dfrac{n!}{(n-r)!}", "Arrange r of n different things, order matters, no repeats."),
    ("Combinations", r"^nC_r=\dbinom{n}{r}=\dfrac{n!}{r!\,(n-r)!}", "Choose r of n, order doesn't matter."),
    ("Link between them", r"^nP_r = r!\times\,^nC_r", "Choose the group, then arrange it."),
    ("With repetition", r"n^r \quad\text{and}\quad ^{n+r-1}C_r", "Arrange with repeats / choose with repeats (stars and bars)."),
    ("Identical items", r"\dfrac{n!}{p!\,q!\,r!\cdots}", "n things where p are alike, q are alike, and so on."),
    ("Circular", r"(n-1)!\quad\text{and}\quad\dfrac{(n-1)!}{2}", "Round table / necklace that can be flipped."),
    ("Pascal's rule", r"\binom{n}{r}+\binom{n}{r-1}=\binom{n+1}{r}", "How Pascal's triangle is built."),
    ("Symmetry", r"\binom{n}{r}=\binom{n}{n-r}", "Choosing who's in = choosing who's out."),
    ("Binomial theorem", r"(a+b)^n=\sum_{r=0}^{n}\binom{n}{r}a^{n-r}b^{r}", "n + 1 terms; general term T(r+1)."),
    ("General term", r"T_{r+1}=\binom{n}{r}a^{n-r}b^{r}", "Use it to find a particular term or coefficient."),
    ("Middle term", r"n \text{ even: } T_{\frac n2+1}\qquad n\text{ odd: }T_{\frac{n+1}{2}},\;T_{\frac{n+3}{2}}", "Has the biggest binomial coefficient."),
    ("Derangements", r"D_n=n!\sum_{k=0}^{n}\dfrac{(-1)^k}{k!}\approx\dfrac{n!}{e}", "Nothing ends up in its own place."),
]

TRAPS = [
    ("Order or not?", "A <b>team</b>, <b>hand of cards</b> or <b>committee</b> has no order → combinations. "
                      "A <b>race result</b>, <b>password</b> or <b>seating</b> does → permutations."),
    ("\"At least one\"", "Count everything, then subtract the cases with <b>none</b>. Picking \"one woman first, then anyone\" counts some groups twice."),
    ("Numbers can't start with 0", "When forming numbers from digits that include 0, remove the arrangements that start with 0."),
    ("Together / apart", "<b>Together:</b> glue them into one block and remember they can swap inside. "
                         "<b>Never side by side:</b> place the others first and drop them into the gaps."),
    ("Round tables", "Fix one person to stop the circle spinning, so it's (n−1)!, not n!. Halve it only if flipping over looks the same (necklaces, garlands)."),
    ("Who chooses whom?", "r letters into n boxes is nʳ, because every <b>letter</b> picks a box. Ask \"which side makes the choices?\""),
    ("Term vs coefficient", "T(r+1) is the (r+1)-th term, so the 5th term uses r = 4. The coefficient includes any numbers inside the bracket, like the 2ʳ in (1+2x)ⁿ."),
]

TIPS = [
    "If a question feels hard, count the opposite and subtract.",
    "Small cases first: try n = 3 by hand and check your formula matches.",
    "ⁿC₀ = ⁿCₙ = 1 and ⁿC₁ = n. Use them to sanity-check answers.",
    "C(n, r) is biggest when r is n/2. That's the middle of Pascal's row.",
    "Choosing r to keep is choosing n − r to throw away: C(100, 98) = C(100, 2) = 4950.",
]


@st.fragment
def learn_tab():
    heading("Learn", "Everything on one page. Each formula comes with the situation it's for.")
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        st.markdown("#### Formula sheet")
        for i, (title, tex, desc) in enumerate(FORMULAS):
            with st.container(border=True, key=f"card_formula{i}"):
                st.markdown(f"**{title}**")
                st.latex(tex)
                st.caption(desc)
    with right:
        st.markdown("#### Which one do I use?")
        md("""
<div class="cl-steps">
<b>1.</b> Are you <b>arranging</b> (order matters) or <b>choosing</b> (it doesn't)?<br>
<b>2.</b> Can a thing be <b>used again</b>?<br>
<b>3.</b> Are some things <b>identical</b>? Divide by their factorials.<br>
<b>4.</b> Is it a <b>circle</b>? Fix one and use (n−1)!.<br>
<b>5.</b> Is there a <b>condition</b>? Glue, gap, or subtract the opposite.
</div>""")
        st.markdown("#### Classic traps")
        for i, (t, d) in enumerate(TRAPS):
            md(f'<div class="cl-formula" style="border-left-color:{SERIES[i % 4]}"><div class="t">{t}</div><div class="d">{d}</div></div>')
        st.markdown("#### Quick tips")
        for tip in TIPS:
            st.markdown(f"- {tip}")
