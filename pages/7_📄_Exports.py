"""Page 7 - Exports PDF / Excel (phase 6)."""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.dataset_store import load_active_personnel
from src.export.emploi_excel import write_emploi_workbook
from src.export.emploi_pdf import write_emploi_pdf
from src.export.report_data import build_report_context
from src.ui.filters import render_emploi_filters
from src.ui.page_setup import after_login
from src.utils.helpers import get_output_path, load_config
from src.utils.params import (
    get_prediction_horizon,
    get_projection_horizon,
    get_retirement_age,
    init_global_params,
)

st.set_page_config(page_title="Exports", page_icon="📄", layout="wide")
config = load_config()
after_login("export", config)
init_global_params(config)
st.title("📄 Exports — Rapport EMPLOI")

try:
    df_raw = load_active_personnel()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

st.markdown("### Filtres (jeu exporté)")
df_filt, _ = render_emploi_filters(df_raw, config)

retirement_age = get_retirement_age(config)
proj_h = get_projection_horizon(config)
pred_h = get_prediction_horizon(config)
scenarios = {s["code"]: s["name"] for s in config["projection"]["scenarios"]}

c1, c2 = st.columns(2)
with c1:
    recruitment = st.number_input(
        "Recrutements / an (projection)",
        0,
        500,
        int(config["projection"].get("default_recruitment_per_year", 10)),
    )
with c2:
    scenario = st.selectbox(
        "Scénario projection",
        list(scenarios.keys()),
        format_func=lambda k: scenarios[k],
    )

use_ml = st.checkbox(
    "Inclure prédictions ML (si modèle entraîné)",
    value="retirement_model" in st.session_state,
)
model = st.session_state.get("retirement_model") if use_ml else None
if use_ml and model is None:
    st.warning("Entraînez le modèle sur la page Prédiction d'abord.")

st.markdown("---")
st.markdown("### Générer les rapports")

if st.button("Construire les exports", type="primary"):
    with st.spinner("Préparation…"):
        ctx = build_report_context(
            df_filt,
            config,
            retirement_age,
            proj_h,
            pred_h,
            recruitment=int(recruitment),
            scenario_code=scenario,
            model=model,
        )
        st.session_state["export_ctx"] = ctx
        ts = ctx["generated_at"].replace("/", "").replace(":", "").replace(" ", "_")
        xlsx_path = write_emploi_workbook(
            get_output_path(f"Rapport_EMPLOI_{ts}.xlsx"), ctx
        )
        pdf_path = write_emploi_pdf(get_output_path(f"Chapitre_EMPLOI_{ts}.pdf"), ctx)
        st.session_state["export_xlsx"] = str(xlsx_path)
        st.session_state["export_pdf"] = str(pdf_path)
    st.success("Exports générés.")

if "export_xlsx" in st.session_state:
    col1, col2 = st.columns(2)
    with col1:
        with open(st.session_state["export_xlsx"], "rb") as f:
            st.download_button(
                "Télécharger Excel (KPIs + tableaux + projection + risques)",
                f,
                file_name=Path(st.session_state["export_xlsx"]).name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
    with col2:
        with open(st.session_state["export_pdf"], "rb") as f:
            st.download_button(
                "Télécharger PDF (Chapitre I. EMPLOI)",
                f,
                file_name=Path(st.session_state["export_pdf"]).name,
                mime="application/pdf",
                use_container_width=True,
            )

    ctx = st.session_state.get("export_ctx")
    if ctx:
        st.markdown("**Contenu Excel :** Synthèse, KPIs, croisés, directions, qualifications, "
                     "vieillissement, projection, risque baseline/ML.")
        st.markdown("**Contenu PDF :** Page de garde, indicateurs, graphiques catégorie / "
                     "pyramide / genre, directions, projection, listes à risque.")
