"""ETL Cleaner - Clean and transform data"""
import pandas as pd
from typing import Tuple, Dict, List
import logging

from src.etl.referential import normalize_join_key

logger = logging.getLogger(__name__)


def parse_dates(series: pd.Series, formats: List[str]) -> pd.Series:
    """Parse dates with multiple formats - log failures"""
    parsed = pd.Series(pd.NaT, index=series.index)

    for fmt in formats:
        mask = parsed.isna() & series.notna()
        if mask.sum() == 0:
            break
        try:
            parsed[mask] = pd.to_datetime(series[mask], format=fmt, errors='coerce')
            success_count = (~parsed[mask].isna()).sum()
            if success_count > 0:
                logger.info(f"Parsed {success_count} dates with format '{fmt}'")
        except Exception as e:
            logger.debug(f"Format '{fmt}' failed: {e}")

    failed = series.notna() & parsed.isna()
    if failed.sum() > 0:
        logger.warning(
            f"Failed to parse {failed.sum()} dates. Sample values: {series[failed].head(3).tolist()}"
        )

    return parsed


def calculate_age(birth_dates: pd.Series) -> pd.Series:
    """Calculate age in years from birth date"""
    today = pd.Timestamp.now()
    ages = (today - birth_dates).dt.days // 365.25
    return ages.astype('Int64')


def calculate_seniority(hire_dates: pd.Series) -> pd.Series:
    """Calculate seniority in years from hire date"""
    today = pd.Timestamp.now()
    years = (today - hire_dates).dt.days / 365.25
    return years.round(2)


def _merge_libelle(
    df: pd.DataFrame,
    left_key: str,
    ref: pd.DataFrame | None,
    libelle_col: str,
) -> pd.DataFrame:
    """Jointure gauche sur code normalisé → libellé référentiel."""
    if left_key not in df.columns:
        df[libelle_col] = pd.NA
        return df
    if ref is None or ref.empty:
        df[libelle_col] = pd.NA
        return df
    if 'code' not in ref.columns or 'libelle' not in ref.columns:
        logger.warning("Référentiel incomplet (attendu: code, libelle)")
        df[libelle_col] = pd.NA
        return df

    tmp = ref[['code', 'libelle']].copy()
    tmp['code'] = normalize_join_key(tmp['code'])
    tmp = tmp.drop_duplicates(subset=['code'], keep='first')

    out = df.copy()
    out[left_key] = normalize_join_key(out[left_key])
    out = out.merge(tmp, left_on=left_key, right_on='code', how='left')
    out = out.drop(columns=['code'], errors='ignore')
    out = out.rename(columns={'libelle': libelle_col})
    return out


def clean_personnel(
    df: pd.DataFrame,
    config: Dict,
    direction_df: pd.DataFrame | None = None,
    nature_df: pd.DataFrame | None = None,
) -> Tuple[pd.DataFrame, Dict]:
    """Clean and validate personnel data (+ libellés direction / nature agent)."""

    df = df.copy()
    errors = {
        'invalid_dates': 0,
        'invalid_age': 0,
        'incoherent_records': 0,
        'rows_excluded': 0,
    }

    date_formats = config.get('date_formats', ['%d/%m/%Y', '%Y-%m-%d'])

    logger.info(f"Parsing dates with formats: {date_formats}")

    if 'date_naissance' in df.columns:
        df['date_naissance'] = parse_dates(df['date_naissance'], date_formats)
        logger.info(
            f"date_naissance: {df['date_naissance'].notna().sum()} valid dates out of {len(df)}"
        )

    if 'date_recrutement' in df.columns:
        df['date_recrutement'] = parse_dates(df['date_recrutement'], date_formats)
        logger.info(
            f"date_recrutement: {df['date_recrutement'].notna().sum()} valid dates out of {len(df)}"
        )

    if 'date_naissance' in df.columns:
        df['age'] = calculate_age(df['date_naissance'])
        logger.info(
            f"Age calculated: min={df['age'].min()}, max={df['age'].max()}, mean={df['age'].mean():.1f}"
        )

    if 'date_recrutement' in df.columns:
        df['seniority'] = calculate_seniority(df['date_recrutement'])
        logger.info(
            f"Seniority calculated: min={df['seniority'].min()}, max={df['seniority'].max()}, mean={df['seniority'].mean():.1f}"
        )

    errors['rows_excluded'] = 0
    df_clean = df.copy()

    df_clean = _merge_libelle(
        df_clean, 'direction_code', direction_df, 'direction_libelle'
    )
    df_clean = _merge_libelle(
        df_clean, 'nature_agent_code', nature_df, 'nature_agent_libelle'
    )

    rename_map = {
        'direction_code': 'direction',
        'nature_agent_code': 'nature_agent',
    }
    df_clean = df_clean.rename(columns=rename_map)

    for col in df_clean.columns:
        if df_clean[col].dtype == 'object':
            df_clean[col] = df_clean[col].astype(str)
            logger.info(f"Converted {col} to string")

    logger.info(f"Cleaned rows: {len(df_clean)}")
    return df_clean, errors
