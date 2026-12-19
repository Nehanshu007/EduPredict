"""
EduPredict – preprocessor.py
==============================
Defines the feature set, column types, and builds the Scikit-learn
ColumnTransformer used inside every model Pipeline.

Design principles applied here:
  1. G1 and G2 (previous period grades) are excluded — predictions are made
     purely from background and behavioural data, so the model is genuinely
     useful before any exams have taken place.
  2. 'sex' and 'address' are excluded to avoid encoding gender and
     socioeconomic (urban/rural) bias into predictions.
  3. The ColumnTransformer returned by build_preprocessor() is UNFITTED.
     It is fitted only inside a Pipeline on training data, preventing
     any data leakage from the test set.
"""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OrdinalEncoder, OneHotEncoder, StandardScaler
from sklearn.model_selection import train_test_split


# ---------------------------------------------------------------------------
# Feature exclusion list (single source of truth)
# ---------------------------------------------------------------------------
FEATURES_TO_DROP = ["G1", "G2", "sex", "address"]
"""
Columns removed before any model sees the data.

  G1, G2   – intermediate grades; excluded so predictions rely only on
              student background (not prior academic performance).
  sex      – sensitive demographic attribute; removing it prevents the
              model from encoding gender bias.
  address  – urban/rural indicator; removing it prevents the model from
              encoding socioeconomic bias related to where a student lives.
"""

TARGET_COLUMN = "G3"

# ---------------------------------------------------------------------------
# Column type groups (after FEATURES_TO_DROP are removed)
# ---------------------------------------------------------------------------

# Binary yes/no columns — mapped to 0/1 via OrdinalEncoder
BINARY_COLS = [
    "school",       # GP = Gabriel Pereira, MS = Mousinho da Silveira
    "famsize",      # LE3 = <=3 family members, GT3 = >3
    "Pstatus",      # T = living together, A = apart
    "schoolsup",    # extra educational support
    "famsup",       # family educational support
    "paid",         # extra paid classes in Math
    "activities",   # extra-curricular activities
    "nursery",      # attended nursery school
    "higher",       # wants to pursue higher education
    "internet",     # internet access at home
    "romantic",     # in a romantic relationship
]

# Multi-class categorical columns — encoded via OneHotEncoder
ONEHOT_COLS = [
    "Mjob",       # mother's job
    "Fjob",       # father's job
    "reason",     # reason to choose this school
    "guardian",   # student's guardian
]

# Numerical columns — standardised via StandardScaler
NUMERIC_COLS = [
    "age",          # student age (15–22)
    "Medu",         # mother's education (0–4)
    "Fedu",         # father's education (0–4)
    "traveltime",   # home-to-school travel time (1–4)
    "studytime",    # weekly study time (1–4)
    "failures",     # number of past class failures (0–4)
    "famrel",       # quality of family relationships (1–5)
    "freetime",     # free time after school (1–5)
    "goout",        # going out with friends (1–5)
    "Dalc",         # workday alcohol consumption (1–5)
    "Walc",         # weekend alcohol consumption (1–5)
    "health",       # current health status (1–5)
    "absences",     # number of school absences (0–93)
]

# All expected feature columns (in order, before one-hot expansion)
ALL_FEATURE_COLS = BINARY_COLS + ONEHOT_COLS + NUMERIC_COLS


def build_preprocessor() -> ColumnTransformer:
    """
    Build and return an UNFITTED Scikit-learn ColumnTransformer.

    The transformer handles three column groups:
      - Binary (yes/no) columns  → OrdinalEncoder mapping to 0.0 / 1.0
      - Multi-class categoricals → OneHotEncoder (unknown categories ignored)
      - Numerical columns        → StandardScaler (zero mean, unit variance)

    The transformer uses remainder='drop', so only the columns explicitly
    listed above are kept — all others (G1, G2, sex, address, G3) are
    automatically dropped when the pipeline calls transform().

    Returns
    -------
    ColumnTransformer
        An unfitted transformer ready to be placed inside a Pipeline.
    """
    binary_transformer = OrdinalEncoder(
        categories=[["no", "yes"]] * len(BINARY_COLS),   # maps no→0, yes→1
        dtype=np.float64,
        handle_unknown="use_encoded_value",
        unknown_value=-1,
    )

    # Special handling: school, famsize, Pstatus have different value pairs
    # Override categories per column
    binary_categories = [
        ["GP", "MS"],       # school
        ["LE3", "GT3"],     # famsize
        ["T", "A"],         # Pstatus
        ["no", "yes"],      # schoolsup
        ["no", "yes"],      # famsup
        ["no", "yes"],      # paid
        ["no", "yes"],      # activities
        ["no", "yes"],      # nursery
        ["no", "yes"],      # higher
        ["no", "yes"],      # internet
        ["no", "yes"],      # romantic
    ]
    binary_transformer = OrdinalEncoder(
        categories=binary_categories,
        dtype=np.float64,
        handle_unknown="use_encoded_value",
        unknown_value=-1,
    )

    onehot_transformer = OneHotEncoder(
        handle_unknown="ignore",   # unseen categories → all-zero row
        sparse_output=False,       # return dense array
        dtype=np.float64,
    )

    numeric_transformer = StandardScaler()

    preprocessor = ColumnTransformer(
        transformers=[
            ("binary",  binary_transformer, BINARY_COLS),
            ("onehot",  onehot_transformer,  ONEHOT_COLS),
            ("numeric", numeric_transformer, NUMERIC_COLS),
        ],
        remainder="drop",   # drop any column not explicitly listed above
        verbose_feature_names_out=False,  # keep names clean (no prefix)
    )

    return preprocessor


def get_feature_names_out(preprocessor: ColumnTransformer) -> list[str]:
    """
    Return the list of output feature names from a FITTED ColumnTransformer.

    This is used by the evaluator to label feature importances correctly
    after one-hot expansion has created multiple columns from a single
    categorical column.

    Parameters
    ----------
    preprocessor : ColumnTransformer
        Must already be fitted (i.e., the parent Pipeline must have been
        trained before calling this).

    Returns
    -------
    list[str]
        Feature names after transformation, in transformer order:
        binary columns first, then one-hot expanded columns, then numeric.
    """
    return list(preprocessor.get_feature_names_out())


def split_data(
    df: pd.DataFrame,
    target: str = TARGET_COLUMN,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """
    Split the raw DataFrame into train and test sets.

    Drops FEATURES_TO_DROP and the target column from X.
    The splitting is done BEFORE any preprocessing so that the
    ColumnTransformer inside each Pipeline is fitted on training data only.

    Parameters
    ----------
    df : pd.DataFrame
        Raw dataset as returned by load_data().
    target : str
        Name of the target column. Default 'G3'.
    test_size : float
        Fraction of data reserved for the test set. Default 0.2.
    random_state : int
        Random seed for reproducibility. Default 42.

    Returns
    -------
    X_train, X_test : pd.DataFrame
        Feature DataFrames (still in raw string/int form — no encoding yet).
    y_train, y_test : pd.Series
        Target grade series.
    """
    # Drop the target and the excluded columns from features
    cols_to_remove = FEATURES_TO_DROP + [target]
    # Only drop columns that actually exist in the DataFrame
    cols_to_remove = [c for c in cols_to_remove if c in df.columns]

    X = df.drop(columns=cols_to_remove)
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    return X_train, X_test, y_train, y_test
