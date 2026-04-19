"""ETL Loader - Load Excel files"""
import pandas as pd
from pathlib import Path
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)

def load_excel(filepath: str) -> Dict[str, pd.DataFrame]:
    """Load all sheets from Excel file"""
    try:
        xls = pd.ExcelFile(filepath)
        sheets = {}
        for sheet_name in xls.sheet_names:
            sheets[sheet_name] = pd.read_excel(filepath, sheet_name=sheet_name)
            logger.info(f"Loaded sheet '{sheet_name}': {len(sheets[sheet_name])} rows")
        return sheets
    except Exception as e:
        logger.error(f"Error loading Excel: {e}")
        raise

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names: lowercase, spaces to underscore"""
    df.columns = (
        df.columns
        .str.lower()
        .str.strip()
        .str.replace(' ', '_')
        .str.replace('[^a-z0-9_]', '', regex=True)
    )
    return df

def rename_columns(df: pd.DataFrame, mapping: Dict[str, str]) -> Tuple[pd.DataFrame, Dict]:
    """Rename columns based on config mapping and log result"""
    errors = {'missing_columns': []}
    df_renamed = df.copy()
    
    for new_name, old_name in mapping.items():
        if old_name not in df.columns:
            errors['missing_columns'].append(old_name)
            logger.warning(f"Column '{old_name}' not found in data")
        else:
            df_renamed = df_renamed.rename(columns={old_name: new_name})
            logger.info(f"Mapped: {old_name} → {new_name}")
    
    return df_renamed, errors

def get_sheet_names(filepath: str) -> list:
    """Get all sheet names from Excel file"""
    xls = pd.ExcelFile(filepath)
    return xls.sheet_names
