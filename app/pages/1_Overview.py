"""
EduPredict – Page 1: Dataset Overview and EDA
===============================================
Shows dataset statistics, the G3 grade distribution, a correlation heatmap,
top correlated features, a Fairness and Limitations section, and a raw data
preview table.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="EduPredict – Overview", page_icon="📊", layout="wide")

from utils import apply_custom_css, load_raw_data  # noqa: E402

apply_custom_css()

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
df = load_raw_data()

# ---------------------------------------------------------------------------
# Page header
# ---------------------------------------------------------------------------
st.title("📊 Dataset Overview")
st.markdown(
    "Explore the UCI Student Performance (Math) dataset — the foundation of every "
    "prediction made by EduPredict."
)
st.divider()

# ---------------------------------------------------------------------------
# KPI metric cards
# ---------------------------------------------------------------------------
pass_count = int((df["G3"] >= 10).sum())
fail_count = int((df["G3"] < 10).sum())
pass_rate  = pass_count / len(df)

# Features used = all columns minus excluded ones and the target
excluded = {"G1", "G2", "sex", "address", "G3"}
n_features_used = len([c for c in df.columns if c not in excluded])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Students",    f"{len(df)}")
c2.metric("Features Used",     f"{n_features_used}")
c3.metric("Average G3 Grade",  f"{df['G3'].mean():.2f} / 20")
c4.metric("Pass Rate (G3>=10)", f"{pass_rate:.1%}")

st.divider()

# ---------------------------------------------------------------------------
# G3 distribution
# ---------------------------------------------------------------------------
st.subheader("Final Grade (G3) Distribution")
st.markdown(
    "Each bar represents the number of students who received that grade. "
    "Green = pass (G3 >= 10), red = fail (G3 < 10)."
)

df_plot = df.copy()
df_plot["Outcome"] = df_plot["G3"].apply(lambda g: "Pass (>=10)" if g >= 10 else "Fail (<10)")

fig_hist = px.histogram(
    df_plot,
    x="G3",
    color="Outcome",
    nbins=21,
    barmode="overlay",
    color_discrete_map={"Pass (>=10)": "#42BE65", "Fail (<10)": "#DA1E28"},
    labels={"G3": "Final Grade (G3)", "count": "Number of Students"},
    title="Distribution of Final Grades (G3)",
)
fig_hist.update_layout(
    bargap=0.05,
    xaxis=dict(tickmode="linear", dtick=1),
    legend_title_text="Outcome",
    height=380,
)
st.plotly_chart(fig_hist, use_container_width=True)

st.divider()

# ---------------------------------------------------------------------------
# Correlation analysis (numerical columns only, excluding G1/G2/sex/address)
# ---------------------------------------------------------------------------
st.subheader("Feature Correlation with G3")

# Select numerical columns that are in the model (drop excluded + target)
num_cols_all = df.select_dtypes(include="number").columns.tolist()
excluded_from_corr = ["G1", "G2", "G3"]  # keep sex/address out but they're object dtype
num_cols = [c for c in num_cols_all if c not in excluded_from_corr]

corr_matrix = df[num_cols + ["G3"]].corr()

col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown("**Top features correlated with G3**")
    corr_with_g3 = (
        corr_matrix["G3"]
        .drop("G3")
        .abs()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    corr_with_g3.columns = ["Feature", "Absolute Correlation"]

    # Add signed correlation for context
    signed = corr_matrix["G3"].drop("G3")
    corr_with_g3["Direction"] = corr_with_g3["Feature"].map(
        lambda f: "Positive" if signed[f] >= 0 else "Negative"
    )

    fig_bar = px.bar(
        corr_with_g3,
        x="Absolute Correlation",
        y="Feature",
        orientation="h",
        color="Direction",
        color_discrete_map={"Positive": "#42BE65", "Negative": "#DA1E28"},
        title="Top 10 Features by |Correlation| with G3",
        height=380,
    )
    fig_bar.update_layout(yaxis=dict(categoryorder="total ascending"))
    st.plotly_chart(fig_bar, use_container_width=True)

with col_right:
    st.markdown("**Correlation heatmap (numerical features)**")
    fig_heat = px.imshow(
        corr_matrix,
        color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1,
        title="Correlation Matrix",
        height=420,
        text_auto=".2f",
    )
    fig_heat.update_layout(coloraxis_colorbar_title="r")
    st.plotly_chart(fig_heat, use_container_width=True)

st.divider()

# ---------------------------------------------------------------------------
# Fairness and Limitations section
# ---------------------------------------------------------------------------
st.subheader("Fairness and Limitations")

with st.expander("Read the Fairness and Limitations discussion", expanded=False):
    st.markdown(
        """
### Why `sex` and `address` are excluded from the model

Two columns present in the original dataset have been deliberately removed before
any model training takes place:

| Column | Type | Why excluded |
|---|---|---|
| `sex` | Binary (F / M) | Including gender as a predictor risks encoding gender bias — the model could learn to systematically predict lower (or higher) grades for one gender group, reinforcing existing inequalities rather than identifying genuine educational patterns. |
| `address` | Binary (U=Urban / R=Rural) | Home location is a proxy for socioeconomic status. Including it would risk the model penalising students from rural areas, encoding social disadvantage rather than individual effort or circumstance. |

### What the model uses instead

All predictions are based on **educational behaviours, family support, and study habits**:
- Parental education levels (`Medu`, `Fedu`)
- Parents' occupations (`Mjob`, `Fjob`)
- Weekly study time, past failures, school support, paid classes
- Social behaviours: going out, free time, alcohol consumption, absences
- Ambitions: desire for higher education, internet access

### Additional limitations

1. **Dataset scope:** The data was collected from two Portuguese secondary schools
   in 2005–2006. Predictions may not generalise well to students in different countries,
   school systems, or time periods.

2. **Sample size:** Only 395 students. This is a small sample for machine learning —
   the models learn broad statistical patterns, not individual characteristics.

3. **Estimates, not verdicts:** A predicted grade is a statistical estimate based on
   historical patterns in a specific population. It reflects what *similar students*
   historically achieved, not what *this student* is capable of.

4. **Missing factors:** Important influences on academic performance — such as
   mental health, teacher quality, learning disabilities, or home environment
   stability — are not in this dataset and therefore not captured by the model.
        """
    )

st.divider()

# ---------------------------------------------------------------------------
# Raw data preview
# ---------------------------------------------------------------------------
st.subheader("Raw Dataset Preview")
st.markdown(
    f"Showing the first 20 rows of the original `student-mat.csv` "
    f"({len(df)} rows total, {len(df.columns)} columns)."
)

st.dataframe(
    df.head(20),
    use_container_width=True,
    height=380,
)

st.markdown(
    '<div class="edu-footer">EduPredict | Dataset Overview | '
    'UCI Student Performance Dataset</div>',
    unsafe_allow_html=True,
)
