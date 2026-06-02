"""Page 1 - Préparation du jeu de données officiel (RH.xls)."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.auth.session import get_role, get_username
from src.data.official_dataset import (
    get_official_dataset_path,
    get_official_filename,
    official_dataset_exists,
)
from src.db.imports_repo import list_runs, save_personnel_version
from src.etl.excel_probe import save_probe_report
from src.etl.loader import load_excel
from src.etl.pipeline import run_etl
from src.etl.validator import format_error_summary, save_report
from src.export.exporter import export_xlsx
from src.ui.page_setup import after_login
from src.utils.helpers import ensure_project_dirs, get_output_path, load_config
from src.utils.import_journal import append_import_log

ensure_project_dirs()
config = load_config()
st.set_page_config(page_title="Données RH", page_icon="📥", layout="wide")
after_login("import", config)

official_name = get_official_filename(config)
official_path = get_official_dataset_path(config)

st.title("📥 Jeu de données RH officiel")
st.markdown(
    f"La plateforme utilise **uniquement** le fichier **`data/raw/{official_name}`**. "
    "Aucun upload : remplacez ce fichier sur le disque si besoin, puis relancez l’ETL."
)

if not official_dataset_exists(config):
    st.error(
        f"Fichier introuvable : `{official_path}`\n\n"
        f"Placez **`{official_name}`** dans le dossier `data/raw/` du projet."
    )
    st.stop()

size_kb = official_path.stat().st_size // 1024
st.success(f"Fichier détecté : `{official_name}` ({size_kb} Ko)")

schema = config["schema"]
try:
    data_preview = load_excel(str(official_path))
    st.write(f"**Feuilles :** {', '.join(data_preview.keys())}")
    st.metric("Lignes PERSONNEL", len(data_preview.get(schema["personnel_sheet"], [])))
except Exception as e:
    st.error(f"Impossible de lire le fichier : {e}")
    st.stop()

with st.expander("Historique des traitements (SQLite)", expanded=False):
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
        st.caption("Aucun traitement enregistré.")

c1, c2 = st.columns(2)
with c1:
    btn_launch_etl = st.button(
        "Lancer l’ETL sur le jeu officiel", type="primary", use_container_width=True
    )
with c2:
    btn_analyze = st.button("Analyser la structure Excel", use_container_width=True)

if btn_analyze:
    out = save_probe_report(official_path)
    st.success(f"Rapport généré : `{out.name}`")

if btn_launch_etl:
    try:
        data = load_excel(str(official_path))
        progress = st.progress(0, text="Démarrage…")
        result = run_etl(data, config, source_filename=official_name)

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
                st.download_button(
                    "Télécharger rejets (Excel)",
                    f,
                    file_name="rapport_rejets.xlsx",
                )

        if result.success and result.personnel_clean is not None:
            run_id = save_personnel_version(
                result.personnel_clean,
                official_name,
                result.errors.get("rows_initial", 0),
                result.errors.get("rows_excluded", 0),
                user_role=get_role(),
                notes=f"user={get_username()}",
            )
            st.session_state["personnel_clean"] = result.personnel_clean
            append_import_log(
                {
                    "file": official_name,
                    "run_id": run_id,
                    "rows_out": result.errors.get("rows_final", 0),
                }
            )
            st.success(
                f"✅ Données prêtes — import **#{run_id}** actif "
                f"({result.errors.get('rows_final', 0)} agents valides)."
            )
        else:
            st.error("❌ Aucun enregistrement valide après nettoyage.")

    except Exception as e:
        st.error(f"❌ Erreur : {e}")
        import traceback

        with st.expander("Détails"):
            st.code(traceback.format_exc())
