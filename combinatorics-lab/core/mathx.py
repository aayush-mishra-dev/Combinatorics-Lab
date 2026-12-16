"""
The counting maths behind Combinatorics Lab.

Every function works with Python's whole numbers, which never overflow,
so 100! or C(500, 250) come out exactly.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb, factorial, perm, prod

VOWELS = set("AEIOU")


# ----------------------------------------------------------------- basics
def nPr(n, r):
    return perm(n, r) if 0 <= r <= n else 0


def nCr(n, r):
    return comb(n, r) if 0 <= r <= n else 0


def multinomial(counts):
    """Ways to arrange items where counts[i] of them are identical."""
    total = factorial(sum(counts))
    for c in counts:
        total //= factorial(c)
    return total


@lru_cache(maxsize=None)
def derangement(n):
    """Arrangements where nothing stays in its own place: D(n)."""
    if n == 0:
        return 1
    if n == 1:
        return 0
    return (n - 1) * (derangement(n - 1) + derangement(n - 2))


def catalan(n):
    return comb(2 * n, n) // (n + 1)


@lru_cache(maxsize=None)
def stirling2(n, k):
    """Ways to split n different things into k non-empty groups."""
    if n == k:
        return 1
    if k == 0 or k > n:
        return 0
    return k * stirling2(n - 1, k) + stirling2(n - 1, k - 1)


def bell(n):
    return sum(stirling2(n, k) for k in range(n + 1))


@lru_cache(maxsize=None)
def partitions_at_most(n, k):
    """Ways to write n as a sum of at most k positive whole numbers (order ignored)."""
    if n == 0:
        return 1
    if k == 0:
        return 0
    # either use fewer than k parts, or take 1 from each of exactly k parts
    return partitions_at_most(n, k - 1) + (partitions_at_most(n - k, k) if n >= k else 0)


def partitions_exactly(n, k):
    if k == 0:
        return 1 if n == 0 else 0
    return partitions_at_most(n - k, k) if n >= k else 0


def fibonacci(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# ------------------------------------------------------------- formatting
def fmt(n):
    """1234567 -> '1,234,567'; huge numbers also get a short form."""
    return f"{n:,}"


def short(n):
    s = str(abs(n))
    if len(s) <= 15:
        return fmt(n)
    mant = s[0] + "." + s[1:4]
    return f"≈ {'-' if n < 0 else ''}{mant} × 10^{len(s) - 1}"


def latex_num(n):
    s = str(n)
    if len(s) <= 18:
        return f"{n:,}".replace(",", "{,}")
    return rf"{s[0]}.{s[1:4]}\times 10^{{{len(s) - 1}}}"


def falling_product(n, r, limit=8):
    """'7 × 6 × 5' for P(7,3); shortened when long."""
    terms = list(range(n, n - r, -1))
    if not terms:
        return "1"
    if len(terms) <= limit:
        return r" \times ".join(map(str, terms))
    return rf"{terms[0]} \times {terms[1]} \times \cdots \times {terms[-1]}"


# ------------------------------------------------------- listing examples
LABELS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def sample_list(kind, n, r, cap=60):
    """A few actual arrangements/selections of A, B, C... so you can see them."""
    items = LABELS[:n]
    gen = {
        "perm": lambda: permutations(items, r),
        "comb": lambda: combinations(items, r),
        "perm_rep": lambda: product(items, repeat=r),
        "comb_rep": lambda: _comb_rep(items, r),
    }[kind]()
    out = []
    for g in gen:
        out.append("".join(g))
        if len(out) >= cap:
            break
    return out


def _comb_rep(items, r):
    from itertools import combinations_with_replacement
    return combinations_with_replacement(items, r)


# ------------------------------------------------------------------ words
def clean_word(w):
    return "".join(ch for ch in w.upper() if ch.isalpha())


def word_arrangements(word):
    return multinomial(Counter(word).values())


def arrangements_starting_with(word, letter):
    c = Counter(word)
    if c[letter] == 0:
        return 0
    c[letter] -= 1
    return multinomial([v for v in c.values() if v])


def vowels_together(word):
    vow = [ch for ch in word if ch in VOWELS]
    con = [ch for ch in word if ch not in VOWELS]
    if len(vow) <= 1:
        return word_arrangements(word)
    outside = multinomial(list(Counter(con).values()) + [1])
    inside = multinomial(Counter(vow).values())
    return outside * inside


def no_two_vowels_adjacent(word):
    vow = [ch for ch in word if ch in VOWELS]
    con = [ch for ch in word if ch not in VOWELS]
    gaps = len(con) + 1
    if len(vow) > gaps:
        return 0
    con_ways = multinomial(Counter(con).values()) if con else 1
    return con_ways * comb(gaps, len(vow)) * multinomial(Counter(vow).values())


def dictionary_rank(word):
    """Position of the word if all its arrangements were listed alphabetically.
    Returns (rank, steps) where steps explain each letter."""
    remaining = Counter(word)
    rank = 0
    steps = []
    for i, ch in enumerate(word):
        smaller = sorted(c for c in remaining if c < ch and remaining[c] > 0)
        here = 0
        for s in smaller:
            remaining[s] -= 1
            here += multinomial([v for v in remaining.values() if v])
            remaining[s] += 1
        steps.append({"pos": i + 1, "letter": ch, "smaller": smaller, "count": here})
        rank += here
        remaining[ch] -= 1
    return rank + 1, steps


def word_at_rank(word, k):
    """The k-th arrangement (1-based) in dictionary order."""
    remaining = Counter(word)
    out = []
    k -= 1
    for _ in range(len(word)):
        for c in sorted(remaining):
            if remaining[c] == 0:
                continue
            remaining[c] -= 1
            block = multinomial([v for v in remaining.values() if v])
            if k < block:
                out.append(c)
                break
            k -= block
            remaining[c] += 1
    return "".join(out)


# ---------------------------------------------------------------- binomial
def binomial_terms(a, b, n):
    """Coefficients of (a·x + b·y)^n, term by term."""
    return [comb(n, r) * a ** (n - r) * b ** r for r in range(n + 1)]


def term_with_power(p, q, c, n, k):
    """In (x^p + c/x^q)^n, find the term containing x^k.
    Power in T(r+1) is p(n-r) - q r, so r = (pn - k)/(p+q)."""
    num = p * n - k
    if (p + q) == 0 or num % (p + q):
        return None
    r = num // (p + q)
    if not 0 <= r <= n:
        return None
    return r, comb(n, r) * c ** r


def prod_list(xs):
    return prod(xs) if xs else 1
