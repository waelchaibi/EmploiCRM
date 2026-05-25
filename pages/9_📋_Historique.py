"""Historique imports — accessible Admin & Analyste."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.db.imports_repo import compare_runs, get_active_run, list_runs, set_active_run
from src.ui.page_setup import after_login
from src.utils.helpers import load_config

st.set_page_config(page_title="Historique", page_icon="📋", layout="wide")
config = load_config()
after_login("history", config)
st.title("📋 Historique des imports")

active = get_active_run()
if active:
    st.info(f"Actif : #{active['id']} — {active['source_file']} ({active['rows_out']} lignes)")

runs = list_runs(20)
if not runs:
    st.caption("Aucun import.")
else:
    st.dataframe(pd.DataFrame(runs), use_container_width=True, hide_index=True)
    ids = [int(r["id"]) for r in runs]
    pick = st.selectbox("Activer l'import", ids)
    if st.button("Appliquer"):
        set_active_run(pick)
        st.success(f"Import #{pick} actif.")
        st.rerun()
    if len(runs) >= 2:
        c1, c2 = st.columns(2)
        id_a = c1.selectbox("A", ids, index=1, key="h_a")
        id_b = c2.selectbox("B", ids, index=0, key="h_b")
        if st.button("Comparer"):
            st.json(compare_runs(id_a, id_b))
