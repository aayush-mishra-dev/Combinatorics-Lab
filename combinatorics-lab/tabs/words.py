"""🔤 Words: arrangements of a word's letters, with conditions, and its dictionary rank."""
from collections import Counter
from itertools import permutations

import plotly.graph_objects as go
import streamlit as st

from core import mathx as M
from core.settings import PLOTLY_CONFIG, VIOLET, TEAL, base_layout
from core.ui import answer, heading, md, note, tiles


def _frac(top, c):
    """n! over the repeated letters' factorials, or just n! when nothing repeats."""
    bottom = _counts_latex(c)
    return top if bottom == "1" else rf"\dfrac{{{top}}}{{{bottom}}}"


def _counts_latex(c):
    rep = [f"{v}!" for v in c.values() if v > 1]
    return r"\,".join(rep) if rep else "1"


@st.fragment
def words_tab():
    heading("Word arrangements", "Type any word. See how many ways its letters can be arranged, with or without conditions, "
                                 "and where it comes in the dictionary of its own arrangements.")
    st.session_state.setdefault("w_word", "ALLAHABAD")
    picks = ["ALLAHABAD", "MISSISSIPPI", "MOTHER", "BANANA", "EXAMINATION", "COMBINATION"]

    def pick():
        if st.session_state.get("w_pick"):
            st.session_state.w_word = st.session_state.w_pick
    st.pills("Try one", picks, key="w_pick", on_change=pick)
    raw = st.text_input("Word", key="w_word", max_chars=20)
    word = M.clean_word(raw)
    if not word:
        st.info("Type a word made of letters.")
        return
    if len(word) > 20:
        word = word[:20]
    c = Counter(word)
    total = M.word_arrangements(word)
    tiles([word])

    left, right = st.columns([1, 1.2], gap="large")
    with left:
        answer("Arrangements", total, f"{len(word)} letters, {len(c)} different")
        st.latex(_frac(f"{len(word)}!", c) + f"={M.latex_num(total)}")
        rep = ", ".join(f"{k}×{v}" for k, v in sorted(c.items()) if v > 1)
        st.caption(("Repeated letters: " + rep + ". Swapping two identical letters doesn't make a new word, so we divide by those factorials.")
                   if rep else "No letter repeats, so it's simply n!.")
        fig = go.Figure(go.Bar(x=sorted(c), y=[c[k] for k in sorted(c)],
                               marker_color=[TEAL if k in M.VOWELS else VIOLET for k in sorted(c)],
                               hovertemplate="%{x}: %{y}<extra></extra>"))
        base_layout(fig, height=210, title=dict(text="Letters (vowels in green)", font=dict(size=13)))
        fig.update_yaxes(dtick=1)
        st.plotly_chart(fig, config=PLOTLY_CONFIG, key="w_bar")

    with right:
        with st.container(border=True, key="card_cond"):
            st.markdown("**With conditions**")
            vow = [ch for ch in word if ch in M.VOWELS]
            con = [ch for ch in word if ch not in M.VOWELS]
            vt = M.vowels_together(word)
            na = M.no_two_vowels_adjacent(word)
            if len(vow) >= 2 and con:
                st.markdown(f"**All vowels together:** `{M.fmt(vt)}`")
                cv, vv = Counter(con), Counter(vow)
                st.latex(rf"\underbrace{{{_frac(f'({len(con)}+1)!', cv)}}}_{{\text{{vowel block + consonants}}}}"
                         rf"\times\underbrace{{{_frac(f'{len(vow)}!', vv)}}}_{{\text{{inside the block}}}}={M.latex_num(vt)}")
                st.markdown(f"**Vowels not all together:** {M.fmt(total)} − {M.fmt(vt)} = `{M.fmt(total - vt)}`")
                st.markdown(f"**No two vowels side by side:** `{M.fmt(na)}`")
                gaps = len(con) + 1
                st.latex(_frac(f"{len(con)}!", cv) + rf"\times\binom{{{gaps}}}{{{len(vow)}}}\times"
                         + _frac(f"{len(vow)}!", vv) + f"={M.latex_num(na)}")
                st.caption(f"Arrange the consonants first, which leaves {gaps} gaps around them. Pick {len(vow)} gaps for the vowels.")
            else:
                st.caption("Vowel conditions need at least two vowels and one consonant.")
            first = st.selectbox("Starts with", sorted(c), key="w_first")
            st.markdown(f"**Starts with {first}:** `{M.fmt(M.arrangements_starting_with(word, first))}` "
                        f"(fix {first} first, arrange the other {len(word) - 1})")

    st.divider()
    heading("Dictionary rank", "List every arrangement in alphabetical order. Where does the word itself land?")
    rank, steps = M.dictionary_rank(word)
    a, b = st.columns([1, 1.4], gap="large")
    with a:
        answer("Rank", rank, f"out of {M.fmt(total)} arrangements")
        k = st.number_input("Or find the word at position", 1, min(total, 2**53 - 1), 1, key=f"w_k_{word}")
        md(f"Arrangement #{M.fmt(int(k))} is <code style='font-size:1.1rem'>{M.word_at_rank(word, int(k))}</code>")
    with b:
        rows = []
        for s in steps:
            if s["count"]:
                rows.append(f"| {s['pos']} | **{s['letter']}** | {', '.join(s['smaller'])} | {M.fmt(s['count'])} |")
        if rows:
            st.markdown("| Place | Letter | Smaller letters still free | Words starting that way first |\n|---|---|---|---|\n" + "\n".join(rows))
        st.caption(f"At each place, count the words that would come earlier because a smaller free letter sits there. "
                   f"Add them up and add 1 for the word itself: {' + '.join(M.fmt(s['count']) for s in steps if s['count']) or '0'} + 1 = {M.fmt(rank)}.")

    if total <= 5040:
        st.markdown("**First arrangements in dictionary order**")
        listing = sorted({"".join(p) for p in permutations(word)}) if len(word) <= 9 else []
        if listing:
            tiles(listing[:40], total, cap=40)
    elif len(word) > 1:
        note(f"{M.fmt(total)} arrangements is too many to list, but the numbers above are exact.")

