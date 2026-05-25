"""Page 4 - Prédiction départ retraite (phase 5)."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.dashboard.labels import prepare_bilan_frame
from src.dashboard.prediction_charts import fig_confusion_matrix, fig_feature_importance
from src.export.exporter import export_xlsx
from src.models.prediction import (
    RetirementModel,
    baseline_retirement_label,
    build_risk_table,
    compare_baseline_vs_ml,
)
from src.data.dataset_store import load_active_personnel
from src.ui.filters import render_emploi_filters
from src.ui.page_setup import after_login
from src.utils.helpers import get_output_path, load_config
from src.utils.params import get_prediction_horizon, get_retirement_age, init_global_params

st.set_page_config(page_title="Prediction", page_icon="🤖", layout="wide")
config = load_config()
after_login("prediction", config)
init_global_params(config)
st.title("🤖 Prédiction — Départ retraite")

try:
    df_raw = load_active_personnel()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

retirement_age = get_retirement_age(config)
horizon = get_prediction_horizon(config)
pred_cfg = config.get("prediction", {})
top_n = int(pred_cfg.get("top_risk_list", 20))

st.markdown("### Filtres")
df_filt, _ = render_emploi_filters(df_raw, config)
df = prepare_bilan_frame(df_filt, config)

st.caption(f"Âge retraite **{retirement_age}** · horizon **{horizon}** ans · effectif **{len(df)}**")

tab_base, tab_ml, tab_eval, tab_list = st.tabs(
    ["Règle métier", "Modèle ML", "Évaluation", "Liste à risque"]
)

with tab_base:
    baseline = baseline_retirement_label(df, retirement_age, horizon)
    at_risk = int(baseline.sum())
    pct = at_risk / len(df) * 100 if len(df) else 0
    c1, c2, c3 = st.columns(3)
    c1.metric("À risque (baseline)", at_risk)
    c2.metric("% effectif", f"{pct:.1f}%")
    c3.metric("Règle", f"âge + {horizon} ≥ {retirement_age}")

    base_df = df.copy()
    base_df["risque_baseline"] = baseline
    show = base_df[base_df["risque_baseline"] == 1]
    cols = [c for c in ("matricule", "age", "seniority", "cat_emp", "direction_libelle", "direction") if c in show.columns]
    st.dataframe(show[cols].head(top_n), use_container_width=True, hide_index=True)

with tab_ml:
    st.markdown(
        "Régression logistique entraînée sur la **même règle** (labels baseline). "
        "Features : âge, ancienneté, catégorie, profil, sexe, direction, qualification, nature agent."
    )
    if st.button("Entraîner le modèle", type="primary", key="train_ml"):
        with st.spinner("Entraînement…"):
            cfg = {
                **config,
                "defaults": {**config["defaults"], "retirement_age": retirement_age},
                "prediction": {
                    **pred_cfg,
                    "prediction_horizon_years": horizon,
                },
            }
            model = RetirementModel(cfg)
            try:
                metrics = model.train(df)
                st.session_state["retirement_model"] = model
                st.session_state["ml_metrics"] = metrics
                st.success("Modèle entraîné.")
            except ValueError as e:
                st.error(str(e))

    if "retirement_model" in st.session_state:
        model = st.session_state["retirement_model"]
        metrics = st.session_state.get("ml_metrics", {})
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Accuracy", f"{metrics.get('accuracy', 0):.3f}")
        c2.metric("Precision", f"{metrics.get('precision', 0):.3f}")
        c3.metric("Recall", f"{metrics.get('recall', 0):.3f}")
        c4.metric("F1", f"{metrics.get('f1', 0):.3f}")
        auc = metrics.get("roc_auc")
        c5.metric("AUC-ROC", f"{auc:.3f}" if auc is not None else "—")

        cmp = compare_baseline_vs_ml(df, model, retirement_age, horizon)
        st.caption(
            f"Accord baseline ↔ ML sur tout l'effectif : **{cmp['agreement_rate']*100:.1f}%**"
        )

with tab_eval:
    metrics = st.session_state.get("ml_metrics")
    if not metrics:
        st.info("Entraînez le modèle dans l'onglet « Modèle ML ».")
    else:
        col_a, col_b = st.columns(2)
        with col_a:
            cm = metrics.get("confusion_matrix", [[0, 0], [0, 0]])
            fig_cm = fig_confusion_matrix(cm, ["Pas départ", "Départ"])
            st.pyplot(fig_cm, clear_figure=True)
            plt.close(fig_cm)
        with col_b:
            imp = metrics.get("feature_importance", [])
            fig_f = fig_feature_importance(imp)
            st.pyplot(fig_f, clear_figure=True)
            plt.close(fig_f)
            st.caption("Rouge = diminue la probabilité · Bleu = l'augmente")

        st.markdown("**Coefficients (top 15)**")
        st.dataframe(
            pd.DataFrame(imp),
            use_container_width=True,
            hide_index=True,
        )

with tab_list:
    if "retirement_model" not in st.session_state:
        st.info("Entraînez le modèle pour obtenir les probabilités.")
    else:
        model = st.session_state["retirement_model"]
        preds = model.predict(df)
        risk_filter = st.selectbox(
            "Niveau de risque",
            ["High", "Medium", "Low", "Tous"],
            index=0,
        )
        level = None if risk_filter == "Tous" else risk_filter
        if level:
            risk_df = build_risk_table(df, preds, top_n=top_n, risk_level=level)
        else:
            merged = df.join(preds).sort_values("probability", ascending=False).head(top_n)
            prefer = (
                "matricule", "age", "seniority", "cat_emp", "direction_libelle",
                "direction", "qualification", "probability", "risk_level", "prediction",
            )
            disp = [c for c in prefer if c in merged.columns]
            risk_df = merged[disp] if disp else merged

        n_high = int((preds["risk_level"].astype(str) == "High").sum())
        st.metric("Agents à risque élevé", n_high, f"{n_high/len(df)*100:.1f}% de l'effectif")
        st.dataframe(risk_df, use_container_width=True, hide_index=True)

        full = df.join(preds).sort_values("probability", ascending=False)
        export_cols = [c for c in full.columns if c in risk_df.columns or c in ("probability", "risk_level", "prediction")]
        export_df = full[export_cols]

        if st.button("Exporter liste à risque (Excel)"):
            path = get_output_path("agents_a_risque.xlsx")
            export_xlsx(export_df, str(path))
            with open(path, "rb") as f:
                st.download_button(
                    "Télécharger",
                    f,
                    file_name="agents_a_risque.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
