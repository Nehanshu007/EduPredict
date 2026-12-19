"""
EduPredict – evaluator.py
==========================
Computes evaluation metrics for all trained model pipelines and extracts
feature importances from tree-based models.

All metric values are computed from actual model predictions on the held-out
test set. No expected or hardcoded performance values appear anywhere here.
"""

import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from src.preprocessor import get_feature_names_out


# ---------------------------------------------------------------------------
# Human-readable model display names
# ---------------------------------------------------------------------------
MODEL_DISPLAY_NAMES = {
    "dummy":             "Dummy (Baseline)",
    "linear_regression": "Linear Regression",
    "random_forest":     "Random Forest",
    "gradient_boosting": "Gradient Boosting",
}


def evaluate_all(
    pipelines: dict[str, Pipeline],
    X_test,
    y_test,
) -> pd.DataFrame:
    """
    Evaluate every pipeline on the test set and return a metrics DataFrame.

    Metrics computed:
      MAE   - Mean Absolute Error (average grade-point error)
      MSE   - Mean Squared Error (penalises large errors more)
      RMSE  - Root Mean Squared Error (same units as the target)
      R2    - Coefficient of Determination (1.0 = perfect, 0.0 = baseline)

    Parameters
    ----------
    pipelines : dict[str, Pipeline]
        Fitted pipelines, keyed by model short-name.
    X_test : pd.DataFrame
        Raw (unencoded) test features.
    y_test : pd.Series
        True target values.

    Returns
    -------
    pd.DataFrame
        Rows = models, columns = ['MAE', 'MSE', 'RMSE', 'R2'].
        Index uses human-readable display names.
    """
    records = []

    for name, pipeline in pipelines.items():
        y_pred = pipeline.predict(X_test)

        mae  = mean_absolute_error(y_test, y_pred)
        mse  = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2   = r2_score(y_test, y_pred)

        records.append({
            "Model":  MODEL_DISPLAY_NAMES.get(name, name),
            "_key":   name,          # internal key kept for programmatic use
            "MAE":    round(mae,  4),
            "MSE":    round(mse,  4),
            "RMSE":   round(rmse, 4),
            "R2":     round(r2,   4),
        })

    df = pd.DataFrame(records).set_index("Model")
    return df


def get_feature_importance(
    pipeline: Pipeline,
    model_name: str,
) -> pd.Series:
    """
    Extract and label feature importances (or coefficients) from a fitted Pipeline.

    For tree-based models (Random Forest, Gradient Boosting):
        Uses model.feature_importances_

    For Linear Regression:
        Uses the absolute value of model.coef_ (magnitude of each coefficient).
        Returned with a note in the Series name.

    For DummyRegressor:
        Raises ValueError — the baseline has no notion of feature importance.

    Parameters
    ----------
    pipeline : Pipeline
        A fitted sklearn Pipeline with named steps 'preprocessor' and 'model'.
    model_name : str
        Short name used to dispatch the extraction logic:
        'random_forest', 'gradient_boosting', 'linear_regression', 'dummy'.

    Returns
    -------
    pd.Series
        Feature importances (or |coefficients|), sorted descending,
        indexed by feature name.

    Raises
    ------
    ValueError
        If called on the DummyRegressor pipeline.
    """
    if model_name == "dummy":
        raise ValueError(
            "DummyRegressor has no feature importances. "
            "It always predicts the training mean regardless of input."
        )

    # Get feature names from the fitted preprocessor step
    preprocessor = pipeline.named_steps["preprocessor"]
    feature_names = get_feature_names_out(preprocessor)

    model = pipeline.named_steps["model"]

    if model_name in ("random_forest", "gradient_boosting"):
        importances = model.feature_importances_
        series_name = "Feature Importance"
    elif model_name == "linear_regression":
        # Use absolute coefficients as a proxy for importance
        importances = np.abs(model.coef_)
        series_name = "|Coefficient| (Linear Regression)"
    else:
        raise ValueError(
            f"Unknown model_name '{model_name}'. "
            "Expected one of: 'dummy', 'linear_regression', "
            "'random_forest', 'gradient_boosting'."
        )

    importance_series = pd.Series(
        importances,
        index=feature_names,
        name=series_name,
    ).sort_values(ascending=False)

    return importance_series


def get_best_model_name(metrics_df: pd.DataFrame) -> str:
    """
    Return the display name of the best-performing model by R2 score.

    Parameters
    ----------
    metrics_df : pd.DataFrame
        DataFrame as returned by evaluate_all().

    Returns
    -------
    str
        The index label (display name) of the model with the highest R2.
    """
    return str(metrics_df["R2"].idxmax())


def get_predictions(pipeline: Pipeline, X_test) -> np.ndarray:
    """
    Return raw predictions from a fitted pipeline on X_test.

    Convenience wrapper used by dashboard pages to generate
    Actual vs Predicted scatter plot data.

    Parameters
    ----------
    pipeline : Pipeline
        Fitted sklearn Pipeline.
    X_test : pd.DataFrame
        Raw (unencoded) test features.

    Returns
    -------
    np.ndarray
        1-D array of predicted G3 values.
    """
    return pipeline.predict(X_test)
