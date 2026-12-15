"""Q-SECURE main page. Run with:  streamlit run app/streamlit_app.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import streamlit as st

import adapters
from tabs import (tab_arena, tab_b92, tab_bb84, tab_e91, tab_message,
                  tab_network, tab_qber, tab_qrng)

import theme  # noqa: E402

st.set_page_config(page_title="Q-SECURE · Quantum Key Distribution Lab", page_icon="🔒", layout="wide")
theme.apply()
theme.hero()

with st.sidebar:
    st.header("Settings")
    fixed = st.checkbox("Fixed random seed (reproducible)", True)
    seed = st.number_input("Seed", 0, 10**6, 42) if fixed else None
    st.markdown("QBER security limit: **11%**")
    with st.expander("Engine status (real vs demo)"):
        st.dataframe(pd.DataFrame(adapters.status()), hide_index=True)

TABS = [("BB84", tab_bb84), ("QBER analysis", tab_qber), ("B92", tab_b92), ("E91", tab_e91),
        ("QRNG", tab_qrng), ("Trusted nodes", tab_network), ("Secure message", tab_message),
        ("Attack & Defence Arena", tab_arena)]
for t, (_, mod) in zip(st.tabs([n for n, _ in TABS]), TABS):
    with t:
        mod.render(seed)
