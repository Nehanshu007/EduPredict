"""
EduPredict – Page 4: Feature Importance
=========================================
Shows which background and behavioural features most influence G3 predictions
for the two tree-based models (Random Forest and Gradient Boosting).
Linear Regression coefficients are shown separately.
DummyRegressor is correctly shown as having no feature importances.

Because sex and address are excluded from the model, all importances here
reflect educational, social, and family factors only.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="EduPredict – Feature Importance", page_icon="🔍", layout="wide")

from utils import apply_custom_css, load_pipeline, MODELS_DIR  # noqa: E402

apply_custom_css()

# ---------------------------------------------------------------------------
# Page header
# ---------------------------------------------------------------------------
st.title("🔍 Feature Importance")
st.markdown(
    "Which student background and behavioural factors most influence the predicted G3 grade? "
    "Because `sex` and `address` are excluded, all importances here reflect "
    "**educational behaviours, family support, and social habits** — not demographic attributes."
)
st.divider()

# ---------------------------------------------------------------------------
# Check models
# ---------------------------------------------------------------------------
missing = [k for k in ["random_forest", "gradient_boosting", "linear_regression"]
           if not (MODELS_DIR / f"{k}.joblib").exists()]
if missing:
    st.error(
        f"Model files not found: {missing}\n\n"
        "Please run `python train.py` from the project root.",
        icon="🚨",
    )
    st.stop()

# ---------------------------------------------------------------------------
# Load tree models
# ---------------------------------------------------------------------------
rf_pipeline = load_pipeline("random_forest")
gb_pipeline = load_pipeline("gradient_boosting")
lr_pipeline = load_pipeline("linear_regression")

from src.evaluator import get_feature_importance  # noqa: E402

rf_importance = get_feature_importance(rf_pipeline, "random_forest")
gb_importance = get_feature_importance(gb_pipeline, "gradient_boosting")
lr_importance = get_feature_importance(lr_pipeline, "linear_regression")

# ---------------------------------------------------------------------------
# Tree model selector
# ---------------------------------------------------------------------------
st.subheader("Tree Model Feature Importances")

selected_model = st.radio(
    "Select tree model:",
    options=["Random Forest", "Gradient Boosting"],
    horizontal=True,
)

importance_series = rf_importance if selected_model == "Random Forest" else gb_importance
importance_key    = "random_forest" if selected_model == "Random Forest" else "gradient_boosting"

# Top 15
top15 = importance_series.head(15).reset_index()
top15.columns = ["Feature", "Importance"]
top15 = top15.sort_values("Importance", ascending=True)  # ascending for horizontal bar

col_chart, col_explain = st.columns([2, 1])

with col_chart:
    fig_imp = px.bar(
        top15,
        x="Importance",
        y="Feature",
        orientation="h",
        color="Importance",
        color_continuous_scale="Blues",
        title=f"Top 15 Feature Importances — {selected_model}",
        labels={"Importance": "Feature Importance Score", "Feature": ""},
        height=480,
        text_auto=".4f",
    )
    fig_imp.update_layout(
        coloraxis_showscale=False,
        yaxis=dict(tickfont=dict(size=12)),
    )
    st.plotly_chart(fig_imp, use_container_width=True)

with col_explain:
    top3 = importance_series.head(3)
    st.markdown("#### Top 3 Features")

    # Feature description dictionary for plain-English explanations
    FEATURE_DESCRIPTIONS = {
        "failures":     "**failures** — Number of past class failures. Students who have failed more times in the past tend to score lower.",
        "absences":     "**absences** — Number of school absences. More absences generally correlate with lower grades.",
        "studytime":    "**studytime** — Weekly study time (1=<2h, 4=>10h). Students who study more tend to perform better.",
        "goout":        "**goout** — Frequency of going out with friends (1=very low, 5=very high). Higher social activity can correlate with less study time.",
        "Dalc":         "**Dalc** — Daily alcohol consumption (1=very low, 5=very high). Higher daily alcohol intake is associated with lower academic performance.",
        "Walc":         "**Walc** — Weekend alcohol consumption. Similar pattern to daily consumption.",
        "health":       "**health** — Self-reported health status (1=very bad, 5=very good). Better health generally supports better academic performance.",
        "Medu":         "**Medu** — Mother's education level (0=none, 4=higher education). Higher parental education often correlates with better student outcomes.",
        "Fedu":         "**Fedu** — Father's education level. Similar pattern to mother's education.",
        "age":          "**age** — Student age. Older students in this dataset may have repeated years, correlating with lower grades.",
        "freetime":     "**freetime** — Free time after school (1=very low, 5=very high). Very high free time may indicate less academic focus.",
        "famrel":       "**famrel** — Quality of family relationships (1=very bad, 5=excellent). Better family environment tends to support academic success.",
        "traveltime":   "**traveltime** — Home-to-school travel time. Longer commutes may leave less time and energy for studying.",
        "schoolsup":    "**schoolsup** — Extra educational support from school. This can go either way — students who need support may already be struggling.",
        "higher":       "**higher** — Whether the student wants to pursue higher education. Strong predictor: motivated students tend to perform better.",
        "internet":     "**internet** — Internet access at home. Can support study but also distraction.",
        "paid":         "**paid** — Whether the student attends paid extra classes in Math.",
    }

    for feat_name, feat_val in top3.items():
        desc = FEATURE_DESCRIPTIONS.get(
            feat_name,
            f"**{feat_name}** — An important predictor in this model."
        )
        st.markdown(
            f"<div style='background:#EDF5FF;border-left:4px solid #0F62FE;"
            f"padding:0.6rem 0.8rem;margin-bottom:0.6rem;border-radius:4px;"
            f"font-size:0.85rem;'>"
            f"{desc}<br><small>Importance: <strong>{feat_val:.4f}</strong></small>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        "<small style='color:#525252;'>"
        "Note: since `sex` and `address` are excluded, importances above "
        "reflect educational and social factors only.</small>",
        unsafe_allow_html=True,
    )

st.divider()

# ---------------------------------------------------------------------------
# Side-by-side comparison: RF vs GB
# ---------------------------------------------------------------------------
st.subheader("Random Forest vs Gradient Boosting — Top 15 Comparison")

top15_rf = rf_importance.head(15).reset_index()
top15_rf.columns = ["Feature", "Importance"]
top15_rf["Model"] = "Random Forest"

top15_gb = gb_importance.head(15).reset_index()
top15_gb.columns = ["Feature", "Importance"]
top15_gb["Model"] = "Gradient Boosting"

compare_df = pd.concat([top15_rf, top15_gb], ignore_index=True)

fig_compare = px.bar(
    compare_df,
    x="Importance",
    y="Feature",
    color="Model",
    orientation="h",
    barmode="group",
    color_discrete_map={"Random Forest": "#0F62FE", "Gradient Boosting": "#42BE65"},
    title="Feature Importance Comparison: Random Forest vs Gradient Boosting",
    labels={"Importance": "Importance Score", "Feature": ""},
    height=480,
)
fig_compare.update_layout(yaxis=dict(categoryorder="total ascending"))
st.plotly_chart(fig_compare, use_container_width=True)

st.divider()

# ---------------------------------------------------------------------------
# Linear Regression coefficients
# ---------------------------------------------------------------------------
st.subheader("Linear Regression — Feature Coefficients")
st.markdown(
    "Linear Regression uses coefficients, not importances. The chart below shows "
    "**absolute coefficient magnitudes** — how strongly each feature pushes the prediction "
    "up or down. Positive = higher feature value → higher G3; Negative = higher value → lower G3."
)

lr_top15 = lr_importance.head(15).reset_index()
lr_top15.columns = ["Feature", "|Coefficient|"]

# Get signed coefficients for colour
preprocessor = lr_pipeline.named_steps["preprocessor"]
from src.preprocessor import get_feature_names_out  # noqa: E402
feat_names = get_feature_names_out(preprocessor)
lr_model = lr_pipeline.named_steps["model"]
signed_coefs = dict(zip(feat_names, lr_model.coef_))

lr_top15["Signed"] = lr_top15["Feature"].map(lambda f: signed_coefs.get(f, 0))
lr_top15["Direction"] = lr_top15["Signed"].apply(lambda v: "Positive" if v >= 0 else "Negative")
lr_top15 = lr_top15.sort_values("|Coefficient|", ascending=True)

fig_lr = px.bar(
    lr_top15,
    x="|Coefficient|",
    y="Feature",
    orientation="h",
    color="Direction",
    color_discrete_map={"Positive": "#42BE65", "Negative": "#DA1E28"},
    title="Top 15 |Coefficients| — Linear Regression",
    labels={"|Coefficient|": "Absolute Coefficient", "Feature": ""},
    height=420,
    text_auto=".4f",
)
fig_lr.update_layout(yaxis=dict(tickfont=dict(size=12)))
st.plotly_chart(fig_lr, use_container_width=True)

# DummyRegressor note
st.info(
    "**Dummy (Baseline):** The DummyRegressor always predicts the training mean "
    "and uses no features whatsoever. Feature importances do not apply to it.",
    icon="ℹ️",
)

st.markdown(
    '<div class="edu-footer">EduPredict | Feature Importance | '
    'Tree-based importances + Linear Regression coefficients</div>',
    unsafe_allow_html=True,
)
