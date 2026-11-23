"""Model training pipeline."""
from typing import Any, Tuple
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split


def train_baseline_model(df: pd.DataFrame, target_col: str = "temperature") -> Tuple[Any, float]:
    """Train a baseline weather forecasting model."""
    feature_cols = [c for c in df.columns if c not in [target_col, "timestamp"]]
    X = df[feature_cols]
    y = df[target_col]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = Ridge()
    model.fit(X_train, y_train)
    score = model.score(X_test, y_test)
    return model, score
