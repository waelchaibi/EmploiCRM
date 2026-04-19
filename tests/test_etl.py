"""Test ETL - Unit tests for ETL pipeline"""
import pytest
import pandas as pd
from src.etl.loader import normalize_columns
from src.etl.cleaner import calculate_age, calculate_seniority

def test_normalize_columns():
    """Test column normalization"""
    df = pd.DataFrame({'Test Column': [1, 2], 'Other Value': [3, 4]})
    result = normalize_columns(df)
    assert 'test_column' in result.columns
    assert 'other_value' in result.columns

def test_calculate_age():
    """Test age calculation"""
    dates = pd.Series([
        pd.Timestamp('1985-01-01'),
        pd.Timestamp('1990-01-01'),
    ])
    ages = calculate_age(dates)
    assert ages[0] > 30
    assert ages[1] > 25

def test_calculate_seniority():
    """Test seniority calculation"""
    dates = pd.Series([
        pd.Timestamp('2015-01-01'),
        pd.Timestamp('2020-01-01'),
    ])
    sen = calculate_seniority(dates)
    assert sen[0] > 8
    assert sen[1] > 3

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
