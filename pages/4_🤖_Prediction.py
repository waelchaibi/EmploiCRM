"""Page 4 - Prediction"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.prediction import RetirementModel, baseline_retirement_label
from src.utils.helpers import load_config, get_data_path

st.set_page_config(page_title="Prediction", page_icon="🤖", layout="wide")
st.title("🤖 Prédiction Départ Retraite")

config = load_config()

try:
    df = pd.read_parquet(get_data_path('personnel_clean.parquet', is_raw=False))
except:
    st.error("❌ Importez d'abord un fichier")
    st.stop()

retirement_age = config['defaults']['retirement_age']
horizon = config['prediction']['prediction_horizon_years']

# Baseline
st.subheader("1️⃣ Baseline (Règle)")
baseline = baseline_retirement_label(df, retirement_age, horizon)
at_risk = baseline.sum()
pct = (at_risk / len(df) * 100)

col1, col2 = st.columns(2)
with col1:
    st.metric("À risque", int(at_risk), f"{pct:.1f}%")
with col2:
    st.write(f"Règle: age + {horizon} >= {retirement_age}")

# ML Model
st.divider()
st.subheader("2️⃣ Modèle ML")

if st.button("🚀 Entraîner Modèle", type="primary"):
    with st.spinner("Entraînement..."):
        model = RetirementModel(config)
        metrics = model.train(df)
        
        st.session_state['model'] = model
        st.session_state['metrics'] = metrics
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Accuracy", f"{metrics['accuracy']:.4f}")
        with col2:
            st.metric("Precision", f"{metrics['precision']:.4f}")
        with col3:
            st.metric("Recall", f"{metrics['recall']:.4f}")
        with col4:
            st.metric("F1", f"{metrics['f1']:.4f}")
        
        st.success("✅ Modèle entraîné!")

if 'model' in st.session_state:
    model = st.session_state['model']
    predictions = model.predict(df)
    
    st.write("**Agents à risque élevé:**")
    at_risk_high = predictions[predictions['risk_level'] == 'High'].shape[0]
    st.write(f"{at_risk_high} agents ({at_risk_high/len(df)*100:.1f}%)")
