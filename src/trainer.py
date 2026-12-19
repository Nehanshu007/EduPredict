"""
EduPredict – trainer.py
========================
Builds four complete Scikit-learn Pipelines (ColumnTransformer preprocessor +
regression model) and trains them on the raw training data.

Each Pipeline is saved to disk as a single .joblib file so that:
  - The prediction form can load one file and call pipeline.predict() directly
    with raw (unenoded) input — no manual preprocessing required.
  - There is zero risk of a preprocessing mismatch between training and
    inference.

Models trained:
  1. DummyRegressor   – always predicts the training-set mean (baseline)
  2. LinearRegression – simple parametric baseline
  3. RandomForest     – ensemble of decision trees (bagging)
  4. GradientBoosting – sequential boosted trees (usually best performer)
"""

import joblib
from pathlib import Path

from sklearn.pipeline import Pipeline
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor

from src.preprocessor import build_preprocessor


# ---------------------------------------------------------------------------
# Directory where trained pipeline files are saved
# ---------------------------------------------------------------------------
MODELS_DIR = Path(__file__).parent.parent / "models"


def build_pipelines() -> dict[str, Pipeline]:
    """
    Construct one Pipeline per model.

    Each pipeline has exactly two named steps:
      'preprocessor' – the ColumnTransformer from preprocessor.py
      'model'        – the regression estimator

    The preprocessors are created fresh for each pipeline so they are
    independent objects (important for reproducibility and inspection).

    Returns
    -------
    dict[str, Pipeline]
        Keys are model short-names used as filenames when saving:
        'dummy', 'linear_regression', 'random_forest', 'gradient_boosting'
    """
    return {
        "dummy": Pipeline([
            ("preprocessor", build_preprocessor()),
            ("model", DummyRegressor(strategy="mean")),
        ]),
        "linear_regression": Pipeline([
            ("preprocessor", build_preprocessor()),
            ("model", LinearRegression()),
        ]),
        "random_forest": Pipeline([
            ("preprocessor", build_preprocessor()),
            ("model", RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                n_jobs=-1,          # use all CPU cores
            )),
        ]),
        "gradient_boosting": Pipeline([
            ("preprocessor", build_preprocessor()),
            ("model", GradientBoostingRegressor(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=3,
                random_state=42,
            )),
        ]),
    }


def train_all(
    pipelines: dict[str, Pipeline],
    X_train,
    y_train,
    models_dir: Path = MODELS_DIR,
) -> dict[str, Pipeline]:
    """
    Fit every pipeline on the raw training data and save each to disk.

    The ColumnTransformer inside each Pipeline is fitted here — on X_train
    only — which prevents data leakage from the test set.

    Parameters
    ----------
    pipelines : dict[str, Pipeline]
        Unfitted pipelines as returned by build_pipelines().
    X_train : pd.DataFrame
        Raw (unencoded) training features.
    y_train : pd.Series
        Training target values (G3).
    models_dir : Path
        Directory where .joblib files will be written.

    Returns
    -------
    dict[str, Pipeline]
        The same dict with each pipeline now fitted.
    """
    models_dir.mkdir(parents=True, exist_ok=True)

    for name, pipeline in pipelines.items():
        print(f"  Training {name}...", end=" ", flush=True)
        pipeline.fit(X_train, y_train)
        save_path = models_dir / f"{name}.joblib"
        joblib.dump(pipeline, save_path)
        print(f"saved → {save_path.name}")

    return pipelines


def load_pipeline(name: str, models_dir: Path = MODELS_DIR) -> Pipeline:
    """
    Load a saved pipeline from disk.

    Parameters
    ----------
    name : str
        Pipeline name, e.g. 'gradient_boosting'.
    models_dir : Path
        Directory containing the .joblib files.

    Returns
    -------
    sklearn.pipeline.Pipeline
        The fitted pipeline, ready for prediction.

    Raises
    ------
    FileNotFoundError
        If the .joblib file does not exist.
    """
    path = models_dir / f"{name}.joblib"
    if not path.exists():
        raise FileNotFoundError(
            f"Model file not found: {path}\n"
            "Run 'python train.py' to train and save the models first."
        )
    return joblib.load(path)
