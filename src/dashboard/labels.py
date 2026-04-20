"""Normalize raw RH labels toward bilan-style buckets (codes + texte)."""
from __future__ import annotations

from typing import Any, Dict, Optional

import pandas as pd

from src.etl.referential import canonical_scalar, normalize_join_key


def _code_map_from_config(raw: Optional[Dict]) -> Dict[str, str]:
    """Construit une table code → libellé (clés toutes formes canoniques)."""
    if not raw:
        return {}
    out: Dict[str, str] = {}
    for k, v in raw.items():
        label = str(v)
        ck = canonical_scalar(k)
        if ck:
            out[ck] = label
        # Doublons explicites si la config mélange int / str / espaces
        sk = str(k).strip()
        if sk and sk != ck:
            out.setdefault(canonical_scalar(sk), label)
    return out


def _normalize_categorie_regex(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.lower()
    cad = s.str.contains("cadre", case=False, na=False)
    mai = s.str.contains("ma[iî]tr", case=False, na=False) & ~cad
    exe = s.str.contains("ex[eé]cut", case=False, na=False) & ~cad & ~mai
    out = pd.Series("Autre", index=series.index, dtype=object)
    out.loc[exe] = "Exécution"
    out.loc[mai] = "Maîtrise"
    out.loc[cad] = "Cadre"
    out.loc[s.isin(["nan", "none", ""])] = "Autre"
    return out


def normalize_categorie(series: pd.Series, config: Optional[Dict[str, Any]] = None) -> pd.Series:
    """Codes (ex. PERS_CATPERS_9) via config `bilan_labels.categorie_codes`, sinon libellés."""
    cmap = {}
    if config:
        cmap = _code_map_from_config(
            (config.get("bilan_labels") or {}).get("categorie_codes")
        )
    s_key = normalize_join_key(series)
    fallback = _normalize_categorie_regex(series)
    if not cmap:
        return fallback
    mapped = s_key.map(cmap)
    return mapped.where(mapped.notna(), fallback)


def _normalize_profil_regex(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.lower()
    tech = s.str.contains(
        r"tech|ingén|ingeni|ingé|labor|opérat|operat|explor|prod|forage|sivp",
        case=False,
        na=False,
    )
    gest = s.str.contains(
        r"gest|admin|financ|compta|jurid|rh|ressource|commercial|commun",
        case=False,
        na=False,
    )
    out = pd.Series("Autre", index=series.index, dtype=object)
    out.loc[tech & ~gest] = "Personnel technique"
    out.loc[~tech & gest] = "Personnel de gestion"
    out.loc[tech & gest] = "Personnel technique"
    out.loc[s.isin(["nan", "none", ""])] = "Autre"
    return out


def normalize_profil(series: pd.Series, config: Optional[Dict[str, Any]] = None) -> pd.Series:
    """Codes (ex. PERS_NATPERS_9) via `bilan_labels.profil_codes`, sinon mots-clés."""
    pmap = {}
    if config:
        pmap = _code_map_from_config(
            (config.get("bilan_labels") or {}).get("profil_codes")
        )
    s_key = normalize_join_key(series)
    fallback = _normalize_profil_regex(series)
    if not pmap:
        return fallback
    mapped = s_key.map(pmap)
    return mapped.where(mapped.notna(), fallback)


def normalize_genre(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.upper()
    out = pd.Series("Autre", index=series.index, dtype=object)
    hom = s.isin(["M", "H", "0", "1", "MASCULIN", "HOMME"]) | s.str.match(
        r"^(M\.?|H\.?)$", na=False
    )
    fem = s.isin(["F", "2", "FEMININ", "FÉMININ", "FEMME"]) | s.str.match(r"^F\.?$", na=False)
    out.loc[hom] = "H"
    out.loc[fem] = "F"
    out.loc[s.isin(["NAN", "NONE", ""])] = "Autre"
    return out


def prepare_bilan_frame(
    df: pd.DataFrame, config: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Copie avec colonnes bilan (cat_emp, profil_emp, genre_emp)."""
    out = df.copy()
    if "categorie" in out.columns:
        out["cat_emp"] = normalize_categorie(out["categorie"], config)
    else:
        out["cat_emp"] = "Autre"
    if "profil" in out.columns:
        out["profil_emp"] = normalize_profil(out["profil"], config)
    else:
        out["profil_emp"] = "Autre"
    if "sexe" in out.columns:
        out["genre_emp"] = normalize_genre(out["sexe"])
    else:
        out["genre_emp"] = "Autre"
    return out
