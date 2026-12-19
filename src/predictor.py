"""
EduPredict – predictor.py
==========================
Provides a single predict() function that takes a raw student input dictionary
(matching original CSV column names) and returns a predicted G3 grade.

The function accepts a fitted Pipeline object directly — it does NOT load
any file from disk. This design makes the function testable without file I/O
and ensures the caller (the Streamlit page) controls which model is used.

The raw input dict is converted to a one-row DataFrame and passed directly
into pipeline.predict(). The Pipeline's internal ColumnTransformer handles
all encoding and scaling automatically — there is no manual preprocessing here.
"""

import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline


def predict(input_dict: dict, pipeline: Pipeline) -> float:
    """
    Predict the final grade (G3) for a single student.

    Parameters
    ----------
    input_dict : dict
        Raw feature values keyed by original CSV column names.
        Example:
            {
                "age": 17, "Medu": 3, "Fedu": 2,
                "Mjob": "teacher", "Fjob": "other",
                "studytime": 2, "failures": 0,
                "schoolsup": "no", "higher": "yes",
                ...
            }
        Do NOT include G1, G2, sex, address, or G3 — these are excluded.

    pipeline : sklearn.pipeline.Pipeline
        A fitted Pipeline (preprocessor + model) as returned by
        trainer.load_pipeline() or trainer.train_all().

    Returns
    -------
    float
        Predicted G3 grade, clamped to the valid range [0, 20].
        Regression models can occasionally predict outside this range;
        clamping ensures the displayed value is always a valid grade.

    Notes
    -----
    This function is intentionally a pure transformation: given the same
    input and pipeline, it always returns the same value. It has no side
    effects and does not write to disk.
    """
    # Wrap the single-student dict in a one-row DataFrame.
    # column order does not matter here — the ColumnTransformer selects
    # columns by name, not by position.
    input_df = pd.DataFrame([input_dict])

    raw_prediction = pipeline.predict(input_df)[0]

    # Clamp to [0, 20] — regression can extrapolate beyond the valid grade range
    clamped = float(np.clip(raw_prediction, 0.0, 20.0))

    return clamped


def grade_category(predicted_grade: float) -> tuple[str, str]:
    """
    Map a predicted G3 score to a human-readable performance category.

    Categories (thresholds based on the Portuguese grading system):
      0  –  9  → Poor     (fail)
      10 – 13  → Average  (pass)
      14 – 16  → Good
      17 – 20  → Excellent

    Parameters
    ----------
    predicted_grade : float
        Predicted G3 value in [0, 20].

    Returns
    -------
    tuple[str, str]
        (category_label, emoji)
        e.g. ('Good', '🟢')
    """
    if predicted_grade < 10:
        return "Poor (Fail)", "🔴"
    elif predicted_grade < 14:
        return "Average (Pass)", "🟡"
    elif predicted_grade < 17:
        return "Good", "🟢"
    else:
        return "Excellent", "🏆"
