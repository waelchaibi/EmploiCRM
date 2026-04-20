"""Page 1 - Import & ETL"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.etl.loader import load_excel, rename_columns
from src.etl.cleaner import clean_personnel
from src.etl.validator import validate_sheets, format_error_summary
from src.utils.helpers import load_config, get_data_path, ensure_project_dirs

ensure_project_dirs()
logger = logging.getLogger(__name__)

st.set_page_config(page_title="Import", page_icon="📥", layout="wide")
st.title("📥 Import & Préparation des Données")

config = load_config()

st.markdown("""
Uploadez votre fichier Excel contenant:
- **PERSONNEL**: données agents
- **DIRECTION**: référentiel
- **NATUREAGENT**: référentiel
""")

uploaded = st.file_uploader("Charger Excel", type=['xls', 'xlsx'])

if uploaded:
    # Save uploaded file
    raw_path = get_data_path(uploaded.name, is_raw=True)
    with open(raw_path, 'wb') as f:
        f.write(uploaded.getbuffer())
    
    st.success(f"✅ {uploaded.name} reçu")
    
    try:
        # Load and validate
        data = load_excel(str(raw_path))
        st.write(f"Feuilles: {list(data.keys())}")
        
        # Validate required sheets
        validation = validate_sheets(list(data.keys()), ['PERSONNEL', 'DIRECTION', 'NATUREAGENT'])
        
        if not validation['valid']:
            st.error(f"❌ Feuilles manquantes: {validation['missing']}")
            st.stop()
        
        # Clean
        if st.button("Lancer ETL", type="primary"):
            with st.spinner("Nettoyage..."):
                # Get column mapping from config
                col_mapping = config['schema']['personnel_columns']
                
                # Rename columns
                personnel, mapping_errors = rename_columns(data['PERSONNEL'], col_mapping)
                
                if mapping_errors['missing_columns']:
                    st.warning(f"⚠️ Colonnes manquantes: {mapping_errors['missing_columns']}")
                
                st.write(f"**Colonnes mappées:** {len(col_mapping)} colonnes")
                st.write(f"**Avant nettoyage:** {len(personnel)} enregistrements")
                
                # Log sample data
                st.write("**Aperçu données:**")
                preview_cols = ['matricule', 'date_naissance', 'date_recrutement']
                for c in ('qualification', 'direction_code', 'nature_agent_code'):
                    if c in personnel.columns:
                        preview_cols.append(c)
                st.dataframe(personnel[preview_cols].head(5))

                schema = config['schema']
                dir_df, _ = rename_columns(
                    data[schema['direction_sheet']], schema['direction_columns']
                )
                nat_df, _ = rename_columns(
                    data[schema['nature_agent_sheet']], schema['nature_agent_columns']
                )

                # Clean (+ jointures référentiels)
                personnel_clean, errors = clean_personnel(
                    personnel, config, direction_df=dir_df, nature_df=nat_df
                )
                
                st.write(f"**Après nettoyage:** {len(personnel_clean)} enregistrements valides")
                st.write(f"**Erreurs:** {format_error_summary(errors)}")
                
                if len(personnel_clean) > 0:
                    # Export
                    processed_path = get_data_path('personnel_clean.parquet', is_raw=False)
                    personnel_clean.to_parquet(processed_path)
                    
                    st.session_state['personnel_clean'] = personnel_clean
                    st.success("✅ ETL complété!")
                else:
                    st.error("❌ Aucun enregistrement valide après nettoyage!")
                    
    except Exception as e:
        st.error(f"❌ Erreur: {e}")
        import traceback
        st.write(traceback.format_exc())
