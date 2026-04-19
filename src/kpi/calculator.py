"""KPI Calculator - Compute HR indicators"""
import pandas as pd
from typing import Dict

class KPICalculator:
    """Calculate all HR EMPLOI indicators"""
    
    def __init__(self, df: pd.DataFrame, config: Dict):
        self.df = df
        self.config = config
    
    def effectif_total(self) -> int:
        """Total headcount"""
        return len(self.df)
    
    def by_category(self) -> Dict:
        """Distribution by category (Exécution/Maîtrise/Cadre)"""
        counts = self.df['categorie'].value_counts()
        return {
            'counts': counts.to_dict(),
            'percentages': (counts / len(self.df) * 100).round(2).to_dict(),
        }
    
    def by_profile(self) -> Dict:
        """Distribution by profile (Gestion/Technique)"""
        counts = self.df['profil'].value_counts()
        return {
            'counts': counts.to_dict(),
            'percentages': (counts / len(self.df) * 100).round(2).to_dict(),
        }
    
    def by_gender(self) -> Dict:
        """Distribution by gender (M/F)"""
        counts = self.df['sexe'].value_counts()
        return {
            'counts': counts.to_dict(),
            'percentages': (counts / len(self.df) * 100).round(2).to_dict(),
        }
    
    def age_stats(self) -> Dict:
        """Age statistics"""
        age_data = self.df['age'].dropna()
        return {
            'mean': round(age_data.mean(), 2),
            'min': int(age_data.min()),
            'max': int(age_data.max()),
            'std': round(age_data.std(), 2),
        }
    
    def seniority_stats(self) -> Dict:
        """Seniority statistics"""
        sen_data = self.df['seniority'].dropna()
        return {
            'mean': round(sen_data.mean(), 2),
            'min': round(sen_data.min(), 2),
            'max': round(sen_data.max(), 2),
        }
    
    def by_direction(self) -> Dict:
        """Headcount by direction"""
        counts = self.df['direction'].value_counts()
        return counts.to_dict()
    
    def risk_retirement(self, years: int = 5) -> Dict:
        """Percentage at retirement risk"""
        retirement_age = self.config.get('defaults', {}).get('retirement_age', 60)
        at_risk = (self.df['age'] + years >= retirement_age).sum()
        return {
            'count': int(at_risk),
            'percentage': round(at_risk / len(self.df) * 100, 2),
        }
    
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
        }
