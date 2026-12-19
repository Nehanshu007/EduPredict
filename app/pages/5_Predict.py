"""
EduPredict – Page 5: Live Student Prediction Form
===================================================
The user fills in a student's background and behavioural details (no G1/G2,
no sex, no address) and gets a real-time G3 prediction using the selected
trained model pipeline.

The raw form inputs are passed directly into pipeline.predict() — the Pipeline
handles all encoding and scaling internally, guaranteeing identical preprocessing
to what was used during training.

A prominent disclaimer is shown before and after every prediction.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import streamlit as st

st.set_page_config(page_title="EduPredict – Predict", page_icon="🎯", layout="wide")

from utils import apply_custom_css, load_pipeline, show_disclaimer, MODELS_DIR, MODEL_DISPLAY_NAMES, MODEL_KEYS  # noqa: E402

apply_custom_css()

# ---------------------------------------------------------------------------
# Page header
# ---------------------------------------------------------------------------
st.title("🎯 Predict Student Grade")
st.markdown(
    "Fill in the student's background and behavioural details below. "
    "The model will predict their expected final Math grade (G3) based on "
    "patterns learned from 395 historical student records."
)

# Disclaimer — shown at top before the form
show_disclaimer()

st.divider()

# ---------------------------------------------------------------------------
# Check models exist
# ---------------------------------------------------------------------------
missing = [k for k in MODEL_KEYS if not (MODELS_DIR / f"{k}.joblib").exists()]
if missing:
    st.error(
        "Model files not found. Please run `python train.py` first.",
        icon="🚨",
    )
    st.stop()

# ---------------------------------------------------------------------------
# Sidebar: model selector
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Model Selection")
    display_names = [MODEL_DISPLAY_NAMES[k] for k in MODEL_KEYS]
    selected_display = st.selectbox(
        "Choose a model for prediction:",
        options=display_names,
        index=display_names.index("Gradient Boosting"),
        help="Gradient Boosting is typically the best-performing model.",
    )
    selected_key = {v: k for k, v in MODEL_DISPLAY_NAMES.items()}[selected_display]

    if selected_key == "dummy":
        st.warning(
            "The Dummy baseline always predicts the training mean grade, "
            "regardless of the input. It is included for educational comparison only.",
            icon="⚠️",
        )

    st.divider()
    st.markdown(
        "**How this works:**\n\n"
        "Your inputs are passed as a raw dictionary directly into the trained "
        "sklearn Pipeline. The Pipeline handles all encoding and scaling internally "
        "— exactly as it was done during training."
    )

# Load the selected pipeline
pipeline = load_pipeline(selected_key)

# ---------------------------------------------------------------------------
# Input form
# ---------------------------------------------------------------------------
st.subheader("Student Details")
st.markdown(
    "Complete all fields. Fields marked with scale descriptions show the "
    "original UCI dataset scale."
)

with st.form("prediction_form"):
    left_col, right_col = st.columns(2)

    # ------------------------------------------------------------------ Left
    with left_col:
        st.markdown("#### Family & Background")

        school = st.selectbox(
            "School",
            options=["GP", "MS"],
            format_func=lambda x: "GP – Gabriel Pereira" if x == "GP" else "MS – Mousinho da Silveira",
            help="Which school the student attends.",
        )
        famsize = st.selectbox(
            "Family Size",
            options=["LE3", "GT3"],
            format_func=lambda x: "LE3 – 3 or fewer members" if x == "LE3" else "GT3 – More than 3 members",
        )
        Pstatus = st.selectbox(
            "Parents' Cohabitation Status",
            options=["T", "A"],
            format_func=lambda x: "T – Living together" if x == "T" else "A – Apart",
        )
        Medu = st.slider(
            "Mother's Education Level",
            min_value=0, max_value=4, value=2,
            help="0=None, 1=Primary (4th grade), 2=Middle (5th–9th), 3=Secondary, 4=Higher",
        )
        Fedu = st.slider(
            "Father's Education Level",
            min_value=0, max_value=4, value=2,
            help="0=None, 1=Primary (4th grade), 2=Middle (5th–9th), 3=Secondary, 4=Higher",
        )
        Mjob = st.selectbox(
            "Mother's Job",
            options=["at_home", "health", "other", "services", "teacher"],
            format_func=lambda x: x.replace("_", " ").title(),
        )
        Fjob = st.selectbox(
            "Father's Job",
            options=["at_home", "health", "other", "services", "teacher"],
            format_func=lambda x: x.replace("_", " ").title(),
            index=2,
        )
        guardian = st.selectbox(
            "Student's Guardian",
            options=["mother", "father", "other"],
            format_func=lambda x: x.title(),
        )
        reason = st.selectbox(
            "Reason for Choosing this School",
            options=["course", "home", "reputation", "other"],
            format_func=lambda x: x.replace("_", " ").title(),
        )

        st.markdown("#### Demographics")
        age = st.slider("Age", min_value=15, max_value=22, value=17)
        traveltime = st.slider(
            "Home-to-School Travel Time",
            min_value=1, max_value=4, value=1,
            help="1=<15min, 2=15–30min, 3=30min–1hr, 4=>1hr",
        )

    # ----------------------------------------------------------------- Right
    with right_col:
        st.markdown("#### School & Academic")

        studytime = st.slider(
            "Weekly Study Time",
            min_value=1, max_value=4, value=2,
            help="1=<2hrs, 2=2–5hrs, 3=5–10hrs, 4=>10hrs",
        )
        failures = st.slider(
            "Number of Past Class Failures",
            min_value=0, max_value=4, value=0,
            help="If >= 3, it is recorded as 3 in the dataset.",
        )
        absences = st.slider(
            "Number of School Absences",
            min_value=0, max_value=93, value=4,
        )
        schoolsup = st.selectbox(
            "Extra Educational Support (School)",
            options=["yes", "no"], index=1,
        )
        famsup = st.selectbox(
            "Family Educational Support",
            options=["yes", "no"], index=0,
        )
        paid = st.selectbox(
            "Extra Paid Math Classes",
            options=["yes", "no"], index=1,
        )
        nursery = st.selectbox(
            "Attended Nursery School",
            options=["yes", "no"], index=0,
        )
        higher = st.selectbox(
            "Wants to Pursue Higher Education",
            options=["yes", "no"], index=0,
        )
        internet = st.selectbox(
            "Internet Access at Home",
            options=["yes", "no"], index=0,
        )

        st.markdown("#### Social & Health")

        activities = st.selectbox("Extra-Curricular Activities", options=["yes", "no"], index=1)
        romantic    = st.selectbox("In a Romantic Relationship",   options=["yes", "no"], index=1)
        famrel      = st.slider("Family Relationship Quality",  min_value=1, max_value=5, value=4,
                                 help="1=Very bad, 5=Excellent")
        freetime    = st.slider("Free Time After School",        min_value=1, max_value=5, value=3,
                                 help="1=Very low, 5=Very high")
        goout       = st.slider("Going Out with Friends",        min_value=1, max_value=5, value=2,
                                 help="1=Very low, 5=Very high")
        Dalc        = st.slider("Daily Alcohol Consumption",     min_value=1, max_value=5, value=1,
                                 help="1=Very low, 5=Very high")
        Walc        = st.slider("Weekend Alcohol Consumption",   min_value=1, max_value=5, value=1,
                                 help="1=Very low, 5=Very high")
        health      = st.slider("Current Health Status",         min_value=1, max_value=5, value=3,
                                 help="1=Very bad, 5=Very good")

    # ---------------------------------------------------------------- Submit
    predict_btn = st.form_submit_button("🎯 Predict Grade", use_container_width=True)

# ---------------------------------------------------------------------------
# Prediction result
# ---------------------------------------------------------------------------
if predict_btn:
    # Build raw input dict — column names match the original CSV exactly
    input_dict = {
        "school":     school,
        "famsize":    famsize,
        "Pstatus":    Pstatus,
        "Medu":       Medu,
        "Fedu":       Fedu,
        "Mjob":       Mjob,
        "Fjob":       Fjob,
        "reason":     reason,
        "guardian":   guardian,
        "traveltime": traveltime,
        "studytime":  studytime,
        "failures":   failures,
        "schoolsup":  schoolsup,
        "famsup":     famsup,
        "paid":       paid,
        "activities": activities,
        "nursery":    nursery,
        "higher":     higher,
        "internet":   internet,
        "romantic":   romantic,
        "famrel":     famrel,
        "freetime":   freetime,
        "goout":      goout,
        "Dalc":       Dalc,
        "Walc":       Walc,
        "health":     health,
        "absences":   absences,
        "age":        age,
    }

    # Run prediction through the full pipeline
    from src.predictor import predict, grade_category  # noqa: E402
    predicted_grade = predict(input_dict, pipeline)
    category, emoji = grade_category(predicted_grade)

    st.divider()
    st.subheader("Prediction Result")

    is_pass = predicted_grade >= 10
    card_class = "pass" if is_pass else "fail"
    border_color = "#42BE65" if is_pass else "#DA1E28"

    # Result card
    st.markdown(
        f"""
        <div style="background:#F4F4F4; border:1px solid #E0E0E0;
                    border-top: 6px solid {border_color};
                    border-radius:8px; padding:1.5rem; text-align:center; margin:1rem 0;">
            <div style="font-size:1rem; color:#525252; font-weight:600;">
                Model: {selected_display}
            </div>
            <div style="font-size:3.5rem; font-weight:800; color:{border_color}; margin:0.5rem 0;">
                {predicted_grade:.1f} / 20
            </div>
            <div style="font-size:1.4rem; font-weight:600; color:#161616;">
                {emoji} {category}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Progress bar
    st.markdown(f"**Grade out of 20** — {predicted_grade:.1f}")
    st.progress(float(predicted_grade / 20))

    # Grade scale legend
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown("🔴 **Poor**\n\n0 – 9 (Fail)")
    c2.markdown("🟡 **Average**\n\n10 – 13 (Pass)")
    c3.markdown("🟢 **Good**\n\n14 – 16")
    c4.markdown("🏆 **Excellent**\n\n17 – 20")

    st.divider()

    # Disclaimer repeated below result
    show_disclaimer()

st.markdown(
    '<div class="edu-footer">EduPredict | Live Prediction | '
    'Powered by Scikit-learn Pipeline</div>',
    unsafe_allow_html=True,
)
