"""Model builders. Each returns a fresh sklearn-style estimator from a config's `model` block.

Preprocessing follows A3 Part 3:
- logistic regression: log of skewed columns, median fill + "was missing" flag,
  standardise; one-hot ZIP and building class
- CatBoost: raw categories and missing values as-is
No resampling. Class weights only if a config asks for them.
Kept in the package (not lab/) so a saved model loads in A5.
"""

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from queens.features import CATEGORICAL

SEED = 42


def _split(features):
    cats = [f for f in features if f in CATEGORICAL]
    return cats, [f for f in features if f not in CATEGORICAL]


def categories_as_text(X: pd.DataFrame) -> pd.DataFrame:
    """CatBoost wants text categories with no missing values."""
    X = X.copy()
    for c in X.columns.intersection(CATEGORICAL):
        X[c] = X[c].fillna("missing").astype(str)
    return X


def benchmark(features, **_):
    """Always predicts the training share of 1s."""
    return DummyClassifier(strategy="prior")


def logreg(features, C=1.0, log_columns=(), class_weight=None, **_):
    cats, nums = _split(features)
    logged = [c for c in nums if c in log_columns]
    plain = [c for c in nums if c not in log_columns]
    num_steps = lambda: [SimpleImputer(strategy="median", add_indicator=True), StandardScaler()]
    pre = ColumnTransformer([
        ("log", make_pipeline(FunctionTransformer(np.log1p), *num_steps()), logged),
        ("num", make_pipeline(*num_steps()), plain),
        ("cat", make_pipeline(SimpleImputer(strategy="constant", fill_value="missing"),
                              OneHotEncoder(handle_unknown="ignore")), cats),
    ])
    lr = LogisticRegression(C=C, class_weight=class_weight, max_iter=5000)
    return Pipeline([("pre", pre), ("model", lr)])


def catboost(features, class_weights=None, **params):
    cats, _ = _split(features)
    cb = CatBoostClassifier(cat_features=cats, auto_class_weights=class_weights,
                            random_seed=SEED, verbose=False, thread_count=-1, **params)
    return Pipeline([("cats", FunctionTransformer(categories_as_text)), ("model", cb)])


BUILDERS = {"benchmark": benchmark, "logreg": logreg, "catboost": catboost}


def make(kind: str, features, **params):
    return BUILDERS[kind](features, **params)
