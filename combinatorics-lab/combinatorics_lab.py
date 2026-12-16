"""
🎲 Combinatorics Lab
An interactive lab for permutations, combinations, Pascal's triangle and the binomial theorem.

Run it with:   streamlit run combinatorics_lab.py
"""
import streamlit as st

from core.settings import APP_ICON, APP_NAME
from core.style import apply_style, banner
from core.visits import count_visit
from tabs.counter import counter_tab
from tabs.history import history_tab
from tabs.learn import learn_tab
from tabs.pascal import pascal_tab
from tabs.quiz import quiz_tab
from tabs.visitors import visitors_tab
from tabs.visual import visual_tab
from tabs.words import words_tab

st.set_page_config(page_title=APP_NAME, page_icon=APP_ICON, layout="wide", initial_sidebar_state="collapsed")
apply_style()
count_visit()
banner()

tabs = st.tabs(["Counter", "Pascal", "Visualiser", "Words", "Quiz & games", "Learn", "History", "Visitors"])
pages = [counter_tab, pascal_tab, visual_tab, words_tab, quiz_tab, learn_tab, history_tab, visitors_tab]
for tab, page in zip(tabs, pages):
    with tab:
        page()

st.markdown(f"<p class='cl-foot'>{APP_NAME}, made with Python and Streamlit.</p>", unsafe_allow_html=True)
