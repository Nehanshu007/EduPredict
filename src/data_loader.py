"""
EduPredict – data_loader.py
============================
Responsible for loading the raw UCI Student Performance dataset from disk
and computing basic descriptive statistics about the dataset.

No transformations or encoding are applied here — this module returns
the raw DataFrame exactly as it appears in the CSV file.
"""

import pandas as pd
from pathlib import Path


# ---------------------------------------------------------------------------
# Default dataset path (relative to project root)
# ---------------------------------------------------------------------------
DEFAULT_DATA_PATH = Path(__file__).parent.parent / "data" / "student-mat.csv"


def load_data(path: str | Path = DEFAULT_DATA_PATH) -> pd.DataFrame:
    """
    Load the UCI Student Performance (Math) dataset from a semicolon-separated CSV.

    Parameters
    ----------
    path : str or Path
        Path to student-mat.csv. Defaults to data/student-mat.csv relative
        to the project root.

    Returns
    -------
    pd.DataFrame
        Raw DataFrame with 395 rows and 33 columns, exactly as in the CSV.

    Raises
    ------
    FileNotFoundError
        If the CSV file does not exist at the given path.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {path}\n"
            "Please place student-mat.csv in the data/ folder.\n"
            "Download from: https://archive.ics.uci.edu/ml/datasets/student+performance"
        )

    df = pd.read_csv(path, sep=";")

    # Sanity-check: warn if the expected column count is off
    if df.shape[1] != 33:
        import warnings
        warnings.warn(
            f"Expected 33 columns but found {df.shape[1]}. "
            "Check that you are using the Math dataset (student-mat.csv).",
            UserWarning,
            stacklevel=2,
        )

    return df


def get_basic_stats(df: pd.DataFrame) -> dict:
    """
    Compute basic descriptive statistics about the raw dataset.

    Parameters
    ----------
    df : pd.DataFrame
        The raw dataset as returned by load_data().

    Returns
    -------
    dict with keys:
        shape         – (rows, cols) tuple
        dtypes        – dict of column_name -> dtype string
        null_counts   – dict of column_name -> number of nulls
        total_nulls   – total number of null values across the whole DataFrame
        target_stats  – pandas Series from df['G3'].describe()
        pass_count    – number of students with G3 >= 10
        fail_count    – number of students with G3 < 10
        pass_rate     – pass_count / total rows as a float (0.0 – 1.0)
    """
    target = df["G3"]

    pass_mask = target >= 10
    pass_count = int(pass_mask.sum())
    fail_count = int((~pass_mask).sum())

    return {
        "shape": df.shape,
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "null_counts": df.isnull().sum().to_dict(),
        "total_nulls": int(df.isnull().sum().sum()),
        "target_stats": target.describe(),
        "pass_count": pass_count,
        "fail_count": fail_count,
        "pass_rate": pass_count / len(df),
    }
