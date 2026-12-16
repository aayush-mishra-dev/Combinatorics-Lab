"""🎮 Quiz & Games: an endless quiz that adapts to you, and 30 challenge levels with stars."""
import random
from math import comb, factorial, perm

import streamlit as st

from core import mathx as M
from core.ui import heading, md, note

TOPICS = {
    "fpc": "Counting rule",
    "perm": "Permutations",
    "comb": "Combinations",
    "rep": "Repetition",
    "circ": "Circular",
    "word": "Words",
    "bin": "Binomial",
    "dist": "Sharing & derangements",
}

WORDS_EASY = ["APPLE", "SCHOOL", "GARDEN", "PLANET", "ORANGE", "LITTLE"]
WORDS_HARD = ["BANANA", "LETTER", "COFFEE", "PEPPER", "MISSISSIPPI", "ALLAHABAD", "ASSASSINATION", "STATISTICS"]


# ------------------------------------------------------------ generators
def q_fpc(L, R):
    if L == 1:
        a, b, c = R.randint(2, 6), R.randint(2, 6), R.randint(2, 5)
        return (f"A café offers {a} starters, {b} mains and {c} desserts. How many different 3-course meals can you order?",
                a * b * c, [a + b + c, a * b + c, (a + b) * c, a * b * c * 2],
                f"One choice from each course: {a} × {b} × {c} = {a * b * c}. When choices happen one *after* another, multiply.")
    if L == 2:
        m = R.randint(4, 9)
        return (f"A coin is tossed {m} times and then a die is rolled. How many outcomes are possible?",
                2 ** m * 6, [2 * m * 6, 2 ** m + 6, 6 ** m * 2, 2 ** m],
                f"Each toss has 2 outcomes and the die has 6: 2^{m} × 6 = {2 ** m * 6}.")
    return ("How many 4-digit numbers have no repeated digit?", 4536, [5040, 6561, 9000, 4032],
            "First digit can't be 0: 9 ways. Then 9, 8, 7 for the rest (0 is allowed now): 9 × 9 × 8 × 7 = 4536.")


def q_perm(L, R):
    if L == 1:
        n, r = R.randint(5, 10), R.randint(2, 4)
        return (f"{n} students, {r} chairs in a row. In how many ways can the chairs be filled?",
                perm(n, r), [comb(n, r), n ** r, factorial(r), perm(n, r - 1)],
                f"Order matters (who sits where): ⁿPᵣ = {M.falling_product(n, r).replace(chr(92) + 'times', '×')} = {perm(n, r)}.")
    n = R.randint(5, 8)
    together = 2 * factorial(n - 1)
    if L == 2:
        return (f"{n} people stand in a line. In how many ways can they stand if two friends insist on standing together?",
                together, [factorial(n - 1), factorial(n) - together, 2 * factorial(n), factorial(n - 2) * 2],
                f"Glue the two friends into one block: ({n}−1)! = {factorial(n - 1)} lines, and the pair can swap: × 2 = {together}.")
    return (f"{n} people stand in a line. In how many ways can they stand if two of them refuse to stand next to each other?",
            factorial(n) - together, [together, factorial(n) - factorial(n - 1), factorial(n - 2) * perm(n - 1, 2), factorial(n)],
            f"All lines minus lines where they're together: {n}! − 2·({n}−1)! = {factorial(n)} − {together} = {factorial(n) - together}.")


def q_comb(L, R):
    if L == 1:
        n, r = R.randint(6, 12), R.randint(2, 4)
        return (f"How many ways can a team of {r} be picked from {n} players?", comb(n, r),
                [perm(n, r), n ** r, comb(n, r - 1), comb(n + 1, r)],
                f"A team has no order: ⁿCᵣ = C({n},{r}) = {comb(n, r)}.")
    if L == 2:
        Mm, W, a, b = R.randint(5, 8), R.randint(4, 6), R.randint(2, 3), 2
        ans = comb(Mm, a) * comb(W, b)
        return (f"A committee needs {a} men from {Mm} and {b} women from {W}. How many committees are possible?", ans,
                [comb(Mm + W, a + b), comb(Mm, a) + comb(W, b), perm(Mm, a) * perm(W, b), comb(Mm, b) * comb(W, a)],
                f"Choose the men and the women separately, then multiply: C({Mm},{a}) × C({W},{b}) = {comb(Mm, a)} × {comb(W, b)} = {ans}.")
    Mm, W, r = R.randint(5, 7), R.randint(3, 5), R.randint(3, 4)
    ans = comb(Mm + W, r) - comb(Mm, r)
    return (f"From {Mm} men and {W} women, a group of {r} is chosen with at least one woman. How many groups?", ans,
            [W * comb(Mm + W - 1, r - 1), comb(Mm + W, r), comb(W, 1) * comb(Mm, r - 1), comb(Mm + W, r) - comb(W, r)],
            f"Easier backwards: all groups minus groups with no women. C({Mm + W},{r}) − C({Mm},{r}) = {comb(Mm + W, r)} − {comb(Mm, r)} = {ans}.")


def q_rep(L, R):
    if L == 1:
        k = R.randint(3, 6)
        return (f"How many {k}-digit PINs are there if digits may repeat (0000 counts)?", 10 ** k,
                [perm(10, k), 9 * 10 ** (k - 1), k ** 10, comb(10 + k - 1, k)],
                f"10 choices for each of the {k} spots: 10^{k} = {10 ** k}.")
    if L == 2:
        k = R.randint(3, 4)
        return (f"A code uses {k} different capital letters (A–Z), no letter used twice. How many codes?", perm(26, k),
                [26 ** k, comb(26, k), perm(26, k - 1), 25 ** k],
                f"26 choices, then 25, then 24…: ²⁶P{k} = {perm(26, k)}.")
    r, n = R.randint(3, 6), R.randint(3, 5)
    return (f"{r} different letters are posted into {n} letterboxes (a box can take many). In how many ways?", n ** r,
            [r ** n, perm(n, r) if r <= n else comb(n + r - 1, r), comb(n + r - 1, r), n * r],
            f"Each letter picks one of {n} boxes on its own: {n}^{r} = {n ** r}. (Not {r}^{n}: it's the letters that choose.)")


def q_circ(L, R):
    n = R.randint(5, 9)
    if L == 1:
        return (f"In how many ways can {n} people sit around a round table?", factorial(n - 1),
                [factorial(n), factorial(n - 1) // 2, n, factorial(n - 2)],
                f"Fix one person to remove the turning, then arrange the rest: ({n}−1)! = {factorial(n - 1)}.")
    if L == 2:
        return (f"How many different necklaces can be made from {n} different beads?", factorial(n - 1) // 2,
                [factorial(n - 1), factorial(n) // 2, factorial(n), factorial(n - 2)],
                f"Round table count ({n}−1)!, halved because a necklace can be flipped over: {factorial(n - 1)}/2 = {factorial(n - 1) // 2}.")
    return (f"{n} people sit at a round table. In how many ways if two particular people must sit together?",
            2 * factorial(n - 2), [factorial(n - 2), 2 * factorial(n - 1), factorial(n - 1) - 2 * factorial(n - 2), factorial(n - 1)],
            f"Treat the pair as one person: ({n}−1 −1)! = {factorial(n - 2)} round-table seatings, × 2 for the pair's order = {2 * factorial(n - 2)}.")


def q_word(L, R):
    if L == 3:
        w = R.choice(["ORANGE", "EDUCATION", "DAUGHTER", "SEQUOIA", "ARTICLE"])
        ans = M.vowels_together(w)
        n = len(w)
        return (f"In how many arrangements of <b>{w}</b> do all the vowels come together?", ans,
                [factorial(n) - ans, M.word_arrangements(w), ans // 2, M.no_two_vowels_adjacent(w) or ans * 2],
                f"Glue the vowels into one block, arrange the block with the consonants, then arrange inside the block: {ans}.")
    w = R.choice(WORDS_EASY if L == 1 else WORDS_HARD)
    ans = M.word_arrangements(w)
    from collections import Counter
    c = Counter(w)
    reps = ", ".join(f"{k}:{v}" for k, v in c.items() if v > 1)
    return (f"How many different arrangements of the letters of <b>{w}</b> are there?", ans,
            [factorial(len(w)), ans * 2, ans // 2 if ans % 2 == 0 else ans + 1, factorial(len(w) - 1)],
            f"{len(w)}! divided by the factorials of the repeats ({reps or 'none'}): {ans}.")


def q_bin(L, R):
    n = R.randint(5, 12)
    if L == 1:
        return (f"How many terms are in the expansion of (a + b)^{n}?", n + 1, [n, n + 2, 2 * n, n - 1],
                f"Powers of b run from 0 up to {n}: that's {n} + 1 = {n + 1} terms.")
    k = R.randint(2, min(5, n - 1))
    if L == 2:
        return (f"What is the coefficient of x^{k} in (1 + x)^{n}?", comb(n, k),
                [comb(n, k - 1), perm(n, k), comb(n - 1, k), n * k],
                f"T(r+1) = C({n},r)·x^r, so take r = {k}: C({n},{k}) = {comb(n, k)}.")
    return (f"What is the coefficient of x^{k} in (1 + 2x)^{n}?", comb(n, k) * 2 ** k,
            [comb(n, k), comb(n, k) * 2, 2 ** k, comb(n, k) * k * 2],
            f"T(r+1) = C({n},r)·(2x)^r, so the coefficient is C({n},{k})·2^{k} = {comb(n, k)} × {2 ** k} = {comb(n, k) * 2 ** k}.")


def q_dist(L, R):
    if L in (1, 2):
        n, k = R.randint(6, 12), R.randint(3, 4)
        if L == 1:
            ans = comb(n + k - 1, k - 1)
            return (f"{n} identical sweets are shared among {k} children. Some may get none. How many ways?", ans,
                    [k ** n, comb(n - 1, k - 1), comb(n + k, k), comb(n, k)],
                    f"Stars and bars: {n} stars and {k}−1 bars, so C({n + k - 1},{k - 1}) = {ans}.")
        ans = comb(n - 1, k - 1)
        return (f"{n} identical sweets are shared among {k} children so that everyone gets at least one. How many ways?", ans,
                [comb(n + k - 1, k - 1), comb(n, k), k ** (n - k), comb(n - 1, k)],
                f"Hand out one each first, then share the remaining {n - k}: C({n - 1},{k - 1}) = {ans}.")
    n = R.randint(4, 6)
    return (f"{n} letters are put into {n} addressed envelopes at random. In how many ways does every letter go in a wrong envelope?",
            M.derangement(n), [factorial(n) - 1, factorial(n - 1), M.derangement(n - 1), factorial(n) - n],
            f"That's a derangement: D_{n} = {M.derangement(n)}. (D₃=2, D₄=9, D₅=44, D₆=265.)")


GEN = {"fpc": q_fpc, "perm": q_perm, "comb": q_comb, "rep": q_rep, "circ": q_circ, "word": q_word, "bin": q_bin, "dist": q_dist}


def make_question(topics, level, seed):
    R = random.Random(seed)
    topic = R.choice(topics)
    text, ans, wrong, why = GEN[topic](level, R)
    opts = []
    for v in wrong:
        if v != ans and v > 0 and v not in opts:
            opts.append(v)
    opts = opts[:3]
    bump = 1
    while len(opts) < 3:
        cand = ans + bump * (1 if R.random() < .5 else -1) * max(1, ans // 10)
        if cand > 0 and cand != ans and cand not in opts:
            opts.append(cand)
        bump += 1
    opts.append(ans)
    R.shuffle(opts)
    return {"topic": topic, "text": text, "answer": ans, "options": opts, "why": why}


# ----------------------------------------------------------------- quiz
def _quiz():
    S = st.session_state
    S.setdefault("qz_level", 1)
    S.setdefault("qz_streak", 0)
    S.setdefault("qz_right", 0)
    S.setdefault("qz_done", 0)
    S.setdefault("qz_best", 0)
    S.setdefault("qz_run", 0)
    S.setdefault("qz_seed", random.randrange(10 ** 9))
    S.setdefault("qz_chosen", None)
    S.setdefault("qz_topic_stats", {})

    heading("Quiz", "Endless questions. Get two in a row and they get harder; miss one and they ease off.")
    topics = st.pills("Topics", list(TOPICS), format_func=TOPICS.get, selection_mode="multi", default=list(TOPICS),
                      key="qz_topics") or list(TOPICS)
    q = make_question(sorted(topics), S.qz_level, S.qz_seed)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Score", f"{S.qz_right}/{S.qz_done}")
    c2.metric("Streak", S.qz_run)
    c3.metric("Best streak", S.qz_best)
    c4.metric("Difficulty", "●" * S.qz_level + "○" * (3 - S.qz_level))

    with st.container(border=True, key="card_quiz"):
        md(f'<div class="cl-kicker">{TOPICS[q["topic"]]}</div>')
        md(f'<div style="font-size:1.15rem;font-weight:700;margin:8px 0 10px">{q["text"]}</div>')
        chosen = S.qz_chosen
        cols = st.columns(2)
        for i, opt in enumerate(q["options"]):
            label = M.fmt(opt)
            if chosen is not None:
                if opt == q["answer"]:
                    label = "✓ " + label
                elif opt == chosen:
                    label = "✗ " + label
            if cols[i % 2].button(label, key=f"qz_opt_{S.qz_seed}_{i}", use_container_width=True, disabled=chosen is not None):
                S.qz_chosen = opt
                right = opt == q["answer"]
                S.qz_done += 1
                ts = S.qz_topic_stats.setdefault(q["topic"], [0, 0])
                ts[1] += 1
                if right:
                    ts[0] += 1
                    S.qz_right += 1
                    S.qz_run += 1
                    S.qz_best = max(S.qz_best, S.qz_run)
                    S.qz_streak += 1
                    if S.qz_streak >= 2 and S.qz_level < 3:
                        S.qz_level += 1
                        S.qz_streak = 0
                else:
                    S.qz_run = 0
                    S.qz_streak = 0
                    S.qz_level = max(1, S.qz_level - 1)
                st.rerun(scope="fragment")
        if chosen is not None:
            if chosen == q["answer"]:
                note("<b>Correct!</b> " + q["why"], "good")
            else:
                note(f"<b>Not quite.</b> The answer is {M.fmt(q['answer'])}. " + q["why"], "bad")
            if st.button("Next question", type="primary", key=f"qz_next_{S.qz_seed}"):
                S.qz_seed = random.randrange(10 ** 9)
                S.qz_chosen = None
                st.rerun(scope="fragment")

    if S.qz_topic_stats:
        st.caption("Your topics so far: " + ", ".join(
            f"{TOPICS[t]} {r}/{n}" for t, (r, n) in sorted(S.qz_topic_stats.items())))


# ----------------------------------------------------------- challenges
LEVELS = [
    ("Outfit maker", "You own 4 shirts and 3 pairs of trousers. How many different outfits can you wear?", 4 * 3,
     "Each shirt goes with each pair of trousers.", "4 × 3 = 12, by the multiplication rule."),
    ("Bookshelf", "In how many orders can 5 different books stand on a shelf?", factorial(5),
     "5 choices for the first spot, then 4…", "5! = 120."),
    ("Podium", "8 runners race. In how many ways can gold, silver and bronze be awarded?", perm(8, 3),
     "Order matters: gold is not the same as bronze.", "⁸P₃ = 8 × 7 × 6 = 336."),
    ("Pizza toppings", "Choose 2 toppings from 6. How many different pizzas?", comb(6, 2),
     "Ham-and-olive is the same as olive-and-ham.", "C(6,2) = 15."),
    ("Handshakes", "10 people each shake hands once with everyone else. How many handshakes?", comb(10, 2),
     "A handshake is a pair of people.", "C(10,2) = 45."),
    ("Lock code", "A lock has 3 dials, each 0–9. How many codes?", 1000,
     "Repeats are allowed.", "10 × 10 × 10 = 1000."),
    ("Palindrome", "How many arrangements of the letters of LEVEL are there?", M.word_arrangements("LEVEL"),
     "L and E each appear twice.", "5!/(2!·2!) = 30."),
    ("Diagonals", "How many diagonals does an octagon (8 sides) have?", comb(8, 2) - 8,
     "Join any two corners, then remove the sides.", "C(8,2) − 8 = 28 − 8 = 20."),
    ("Dinner party", "In how many ways can 7 people sit around a round table?", factorial(6),
     "Turning everyone round one seat doesn't count as new.", "(7−1)! = 720."),
    ("Subsets", "How many subsets does a set with 6 elements have (including the empty set)?", 2 ** 6,
     "Each element is either in or out.", "2⁶ = 64."),
    ("No repeats", "How many 4-digit numbers have all different digits?", 4536,
     "The first digit can't be 0.", "9 × 9 × 8 × 7 = 4536."),
    ("Banana", "How many arrangements of the letters of BANANA?", M.word_arrangements("BANANA"),
     "Three A's and two N's.", "6!/(3!·2!) = 60."),
    ("Committee", "Pick 3 men from 6 and 2 women from 5. How many committees?", comb(6, 3) * comb(5, 2),
     "Choose each group separately, then multiply.", "C(6,3) × C(5,2) = 20 × 10 = 200."),
    ("Triangles", "10 points, no three in a straight line. How many triangles can be drawn?", comb(10, 3),
     "Any 3 points make a triangle.", "C(10,3) = 120."),
    ("City blocks", "Walk 5 blocks east and 3 blocks north, never going back. How many routes?", comb(8, 3),
     "Choose which 3 of the 8 steps go north.", "C(8,3) = 56. Try it in Visualiser › Grid paths."),
    ("Chocolates", "Share 10 identical chocolates among 4 kids (some may get none). How many ways?", comb(13, 3),
     "Stars and bars: 10 stars, 3 bars.", "C(13,3) = 286."),
    ("Fair share", "Share 10 identical chocolates among 4 kids so each gets at least one. How many ways?", comb(9, 3),
     "Give everyone one first.", "C(9,3) = 84."),
    ("Expansion", "How many terms are in the expansion of (x + y)²⁰?", 21,
     "Powers of y go from 0 to 20.", "20 + 1 = 21."),
    ("Coefficient", "What is the coefficient of x³ in (1 + x)⁷?", comb(7, 3),
     "Row 7 of Pascal's triangle.", "C(7,3) = 35."),
    ("Wrong envelopes", "5 letters go into 5 addressed envelopes at random. In how many ways is every letter wrong?", M.derangement(5),
     "This is a derangement, D₅.", "D₅ = 44."),
    ("Mississippi", "How many arrangements of MISSISSIPPI?", M.word_arrangements("MISSISSIPPI"),
     "1 M, 4 I, 4 S, 2 P.", "11!/(4!·4!·2!) = 34650."),
    ("Best friends", "6 people stand in a row, and A and B must stand together. How many ways?", 2 * factorial(5),
     "Glue A and B together.", "5! × 2 = 240."),
    ("At least one", "Choose 4 people from 5 men and 4 women with at least one woman. How many ways?", comb(9, 4) - comb(5, 4),
     "Count all groups, subtract the all-men groups.", "C(9,4) − C(5,4) = 126 − 5 = 121."),
    ("Necklace", "How many necklaces can be made with 8 different beads?", factorial(7) // 2,
     "Round, and it can be flipped.", "7!/2 = 2520."),
    ("Straight lines", "12 points, of which exactly 5 lie on one line (no other 3 in a line). How many lines?", comb(12, 2) - comb(5, 2) + 1,
     "The 5 points in a row give just one line, not C(5,2).", "C(12,2) − C(5,2) + 1 = 66 − 10 + 1 = 57."),
    ("No x", "Find the term independent of x in (x + 1/x)⁸.", comb(8, 4),
     "Power of x in T(r+1) is 8 − 2r.", "8 − 2r = 0 gives r = 4: C(8,4) = 70."),
    ("Dictionary", "List all arrangements of MOTHER alphabetically. What is the rank of MOTHER?", M.dictionary_rank("MOTHER")[0],
     "Count the words starting with E, H first.", "2×120 + 2×24 + 3×6 + 1×2 + 0 + 1 = 309. Try it in the Words tab."),
    ("Big numbers", "How many numbers greater than 1,000,000 can be formed using the digits 1, 2, 0, 2, 4, 2, 4?", 360,
     "Use all 7 digits; a number can't start with 0.", "7!/(3!·2!) − 6!/(3!·2!) = 420 − 60 = 360."),
    ("Staircase", "Climb 10 stairs taking 1 or 2 steps at a time. How many ways?", M.fibonacci(11),
     "Ways for n stairs = ways for n−1 + ways for n−2.", "1, 2, 3, 5, 8, … the 10th is 89."),
    ("Toy groups", "Split 6 different toys into 3 groups (unlabelled, none empty). How many ways?", M.stirling2(6, 3),
     "This is a Stirling number S(6,3).", "S(6,3) = 90."),
]


def _stars(n):
    return "★" * n + "☆" * (3 - n)


def _challenges():
    S = st.session_state
    S.setdefault("ch_stars", {})   # level index -> stars earned
    S.setdefault("ch_tries", {})
    S.setdefault("ch_hint", set())
    done = len(S.ch_stars)
    total_stars = sum(S.ch_stars.values())
    heading("Challenges", "30 levels, from warm-up to tough. Solve one to unlock the next. "
                          "A first try without a hint earns three stars.")
    c1, c2 = st.columns(2)
    c1.metric("Levels solved", f"{done}/30")
    c2.metric("Stars", f"{total_stars}/90")
    st.progress(done / 30)

    unlocked = min(done, 29)
    options = list(range(unlocked + 1))
    S.ch_sel = min(S.get("ch_sel", 0), unlocked)
    cur = st.selectbox("Level", options,
                       format_func=lambda i: f"Level {i + 1}: {LEVELS[i][0]}  {_stars(S.ch_stars[i]) if i in S.ch_stars else ''}",
                       key="ch_sel")
    title, text, ans, hint, why = LEVELS[cur]
    with st.container(border=True, key="card_level"):
        md(f'<div class="cl-kicker">Level {cur + 1} of 30</div>')
        md(f'<div style="font-size:1.2rem;font-weight:800;margin:6px 0 2px">{title}</div>'
           f'<div style="font-size:1.05rem;margin-bottom:10px">{text}</div>')
        if cur in S.ch_stars:
            note(f"Solved {_stars(S.ch_stars[cur])}. The answer is <b>{M.fmt(ans)}</b>: {why}", "good")
            if cur < 29:
                st.button("Next level", type="primary", key=f"ch_next{cur}",
                          on_click=lambda: S.update(ch_sel=cur + 1))
            return
        with st.form(f"ch_form{cur}", border=False):
            a, b = st.columns([2, 1])
            guess = a.number_input("Your answer", min_value=0, step=1, value=None, key=f"ch_in{cur}",
                                   label_visibility="collapsed", placeholder="Type your answer")
            sent = b.form_submit_button("Check", type="primary", use_container_width=True)
        h1, _ = st.columns([1, 2])
        if cur in S.ch_hint:
            note("<b>Hint:</b> " + hint)
        elif h1.button("Show a hint", key=f"ch_hint{cur}"):
            S.ch_hint.add(cur)
            st.rerun(scope="fragment")
        if sent and guess is not None:
            tries = S.ch_tries.get(cur, 0) + 1
            S.ch_tries[cur] = tries
            if int(guess) == ans:
                stars = 3 if tries == 1 and cur not in S.ch_hint else (2 if tries <= 2 else 1)
                S.ch_stars[cur] = stars
                st.balloons() if cur == 29 else None
                st.rerun(scope="fragment")
            else:
                note(f"Not yet. That's try {tries}. " + ("Have a look at the hint." if cur not in S.ch_hint else "Keep going!"), "bad")
    if done == 30:
        note(f"All 30 levels done with {total_stars} stars. Go back to any level to see the worked answer.", "good")


@st.fragment
def quiz_tab():
    view = st.segmented_control("Mode", ["Quiz", "Challenges"], default="Quiz", key="qz_view",
                                label_visibility="collapsed") or "Quiz"
    _quiz() if view == "Quiz" else _challenges()
