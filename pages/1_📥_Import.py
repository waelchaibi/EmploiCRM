"""Page 1 - Import & ETL"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.auth.session import get_role
from src.db.imports_repo import list_runs, save_personnel_version
from src.etl.excel_probe import find_rh_file, save_probe_report
from src.etl.loader import load_excel
from src.etl.pipeline import run_etl
from src.etl.validator import format_error_summary, save_report
from src.export.exporter import export_xlsx
from src.ui.page_setup import after_login
from src.utils.helpers import ensure_project_dirs, get_output_path, load_config
from src.utils.import_journal import append_import_log

ensure_project_dirs()
config = load_config()
st.set_page_config(page_title="Import", page_icon="📥", layout="wide")
after_login("import", config)
st.title("📥 Import & Préparation des Données")

schema = config["schema"]
rh_local = find_rh_file()

if rh_local:
    st.info(f"Fichier local : `{rh_local.name}` ({rh_local.stat().st_size // 1024} Ko)")
    if st.button("Analyser structure (toutes feuilles)"):
        out = save_probe_report(rh_local)
        st.success(f"Rapport : `{out.name}`")

st.markdown(
    "ETL : mapping → dates → **actifs (PERS_CET_9=0)** → qualité → jointures. "
    "Chaque import est **versionné** en base SQLite."
)

with st.expander("Historique imports (SQLite)", expanded=False):
    runs = list_runs(10)
    if runs:
        st.dataframe(
            pd.DataFrame(runs)[
                ["id", "created_at", "source_file", "rows_out", "is_active", "user_role"]
            ],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.caption("Aucun import enregistré.")

col_up, col_run = st.columns([2, 1])
with col_up:
    uploaded = st.file_uploader("Charger Excel", type=["xls", "xlsx"])
with col_run:
    run_local = rh_local and st.button("ETL sur fichier local", type="secondary")

source_name = None
file_to_load = None
if uploaded:
    from src.utils.helpers import get_data_path

    source_name = uploaded.name
    raw_path = get_data_path(uploaded.name, is_raw=True)
    with open(raw_path, "wb") as f:
        f.write(uploaded.getbuffer())
    file_to_load = raw_path
elif run_local and rh_local:
    source_name = rh_local.name
    file_to_load = rh_local

if file_to_load:
    st.success(f"✅ {source_name} prêt")
    try:
        data = load_excel(str(file_to_load))
        st.write(f"**Feuilles :** {', '.join(data.keys())}")
        st.metric("Lignes PERSONNEL", len(data.get(schema["personnel_sheet"], [])))

        if st.button("Lancer ETL", type="primary"):
            progress = st.progress(0, text="Démarrage…")
            result = run_etl(data, config, source_filename=source_name or "")

            for i, step in enumerate(result.steps):
                progress.progress(
                    (i + 1) / max(len(result.steps), 1),
                    text=step["name"],
                )
                icon = "✅" if step["ok"] else "⚠️"
                st.write(f"{icon} **{step['name']}** — {step['detail']}")

            progress.empty()
            if result.mapping_warnings:
                st.warning(f"Colonnes manquantes : {result.mapping_warnings}")
            st.markdown(format_error_summary(result.errors))

            if result.rejected is not None and len(result.rejected):
                st.subheader("Lignes rejetées (extrait)")
                st.dataframe(result.rejected.head(20), use_container_width=True)
                rej_path = get_output_path("dernier_rejets.xlsx")
                export_xlsx(result.rejected, str(rej_path))
                with open(rej_path, "rb") as f:
                    st.download_button("Télécharger rejets (Excel)", f, file_name="rapport_rejets.xlsx")

            if result.success and result.personnel_clean is not None:
                run_id = save_personnel_version(
                    result.personnel_clean,
                    source_name or "",
                    result.errors.get("rows_initial", 0),
                    result.errors.get("rows_excluded", 0),
                    user_role=get_role(),
                )
                st.session_state["personnel_clean"] = result.personnel_clean
                append_import_log(
                    {
                        "file": source_name,
                        "run_id": run_id,
                        "rows_out": result.errors.get("rows_final", 0),
                    }
                )
                st.success(f"✅ Import **#{run_id}** enregistré et activé.")
            else:
                st.error("❌ Aucun enregistrement valide.")

    except Exception as e:
        st.error(f"❌ Erreur : {e}")
        import traceback

        with st.expander("Détails"):
            st.code(traceback.format_exc())
