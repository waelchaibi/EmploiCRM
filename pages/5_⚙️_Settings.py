"""Page 5 - Settings"""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.helpers import load_config

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")
st.title("⚙️ Configuration")

config = load_config()

st.write("**Configuration actuelle (config/config.yml):**")

with st.expander("Paramètres RH"):
    st.json(config['defaults'])

with st.expander("Schéma"):
    st.json(config['schema'])

with st.expander("Formats Dates"):
    st.write(config['date_formats'])

st.info("💡 Modifiez config/config.yml pour changer les paramètres")
