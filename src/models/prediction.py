"""Prediction - ML model for retirement risk"""
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.preprocessing import LabelEncoder
import logging

logger = logging.getLogger(__name__)

def baseline_retirement_label(df: pd.DataFrame, retirement_age: int, horizon: int) -> pd.Series:
    """Create baseline labels: 1 if at retirement risk, 0 otherwise"""
    return (df['age'] + horizon >= retirement_age).astype(int)

class RetirementModel:
    """ML model for retirement prediction"""
    
    def __init__(self, config: dict):
        self.config = config
        self.model = None
        self.metrics = {}
        self.feature_names = []
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for ML"""
        X = pd.DataFrame()
        
        # Numeric features
        X['age'] = df['age'].fillna(df['age'].mean())
        X['seniority'] = df['seniority'].fillna(df['seniority'].mean())
        
        # Categorical features (one-hot)
        if 'categorie' in df.columns:
            cat_dummies = pd.get_dummies(df['categorie'], prefix='cat')
            X = pd.concat([X, cat_dummies], axis=1)
        
        if 'profil' in df.columns:
            prof_dummies = pd.get_dummies(df['profil'], prefix='prof')
            X = pd.concat([X, prof_dummies], axis=1)
        
        if 'sexe' in df.columns:
            gender_dummies = pd.get_dummies(df['sexe'], prefix='sexe')
            X = pd.concat([X, gender_dummies], axis=1)

        if 'direction' in df.columns:
            dir_dummies = pd.get_dummies(df['direction'], prefix='dir')
            X = pd.concat([X, dir_dummies], axis=1)

        if 'qualification' in df.columns:
            qual_dummies = pd.get_dummies(df['qualification'], prefix='qual')
            X = pd.concat([X, qual_dummies], axis=1)

        self.feature_names = X.columns.tolist()
        return X
    
    def train(self, df: pd.DataFrame) -> Dict:
        """Train the model"""
        retirement_age = self.config.get('defaults', {}).get('retirement_age', 60)
        horizon = self.config.get('prediction', {}).get('prediction_horizon_years', 5)
        
        X = self.prepare_features(df)
        y = baseline_retirement_label(df, retirement_age, horizon)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        self.model = LogisticRegression(max_iter=1000, random_state=42)
        self.model.fit(X_train, y_train)
        
        y_pred = self.model.predict(X_test)
        
        self.metrics = {
            'accuracy': float(accuracy_score(y_test, y_pred)),
            'precision': float(precision_score(y_test, y_pred, zero_division=0)),
            'recall': float(recall_score(y_test, y_pred, zero_division=0)),
            'f1': float(f1_score(y_test, y_pred, zero_division=0)),
            'test_size': len(X_test),
            'train_size': len(X_train),
        }
        
        logger.info(f"Model trained. Accuracy: {self.metrics['accuracy']:.4f}")
        return self.metrics
    
    def predict(self, df: pd.DataFrame) -> pd.DataFrame:
        """Make predictions"""
        X = self.prepare_features(df)
        
        if self.model is None:
            raise ValueError("Model not trained")
        
        probabilities = self.model.predict_proba(X)[:, 1]
        predictions = self.model.predict(X)
        
        return pd.DataFrame({
            'prediction': predictions,
            'probability': probabilities,
            'risk_level': pd.cut(
                probabilities,
                bins=[0, 0.33, 0.66, 1.0],
                labels=['Low', 'Medium', 'High']
            ),
        })
