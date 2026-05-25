"""KPI Calculator - Compute HR indicators"""
import pandas as pd
from typing import Dict

from src.kpi.brackets import distribution_in_brackets


class KPICalculator:
    """Calculate all HR EMPLOI indicators"""
    
    def __init__(self, df: pd.DataFrame, config: Dict):
        self.df = df
        self.config = config
    
    def effectif_total(self) -> int:
        """Total headcount"""
        return len(self.df)

    def _empty(self) -> bool:
        return len(self.df) == 0
    
    def by_category(self) -> Dict:
        """Distribution by category (Exécution/Maîtrise/Cadre)"""
        if self._empty():
            return {'counts': {}, 'percentages': {}}
        counts = self.df['categorie'].value_counts()
        return {
            'counts': counts.to_dict(),
            'percentages': (counts / len(self.df) * 100).round(2).to_dict(),
        }
    
    def by_profile(self) -> Dict:
        """Distribution by profile (Gestion/Technique)"""
        if self._empty():
            return {'counts': {}, 'percentages': {}}
        counts = self.df['profil'].value_counts()
        return {
            'counts': counts.to_dict(),
            'percentages': (counts / len(self.df) * 100).round(2).to_dict(),
        }
    
    def by_gender(self) -> Dict:
        """Distribution by gender (M/F)"""
        if self._empty():
            return {'counts': {}, 'percentages': {}}
        counts = self.df['sexe'].value_counts()
        return {
            'counts': counts.to_dict(),
            'percentages': (counts / len(self.df) * 100).round(2).to_dict(),
        }
    
    def age_stats(self) -> Dict:
        """Age statistics"""
        age_data = self.df['age'].dropna()
        if age_data.empty:
            return {'mean': float('nan'), 'min': 0, 'max': 0, 'std': 0.0}
        return {
            'mean': round(age_data.mean(), 2),
            'min': int(age_data.min()),
            'max': int(age_data.max()),
            'std': round(age_data.std(), 2),
        }
    
    def seniority_stats(self) -> Dict:
        """Seniority statistics"""
        sen_data = self.df['seniority'].dropna()
        if sen_data.empty:
            return {'mean': float('nan'), 'min': 0.0, 'max': 0.0}
        return {
            'mean': round(sen_data.mean(), 2),
            'min': round(sen_data.min(), 2),
            'max': round(sen_data.max(), 2),
        }
    
    def by_direction(self) -> Dict:
        """Headcount by direction"""
        if self._empty():
            return {}
        counts = self.df['direction'].value_counts()
        return counts.to_dict()
    
    def risk_retirement(self, years: int = 5) -> Dict:
        """Percentage at retirement risk"""
        if self._empty():
            return {'count': 0, 'percentage': 0.0}
        retirement_age = self.config.get('defaults', {}).get('retirement_age', 60)
        age = pd.to_numeric(self.df['age'], errors='coerce')
        at_risk = (age + years >= retirement_age).sum()
        return {
            'count': int(at_risk),
            'percentage': round(at_risk / len(self.df) * 100, 2),
        }

    def aging_index(self) -> Dict:
        """Indice de vieillissement : part > 40 ans et > 50 ans."""
        if self._empty() or 'age' not in self.df.columns:
            return {'over_40': 0, 'over_50': 0, 'pct_40': 0.0, 'pct_50': 0.0}
        age = pd.to_numeric(self.df['age'], errors='coerce')
        n = len(self.df)
        o40 = int((age > 40).sum())
        o50 = int((age > 50).sum())
        return {
            'over_40': o40,
            'over_50': o50,
            'pct_40': round(o40 / n * 100, 2),
            'pct_50': round(o50 / n * 100, 2),
        }

    def cadre_ratio(self, cat_col: str = 'categorie') -> Dict:
        """Ratio cadres / non-cadres (libellé ou code contenant 'cadre')."""
        if self._empty() or cat_col not in self.df.columns:
            return {'cadres': 0, 'non_cadres': 0, 'ratio': 0.0}
        s = self.df[cat_col].astype(str).str.lower()
        cadres = int(s.str.contains('cadre', na=False).sum())
        n = len(self.df)
        non = n - cadres
        return {
            'cadres': cadres,
            'non_cadres': non,
            'ratio': round(cadres / non, 2) if non else float('inf'),
        }

    def age_distribution(self) -> Dict[str, int]:
        brackets = self.config.get('kpi', {}).get('age_brackets', [])
        if not brackets or 'age' not in self.df.columns:
            return {}
        return distribution_in_brackets(self.df['age'], brackets)

    def seniority_distribution(self) -> Dict[str, int]:
        brackets = self.config.get('kpi', {}).get('seniority_brackets', [])
        if not brackets or 'seniority' not in self.df.columns:
            return {}
        return distribution_in_brackets(self.df['seniority'], brackets)

    def all_kpis(self) -> Dict:
        """Calculate all KPIs"""
        return {
            'effectif': self.effectif_total(),
            'category': self.by_category(),
            'profile': self.by_profile(),
            'gender': self.by_gender(),
            'age': self.age_stats(),
            'seniority': self.seniority_stats(),
            'direction': self.by_direction(),
            'risk_5y': self.risk_retirement(5),
            'risk_3y': self.risk_retirement(3),
            'aging': self.aging_index(),
            'cadre_ratio': self.cadre_ratio(),
            'age_distribution': self.age_distribution(),
            'seniority_distribution': self.seniority_distribution(),
        }
