"""Projection - Headcount scenarios"""
import pandas as pd
from typing import Dict

def project_headcount(
    current: int,
    retirement_rate: float,
    recruitment: int,
    years: int,
    scenario: str = 'constant'
) -> Dict:
    """Project headcount over years"""
    
    result = {
        'year': [],
        'headcount': [],
        'departures': [],
        'recruitments': [],
        'scenario': scenario,
    }
    
    h = current
    
    for y in range(years + 1):
        result['year'].append(y)
        result['headcount'].append(h)
        
        if y == 0:
            result['departures'].append(0)
            result['recruitments'].append(0)
        else:
            # Calculate departures
            departures = max(1, int(h * retirement_rate))
            result['departures'].append(departures)
            
            # Calculate recruitments based on scenario
            if scenario == 'none':
                recruit = 0
            elif scenario == 'constant':
                recruit = recruitment
            elif scenario == 'targeted':
                recruit = max(recruitment, departures)
            else:
                recruit = recruitment
            
            result['recruitments'].append(recruit)
            h = h - departures + recruit
    
    return result

def project_by_category(df: pd.DataFrame, config: Dict) -> Dict:
    """Project headcount by category"""
    
    results = {}
    retirement_age = config.get('defaults', {}).get('retirement_age', 60)
    
    for category in df['categorie'].unique():
        df_cat = df[df['categorie'] == category]
        current = len(df_cat)
        
        # Calculate retirement rate
        at_risk = (df_cat['age'] >= retirement_age - 5).sum()
        rate = (at_risk / current) if current > 0 else 0.01
        
        results[category] = project_headcount(
            current, rate, 0, 5, 'constant'
        )
    
    return results
