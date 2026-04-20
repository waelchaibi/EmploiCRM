"""Tabular summaries for bilan EMPLOI style."""
from __future__ import annotations

import pandas as pd


def _pct(n: int, total: int) -> str:
    if total <= 0:
        return "—"
    return f"{100.0 * n / total:.2f}%"


def table_principaux_indicateurs(df: pd.DataFrame) -> pd.DataFrame:
    """Une colonne indicateur + valeur (jeu actuel, style rapport)."""
    total = len(df)
    rows = []
    rows.append({"Indicateur": "Effectif total", "Valeur": str(total)})

    if "cat_emp" in df.columns and total:
        vc = df["cat_emp"].value_counts()
        for lab in ["Cadre", "Maîtrise", "Exécution", "Autre"]:
            n = int(vc.get(lab, 0))
            rows.append(
                {
                    "Indicateur": f"  — {lab}",
                    "Valeur": f"{n} ({_pct(n, total)})",
                }
            )

    if "profil_emp" in df.columns and total:
        vc = df["profil_emp"].value_counts()
        for lab in ["Personnel technique", "Personnel de gestion", "Autre"]:
            n = int(vc.get(lab, 0))
            rows.append(
                {
                    "Indicateur": f"Profil — {lab}",
                    "Valeur": f"{n} ({_pct(n, total)})",
                }
            )

    if "genre_emp" in df.columns and total:
        for g, label in [("H", "Hommes"), ("F", "Femmes")]:
            n = int((df["genre_emp"] == g).sum())
            rows.append(
                {
                    "Indicateur": f"Genre — {label}",
                    "Valeur": f"{n} ({_pct(n, total)})",
                }
            )

    if "age" in df.columns and df["age"].notna().any():
        m = float(df["age"].mean())
        y, mo = int(m), int(round((m % 1) * 12))
        rows.append({"Indicateur": "Âge moyen", "Valeur": f"{y} ans et {mo} mois"})
    else:
        rows.append({"Indicateur": "Âge moyen", "Valeur": "—"})

    if "seniority" in df.columns and df["seniority"].notna().any():
        m = float(df["seniority"].mean())
        y, mo = int(m), int(round((m % 1) * 12))
        rows.append(
            {"Indicateur": "Ancienneté moyenne", "Valeur": f"{y} ans et {mo} mois"}
        )
    else:
        rows.append({"Indicateur": "Ancienneté moyenne", "Valeur": "—"})

    if "qualification" in df.columns and total:
        qual = (
            df["qualification"]
            .replace("nan", pd.NA)
            .dropna()
        )
        if len(qual) > 0:
            vc = qual.value_counts().head(5)
            for lab, n in vc.items():
                lab_s = str(lab)[:80]
                rows.append(
                    {
                        "Indicateur": f"  — Qualif. {lab_s}",
                        "Valeur": f"{int(n)} ({_pct(int(n), total)})",
                    }
                )

    return pd.DataFrame(rows)


def table_categorie_x_profil(df: pd.DataFrame) -> pd.DataFrame:
    if not {"cat_emp", "profil_emp"}.issubset(df.columns):
        return pd.DataFrame()
    ct = pd.crosstab(df["profil_emp"], df["cat_emp"], margins=True)
    return ct


def table_genre_x_categorie(df: pd.DataFrame) -> pd.DataFrame:
    if not {"genre_emp", "cat_emp"}.issubset(df.columns):
        return pd.DataFrame()
    return pd.crosstab(df["genre_emp"], df["cat_emp"], margins=True)


def table_direction_top(df: pd.DataFrame, n: int = 20) -> pd.DataFrame:
    if "direction" not in df.columns or len(df) == 0:
        return pd.DataFrame()
    t = len(df)
    if "direction_libelle" in df.columns:
        disp = df["direction_libelle"].astype(str)
        disp = disp.where(
            disp.str.lower() != "nan", df["direction"].astype(str)
        )
    else:
        disp = df["direction"].astype(str)
    vc = disp.value_counts().head(n)
    out = pd.DataFrame(
        {
            "Direction": vc.index.astype(str),
            "Effectif": vc.values.astype(int),
            "%": [round(100 * v / t, 2) for v in vc.values],
        }
    )
    return out.reset_index(drop=True)


def table_nature_agent(df: pd.DataFrame, n: int = 20) -> pd.DataFrame:
    if "nature_agent" not in df.columns or len(df) == 0:
        return pd.DataFrame()
    t = len(df)
    if "nature_agent_libelle" in df.columns:
        disp = df["nature_agent_libelle"].astype(str)
        disp = disp.where(
            disp.str.lower() != "nan", df["nature_agent"].astype(str)
        )
    else:
        disp = df["nature_agent"].astype(str)
    vc = disp.value_counts().head(n)
    return pd.DataFrame(
        {
            "Nature agent": vc.index.astype(str),
            "Effectif": vc.values.astype(int),
            "%": [round(100 * v / t, 2) for v in vc.values],
        }
    ).reset_index(drop=True)


def table_qualification(df: pd.DataFrame, top: int = 20) -> pd.DataFrame:
    if "qualification" not in df.columns or len(df) == 0:
        return pd.DataFrame()
    q = df["qualification"].replace("nan", pd.NA).dropna()
    if q.empty:
        return pd.DataFrame()
    vc = q.value_counts().head(top)
    tt = len(df)
    return pd.DataFrame(
        {
            "Qualification": vc.index.astype(str),
            "Effectif": vc.values.astype(int),
            "%": [round(100 * int(v) / tt, 2) for v in vc.values],
        }
    ).reset_index(drop=True)

