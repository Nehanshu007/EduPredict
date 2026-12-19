"""
EduPredict – app/utils.py
==========================
Shared utilities used by all Streamlit pages:
  - Path constants (models directory, data file)
  - Cached pipeline and dataset loaders
  - CSS injector
  - Disclaimer text constant
  - Shared model name / display name mappings
"""

import sys
from pathlib import Path

import streamlit as st

# ---------------------------------------------------------------------------
# Project root — works whether the app is run from the project root or
# from the app/ directory.
# ---------------------------------------------------------------------------
APP_DIR     = Path(__file__).parent          # …/EduPredict/app/
PROJECT_ROOT = APP_DIR.parent                # …/EduPredict/

# Ensure src/ is importable from within the Streamlit process
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ---------------------------------------------------------------------------
# Path constants
# ---------------------------------------------------------------------------
MODELS_DIR = PROJECT_ROOT / "models"
DATA_PATH  = PROJECT_ROOT / "data" / "student-mat.csv"
CSS_PATH   = PROJECT_ROOT / "assets" / "style.css"

# ---------------------------------------------------------------------------
# Model registry – short names, display names, and file names
# ---------------------------------------------------------------------------
MODEL_KEYS = ["dummy", "linear_regression", "random_forest", "gradient_boosting"]

MODEL_DISPLAY_NAMES = {
    "dummy":             "Dummy (Baseline)",
    "linear_regression": "Linear Regression",
    "random_forest":     "Random Forest",
    "gradient_boosting": "Gradient Boosting",
}

# Reverse lookup: display name -> key
DISPLAY_TO_KEY = {v: k for k, v in MODEL_DISPLAY_NAMES.items()}

# ---------------------------------------------------------------------------
# Prediction disclaimer – shown prominently on the Predict page
# ---------------------------------------------------------------------------
DISCLAIMER_TEXT = (
    "**Important:** This is a statistical estimate based on aggregated historical data "
    "from a specific school context (Portugal, 2005-2006). "
    "It is **not** a definitive assessment of any individual student's ability or potential. "
    "Predictions should never be used to label, limit, or judge a student. "
    "Many factors that influence academic success are not captured in this dataset."
)

# ---------------------------------------------------------------------------
# Cached loaders
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner="Loading dataset...")
def load_raw_data():
    """
    Load the raw student-mat.csv and return it as a DataFrame.
    Cached so it is read from disk only once per Streamlit session.

    Returns
    -------
    pd.DataFrame
        Raw dataset, 395 rows x 33 columns.
    """
    from src.data_loader import load_data
    return load_data(DATA_PATH)


@st.cache_data(show_spinner="Preparing train/test splits...")
def get_processed_splits():
    """
    Load the raw data, apply the train/test split, and return the four arrays.
    The split is deterministic (random_state=42), so this is safe to cache.

    Returns
    -------
    X_train, X_test : pd.DataFrame  (raw, unencoded)
    y_train, y_test : pd.Series
    """
    from src.data_loader import load_data
    from src.preprocessor import split_data
    df = load_data(DATA_PATH)
    return split_data(df)


@st.cache_resource(show_spinner="Loading model pipeline...")
def load_pipeline(model_name: str):
    """
    Load a saved sklearn Pipeline from disk.
    Uses st.cache_resource so the Pipeline object is shared across reruns.

    Parameters
    ----------
    model_name : str
        One of MODEL_KEYS.

    Returns
    -------
    sklearn.pipeline.Pipeline
    """
    from src.trainer import load_pipeline as _load
    return _load(model_name, MODELS_DIR)


# ---------------------------------------------------------------------------
# CSS injector
# ---------------------------------------------------------------------------

def apply_custom_css() -> None:
    """
    Read assets/style.css and inject it into the current Streamlit page.
    Must be called at the top of every page after st.set_page_config().

    Uses st.markdown with unsafe_allow_html=True, which is the only reliable
    way to inject a <style> block in Streamlit 1.28+.

    st.html() is NOT used here because Streamlit 1.68 runs st.html() content
    through DOMPurify sanitisation, which strips <style> tags entirely.
    """
    if CSS_PATH.exists():
        css = CSS_PATH.read_text(encoding="utf-8")
        # Build the style tag as a plain string concatenation — no f-string —
        # to guarantee no Python interpolation touches the CSS content.
        style_block = "<style>\n" + css + "\n</style>"
        st.markdown(style_block, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Convenience helper: inject a disclaimer warning box
# ---------------------------------------------------------------------------

def show_disclaimer() -> None:
    """Render the prediction disclaimer as a Streamlit warning widget."""
    st.warning(DISCLAIMER_TEXT, icon="⚠️")
