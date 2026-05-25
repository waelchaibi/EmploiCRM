"""ETL Validator - Validation and error reporting"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

import pandas as pd


def validate_sheets(sheets: List[str], required: List[str]) -> Dict:
    """Validate required sheets exist"""
    missing = set(required) - set(sheets)
    return {
        'valid': len(missing) == 0,
        'missing': list(missing),
        'available': sheets,
    }


def format_error_summary(errors: Dict[str, Any]) -> str:
    """Format errors for display"""
    lines = []
    initial = errors.get('rows_initial')
    final = errors.get('rows_final')
    if initial is not None and final is not None:
        lines.append(f"📊 {initial} lignes → **{final}** valides")

    ex = errors.get('rows_excluded', 0)
    if ex > 0:
        lines.append(f"❌ {ex} lignes exclues")
        by = errors.get('by_reason') or {}
        labels = {
            'non_actif': 'Non actifs',
            'dates_invalides': 'Dates invalides',
            'age_hors_plage': 'Âge hors plage',
            'dates_incoherentes': 'Dates incohérentes',
        }
        for key, n in by.items():
            lines.append(f"  • {labels.get(key, key)}: {n}")

    ud = errors.get('unknown_direction', 0)
    un = errors.get('unknown_nature_agent', 0)
    if ud:
        lines.append(f"⚠️ {ud} direction(s) sans libellé référentiel")
    if un:
        lines.append(f"⚠️ {un} nature(s) agent sans libellé référentiel")

    return '\n'.join(lines) if lines else "✅ Aucune anomalie bloquante"


def build_error_report(errors: Dict, rejected: pd.DataFrame | None = None) -> Dict:
    """Payload JSON pour export rapport."""
    report = {
        'timestamp': datetime.now().isoformat(),
        'summary': errors,
    }
    if rejected is not None and len(rejected):
        report['rejected_sample'] = rejected.head(100).to_dict(orient='records')
        report['rejected_count'] = len(rejected)
    return report


def save_report(errors: Dict, output_path: str, rejected: pd.DataFrame | None = None) -> None:
    """Save error report as JSON"""
    report = build_error_report(errors, rejected)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
