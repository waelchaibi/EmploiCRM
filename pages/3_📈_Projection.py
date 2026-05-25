"""Page 3 - Projection scénarios (phase 4)."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.dashboard.labels import prepare_bilan_frame
from src.dashboard.projection_charts import (
    fig_departures_bars,
    fig_projection_lines,
    fig_segment_final,
)
from src.export.exporter import export_xlsx
from src.models.projection import (
    compare_scenarios,
    project_by_group,
    project_from_dataframe,
    recruitment_to_stabilize,
)
from src.data.dataset_store import load_active_personnel
from src.ui.filters import render_emploi_filters
from src.ui.page_setup import after_login
from src.utils.helpers import get_output_path, load_config
from src.utils.params import get_projection_horizon, get_retirement_age, init_global_params

st.set_page_config(page_title="Projection", page_icon="📈", layout="wide")
config = load_config()
after_login("projection", config)
init_global_params(config)
st.title("📈 Projection — Scénarios effectifs")

try:
    df_raw = load_active_personnel()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

retirement_age = get_retirement_age(config)
horizon = get_projection_horizon(config)
scenario_list = config["projection"]["scenarios"]
scenario_map = {s["code"]: s["name"] for s in scenario_list}
scenario_codes = list(scenario_map.keys())

st.markdown("### Filtres population")
df_filt, _ = render_emploi_filters(df_raw, config)
df = prepare_bilan_frame(df_filt, config)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Effectif filtré", len(df))
with c2:
    st.metric("Âge retraite", retirement_age)
with c3:
    st.metric("Horizon", f"{horizon} ans")
with c4:
    recruitment = st.number_input(
        "Recrutements / an (scénario)",
        min_value=0,
        max_value=500,
        value=int(config["projection"].get("default_recruitment_per_year", 10)),
        key="proj_recruitment",
    )

scenario_code = st.selectbox(
    "Scénario principal",
    scenario_codes,
    format_func=lambda c: scenario_map[c],
    key="proj_scenario",
)
compare_all = st.checkbox("Comparer les 3 scénarios sur un même graphique", value=False)

tab_global, tab_cat, tab_dir, tab_stab = st.tabs(
    ["Global", "Par catégorie", "Par direction", "Besoin recrutement"]
)

proj_main = project_from_dataframe(
    df, retirement_age, recruitment, horizon, scenario_code
)
deps = proj_main.get("departures_schedule", [])

with tab_global:
    if compare_all:
        series = {
            scenario_map[c]: project_from_dataframe(
                df, retirement_age, recruitment, horizon, c
            )
            for c in scenario_codes
        }
        fig = fig_projection_lines(series, "Comparaison des scénarios")
    else:
        fig = fig_projection_lines(
            {scenario_map[scenario_code]: proj_main},
            f"Scénario : {scenario_map[scenario_code]}",
        )
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)

    if deps:
        fig_d = fig_departures_bars(deps, horizon)
        st.pyplot(fig_d, clear_figure=True)
        plt.close(fig_d)

    st.dataframe(
        pd.DataFrame(
            {
                "Année": proj_main["year"],
                "Effectif": proj_main["headcount"],
                "Départs": proj_main["departures"],
                "Recrutements": proj_main["recruitments"],
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

with tab_cat:
    by_cat = project_by_group(
        df, "cat_emp", retirement_age, recruitment, horizon, scenario_code, min_size=1
    )
    if not by_cat:
        st.warning("Colonne catégorie indisponible.")
    else:
        fig_c = fig_segment_final(by_cat, f"Effectif par catégorie — fin horizon ({horizon} ans)")
        st.pyplot(fig_c, clear_figure=True)
        plt.close(fig_c)
        rows = []
        for lab, p in by_cat.items():
            rows.append(
                {
                    "Catégorie": lab,
                    "Actuel": p["current"],
                    f"Année {horizon}": p["headcount"][-1],
                    "Départs (total)": p["total_departures"],
                }
            )
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

with tab_dir:
    dir_col = (
        "direction_libelle"
        if "direction_libelle" in df.columns
        else "direction"
    )
    top_dirs = (
        df[dir_col].astype(str).value_counts().head(12).index.tolist()
        if dir_col in df.columns
        else []
    )
    df_dir = df[df[dir_col].isin(top_dirs)] if top_dirs else df
    by_dir = project_by_group(
        df_dir, dir_col, retirement_age, recruitment, horizon, scenario_code, min_size=3
    )
    if not by_dir:
        st.warning("Colonne direction indisponible.")
    else:
        fig_dir = fig_segment_final(
            by_dir, f"Top directions — fin horizon ({horizon} ans)"
        )
        st.pyplot(fig_dir, clear_figure=True)
        plt.close(fig_dir)
        rows = []
        for lab, p in sorted(by_dir.items(), key=lambda x: -x[1]["current"]):
            rows.append(
                {
                    "Direction": lab[:60],
                    "Actuel": p["current"],
                    f"Année {horizon}": p["headcount"][-1],
                    "Écart": p["headcount"][-1] - p["current"],
                }
            )
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

with tab_stab:
    st.markdown(
        "Estimation pour **maintenir l'effectif initial** selon les départs "
        f"(âge + année ≥ {retirement_age})."
    )
    cmp = compare_scenarios(df, retirement_age, recruitment, horizon, scenario_codes)
    st.dataframe(cmp, use_container_width=True, hide_index=True)

    stab = recruitment_to_stabilize(df, retirement_age, horizon, scenario_code)
    m1, m2, m3 = st.columns(3)
    m1.metric("Départs totaux estimés", stab["total_departures"])
    if stab.get("annual_recruitment") is not None:
        m2.metric("Recrutement / an (stabiliser)", stab["annual_recruitment"])
    else:
        m2.metric("Recrutement / an", "Variable", help="Scénario ciblé : = départs chaque année")
    m3.metric("Effectif final (scénario actuel)", proj_main["headcount"][-1])

    if scenario_code == "constant" and stab.get("annual_recruitment") is not None:
        suggested = stab["annual_recruitment"]
        if recruitment < suggested:
            st.warning(
                f"Avec **{recruitment}** recrutements/an, l'effectif baisse. "
                f"Pour stabiliser : environ **{suggested}** / an sur {horizon} ans."
            )
        else:
            st.success("Le volume de recrutement saisi couvre environ le besoin de stabilisation.")

    if st.button("Exporter synthèse projection (Excel)"):
        path = get_output_path("projection_synthese.xlsx")
        with pd.ExcelWriter(path, engine="openpyxl") as xl:
            pd.DataFrame(
                {
                    "Année": proj_main["year"],
                    "Effectif": proj_main["headcount"],
                    "Départs": proj_main["departures"],
                    "Recrutements": proj_main["recruitments"],
                }
            ).to_excel(xl, sheet_name="Global", index=False)
            cmp.to_excel(xl, sheet_name="Scenarios", index=False)
        st.success(f"Export : `{path.name}`")
