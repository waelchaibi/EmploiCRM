"""Orchestration ETL — étapes traçables pour l'UI Import."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional

import pandas as pd

from src.etl.cleaner import clean_personnel
from src.etl.loader import rename_columns
from src.etl.quality import apply_quality_filters, count_unknown_referential
from src.etl.validator import validate_sheets


@dataclass
class ETLResult:
    success: bool
    personnel_clean: Optional[pd.DataFrame] = None
    rejected: Optional[pd.DataFrame] = None
    errors: Dict[str, Any] = field(default_factory=dict)
    steps: list = field(default_factory=list)
    mapping_warnings: list = field(default_factory=list)


def run_etl(
    sheets: Dict[str, pd.DataFrame],
    config: Dict[str, Any],
    source_filename: str = "",
) -> ETLResult:
    """Pipeline complet : validation → mapping → nettoyage → qualité → jointures."""
    result = ETLResult(success=False)
    schema = config["schema"]
    wb = config.get("workbook", {})
    required = wb.get("etl_required") or [
        schema["personnel_sheet"],
        schema["direction_sheet"],
        schema["nature_agent_sheet"],
    ]

    validation = validate_sheets(list(sheets.keys()), required)
    result.steps.append(
        {
            "name": "Validation structure",
            "ok": validation["valid"],
            "detail": f"Feuilles: {', '.join(validation['available'])}",
        }
    )
    if not validation["valid"]:
        result.errors["missing_sheets"] = validation["missing"]
        return result

    personnel_raw = sheets[schema["personnel_sheet"]]
    personnel, map_err = rename_columns(personnel_raw, schema["personnel_columns"])
    result.mapping_warnings = map_err.get("missing_columns", [])
    result.steps.append(
        {
            "name": "Mapping colonnes",
            "ok": True,
            "detail": f"{len(personnel)} lignes, {len(personnel.columns)} colonnes",
        }
    )

    dir_df, _ = rename_columns(
        sheets[schema["direction_sheet"]], schema["direction_columns"]
    )
    nat_df, _ = rename_columns(
        sheets[schema["nature_agent_sheet"]], schema["nature_agent_columns"]
    )

    personnel_clean, etl_errors, rejected = clean_personnel(
        personnel,
        config,
        direction_df=dir_df,
        nature_df=nat_df,
        apply_quality=True,
    )
    result.errors = etl_errors
    result.rejected = rejected if rejected is not None and len(rejected) else None

    result.steps.append(
        {
            "name": "Nettoyage dates & âges",
            "ok": True,
            "detail": f"{etl_errors.get('rows_initial', 0)} lignes parsées",
        }
    )
    result.steps.append(
        {
            "name": "Filtrage qualité (actifs, dates, âge)",
            "ok": etl_errors.get("rows_final", 0) > 0 or etl_errors.get("rows_excluded", 0) == 0,
            "detail": (
                f"{etl_errors.get('rows_excluded', 0)} exclues — "
                f"{etl_errors.get('rows_final', 0)} restantes"
            ),
        }
    )
    result.steps.append(
        {
            "name": "Jointures DIRECTION / NATUREAGENT",
            "ok": True,
            "detail": "Libellés direction et nature agent",
        }
    )

    unknown_dir = count_unknown_referential(
        personnel_clean, "direction_libelle", "direction"
    )
    unknown_nat = count_unknown_referential(
        personnel_clean, "nature_agent_libelle", "nature_agent"
    )
    result.errors["unknown_direction"] = unknown_dir
    result.errors["unknown_nature_agent"] = unknown_nat

    result.personnel_clean = personnel_clean
    result.success = len(personnel_clean) > 0
    result.steps.append(
        {
            "name": "Dataset analytique",
            "ok": result.success,
            "detail": f"{len(personnel_clean)} actifs valides"
            if result.success
            else "Aucune ligne valide",
        }
    )
    result.errors["source_file"] = source_filename
    return result
