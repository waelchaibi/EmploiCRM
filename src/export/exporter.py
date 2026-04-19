"""Exporter - Export to various formats"""
import pandas as pd
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

def export_xlsx(df: pd.DataFrame, output_path: str) -> None:
    """Export DataFrame to Excel"""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(output_path, index=False)
    logger.info(f"Exported to Excel: {output_path}")

def export_csv(df: pd.DataFrame, output_path: str) -> None:
    """Export DataFrame to CSV"""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    logger.info(f"Exported to CSV: {output_path}")

def export_parquet(df: pd.DataFrame, output_path: str) -> None:
    """Export DataFrame to Parquet"""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, engine='pyarrow')
    logger.info(f"Exported to Parquet: {output_path}")

def export_json(data: dict, output_path: str) -> None:
    """Export dict to JSON"""
    import json
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    logger.info(f"Exported to JSON: {output_path}")
