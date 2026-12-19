"""
EduPredict – Page 3: Model Evaluation
=======================================
Displays a side-by-side comparison of all four trained model pipelines.
All metric values are computed live from actual predictions on the held-out
test set — no hardcoded values are used anywhere on this page.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="EduPredict – Model Evaluation", page_icon="🤖", layout="wide")

from utils import apply_custom_css, load_pipeline, get_processed_splits, MODEL_KEYS, MODEL_DISPLAY_NAMES  # noqa: E402

apply_custom_css()

# ---------------------------------------------------------------------------
# Page header
# ---------------------------------------------------------------------------
st.title("🤖 Model Evaluation")
st.markdown(
    "Compare all four trained models on the held-out test set. "
    "All metrics are computed from actual predictions — no values are hardcoded."
)
st.divider()

# ---------------------------------------------------------------------------
# Check models exist before trying to load them
# ---------------------------------------------------------------------------
from utils import MODELS_DIR  # noqa: E402

missing = [k for k in MODEL_KEYS if not (MODELS_DIR / f"{k}.joblib").exists()]
if missing:
    st.error(
        f"Model files not found: {missing}\n\n"
        "Please run `python train.py` from the project root to train and save all models.",
        icon="🚨",
    )
    st.stop()

# ---------------------------------------------------------------------------
# Load data splits and all pipelines
# ---------------------------------------------------------------------------
X_train, X_test, y_train, y_test = get_processed_splits()

pipelines = {key: load_pipeline(key) for key in MODEL_KEYS}

# ---------------------------------------------------------------------------
# Compute metrics
# ---------------------------------------------------------------------------
from src.evaluator import evaluate_all, get_best_model_name, get_predictions  # noqa: E402

metrics_df = evaluate_all(pipelines, X_test, y_test)
# Drop the internal _key column for display
display_df = metrics_df.drop(columns=["_key"], errors="ignore")

best_model_name = get_best_model_name(metrics_df)

# ---------------------------------------------------------------------------
# KPI cards: best model summary
# ---------------------------------------------------------------------------
best_key = metrics_df.loc[best_model_name, "_key"] if "_key" in metrics_df.columns else ""
best_row = display_df.loc[best_model_name]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Best Model",  best_model_name)
c2.metric("R2 Score",   f"{best_row['R2']:.4f}")
c3.metric("RMSE",        f"{best_row['RMSE']:.4f}")
c4.metric("MAE",         f"{best_row['MAE']:.4f}")

st.divider()

# ---------------------------------------------------------------------------
# Metrics table with pandas Styler highlighting
# ---------------------------------------------------------------------------
st.subheader("All Models — Metric Comparison")

st.markdown(
    "Lower is better for MAE, MSE, RMSE. Higher is better for R2. "
    "Green cells = best value in that column."
)

def highlight_best(col):
    """Highlight the best cell in each metric column green."""
    if col.name in ("MAE", "MSE", "RMSE"):
        best_val = col.min()
    elif col.name == "R2":
        best_val = col.max()
    else:
        return [""] * len(col)
    return [
        "background-color: #d4edda; color: #155724; font-weight: bold;"
        if v == best_val else ""
        for v in col
    ]

styled = display_df.style.apply(highlight_best).format("{:.4f}")
st.dataframe(styled, use_container_width=True, height=200)

# DummyRegressor explanation
with st.expander("What is the Dummy (Baseline) model?", expanded=False):
    st.markdown(
        """
The **DummyRegressor** is a trivial model that always predicts the **mean G3 grade**
of the training set, regardless of any input features.

**Why include it?**
- It establishes the *minimum acceptable performance* floor.
- A real ML model is only genuinely useful if it beats this baseline.
- If a sophisticated model only slightly outperforms the dummy, it may not be adding
  much real predictive power.

**How to interpret its metrics:**
- Its R2 score will be close to 0 (or even negative if the test mean differs slightly).
- Any model with a higher R2 is extracting real signal from the features.
        """
    )

st.divider()

# ---------------------------------------------------------------------------
# R2 comparison bar chart
# ---------------------------------------------------------------------------
st.subheader("R2 Score Comparison")

r2_df = display_df["R2"].reset_index()
r2_df.columns = ["Model", "R2 Score"]
r2_df["Is Baseline"] = r2_df["Model"].str.contains("Dummy")
r2_df["Color"] = r2_df["Is Baseline"].map({True: "#F1C21B", False: "#0F62FE"})

fig_r2 = go.Figure()
for _, row in r2_df.iterrows():
    fig_r2.add_trace(go.Bar(
        x=[row["Model"]],
        y=[row["R2 Score"]],
        marker_color=row["Color"],
        name=row["Model"],
        text=[f"{row['R2 Score']:.4f}"],
        textposition="outside",
    ))

fig_r2.update_layout(
    title="R2 Score by Model (yellow = baseline)",
    yaxis_title="R2 Score",
    xaxis_title="Model",
    showlegend=False,
    height=380,
    yaxis=dict(range=[min(r2_df["R2 Score"].min() - 0.05, -0.05), 1.05]),
)
fig_r2.add_hline(y=0, line_dash="dash", line_color="grey", annotation_text="R2 = 0 (dummy threshold)")
st.plotly_chart(fig_r2, use_container_width=True)

st.divider()

# ---------------------------------------------------------------------------
# Actual vs Predicted scatter — one tab per model
# ---------------------------------------------------------------------------
st.subheader("Actual vs Predicted Grades")
st.markdown(
    "Perfect predictions would lie on the diagonal line. Points above = over-predicted; "
    "points below = under-predicted."
)

tabs = st.tabs([MODEL_DISPLAY_NAMES[k] for k in MODEL_KEYS])

for tab, key in zip(tabs, MODEL_KEYS):
    with tab:
        y_pred = get_predictions(pipelines[key], X_test)
        y_actual = y_test.values

        scatter_df = pd.DataFrame({
            "Actual G3":    y_actual,
            "Predicted G3": np.clip(y_pred, 0, 20),
        })

        # Reference diagonal (perfect prediction line)
        min_val = max(0, min(y_actual.min(), y_pred.min()) - 0.5)
        max_val = min(20, max(y_actual.max(), y_pred.max()) + 0.5)

        fig_avp = px.scatter(
            scatter_df,
            x="Actual G3",
            y="Predicted G3",
            opacity=0.7,
            color_discrete_sequence=["#0F62FE"],
            labels={"Actual G3": "Actual Grade (G3)", "Predicted G3": "Predicted Grade (G3)"},
            title=f"{MODEL_DISPLAY_NAMES[key]} — Actual vs Predicted",
            height=400,
        )
        # Perfect prediction diagonal
        fig_avp.add_shape(
            type="line", x0=min_val, y0=min_val, x1=max_val, y1=max_val,
            line=dict(color="#DA1E28", dash="dash", width=1.5),
        )
        fig_avp.add_annotation(
            x=max_val - 0.5, y=max_val + 0.3,
            text="Perfect prediction", showarrow=False,
            font=dict(color="#DA1E28", size=11),
        )

        col_a, col_b = st.columns([2, 1])
        with col_a:
            st.plotly_chart(fig_avp, use_container_width=True)
        with col_b:
            row_metrics = display_df.loc[MODEL_DISPLAY_NAMES[key]]
            st.markdown("**Metrics on test set:**")
            st.metric("R2",   f"{row_metrics['R2']:.4f}")
            st.metric("RMSE", f"{row_metrics['RMSE']:.4f}")
            st.metric("MAE",  f"{row_metrics['MAE']:.4f}")
            st.metric("MSE",  f"{row_metrics['MSE']:.4f}")
            if key == "dummy":
                st.warning(
                    "This is the baseline — it always predicts the training mean.",
                    icon="⚠️",
                )

# ---------------------------------------------------------------------------
# Best model callout
# ---------------------------------------------------------------------------
st.divider()
st.success(
    f"**Best performing model: {best_model_name}** "
    f"(R2 = {display_df.loc[best_model_name, 'R2']:.4f}, "
    f"RMSE = {display_df.loc[best_model_name, 'RMSE']:.4f})",
    icon="✅",
)
st.markdown(
    "The best model is determined automatically from the highest R2 score on the "
    "held-out test set. This value may vary if you retrain with a different random split."
)

st.markdown(
    '<div class="edu-footer">EduPredict | Model Evaluation | '
    'Metrics computed on held-out test set</div>',
    unsafe_allow_html=True,
)
