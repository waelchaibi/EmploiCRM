"""Page 8 - Flux absence / congé + forecast mensuel."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.dashboard.flux_charts import fig_absence_vs_conge, fig_flux_trend
from src.data.official_dataset import find_rh_file, get_official_filename
from src.etl.flux import run_flux_etl, save_flux_parquet
from src.models.flux_forecast import combined_timeline, forecast_monthly
from src.ui.page_setup import after_login
from src.utils.helpers import get_processed_dir, load_config

st.set_page_config(page_title="Flux RH", page_icon="📉", layout="wide")
config = load_config()
after_login("flux", config)
st.title("📉 Flux — Absences & congés")

flux_cfg = config.get("flux", {})
horizon_fc = int(flux_cfg.get("default_forecast_months", 6))
metric_options = {
    "total_jours": "Total jours",
    "nb_evenements": "Nb événements",
    "agents_distincts": "Agents distincts",
}
metric_key = st.sidebar.selectbox(
    "Indicateur",
    list(metric_options.keys()),
    format_func=lambda k: metric_options[k],
    index=0,
)
horizon_fc = st.sidebar.slider("Horizon prévision (mois)", 1, 12, horizon_fc)

rh_path = find_rh_file()
proc = get_processed_dir()
cached_abs = proc / "flux_absence_monthly.parquet"
cached_cong = proc / "flux_conge_monthly.parquet"

if rh_path:
    st.caption(f"Source officielle : `data/raw/{get_official_filename(config)}`")
else:
    st.warning(f"Placez `{get_official_filename(config)}` dans `data/raw/`.")

col_a, col_b = st.columns(2)
with col_a:
    run_etl = st.button("Charger & agréger les flux", type="primary")
with col_b:
    use_cache = cached_abs.exists() and cached_cong.exists()

if run_etl and rh_path:
    with st.spinner("Traitement ABSENCE / CONGE…"):
        etl = run_flux_etl(rh_path, config)
        if not etl["success"]:
            st.error(" / ".join(etl.get("errors", ["Échec"])))
        else:
            save_flux_parquet(etl, proc)
            st.session_state["flux_etl"] = etl
            st.success(
                f"✅ {etl['stats']['absence_rows']} absences, "
                f"{etl['stats']['conge_rows']} congés — "
                f"{etl['stats']['absence_months']} mois agrégés"
            )

def _load_monthly() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    if "flux_etl" in st.session_state:
        e = st.session_state["flux_etl"]
        return e["absence_monthly"], e["conge_monthly"], e.get("stats", {})
    if cached_abs.exists() and cached_cong.exists():
        return (
            pd.read_parquet(cached_abs),
            pd.read_parquet(cached_cong),
            {},
        )
    return pd.DataFrame(), pd.DataFrame(), {}


abs_m, cong_m, stats = _load_monthly()

if abs_m.empty and cong_m.empty:
    st.info("Cliquez sur **Charger & agréger les flux** pour analyser ABSENCE et CONGE.")
    st.stop()

if stats:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Lignes absences", stats.get("absence_rows", "—"))
    c2.metric("Lignes congés", stats.get("conge_rows", "—"))
    c3.metric("Période absences", stats.get("period_absence", "—"))
    c4.metric("Période congés", stats.get("period_conge", "—"))

tab_trend, tab_cmp, tab_nat, tab_agents = st.tabs(
    ["Tendances & prévision", "Comparaison", "Par nature", "Top agents"]
)

with tab_trend:
    t1, t2 = st.columns(2)
    for col, monthly, label in [
        (t1, abs_m, "Absences"),
        (t2, cong_m, "Congés"),
    ]:
        with col:
            if monthly.empty:
                st.warning(f"Pas de données {label}")
                continue
            hist, fc = forecast_monthly(
                monthly, metric=metric_key, horizon_months=horizon_fc
            )
            fig = fig_flux_trend(
                hist,
                fc,
                f"{label} — {metric_options[metric_key]}",
                ylabel=metric_options[metric_key],
            )
            st.pyplot(fig, clear_figure=True)
            plt.close(fig)
            timeline = combined_timeline(hist, fc)
            st.dataframe(
                timeline.rename(columns={"valeur": metric_key}),
                use_container_width=True,
                hide_index=True,
            )

with tab_cmp:
    fig_c = fig_absence_vs_conge(abs_m, cong_m, metric=metric_key)
    st.pyplot(fig_c, clear_figure=True)
    plt.close(fig_c)
    if not abs_m.empty and not cong_m.empty:
        merged = abs_m[["mois_str", metric_key]].merge(
            cong_m[["mois_str", metric_key]],
            on="mois_str",
            suffixes=("_absence", "_conge"),
        )
        st.dataframe(merged, use_container_width=True, hide_index=True)

with tab_nat:
    nat_path = proc / "flux_absence_by_nature.parquet"
    if nat_path.exists():
        by_nat = pd.read_parquet(nat_path)
        if "libelle" in by_nat.columns:
            by_nat["libelle"] = by_nat["libelle"].fillna(by_nat.get("nature_code", ""))
            top = (
                by_nat.groupby("libelle", observed=True)[metric_key]
                .sum()
                .sort_values(ascending=False)
                .head(10)
            )
            st.bar_chart(top)
        st.dataframe(
            by_nat.sort_values(["mois", metric_key], ascending=[True, False]).head(50),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.caption("Relancez l’agrégation flux pour voir le détail par nature.")

with tab_agents:
    etl = st.session_state.get("flux_etl")
    if etl:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Top absences (jours)**")
            st.dataframe(etl.get("absence_top_agents"), use_container_width=True, hide_index=True)
        with c2:
            st.markdown("**Top congés (jours)**")
            st.dataframe(etl.get("conge_top_agents"), use_container_width=True, hide_index=True)
    else:
        st.caption("Top agents disponible après un chargement flux dans cette session.")
