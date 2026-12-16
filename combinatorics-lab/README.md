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

## Run it on your computer

```bash
pip install -r requirements.txt
streamlit run combinatorics_lab.py
```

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

## Visitor counts online (optional)

Streamlit Community Cloud wipes the app's files whenever it restarts, so `visits.json` would keep resetting. To keep the counts forever, use a free Supabase database:

1. Make a free account at supabase.com and create a project.
2. Open **SQL Editor**, paste this and click **Run**:

```sql
create table visits (
  id bigint generated always as identity primary key,
  day date not null,
  iso3 text,
  country text
);
alter table visits enable row level security;
create policy "anyone can add a visit" on visits for insert to anon with check (true);
create policy "anyone can read visits" on visits for select to anon using (true);
```

3. In **Project Settings → API**, copy the **Project URL** and the **publishable** (or `anon`) key.
4. On Streamlit Cloud, open your app's **Settings → Secrets** and paste:

```toml
[supabase]
url = "https://YOUR-PROJECT.supabase.co"
key = "YOUR-PUBLISHABLE-KEY"
```

Never put these keys in the code or upload `.streamlit/secrets.toml` to GitHub. The `.gitignore` file already stops that.

Only the visitor's country is saved, never their IP address.
