# Combinatorics Lab

An interactive maths lab about counting, built with Python and Streamlit. It covers permutations, combinations, Pascal's triangle and the binomial theorem, and every answer is worked out step by step and shown with real examples.

It's designed for phones first, and works just as well on a laptop.

## What's inside

- **Counter**: eight kinds of counting problem: arranging, choosing, with repeats, round tables, identical items, derangements, and sharing balls into boxes. Each one shows the answer, the working and the actual arrangements as coloured tiles.
- **Pascal**: Pascal's triangle with its hidden patterns (odd & even / Sierpiński, remainders, hockey stick, Fibonacci diagonals, mirror symmetry, row sums). Tap any cell to pick it. There's also a binomial theorem tool that expands (ax + by)ⁿ, finds the general and middle terms, and finds the term with any power of x.
- **Visualiser**: animated grid paths (with a blocked crossing), counting trees, Catalan mountain ranges, the birthday problem and a Secret Santa simulator.
- **Words**: type any word to get its arrangements, the vowel conditions (together, not together, never side by side), its dictionary rank with a table showing how it's worked out, and the word at any position.
- **Quiz & games**: an endless adaptive quiz across 8 topics, plus 30 challenge levels with hints and stars.
- **Learn**: a formula sheet, a "which formula do I use?" guide, the classic traps and quick tips.
- **History**: 30 moments, from the I Ching and Piṅgala to computer-sized proofs, each with a pointer to where you can try it in the app.
- **Visitors**: visit counts, a world map, top countries and a 30-day chart.

## How it's built

Everything is Python. The styling is CSS written inside `core/style.py`, the charts are Plotly, and each tab runs as an `st.fragment`, so changing a setting only redraws that tab.

```
combinatorics_lab.py   the app's entry point
core/settings.py       name, colours and shared chart settings
core/style.py          the look (CSS), the banner and "Did you know?"
core/mathx.py          all the counting maths (exact whole numbers, no overflow)
core/ui.py             answer boxes, tiles and other small pieces
core/visits.py         the visitor counter
tabs/                  one file per tab
.streamlit/config.toml theme
```

## Visitor counts online 
Only the visitor's country is saved, never their IP address.

### Initiative by Aayush Mishra.
