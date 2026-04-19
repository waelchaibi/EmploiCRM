"""Test KPI - Unit tests for KPI calculator"""
import pytest
import pandas as pd
from src.kpi.calculator import KPICalculator

@pytest.fixture
def sample_df():
    """Create sample data"""
    return pd.DataFrame({
        'age': [30, 40, 50, 55, 60],
        'seniority': [2.5, 5.0, 10.0, 15.0, 20.0],
        'categorie': ['CADRE', 'EXECUTION', 'MAITRISE', 'CADRE', 'EXECUTION'],
        'profil': ['GESTION', 'TECHNIQUE', 'GESTION', 'TECHNIQUE', 'GESTION'],
        'sexe': ['M', 'F', 'M', 'F', 'M'],
        'direction': ['DG', 'DG', 'HR', 'HR', 'IT'],
    })

def test_effectif_total(sample_df):
    """Test total headcount"""
    calc = KPICalculator(sample_df, {})
    assert calc.effectif_total() == 5

def test_by_category(sample_df):
    """Test category distribution"""
    calc = KPICalculator(sample_df, {})
    result = calc.by_category()
    assert result['counts']['CADRE'] == 2
    assert result['counts']['EXECUTION'] == 2

def test_age_stats(sample_df):
    """Test age statistics"""
    calc = KPICalculator(sample_df, {})
    result = calc.age_stats()
    assert result['mean'] == 47.0
    assert result['min'] == 30
    assert result['max'] == 60

def test_all_kpis(sample_df):
    """Test all KPIs"""
    calc = KPICalculator(sample_df, {'defaults': {'retirement_age': 60}})
    kpis = calc.all_kpis()
    assert 'effectif' in kpis
    assert 'category' in kpis
    assert 'age' in kpis
    assert 'risk_5y' in kpis

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
