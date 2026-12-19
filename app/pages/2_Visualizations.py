"""
EduPredict – Page 2: Interactive Visualizations
=================================================
Lets the user explore relationships between individual features and G3
through interactive Plotly charts. sex and address are intentionally
excluded from selectable features.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="EduPredict – Visualizations", page_icon="📈", layout="wide")

from utils import apply_custom_css, load_raw_data  # noqa: E402

apply_custom_css()

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
df = load_raw_data()

# ---------------------------------------------------------------------------
# Feature lists (excluding sex, address, G1, G2, G3 from selectors)
# sex and address are excluded because they are excluded from the model
# for fairness reasons (see Overview page for full discussion).
# ---------------------------------------------------------------------------
NUMERIC_FEATURES = [
    "age", "Medu", "Fedu", "traveltime", "studytime", "failures",
    "famrel", "freetime", "goout", "Dalc", "Walc", "health", "absences",
]

CATEGORICAL_FEATURES = [
    "school", "famsize", "Pstatus", "Mjob", "Fjob", "reason", "guardian",
    "schoolsup", "famsup", "paid", "activities", "nursery",
    "higher", "internet", "romantic",
]

NUMERIC_LABELS = {
    "age": "Age", "Medu": "Mother Education", "Fedu": "Father Education",
    "traveltime": "Travel Time", "studytime": "Study Time",
    "failures": "Past Failures", "famrel": "Family Relations",
    "freetime": "Free Time", "goout": "Going Out",
    "Dalc": "Daily Alcohol", "Walc": "Weekend Alcohol",
    "health": "Health Status", "absences": "Absences",
}

# ---------------------------------------------------------------------------
# Page header
# ---------------------------------------------------------------------------
st.title("📈 Interactive Visualizations")
st.markdown(
    "Explore how individual student attributes relate to the final grade (G3). "
    "Use the sidebar controls to change what is displayed."
)

st.info(
    "**Note:** `sex` and `address` are not shown here because they have been "
    "excluded from the prediction model for fairness reasons. "
    "See the **Dataset Overview** page for a full explanation.",
    icon="ℹ️",
)

st.divider()

# ---------------------------------------------------------------------------
# Sidebar controls
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Chart Controls")
    selected_num = st.selectbox(
        "Numerical feature (scatter / bar charts)",
        options=NUMERIC_FEATURES,
        format_func=lambda x: NUMERIC_LABELS.get(x, x),
        index=NUMERIC_FEATURES.index("studytime"),
    )
    selected_cat = st.selectbox(
        "Categorical feature (box plot)",
        options=CATEGORICAL_FEATURES,
        index=CATEGORICAL_FEATURES.index("higher"),
    )

# ---------------------------------------------------------------------------
# Row 1: Scatter plot + Box plot
# ---------------------------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader(f"{NUMERIC_LABELS.get(selected_num, selected_num)} vs Final Grade (G3)")
    fig_scatter = px.scatter(
        df,
        x=selected_num,
        y="G3",
        trendline="ols",
        trendline_color_override="#0F62FE",
        opacity=0.65,
        labels={selected_num: NUMERIC_LABELS.get(selected_num, selected_num), "G3": "Final Grade (G3)"},
        color_discrete_sequence=["#525252"],
        height=380,
    )
    fig_scatter.update_traces(marker=dict(size=6))
    st.plotly_chart(fig_scatter, use_container_width=True)

with col2:
    st.subheader(f"G3 Distribution by {selected_cat}")
    fig_box = px.box(
        df,
        x=selected_cat,
        y="G3",
        color=selected_cat,
        labels={selected_cat: selected_cat, "G3": "Final Grade (G3)"},
        height=380,
        points="outliers",
    )
    fig_box.update_layout(showlegend=False)
    st.plotly_chart(fig_box, use_container_width=True)

st.divider()

# ---------------------------------------------------------------------------
# Row 2: Average G3 by parent education (Medu / Fedu) + Pass/Fail pie
# ---------------------------------------------------------------------------
col3, col4 = st.columns(2)

with col3:
    st.subheader("Average G3 by Parent Education Level")

    medu_avg = df.groupby("Medu")["G3"].mean().reset_index()
    medu_avg.columns = ["Education Level", "Average G3"]
    medu_avg["Parent"] = "Mother (Medu)"

    fedu_avg = df.groupby("Fedu")["G3"].mean().reset_index()
    fedu_avg.columns = ["Education Level", "Average G3"]
    fedu_avg["Parent"] = "Father (Fedu)"

    edu_df = pd.concat([medu_avg, fedu_avg], ignore_index=True)

    edu_labels = {0: "0: None", 1: "1: Primary", 2: "2: Middle", 3: "3: Secondary", 4: "4: Higher"}
    edu_df["Education Label"] = edu_df["Education Level"].map(edu_labels)

    fig_edu = px.bar(
        edu_df,
        x="Education Label",
        y="Average G3",
        color="Parent",
        barmode="group",
        color_discrete_map={"Mother (Medu)": "#0F62FE", "Father (Fedu)": "#42BE65"},
        labels={"Education Label": "Education Level", "Average G3": "Average Final Grade (G3)"},
        title="Average G3 by Mother and Father Education Level",
        height=380,
        text_auto=".1f",
    )
    fig_edu.update_traces(textposition="outside")
    st.plotly_chart(fig_edu, use_container_width=True)

with col4:
    st.subheader("Pass vs Fail Distribution")

    outcome_counts = df["G3"].apply(
        lambda g: "Pass (G3 >= 10)" if g >= 10 else "Fail (G3 < 10)"
    ).value_counts().reset_index()
    outcome_counts.columns = ["Outcome", "Count"]

    fig_pie = px.pie(
        outcome_counts,
        names="Outcome",
        values="Count",
        color="Outcome",
        color_discrete_map={
            "Pass (G3 >= 10)": "#42BE65",
            "Fail (G3 < 10)":  "#DA1E28",
        },
        title="Pass / Fail Split (threshold: G3 = 10)",
        height=380,
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label+value")
    st.plotly_chart(fig_pie, use_container_width=True)

st.divider()

# ---------------------------------------------------------------------------
# Row 3: Average G3 by selected numerical feature (binned) 
# ---------------------------------------------------------------------------
st.subheader(f"Average G3 by {NUMERIC_LABELS.get(selected_num, selected_num)}")

avg_by_feat = df.groupby(selected_num)["G3"].agg(["mean", "count"]).reset_index()
avg_by_feat.columns = [selected_num, "Average G3", "Student Count"]

fig_avg = px.bar(
    avg_by_feat,
    x=selected_num,
    y="Average G3",
    color="Average G3",
    color_continuous_scale="Blues",
    text="Student Count",
    labels={
        selected_num: NUMERIC_LABELS.get(selected_num, selected_num),
        "Average G3": "Average Final Grade (G3)",
        "Student Count": "# Students",
    },
    title=f"Average G3 for each value of {NUMERIC_LABELS.get(selected_num, selected_num)}",
    height=360,
)
fig_avg.update_traces(texttemplate="n=%{text}", textposition="outside")
fig_avg.update_layout(coloraxis_showscale=False)
st.plotly_chart(fig_avg, use_container_width=True)

st.markdown(
    '<div class="edu-footer">EduPredict | Interactive Visualizations | '
    'UCI Student Performance Dataset</div>',
    unsafe_allow_html=True,
)
