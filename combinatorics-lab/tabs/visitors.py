"""🌍 Visitors: how many people use the lab, and where they're from."""
import datetime as dt
from collections import Counter

import plotly.graph_objects as go
import streamlit as st

from core.settings import GRID, PLOTLY_CONFIG, VIOLET, base_layout
from core.ui import heading, stat
from core.visits import load_visits


@st.fragment(run_every=60)
def visitors_tab():
    heading("Visitors", "How many people have opened Combinatorics Lab, and where in the world they are.")
    st.caption("Each visit is counted once. Only the visitor's country is saved, never "
               "their IP address or anything else about them.")
    rows = load_visits()
    today = dt.date.today().isoformat()
    by_country = Counter(r.get("country", "Unknown") for r in rows)
    iso = {r.get("country", "Unknown"): r.get("iso3", "ZZZ") for r in rows}
    known = {c: n for c, n in by_country.items() if iso.get(c) != "ZZZ"}

    c1, c2, c3 = st.columns(3)
    with c1:
        stat("Total visits", len(rows))
    with c2:
        stat("Visits today", sum(1 for r in rows if r.get("day") == today))
    with c3:
        stat("Countries", len(known))

    if not rows:
        st.info("No visits saved yet. Refresh the page in a minute and yours will show up here.")
        return

    fig = go.Figure(go.Choropleth(locations=[iso[c] for c in known], z=list(known.values()), text=list(known),
                                  colorscale=[[0, "#C9D5F3"], [1, "#1A3078"]], marker_line_color="white", marker_line_width=0.5,
                                  showscale=False, hovertemplate="%{text}: %{z} visits<extra></extra>"))
    fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth", bgcolor="rgba(0,0,0,0)",
                    showland=True, landcolor="#E3E8EF", showcountries=True, countrycolor="white")
    base_layout(fig, height=380)
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig, config=PLOTLY_CONFIG, key="vis_map")

    left, right = st.columns(2, gap="large")
    with left:
        top = by_country.most_common(8)[::-1]
        bar = go.Figure(go.Bar(x=[n for _, n in top], y=[c for c, _ in top], orientation="h", marker_color=VIOLET,
                               hovertemplate="%{y}: %{x}<extra></extra>"))
        base_layout(bar, height=300, title=dict(text="Top countries", font=dict(size=14)))
        st.plotly_chart(bar, config=PLOTLY_CONFIG, key="vis_bar")
    with right:
        days = [(dt.date.today() - dt.timedelta(days=i)) for i in range(29, -1, -1)]
        per_day = Counter(r.get("day") for r in rows)
        line = go.Figure(go.Scatter(x=days, y=[per_day.get(d.isoformat(), 0) for d in days], mode="lines+markers",
                                    line=dict(color=VIOLET, width=3), marker=dict(size=6), fill="tozeroy",
                                    fillcolor="rgba(47,84,200,.08)", hovertemplate="%{x|%d %b}: %{y}<extra></extra>"))
        base_layout(line, height=300, title=dict(text="Visits per day (last 30 days)", font=dict(size=14)))
        line.update_xaxes(gridcolor=GRID, tickformat="%d %b")
        line.update_yaxes(rangemode="tozero")
        st.plotly_chart(line, config=PLOTLY_CONFIG, key="vis_line")
