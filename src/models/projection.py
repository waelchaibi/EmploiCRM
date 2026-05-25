"""Projection effectifs — scénarios, segments, besoin recrutement."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd


def departures_by_year(
    df: pd.DataFrame,
    retirement_age: int,
    years: int,
    age_col: str = "age",
) -> List[int]:
    """Départs estimés par année (règle : atteint l'âge retraite pendant l'année y)."""
    age = pd.to_numeric(df[age_col], errors="coerce")
    out: List[int] = []
    for y in range(1, years + 1):
        n = int(((age + y - 1 < retirement_age) & (age + y >= retirement_age)).sum())
        out.append(n)
    return out


def retirement_pressure_rate(
    df: pd.DataFrame,
    retirement_age: int,
    horizon: int,
    age_col: str = "age",
) -> float:
    """Taux annuel moyen (départs à risque / effectif / horizon) — fallback."""
    if len(df) == 0 or horizon <= 0:
        return 0.01
    age = pd.to_numeric(df[age_col], errors="coerce")
    at_risk = int((age + horizon >= retirement_age).sum())
    return max(at_risk / len(df) / horizon, 0.001)


def _recruitment_for_year(
    departures: int,
    recruitment: int,
    scenario: str,
) -> int:
    if scenario == "none":
        return 0
    if scenario == "targeted":
        return max(recruitment, departures)
    return recruitment


def project_headcount(
    current: int,
    retirement_rate: float,
    recruitment: int,
    years: int,
    scenario: str = "constant",
    departures_schedule: Optional[List[int]] = None,
) -> Dict[str, Any]:
    """Projette l'effectif global sur `years` années."""
    result: Dict[str, Any] = {
        "year": [],
        "headcount": [],
        "departures": [],
        "recruitments": [],
        "scenario": scenario,
    }
    h = current
    for y in range(years + 1):
        result["year"].append(y)
        result["headcount"].append(h)
        if y == 0:
            result["departures"].append(0)
            result["recruitments"].append(0)
        else:
            dep = (
                departures_schedule[y - 1]
                if departures_schedule and y - 1 < len(departures_schedule)
                else max(1, int(h * retirement_rate))
            )
            rec = _recruitment_for_year(dep, recruitment, scenario)
            result["departures"].append(dep)
            result["recruitments"].append(rec)
            h = h - dep + rec
    return result


def project_from_dataframe(
    df: pd.DataFrame,
    retirement_age: int,
    recruitment: int,
    years: int,
    scenario: str = "constant",
) -> Dict[str, Any]:
    """Projection basée sur la pyramide des âges (départs par cohorte)."""
    deps = departures_by_year(df, retirement_age, years)
    rate = retirement_pressure_rate(df, retirement_age, years)
    proj = project_headcount(
        len(df),
        rate,
        recruitment,
        years,
        scenario,
        departures_schedule=deps,
    )
    proj["total_departures"] = sum(deps)
    proj["departures_schedule"] = deps
    return proj


def recruitment_to_stabilize(
    df: pd.DataFrame,
    retirement_age: int,
    years: int,
    scenario: str = "constant",
) -> Dict[str, Any]:
    """
    Recrutements nécessaires pour maintenir l'effectif actuel.
    - constant : moyenne annuelle = total départs / années
    - targeted : chaque année compense les départs
    - none : gap = total départs (pas de recrutement)
    """
    deps = departures_by_year(df, retirement_age, years)
    total_dep = sum(deps)
    current = len(df)
    if scenario == "none":
        return {
            "total_departures": total_dep,
            "annual_recruitment": 0,
            "total_recruitment": 0,
            "gap_vs_initial": total_dep,
            "final_headcount": current - total_dep,
        }
    if scenario == "targeted":
        return {
            "total_departures": total_dep,
            "annual_recruitment": None,
            "total_recruitment": total_dep,
            "per_year": deps,
            "gap_vs_initial": 0,
            "final_headcount": current,
        }
    annual = int(round(total_dep / years)) if years else 0
    if annual == 0 and total_dep > 0:
        annual = 1
    total_rec = annual * years
    return {
        "total_departures": total_dep,
        "annual_recruitment": annual,
        "total_recruitment": total_rec,
        "gap_vs_initial": max(0, total_dep - total_rec),
        "final_headcount": current - total_dep + total_rec,
    }


def project_by_group(
    df: pd.DataFrame,
    group_col: str,
    retirement_age: int,
    recruitment: int,
    years: int,
    scenario: str = "constant",
    min_size: int = 1,
) -> Dict[str, Dict[str, Any]]:
    """Projection par segment (catégorie, direction, …)."""
    if group_col not in df.columns:
        return {}
    results: Dict[str, Dict[str, Any]] = {}
    for key, grp in df.groupby(group_col, dropna=False):
        label = str(key).strip()
        if label.lower() in ("nan", "none", "") or len(grp) < min_size:
            continue
        proj = project_from_dataframe(grp, retirement_age, recruitment, years, scenario)
        proj["current"] = len(grp)
        results[label] = proj
    return results


def compare_scenarios(
    df: pd.DataFrame,
    retirement_age: int,
    recruitment: int,
    years: int,
    scenario_codes: List[str],
) -> pd.DataFrame:
    """Tableau comparatif effectif final par scénario."""
    rows = []
    for code in scenario_codes:
        p = project_from_dataframe(df, retirement_age, recruitment, years, code)
        stab = recruitment_to_stabilize(df, retirement_age, years, code)
        rows.append(
            {
                "scenario": code,
                "effectif_initial": len(df),
                "effectif_final": p["headcount"][-1],
                "total_departs": p["total_departures"],
                "recrutement_annuel_stabilisation": stab.get("annual_recruitment"),
                "recrutement_total_stabilisation": stab.get("total_recruitment"),
            }
        )
    return pd.DataFrame(rows)


def project_by_category(
    df: pd.DataFrame,
    config: Dict[str, Any],
    recruitment: int = 0,
    years: int = 5,
    scenario: str = "constant",
    cat_col: str = "cat_emp",
) -> Dict[str, Dict[str, Any]]:
    """Rétrocompat — utilise colonne bilan si présente."""
    col = cat_col if cat_col in df.columns else "categorie"
    retirement_age = config.get("defaults", {}).get("retirement_age", 62)
    return project_by_group(df, col, retirement_age, recruitment, years, scenario)
