"""Analyse structure RH.xls / RH.xlsx — génère outputs/rh_analysis.json."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from src.utils.helpers import PROJECT_ROOT, get_output_path


def probe_workbook(path: Path | str) -> Dict[str, Any]:
    path = Path(path)
    xls = pd.ExcelFile(path)
    report: Dict[str, Any] = {"file": str(path.resolve()), "sheets": {}}
    for sn in xls.sheet_names:
        df = pd.read_excel(path, sheet_name=sn)
        cols = {}
        for c in df.columns:
            s = df[c]
            vc = s.dropna().astype(str).str.strip().value_counts().head(12)
            cols[str(c)] = {
                "dtype": str(s.dtype),
                "null_pct": round(float(s.isna().mean() * 100), 1),
                "nunique": int(s.nunique()),
                "top_values": {str(k): int(v) for k, v in vc.items()},
            }
        report["sheets"][sn] = {"rows": len(df), "columns": cols}
    return report


def save_probe_report(path: Path | str, out_path: Path | None = None) -> Path:
    report = probe_workbook(path)
    out = out_path or get_output_path("rh_analysis.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    return out


def find_rh_file() -> Path | None:
    raw = PROJECT_ROOT / "data" / "raw"
    for name in ("RH.xlsx", "RH.xls"):
        p = raw / name
        if p.exists():
            return p
    return None
