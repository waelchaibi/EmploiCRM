"""Page 5 - Settings & historique imports."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.auth.session import get_role
from src.db.imports_repo import compare_runs, get_active_run, list_runs, set_active_run
from src.ui.page_setup import after_login
from src.utils.helpers import load_config

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")
config = load_config()
after_login("settings", config)
st.title("⚙️ Administration & historique")

tab_cfg, tab_hist = st.tabs(["Configuration YAML", "Historique imports"])

with tab_cfg:
    st.write("**Configuration actuelle (`config/config.yml`)**")
    with st.expander("Paramètres RH"):
        st.json(config["defaults"])
    with st.expander("Schéma"):
        st.json(config["schema"])
    with st.expander("Formats dates"):
        st.write(config["date_formats"])
    st.info("Modifiez `config/config.yml` sur le disque pour changer les paramètres.")

with tab_hist:
    st.markdown("### Historique (SQLite)")
    active = get_active_run()
    if active:
        st.success(
            f"Import actif : **#{active['id']}** — {active['source_file']} "
            f"({active['rows_out']} lignes, {active['created_at']})"
        )

    runs = list_runs(15)
    if not runs:
        st.caption("Aucun import enregistré.")
    else:
        df_runs = pd.DataFrame(runs)
        st.dataframe(
            df_runs[
                [
                    "id",
                    "created_at",
                    "source_file",
                    "rows_in",
                    "rows_out",
                    "rows_excluded",
                    "is_active",
                    "user_role",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("#### Activer un import")
        ids = [int(r["id"]) for r in runs]
        pick = st.selectbox("Choisir l'import à activer", ids)
        if st.button("Définir comme import actif"):
            set_active_run(pick)
            st.success(f"Import #{pick} actif — toutes les pages utilisent ce jeu de données.")
            st.rerun()

        st.markdown("#### Comparer deux imports")
        if len(runs) >= 2:
            c1, c2 = st.columns(2)
            with c1:
                id_a = st.selectbox("Import A", ids, index=min(1, len(ids) - 1), key="cmp_a")
            with c2:
                id_b = st.selectbox("Import B", ids, index=0, key="cmp_b")
            if st.button("Comparer"):
                cmp = compare_runs(id_a, id_b)
                if cmp.get("error"):
                    st.error(cmp["error"])
                else:
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Effectif A", cmp["effectif_a"])
                    m2.metric("Effectif B", cmp["effectif_b"])
                    m3.metric("Delta", cmp["delta_effectif"])
                    st.write(
                        f"Âge moyen : {cmp.get('age_moyen_a')} → {cmp.get('age_moyen_b')}"
                    )
