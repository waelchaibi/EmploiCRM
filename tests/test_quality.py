"""Tests règles qualité ETL."""
import pandas as pd
import pytest

from src.etl.quality import apply_quality_filters


@pytest.fixture
def sample_config():
    return {
        "cleaning": {
            "age_min": 16,
            "age_max": 75,
            "active_status_values": ["0"],
        }
    }


def test_filter_inactive(sample_config):
    df = pd.DataFrame(
        {
            "etat": [0, 2],
            "date_naissance": pd.to_datetime(["1990-01-01", "1980-01-01"]),
            "date_recrutement": pd.to_datetime(["2015-01-01", "2000-01-01"]),
            "age": [34, 44],
        }
    )
    valid, rejected, stats = apply_quality_filters(df, sample_config)
    assert len(valid) == 1
    assert stats["inactive_excluded"] == 1


def test_incoherent_dates(sample_config):
    df = pd.DataFrame(
        {
            "etat": ["actif"],
            "date_naissance": pd.to_datetime(["1990-01-01"]),
            "date_recrutement": pd.to_datetime(["1985-01-01"]),
            "age": [35],
        }
    )
    valid, _, stats = apply_quality_filters(df, sample_config)
    assert len(valid) == 0
    assert stats["incoherent_records"] == 1
