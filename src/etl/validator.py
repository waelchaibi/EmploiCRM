"""ETL Validator - Validation and error reporting"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List

def validate_sheets(sheets: List[str], required: List[str]) -> Dict:
    """Validate required sheets exist"""
    missing = set(required) - set(sheets)
    return {
        'valid': len(missing) == 0,
        'missing': list(missing),
        'available': sheets,
    }

def format_error_summary(errors: Dict) -> str:
    """Format errors for display"""
    lines = []
    if errors.get('rows_excluded', 0) > 0:
        lines.append(f"❌ {errors['rows_excluded']} rows excluded (invalid dates/age)")
    if errors.get('invalid_dates', 0) > 0:
        lines.append(f"⚠️ {errors['invalid_dates']} invalid dates")
    if errors.get('invalid_age', 0) > 0:
        lines.append(f"⚠️ {errors['invalid_age']} invalid ages")
    
    return '\n'.join(lines) if lines else "✅ No errors"

def save_report(errors: Dict, output_path: str) -> None:
    """Save error report as JSON"""
    report = {
        'timestamp': datetime.now().isoformat(),
        'errors': errors,
    }
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2)
