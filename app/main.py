"""
EduPredict – app/main.py
=========================
Streamlit application entry point.

Run with:
    streamlit run app/main.py

This file configures the page, applies global CSS, and renders the
home / welcome page. The five sub-pages live in app/pages/ and are
automatically discovered by Streamlit's multi-page app mechanism.
"""

import streamlit as st

# ---------------------------------------------------------------------------
# Page configuration — must be the very first Streamlit call
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="EduPredict",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "EduPredict – AI-Based Student Performance Prediction System\n"
                 "Built with Python, Scikit-learn, and Streamlit.\n"
                 "IBM SkillsBuild AI/ML Internship Project.",
    },
)

# ---------------------------------------------------------------------------
# Import utils AFTER set_page_config
# ---------------------------------------------------------------------------
from utils import apply_custom_css, MODEL_DISPLAY_NAMES  # noqa: E402

apply_custom_css()

# ---------------------------------------------------------------------------
# Sidebar branding
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🎓 EduPredict")
    st.markdown(
        "**AI-Based Student Performance Prediction**\n\n"
        "Predict a student's final Math grade (G3) using background "
        "and behavioural data — no prior grades required."
    )
    st.divider()
    st.markdown(
        "**Navigate using the pages above.**\n\n"
        "Run `python train.py` first if models are not yet trained."
    )
    st.divider()
    st.caption("IBM SkillsBuild AI/ML Internship Project")

# ---------------------------------------------------------------------------
# Home page content
# ---------------------------------------------------------------------------
st.title("🎓 EduPredict")
st.markdown(
    "### AI-Based Student Performance Prediction System\n"
    "Predict a student's final Math grade using Machine Learning — "
    "powered by the **UCI Student Performance Dataset**."
)

st.divider()

# --- Feature highlights grid ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("#### 📊 Data Overview")
    st.markdown(
        "Explore the UCI dataset: 395 students, 30 background and "
        "behavioural features, zero missing values."
    )

with col2:
    st.markdown("#### 📈 Visualizations")
    st.markdown(
        "Interactive Plotly charts — scatter plots, box plots, "
        "correlation heatmaps, and more."
    )

with col3:
    st.markdown("#### 🤖 Model Evaluation")
    st.markdown(
        "Compare four models side-by-side: Dummy baseline, "
        "Linear Regression, Random Forest, and Gradient Boosting."
    )

with col4:
    st.markdown("#### 🎯 Live Prediction")
    st.markdown(
        "Fill in a student's details and get a predicted G3 grade "
        "in real time using the trained model pipeline."
    )

st.divider()

# --- Dataset and model summary ---
col_a, col_b = st.columns(2)

with col_a:
    st.markdown("### Dataset at a Glance")
    st.markdown("""
| Property | Value |
|---|---|
| Source | UCI ML Repository |
| Subject | Mathematics |
| Students | 395 |
| Features used | 28 (after exclusions) |
| Target | G3 — Final Grade (0–20) |
| Missing values | None |
""")

with col_b:
    st.markdown("### Models Trained")
    for key, name in MODEL_DISPLAY_NAMES.items():
        icon = "📏" if key == "dummy" else ("📐" if key == "linear_regression" else "🌲" if key == "random_forest" else "🚀")
        st.markdown(f"- {icon} **{name}**")
    st.markdown("""
> All models are saved as full Scikit-learn Pipelines.
> The prediction form uses the same pipeline — guaranteeing
> identical preprocessing between training and inference.
""")

st.divider()

# --- Fairness notice on home page ---
st.info(
    "**Fairness Notice:** The features `sex` and `address` have been deliberately "
    "excluded from all models to avoid encoding gender or socioeconomic bias into "
    "predictions. See the **Dataset Overview** page for a full discussion.",
    icon="ℹ️",
)

# --- Footer ---
st.markdown(
    '<div class="edu-footer">EduPredict &nbsp;|&nbsp; '
    'IBM SkillsBuild AI/ML Internship &nbsp;|&nbsp; '
    'UCI Student Performance Dataset &nbsp;|&nbsp; '
    'Built with Python &amp; Streamlit</div>',
    unsafe_allow_html=True,
)
