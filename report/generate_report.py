"""
EduPredict - report/generate_report.py
=======================================
Generates the complete project report as a DOCX file.
Run with:   .venv/Scripts/python.exe report/generate_report.py

Screenshots must be placed in report/screenshots/ before running:
  page1_overview.png
  page2_visualizations.png
  page3_model_evaluation.png
  page4_feature_importance.png
  page5_predict.png
If any screenshot file is absent the script will insert a labelled
placeholder paragraph instead of crashing.
"""

import sys
import os
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
REPORT_DIR   = Path(__file__).parent
SCREENS_DIR  = REPORT_DIR / "screenshots"
OUTPUT_DOCX  = REPORT_DIR / "EduPredict_Project_Report.docx"

# ---------------------------------------------------------------------------
# Verified data (from _validate.py output)
# ---------------------------------------------------------------------------
METRICS = [
    # (Model,              MAE,    MSE,     RMSE,   R2)
    ("Dummy (Baseline)",   3.6459, 20.7041, 4.5502, -0.0097),
    ("Linear Regression",  3.3890, 17.7424, 4.2122,  0.1347),
    ("Random Forest",      3.1296, 15.1288, 3.8896,  0.2622),
    ("Gradient Boosting",  3.1166, 15.0043, 3.8735,  0.2683),
]

FEATURES_TABLE = [
    ("Family Background",   "Medu, Fedu, Mjob, Fjob, famsize, Pstatus, guardian"),
    ("Study Habits",        "studytime, failures, schoolsup, famsup, paid, higher, nursery"),
    ("Social Behaviour",    "activities, romantic, goout, freetime"),
    ("Health & Lifestyle",  "health, Dalc, Walc, absences"),
    ("School Choice",       "school, reason, internet"),
    ("Demographics",        "age, traveltime"),
]

EXCLUDED_TABLE = [
    ("G1, G2",   "Intermediate exam grades — excluded so predictions are based purely on "
                 "background data, making the system useful before exams have taken place."),
    ("sex",      "Sensitive demographic attribute — including gender risks encoding bias "
                 "where the model systematically predicts higher or lower grades for one group."),
    ("address",  "Urban/rural indicator — a proxy for socioeconomic status. Inclusion could "
                 "penalise students from rural areas, encoding social disadvantage rather "
                 "than individual academic effort."),
]

# ---------------------------------------------------------------------------
# Screenshot manifest — actual filenames mapped to page sections
# Each entry: (filename, figure_number, caption)
# ---------------------------------------------------------------------------
SCREENSHOTS_OVERVIEW = [
    ("Screenshot 2026-12-17 142842.png",
     "Figure 1",
     "Page 1 (Overview) – KPI metric cards showing 395 students, 28 features, "
     "average G3 of 10.42/20, and 67.1% pass rate; G3 grade distribution "
     "histogram colour-coded by pass (green) and fail (red)."),
    ("Screenshot 2026-12-17 142858.png",
     "Figure 2",
     "Page 1 (Overview) – Top-10 features by absolute correlation with G3 "
     "(failures and Medu are strongest predictors) alongside the numerical "
     "feature correlation heatmap."),
    ("Screenshot 2026-12-17 142904.png",
     "Figure 3",
     "Page 1 (Overview) – Fairness and Limitations expandable section and "
     "Raw Dataset Preview table showing the first 20 rows of student-mat.csv."),
]

SCREENSHOTS_VISUALIZATIONS = [
    ("Screenshot 2026-12-17 143111.png",
     "Figure 4",
     "Page 2 (Visualizations) – Study Time vs G3 scatter with OLS trendline; "
     "G3 distribution box plot by 'higher' (want higher education); "
     "Average G3 by parent education level bar chart; Pass/Fail pie chart."),
    ("Screenshot 2026-12-17 143133.png",
     "Figure 5",
     "Page 2 (Visualizations) – Average G3 by parent education level (mother "
     "and father side-by-side); Pass/Fail split pie chart (67.1% pass); "
     "Average G3 for each value of Study Time."),
]

SCREENSHOTS_MODEL = [
    ("Screenshot 2026-12-17 143310.png",
     "Figure 6",
     "Page 3 (Model Evaluation) – Best model summary KPI cards (Gradient "
     "Boosting: R2=0.2683, RMSE=3.8735, MAE=3.1166); all-models metric "
     "comparison table with Gradient Boosting row highlighted green."),
    ("Screenshot 2026-12-17 143330.png",
     "Figure 7",
     "Page 3 (Model Evaluation) – R2 Score comparison bar chart across all "
     "four models (yellow = Dummy baseline); Actual vs Predicted scatter plot "
     "for the Dummy (Baseline) model showing flat horizontal predictions."),
    ("Screenshot 2026-12-17 143347.png",
     "Figure 8",
     "Page 3 (Model Evaluation) – Actual vs Predicted scatter plot with "
     "perfect-prediction diagonal reference line; Best performing model "
     "callout: Gradient Boosting (R2=0.2683, RMSE=3.8735)."),
]

SCREENSHOTS_IMPORTANCE = [
    ("Screenshot 2026-12-17 143440.png",
     "Figure 9",
     "Page 4 (Feature Importance) – Top 15 feature importances for Random "
     "Forest; absences (0.1909) and failures (0.1428) are the most influential "
     "features; Top 3 feature explanation cards shown on the right."),
    ("Screenshot 2026-12-17 143506.png",
     "Figure 10",
     "Page 4 (Feature Importance) – Side-by-side comparison of Random Forest "
     "(blue) vs Gradient Boosting (green) top-15 feature importances; "
     "absences dominates both models."),
    ("Screenshot 2026-12-17 143514.png",
     "Figure 11",
     "Page 4 (Feature Importance) – Linear Regression absolute coefficient "
     "magnitudes (higher and failures have the largest effect); info box "
     "confirming DummyRegressor has no feature importances."),
]

SCREENSHOTS_PREDICT = [
    ("Screenshot 2026-12-17 143601.png",
     "Figure 12",
     "Page 5 (Predict) – Live prediction form showing the prediction "
     "disclaimer, model selector (Gradient Boosting), and the Family & "
     "Background / School & Academic two-column input layout."),
    ("Screenshot 2026-12-17 143618.png",
     "Figure 13",
     "Page 5 (Predict) – Lower half of the prediction form showing "
     "Demographics and Social & Health sliders, and the Predict Grade "
     "button ready to submit all 28 input features."),
]

# Flat list used for the missing-file check at script end
SCREENSHOTS_ALL = (SCREENSHOTS_OVERVIEW + SCREENSHOTS_VISUALIZATIONS +
                   SCREENSHOTS_MODEL + SCREENSHOTS_IMPORTANCE +
                   SCREENSHOTS_PREDICT)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def set_cell_bg(cell, hex_color: str):
    """Set table cell background colour (hex without #)."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  hex_color)
    tcPr.append(shd)


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # Remove paragraph spacing after heading
    h.paragraph_format.space_after  = Pt(4)
    h.paragraph_format.space_before = Pt(10) if level == 1 else Pt(6)
    return h


def add_para(doc, text, bold=False, italic=False, size=11, space_after=6, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = alignment
    p.paragraph_format.space_after  = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    run = p.add_run(text)
    run.bold   = bold
    run.italic = italic
    run.font.size = Pt(size)
    return p


def add_bullet(doc, text, size=11):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.font.size = Pt(size)
    return p


def add_screenshot(doc, filename, fig_num, caption):
    """Embed a screenshot with figure number and caption.
    If the file is missing, insert a clearly marked placeholder."""
    path = SCREENS_DIR / filename
    if path.exists():
        doc.add_picture(str(path), width=Inches(5.8))
        last = doc.paragraphs[-1]
        last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"[Missing: {filename}]")
        run.bold = True
        run.font.color.rgb = RGBColor(0xDA, 0x1E, 0x28)
        run.font.size = Pt(11)
    # Figure number + caption on one line
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    fig_run = cap.add_run(f"{fig_num}: ")
    fig_run.bold = True
    fig_run.italic = True
    fig_run.font.size = Pt(9)
    r = cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(9)


def add_screenshot_group(doc, group, section_heading):
    """Embed a group of screenshots under a subheading."""
    add_heading(doc, section_heading, level=2)
    for fname, fig_num, caption in group:
        add_screenshot(doc, fname, fig_num, caption)
        doc.add_paragraph()


def add_table_header_row(table, headers, bg="0F62FE"):
    row = table.rows[0]
    for i, h in enumerate(headers):
        cell = row.cells[i]
        cell.text = h
        set_cell_bg(cell, bg)
        for para in cell.paragraphs:
            for run in para.runs:
                run.bold            = True
                run.font.color.rgb  = RGBColor(0xFF, 0xFF, 0xFF)
                run.font.size       = Pt(10)
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_divider(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(2)
    pPr = p._p.get_or_add_pPr()
    pb  = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"),   "single")
    bottom.set(qn("w:sz"),    "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "0F62FE")
    pb.append(bottom)
    pPr.append(pb)


# ---------------------------------------------------------------------------
# Main builder
# ---------------------------------------------------------------------------

def build_report():
    doc = Document()

    # ---- Page margins ----
    for section in doc.sections:
        section.top_margin    = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin   = Cm(3.0)
        section.right_margin  = Cm(2.5)

    # ================================================================
    # TITLE PAGE
    # ================================================================
    doc.add_paragraph()
    doc.add_paragraph()

    # Institution
    inst = doc.add_paragraph()
    inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = inst.add_run("Silver Oak University")
    r.bold = True; r.font.size = Pt(16)

    dept = doc.add_paragraph()
    dept.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = dept.add_run("Department of Computer Science & Engineering")
    r.font.size = Pt(13)

    doc.add_paragraph()
    doc.add_paragraph()

    # Project title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("EduPredict")
    r.bold = True; r.font.size = Pt(28)
    r.font.color.rgb = RGBColor(0x0F, 0x62, 0xFE)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = sub.add_run("AI-Based Student Performance Prediction System")
    r.bold = True; r.font.size = Pt(16)

    doc.add_paragraph()
    context_p = doc.add_paragraph()
    context_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = context_p.add_run("IBM SkillsBuild AI/ML Internship Project")
    r.italic = True; r.font.size = Pt(12)

    doc.add_paragraph()
    doc.add_paragraph()

    # Student details table
    details = [
        ("Submitted by",     "Parikh Nehanshu Ramesh Bhai"),
        ("Program",          "B.Tech Computer Science & Engineering"),
        ("Semester",         "6th Semester"),
        ("University",       "Silver Oak University"),
        ("Project Guide",    "[Name of Project Guide — to be filled]"),
        ("Academic Year",    "[Academic Year — to be filled]"),
    ]
    tbl = doc.add_table(rows=len(details), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    for i, (label, value) in enumerate(details):
        tbl.rows[i].cells[0].text = label
        tbl.rows[i].cells[1].text = value
        for cell in tbl.rows[i].cells:
            cell.paragraphs[0].runs[0].font.size = Pt(11)
        tbl.rows[i].cells[0].paragraphs[0].runs[0].bold = True

    doc.add_page_break()

    # ================================================================
    # CERTIFICATE PAGE  (placeholder — institution fills and signs)
    # ================================================================
    add_heading(doc, "Certificate", level=1)
    add_divider(doc)
    doc.add_paragraph()

    cert_text = (
        "This is to certify that the project entitled \"EduPredict – AI-Based Student "
        "Performance Prediction System\" has been carried out by Parikh Nehanshu Ramesh Bhai, "
        "student of B.Tech Computer Science & Engineering (6th Semester), Silver Oak University, "
        "in partial fulfilment of the requirements for the IBM SkillsBuild AI/ML Internship Programme."
    )
    add_para(doc, cert_text, size=11, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)
    doc.add_paragraph()
    add_para(doc, "The work embodied in this report is original and has not been submitted "
                  "to any other university or institution for the award of any degree.", size=11)
    doc.add_paragraph()
    doc.add_paragraph()

    sig_tbl = doc.add_table(rows=4, cols=2)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_data = [
        ("Project Guide:",          "Head of Department:"),
        ("[Signature]",             "[Signature]"),
        ("[Name of Project Guide]", "[Name of HOD]"),
        ("Silver Oak University",   "Silver Oak University"),
    ]
    for i, (l, r_text) in enumerate(sig_data):
        sig_tbl.rows[i].cells[0].text = l
        sig_tbl.rows[i].cells[1].text = r_text
        for cell in sig_tbl.rows[i].cells:
            cell.paragraphs[0].runs[0].font.size = Pt(11)
            if i == 0:
                cell.paragraphs[0].runs[0].bold = True

    doc.add_paragraph()
    add_para(doc, "Date: _______________", size=11)
    doc.add_paragraph()
    add_para(doc, "Place: Ahmedabad, Gujarat", size=11)
    doc.add_page_break()

    # ================================================================
    # ACKNOWLEDGEMENT
    # ================================================================
    add_heading(doc, "Acknowledgement", level=1)
    add_divider(doc)
    doc.add_paragraph()

    ack = (
        "I would like to express my sincere gratitude to [Name of Project Guide], "
        "[Designation], Department of Computer Science & Engineering, Silver Oak University, "
        "for their valuable guidance, continuous support, and encouragement throughout the "
        "development of this project."
        "\n\n"
        "I am grateful to the IBM SkillsBuild Programme for providing the internship opportunity "
        "and learning resources that made this project possible."
        "\n\n"
        "I also thank the UCI Machine Learning Repository for making the Student Performance "
        "Dataset publicly available, and the developers of Scikit-learn, Streamlit, and Plotly "
        "whose open-source tools were used throughout this work."
        "\n\n"
        "Finally, I thank my family and classmates at Silver Oak University for their moral "
        "support and encouragement."
    )
    for para_text in ack.split("\n\n"):
        add_para(doc, para_text, size=11)

    doc.add_paragraph()
    sign_p = doc.add_paragraph()
    sign_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    sign_p.add_run("Parikh Nehanshu Ramesh Bhai\n"
                   "B.Tech CSE, 6th Semester\n"
                   "Silver Oak University").font.size = Pt(11)
    doc.add_page_break()

    # ================================================================
    # TABLE OF CONTENTS  (manual — Word will update on open)
    # ================================================================
    add_heading(doc, "Table of Contents", level=1)
    add_divider(doc)
    toc_entries = [
        ("1.",  "Abstract"),
        ("2.",  "Introduction"),
        ("3.",  "Problem Statement and Objectives"),
        ("4.",  "Dataset Details"),
        ("5.",  "Preprocessing Strategy"),
        ("6.",  "System Architecture and Workflow"),
        ("7.",  "Machine Learning Algorithms"),
        ("8.",  "Model Evaluation Results"),
        ("9.",  "Dashboard Features"),
        ("10.", "Screenshots"),
        ("11.", "Fairness, Limitations and Future Scope"),
        ("12.", "Conclusion"),
        ("13.", "References"),
    ]
    for num, entry in toc_entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(f"{num}  {entry}")
        r.font.size = Pt(11)
    doc.add_page_break()

    # ================================================================
    # CHAPTER 1 — ABSTRACT
    # ================================================================
    add_heading(doc, "1. Abstract", level=1)
    add_divider(doc)
    doc.add_paragraph()

    abstract = (
        "EduPredict is an AI-based student academic performance prediction system developed "
        "as part of the IBM SkillsBuild AI/ML Internship Programme. The system predicts a "
        "student's final Mathematics grade (G3, on a 0–20 scale) using background, family, "
        "and behavioural data — without relying on any previous examination grades. This design "
        "makes the system genuinely useful before assessments have taken place."
        "\n\n"
        "The UCI Student Performance Dataset (395 student records, 33 attributes) forms the "
        "foundation. Four regression models are trained and compared: a DummyRegressor baseline, "
        "Linear Regression, Random Forest, and Gradient Boosting. Each model is implemented as a "
        "complete Scikit-learn Pipeline — the preprocessing transformer and the estimator are "
        "saved together as a single serialised object — which eliminates data leakage and "
        "guarantees identical preprocessing between training and live inference."
        "\n\n"
        "On the held-out test set (79 samples, 20% of the data), Gradient Boosting achieved the "
        "best performance with an R\u00b2 of 0.2683, MAE of 3.1166, and RMSE of 3.8735. The "
        "system is delivered as a five-page interactive Streamlit web dashboard supporting "
        "exploratory data analysis, model evaluation, feature importance visualisation, and "
        "real-time grade prediction. Sensitive demographic attributes (sex and address) are "
        "explicitly excluded from all models to avoid encoding gender or socioeconomic bias."
    )
    for para_text in abstract.split("\n\n"):
        add_para(doc, para_text, size=11)
    doc.add_paragraph()
    kw = doc.add_paragraph()
    kw.add_run("Keywords: ").bold = True
    kw.add_run("Machine Learning, Student Performance Prediction, Scikit-learn Pipeline, "
               "Random Forest, Gradient Boosting, Streamlit, UCI Dataset, Fairness-Aware ML")
    doc.add_page_break()

    # ================================================================
    # CHAPTER 2 — INTRODUCTION
    # ================================================================
    add_heading(doc, "2. Introduction", level=1)
    add_divider(doc)
    doc.add_paragraph()

    intro = (
        "Education is one of the most data-rich domains in modern society, yet actionable "
        "insights from educational data remain underutilised in many institutions. Early "
        "identification of students at risk of academic underperformance could enable timely "
        "interventions — additional tutoring, counselling, or adjusted teaching strategies — "
        "that meaningfully improve outcomes."
        "\n\n"
        "Machine learning offers a systematic approach to discovering patterns in educational "
        "data. Rather than relying solely on teacher intuition or anecdotal observation, a "
        "trained regression model can quantify how factors such as parental education, study "
        "habits, social behaviour, and school attendance collectively relate to final grades."
        "\n\n"
        "EduPredict is a complete, end-to-end AI/ML project that demonstrates this approach. "
        "It was developed as part of the IBM SkillsBuild AI/ML Internship Programme and is "
        "intended to be GitHub-ready, educationally honest, and fairness-aware. The project "
        "emphasises proper ML engineering practices: Scikit-learn Pipelines to prevent data "
        "leakage, a DummyRegressor baseline to contextualise results, exclusion of demographic "
        "attributes to reduce bias, and clear user-facing disclaimers that model predictions "
        "are statistical estimates rather than individual judgements."
    )
    for para_text in intro.split("\n\n"):
        add_para(doc, para_text, size=11)
    doc.add_page_break()

    # ================================================================
    # CHAPTER 3 — PROBLEM STATEMENT AND OBJECTIVES
    # ================================================================
    add_heading(doc, "3. Problem Statement and Objectives", level=1)
    add_divider(doc)
    doc.add_paragraph()

    add_heading(doc, "3.1 Problem Statement", level=2)
    add_para(doc,
        "Traditional approaches to assessing student performance rely almost entirely on "
        "examination results, which by definition are only available after the fact. There is "
        "no mechanism to identify, in advance, which students may struggle in their final "
        "examination based on their background and study habits alone. This project addresses "
        "that gap by building a regression model that predicts the final Mathematics grade (G3) "
        "purely from pre-examination attributes.", size=11)

    add_heading(doc, "3.2 Objectives", level=2)
    objectives = [
        "Train and compare four regression models on the UCI Student Performance dataset.",
        "Implement proper ML engineering: Scikit-learn Pipelines, train/test splitting before "
        "any preprocessing, and serialisation of complete pipeline objects.",
        "Exclude sensitive demographic attributes (sex, address) from all model features to "
        "reduce the risk of encoding demographic bias.",
        "Build a five-page interactive Streamlit dashboard for data exploration, model "
        "evaluation, feature importance analysis, and live grade prediction.",
        "Provide a DummyRegressor baseline so that all model performances can be contextualised "
        "against the minimum acceptable threshold.",
        "Include clear user-facing disclaimers that all predictions are statistical estimates.",
        "Produce a GitHub-ready, well-documented codebase suitable for university submission.",
    ]
    for obj in objectives:
        add_bullet(doc, obj)
    doc.add_page_break()

    # ================================================================
    # CHAPTER 4 — DATASET DETAILS
    # ================================================================
    add_heading(doc, "4. Dataset Details", level=1)
    add_divider(doc)
    doc.add_paragraph()

    add_para(doc,
        "The UCI Student Performance Dataset was originally collected by Paulo Cortez and Alice "
        "Silva from two Portuguese secondary schools during the 2005–2006 academic year. It is "
        "publicly available from the UCI Machine Learning Repository.", size=11)

    doc.add_paragraph()
    # Dataset overview table
    ds_tbl = doc.add_table(rows=8, cols=2)
    ds_tbl.style = "Table Grid"
    ds_tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    add_table_header_row(ds_tbl, ["Property", "Value"])
    ds_rows = [
        ("Source",          "UCI Machine Learning Repository"),
        ("Subject",         "Mathematics"),
        ("File",            "student-mat.csv (semicolon-separated)"),
        ("Total Records",   "395 students"),
        ("Total Columns",   "33 attributes"),
        ("Missing Values",  "None"),
        ("Target Variable", "G3 — Final Grade (integer, 0 to 20)"),
    ]
    for i, (k, v) in enumerate(ds_rows):
        ds_tbl.rows[i + 1].cells[0].text = k
        ds_tbl.rows[i + 1].cells[1].text = v
        ds_tbl.rows[i + 1].cells[0].paragraphs[0].runs[0].bold = True
        for cell in ds_tbl.rows[i + 1].cells:
            cell.paragraphs[0].runs[0].font.size = Pt(10)

    doc.add_paragraph()
    add_heading(doc, "4.1 Attribute Categories", level=2)

    feat_tbl = doc.add_table(rows=len(FEATURES_TABLE) + 1, cols=2)
    feat_tbl.style = "Table Grid"
    feat_tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    add_table_header_row(feat_tbl, ["Category", "Features Used"])
    for i, (cat, feats) in enumerate(FEATURES_TABLE):
        feat_tbl.rows[i + 1].cells[0].text = cat
        feat_tbl.rows[i + 1].cells[1].text = feats
        feat_tbl.rows[i + 1].cells[0].paragraphs[0].runs[0].bold = True
        for cell in feat_tbl.rows[i + 1].cells:
            cell.paragraphs[0].runs[0].font.size = Pt(10)

    doc.add_paragraph()
    add_heading(doc, "4.2 Excluded Features", level=2)
    add_para(doc,
        "Four attributes present in the original dataset are explicitly excluded from model "
        "training for the following reasons:", size=11)

    excl_tbl = doc.add_table(rows=len(EXCLUDED_TABLE) + 1, cols=2)
    excl_tbl.style = "Table Grid"
    excl_tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    add_table_header_row(excl_tbl, ["Excluded Feature(s)", "Reason"])
    for i, (feat, reason) in enumerate(EXCLUDED_TABLE):
        excl_tbl.rows[i + 1].cells[0].text = feat
        excl_tbl.rows[i + 1].cells[1].text = reason
        excl_tbl.rows[i + 1].cells[0].paragraphs[0].runs[0].bold = True
        for cell in excl_tbl.rows[i + 1].cells:
            cell.paragraphs[0].runs[0].font.size = Pt(10)

    doc.add_paragraph()
    add_para(doc,
        "After exclusions, 28 feature columns (after one-hot encoding of categorical variables: "
        "Mjob, Fjob, reason, guardian) are used as model inputs. The final feature matrix "
        "contains 316 training samples and 79 test samples.", size=11)
    doc.add_page_break()

    # ================================================================
    # CHAPTER 5 — PREPROCESSING STRATEGY
    # ================================================================
    add_heading(doc, "5. Preprocessing Strategy", level=1)
    add_divider(doc)
    doc.add_paragraph()

    add_para(doc,
        "All preprocessing is implemented using Scikit-learn's ColumnTransformer and Pipeline "
        "classes. The critical engineering principle is that all transformers are fitted "
        "exclusively on the training set — the test set is never seen during fitting. This "
        "prevents data leakage, which would cause the model to overestimate its real-world "
        "performance.", size=11)

    doc.add_paragraph()
    add_heading(doc, "5.1 Preprocessing Pipeline Steps", level=2)
    steps = [
        ("Step 1 — Train/Test Split",
         "The raw dataset is split 80/20 (316 training, 79 test) using random_state=42 "
         "BEFORE any transformation is applied. All subsequent steps use only training data "
         "for fitting."),
        ("Step 2 — Binary Encoding",
         "Eleven binary (yes/no) columns — school, famsize, Pstatus, schoolsup, famsup, "
         "paid, activities, nursery, higher, internet, romantic — are encoded using "
         "OrdinalEncoder with explicit category lists (e.g. GP→0, MS→1 for school; "
         "no→0, yes→1 for boolean columns)."),
        ("Step 3 — One-Hot Encoding",
         "Four multi-class categorical columns — Mjob, Fjob, reason, guardian — are encoded "
         "using OneHotEncoder(handle_unknown='ignore', sparse_output=False). Unknown categories "
         "in the test set or live input produce all-zero rows rather than errors."),
        ("Step 4 — Standard Scaling",
         "Thirteen numerical columns — age, Medu, Fedu, traveltime, studytime, failures, "
         "famrel, freetime, goout, Dalc, Walc, health, absences — are standardised to zero "
         "mean and unit variance using StandardScaler."),
        ("Step 5 — Pipeline Integration",
         "Each model is wrapped in a two-step sklearn Pipeline: step 'preprocessor' (the "
         "ColumnTransformer above) and step 'model' (the estimator). The entire pipeline is "
         "serialised to disk as a single .joblib file. At inference time, raw input is passed "
         "directly to pipeline.predict() — no manual preprocessing is ever required."),
    ]
    for title, body in steps:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after  = Pt(2)
        r = p.add_run(title)
        r.bold = True; r.font.size = Pt(11)
        add_para(doc, body, size=11)

    doc.add_paragraph()
    add_para(doc,
        "Because the full Pipeline (preprocessor + model) is saved as one object, the "
        "prediction form in the web dashboard is guaranteed to apply identical transformations "
        "to those used during training — there is zero risk of a preprocessing mismatch.", size=11)
    doc.add_page_break()

    # ================================================================
    # CHAPTER 6 — SYSTEM ARCHITECTURE AND WORKFLOW
    # ================================================================
    add_heading(doc, "6. System Architecture and Workflow", level=1)
    add_divider(doc)
    doc.add_paragraph()

    add_heading(doc, "6.1 High-Level Architecture", level=2)
    add_para(doc,
        "EduPredict is structured in three layers: a data layer (CSV dataset and loader), "
        "a machine learning layer (preprocessing, training, evaluation, prediction modules), "
        "and a presentation layer (Streamlit multi-page dashboard). The layers communicate "
        "exclusively through the saved Pipeline .joblib files and cached data loaders.", size=11)

    doc.add_paragraph()

    # Architecture as ASCII diagram in a styled paragraph
    arch_lines = [
        "Data Layer",
        "  student-mat.csv  -->  data_loader.py  -->  raw DataFrame",
        "",
        "ML Layer",
        "  preprocessor.py  -->  ColumnTransformer (unfitted)",
        "  trainer.py        -->  Pipeline(preprocessor + model).fit(X_train)",
        "  Saved artefacts:  models/dummy.joblib",
        "                    models/linear_regression.joblib",
        "                    models/random_forest.joblib",
        "                    models/gradient_boosting.joblib",
        "  evaluator.py      -->  metrics DataFrame (MAE, MSE, RMSE, R2)",
        "  predictor.py      -->  single-student grade prediction",
        "",
        "Presentation Layer (Streamlit)",
        "  app/main.py         -->  Home / Welcome page",
        "  pages/1_Overview    -->  EDA, KPIs, fairness notice",
        "  pages/2_Visual      -->  Interactive Plotly charts",
        "  pages/3_Evaluation  -->  Model comparison, Actual vs Predicted",
        "  pages/4_Importance  -->  Feature importances & LR coefficients",
        "  pages/5_Predict     -->  Live prediction form + disclaimer",
    ]
    p = doc.add_paragraph()
    p.style = doc.styles["No Spacing"]
    for line in arch_lines:
        run = p.add_run(line + "\n")
        run.font.name = "Courier New"
        run.font.size = Pt(9)

    doc.add_paragraph()
    add_heading(doc, "6.2 Training Workflow", level=2)
    workflow_steps = [
        "User runs: python train.py",
        "load_data() reads student-mat.csv (395 rows, semicolon-separated)",
        "split_data() performs 80/20 train/test split (random_state=42)",
        "build_pipelines() creates four unfitted Pipeline objects",
        "train_all() fits each pipeline on X_train, saves to models/*.joblib",
        "evaluate_all() runs pipeline.predict(X_test) for each model, computes MAE/MSE/RMSE/R2",
        "Terminal output: formatted metrics table and best model name",
    ]
    for i, step in enumerate(workflow_steps):
        add_bullet(doc, f"{i+1}. {step}")

    doc.add_paragraph()
    add_heading(doc, "6.3 Inference Workflow (Live Prediction)", level=2)
    infer_steps = [
        "User navigates to Page 5 (Predict) in the dashboard",
        "User fills in all student background fields (28 raw inputs — no encoding required)",
        "User clicks 'Predict Grade'",
        "predictor.predict(input_dict, pipeline) wraps inputs in a one-row DataFrame",
        "pipeline.predict() applies fitted ColumnTransformer, then the trained model",
        "Predicted G3 is clamped to [0, 20] and returned as a float",
        "Dashboard displays: numeric grade, grade category, progress bar, disclaimer",
    ]
    for i, step in enumerate(infer_steps):
        add_bullet(doc, f"{i+1}. {step}")
    doc.add_page_break()

    # ================================================================
    # CHAPTER 7 — MACHINE LEARNING ALGORITHMS
    # ================================================================
    add_heading(doc, "7. Machine Learning Algorithms", level=1)
    add_divider(doc)
    doc.add_paragraph()

    algorithms = [
        ("7.1 DummyRegressor (Baseline)",
         "strategy='mean'",
         "sklearn.dummy.DummyRegressor",
         "The DummyRegressor is not a real predictive model — it always returns the mean G3 "
         "of the training set regardless of any input features. Its sole purpose is to "
         "establish the performance floor. Any real model must achieve a higher R\u00b2 score "
         "than the DummyRegressor to be considered useful. Including it makes the evaluation "
         "rigorous and transparent."),

        ("7.2 Linear Regression",
         "No hyperparameters",
         "sklearn.linear_model.LinearRegression",
         "Linear Regression fits a hyperplane y = w\u2080 + w\u2081x\u2081 + ... + w\u2099x\u2099 by "
         "minimising the sum of squared residuals (OLS). It is the simplest parametric model "
         "and serves as an interpretable baseline. Its coefficients directly indicate the "
         "direction and magnitude of each feature's linear relationship with G3. It assumes "
         "a linear relationship between inputs and output, which may not capture complex "
         "interactions in the data."),

        ("7.3 Random Forest Regressor",
         "n_estimators=100, random_state=42, n_jobs=-1",
         "sklearn.ensemble.RandomForestRegressor",
         "Random Forest is a bagging ensemble that trains 100 decision trees, each on a "
         "bootstrapped sample of the training data and a random subset of features at each "
         "split. Predictions are averaged across all trees, reducing variance and overfitting. "
         "It naturally provides feature importance scores via the mean decrease in impurity "
         "across all splits. It handles non-linear relationships and feature interactions "
         "without manual engineering."),

        ("7.4 Gradient Boosting Regressor",
         "n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42",
         "sklearn.ensemble.GradientBoostingRegressor",
         "Gradient Boosting is a sequential boosting ensemble that builds trees one at a time, "
         "where each new tree is trained to correct the residual errors of the previous "
         "ensemble. The learning_rate parameter scales the contribution of each tree. With "
         "max_depth=3 (shallow trees), the model is regularised against overfitting. Gradient "
         "Boosting typically achieves the best predictive performance on structured tabular "
         "data and was the best-performing model in this project."),
    ]

    for title, params, cls, description in algorithms:
        add_heading(doc, title, level=2)
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run("Class: ")
        r.bold = True; r.font.size = Pt(10)
        p.add_run(cls).font.size = Pt(10)

        p2 = doc.add_paragraph()
        p2.paragraph_format.space_after = Pt(4)
        r2 = p2.add_run("Key Parameters: ")
        r2.bold = True; r2.font.size = Pt(10)
        p2.add_run(params).font.size = Pt(10)

        add_para(doc, description, size=11)
        doc.add_paragraph()

    doc.add_page_break()

    # ================================================================
    # CHAPTER 8 — MODEL EVALUATION RESULTS
    # ================================================================
    add_heading(doc, "8. Model Evaluation Results", level=1)
    add_divider(doc)
    doc.add_paragraph()

    add_para(doc,
        "All four models were evaluated on the held-out test set (79 samples). Metrics are "
        "computed at runtime from actual model predictions — no values are hardcoded. The "
        "table below presents the verified results obtained from running python train.py on "
        "the project dataset.", size=11)
    doc.add_paragraph()

    add_heading(doc, "8.1 Metrics Explanation", level=2)
    metric_defs = [
        ("MAE (Mean Absolute Error)",
         "Average absolute difference between predicted and actual G3. Expressed in grade "
         "points (0–20 scale). Lower is better."),
        ("MSE (Mean Squared Error)",
         "Average squared difference. Penalises large errors more heavily than MAE. Lower is better."),
        ("RMSE (Root Mean Squared Error)",
         "Square root of MSE. Same units as G3 (grade points). Most intuitive error measure. "
         "Lower is better."),
        ("R\u00b2 (Coefficient of Determination)",
         "Proportion of variance in G3 explained by the model. 1.0 = perfect prediction; "
         "0.0 = no better than predicting the mean; negative = worse than predicting the mean. "
         "Higher is better."),
    ]
    for metric, definition in metric_defs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(f"{metric}: ")
        r.bold = True; r.font.size = Pt(10)
        p.add_run(definition).font.size = Pt(10)

    doc.add_paragraph()
    add_heading(doc, "8.2 Comparison Table", level=2)

    m_tbl = doc.add_table(rows=len(METRICS) + 1, cols=5)
    m_tbl.style = "Table Grid"
    m_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_table_header_row(m_tbl, ["Model", "MAE", "MSE", "RMSE", "R\u00b2"])
    best_r2 = max(r[4] for r in METRICS)
    for i, (model, mae, mse, rmse, r2) in enumerate(METRICS):
        row = m_tbl.rows[i + 1]
        row.cells[0].text = model
        row.cells[1].text = f"{mae:.4f}"
        row.cells[2].text = f"{mse:.4f}"
        row.cells[3].text = f"{rmse:.4f}"
        row.cells[4].text = f"{r2:.4f}"
        for cell in row.cells:
            cell.paragraphs[0].runs[0].font.size = Pt(10)
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        # Highlight best row
        if r2 == best_r2:
            for cell in row.cells:
                set_cell_bg(cell, "D4EDDA")
                cell.paragraphs[0].runs[0].bold = True

    doc.add_paragraph()
    add_para(doc,
        "The green row (Gradient Boosting) achieved the best performance on all four metrics. "
        "The DummyRegressor row confirms that all three real models outperform the minimum "
        "baseline, validating that they extract genuine signal from the student background data.",
        size=11)

    doc.add_paragraph()
    add_heading(doc, "8.3 Interpretation", level=2)
    add_para(doc,
        "The R\u00b2 values (0.13 to 0.27) are modest, which is expected and educationally "
        "honest. Without previous exam grades (G1, G2), predicting a final grade purely from "
        "background and behavioural data is a genuinely hard problem. Many factors that "
        "influence academic performance — such as the quality of teaching, mental health, "
        "and home environment stability — are simply not captured in this dataset. The models "
        "learn broad statistical patterns rather than making precise individual predictions, "
        "and the system's disclaimers reflect this clearly.", size=11)
    doc.add_page_break()

    # ================================================================
    # CHAPTER 9 — DASHBOARD FEATURES
    # ================================================================
    add_heading(doc, "9. Dashboard Features and Prediction Functionality", level=1)
    add_divider(doc)
    doc.add_paragraph()

    add_para(doc,
        "EduPredict is delivered as a five-page Streamlit web application, accessible at "
        "http://localhost:8501 after running the application. All pages share a common "
        "IBM-inspired stylesheet and a consistent sidebar navigation.", size=11)
    doc.add_paragraph()

    pages = [
        ("Page 1 — Dataset Overview",
         [
             "Four KPI metric cards: total students (395), features used (28), "
             "average G3 (10.42), and pass rate (67.1%, G3 >= 10).",
             "Interactive Plotly histogram of G3 distribution, colour-coded by pass/fail.",
             "Correlation heatmap of all numerical features (G1, G2, sex, address excluded).",
             "Horizontal bar chart: top-10 features by absolute correlation with G3.",
             "Expandable 'Fairness and Limitations' section explaining excluded features and "
             "dataset scope.",
             "Raw dataset preview table (first 20 rows of student-mat.csv).",
         ]),
        ("Page 2 — Interactive Visualizations",
         [
             "Sidebar selectbox to choose any numerical feature; scatter plot vs G3 with "
             "OLS trendline (powered by statsmodels).",
             "Sidebar selectbox to choose any categorical feature; box plot of G3 distribution "
             "by category.",
             "Grouped bar chart: average G3 by mother's education (Medu) and father's "
             "education (Fedu) side by side.",
             "Pie chart: pass vs fail split with absolute counts.",
             "Average G3 bar chart for each value of the selected numerical feature.",
             "Info box noting that sex and address are excluded for fairness reasons.",
         ]),
        ("Page 3 — Model Evaluation",
         [
             "Four KPI cards showing best model name, R\u00b2, RMSE, and MAE.",
             "Styled metrics table with all four models; best values highlighted green.",
             "R\u00b2 comparison bar chart with DummyRegressor distinguished by colour.",
             "Tabbed Actual vs Predicted scatter plots (one tab per model) with diagonal "
             "reference line.",
             "Dynamic 'Best model' success callout — determined from actual metrics at runtime.",
             "Expandable explanation of the DummyRegressor baseline.",
         ]),
        ("Page 4 — Feature Importance",
         [
             "Radio toggle to switch between Random Forest and Gradient Boosting importance "
             "charts.",
             "Horizontal bar chart of top-15 feature importances for the selected tree model.",
             "Side-by-side comparison bar chart: Random Forest vs Gradient Boosting top-15.",
             "Linear Regression absolute coefficient bar chart (separately labelled).",
             "Plain-English explanation cards for the top 3 features in the current chart.",
             "Note that sex and address are absent from all importances due to exclusion.",
         ]),
        ("Page 5 — Live Prediction",
         [
             "Prominent prediction disclaimer shown at top and bottom of the page.",
             "Sidebar model selector: choose from all four trained models.",
             "Two-column form: 28 input fields using sliders (numerical) and "
             "selectboxes (categorical) with the exact UCI value ranges.",
             "Single 'Predict Grade' button — no manual encoding needed.",
             "Result card showing predicted G3 (0–20), grade category "
             "(Poor/Average/Good/Excellent), and a progress bar.",
             "All preprocessing handled internally by the saved Pipeline object.",
         ]),
    ]

    for page_title, features in pages:
        add_heading(doc, page_title, level=2)
        for feat in features:
            add_bullet(doc, feat)
        doc.add_paragraph()

    doc.add_page_break()

    # ================================================================
    # CHAPTER 10 — SCREENSHOTS (13 genuine screenshots embedded)
    # ================================================================
    add_heading(doc, "10. Application Screenshots", level=1)
    add_divider(doc)
    doc.add_paragraph()
    add_para(doc,
        "The following 13 screenshots were captured from the live EduPredict dashboard "
        "running at http://localhost:8501. They are presented in page order: "
        "Dataset Overview (3), Interactive Visualizations (2), Model Evaluation (3), "
        "Feature Importance (3), and Predict Student Grade (2).", size=11)
    doc.add_paragraph()

    add_screenshot_group(doc, SCREENSHOTS_OVERVIEW,       "10.1 Page 1 — Dataset Overview")
    add_screenshot_group(doc, SCREENSHOTS_VISUALIZATIONS, "10.2 Page 2 — Interactive Visualizations")
    add_screenshot_group(doc, SCREENSHOTS_MODEL,          "10.3 Page 3 — Model Evaluation")
    add_screenshot_group(doc, SCREENSHOTS_IMPORTANCE,     "10.4 Page 4 — Feature Importance")
    add_screenshot_group(doc, SCREENSHOTS_PREDICT,        "10.5 Page 5 — Predict Student Grade")

    doc.add_page_break()

    # ================================================================
    # CHAPTER 11 — FAIRNESS, LIMITATIONS AND FUTURE SCOPE
    # ================================================================
    add_heading(doc, "11. Fairness, Limitations, and Future Scope", level=1)
    add_divider(doc)
    doc.add_paragraph()

    add_heading(doc, "11.1 Fairness Measures", level=2)
    fairness = [
        "sex excluded: Including gender as a predictor could cause the model to "
        "systematically assign higher or lower predicted grades to one gender group, "
        "reinforcing historical inequalities rather than identifying genuine educational "
        "patterns. Removing it means predictions are based entirely on behaviours and "
        "circumstances within a student's control or reflecting their family environment.",
        "address excluded: Home location (urban/rural) is a proxy for socioeconomic status. "
        "Including it would risk penalising students from rural areas, encoding social "
        "disadvantage rather than individual academic effort.",
        "Prediction disclaimer: Every prediction is accompanied by a prominent warning that "
        "results are statistical estimates, not individual assessments, and should never be "
        "used to label or limit a student.",
        "Transparent baseline: The DummyRegressor is included so that any reader can judge "
        "how much genuine predictive power the real models add above trivial guessing.",
    ]
    for f in fairness:
        add_bullet(doc, f)

    doc.add_paragraph()
    add_heading(doc, "11.2 Known Limitations", level=2)
    limitations = [
        "Dataset scope: Data was collected from two Portuguese secondary schools in 2005–2006. "
        "Results may not generalise to students in other countries, educational systems, or "
        "time periods.",
        "Small sample size: 395 student records is a relatively small dataset for machine "
        "learning. The models learn broad statistical patterns that may not apply to "
        "individual cases.",
        "Missing factors: Mental health, teacher quality, learning disabilities, home "
        "environment stability, and many other important factors are absent from the dataset "
        "and therefore not captured by any model trained on it.",
        "Modest R\u00b2: The best R\u00b2 of 0.2683 means approximately 73% of the variance in "
        "final grades is not explained by the model — a reflection of how complex and "
        "multifactorial academic performance truly is.",
        "Local deployment only: The application runs locally; there is no cloud hosting, "
        "authentication, or multi-user support.",
    ]
    for lim in limitations:
        add_bullet(doc, lim)

    doc.add_paragraph()
    add_heading(doc, "11.3 Future Scope", level=2)
    future = [
        "Hyperparameter tuning using GridSearchCV or RandomizedSearchCV to improve model "
        "performance without overfitting.",
        "Addition of XGBoost or LightGBM models for further comparison.",
        "SHAP (SHapley Additive exPlanations) integration for more rigorous and interpretable "
        "feature attribution on individual predictions.",
        "Cross-validation (k-fold) instead of a single hold-out split for more stable "
        "metric estimates.",
        "Support for the Portuguese Language dataset with a sidebar toggle, enabling "
        "cross-subject comparison.",
        "Cloud deployment (Streamlit Community Cloud or Heroku) for wider accessibility.",
        "Formal fairness metric analysis (e.g. demographic parity, equalised odds) across "
        "sub-groups once appropriate protected-attribute data is available.",
    ]
    for fs in future:
        add_bullet(doc, fs)
    doc.add_page_break()

    # ================================================================
    # CHAPTER 12 — CONCLUSION
    # ================================================================
    add_heading(doc, "12. Conclusion", level=1)
    add_divider(doc)
    doc.add_paragraph()

    conclusion = (
        "EduPredict demonstrates a complete, production-quality approach to building a "
        "machine learning system for educational data analysis. By predicting a student's "
        "final Mathematics grade purely from background and behavioural attributes — without "
        "any prior exam grades — the system addresses a genuinely useful problem: identifying "
        "students who may need early support before assessments have taken place."
        "\n\n"
        "The project embodies correct ML engineering practice throughout. Scikit-learn "
        "Pipelines are used to encapsulate preprocessing and modelling in a single serialised "
        "object, eliminating data leakage and preprocessing mismatches. A DummyRegressor "
        "baseline contextualises all results. Sensitive demographic attributes are excluded "
        "to reduce bias. All evaluation metrics are computed from actual model predictions "
        "on a held-out test set — no values are hardcoded."
        "\n\n"
        "On the test set, Gradient Boosting achieved the best performance: R\u00b2 = 0.2683, "
        "MAE = 3.1166 grade points, RMSE = 3.8735 grade points. These modest figures are "
        "honest and expected; predicting individual academic performance from background "
        "data alone is inherently difficult because many influential factors are absent "
        "from any available dataset."
        "\n\n"
        "The five-page Streamlit dashboard makes the system accessible to non-technical "
        "users while maintaining scientific rigour. Data exploration, model evaluation, "
        "feature importance analysis, and live grade prediction are all available through "
        "an intuitive browser interface. Prominent disclaimers on the prediction page "
        "ensure that results are always framed as statistical estimates rather than "
        "individual judgements."
        "\n\n"
        "This project was developed as part of the IBM SkillsBuild AI/ML Internship "
        "Programme and is designed to serve as a reusable, well-documented reference "
        "implementation for educational performance prediction in Python."
    )
    for para_text in conclusion.split("\n\n"):
        add_para(doc, para_text, size=11)
    doc.add_page_break()

    # ================================================================
    # CHAPTER 13 — REFERENCES
    # ================================================================
    add_heading(doc, "13. References", level=1)
    add_divider(doc)
    doc.add_paragraph()

    references = [
        "[1] P. Cortez and A. Silva, \"Using Data Mining to Predict Secondary School Student "
        "Performance,\" in Proceedings of 5th Annual Future Business Technology Conference, "
        "Porto, 2008, pp. 5-12.",

        "[2] UCI Machine Learning Repository — Student Performance Dataset. "
        "Available: https://archive.ics.uci.edu/ml/datasets/student+performance "
        "[Accessed: December 2026].",

        "[3] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" "
        "Journal of Machine Learning Research, vol. 12, pp. 2825-2830, 2011.",

        "[4] Streamlit Inc., \"Streamlit Documentation,\" version 1.68. "
        "Available: https://docs.streamlit.io [Accessed: December 2026].",

        "[5] Plotly Technologies Inc., \"Plotly Python Open Source Graphing Library.\" "
        "Available: https://plotly.com/python/ [Accessed: December 2026].",

        "[6] L. Breiman, \"Random Forests,\" Machine Learning, vol. 45, no. 1, "
        "pp. 5-32, 2001.",

        "[7] J. H. Friedman, \"Greedy Function Approximation: A Gradient Boosting Machine,\" "
        "Annals of Statistics, vol. 29, no. 5, pp. 1189-1232, 2001.",

        "[8] IBM SkillsBuild AI/ML Internship Programme. "
        "Available: https://skillsbuild.org [Accessed: December 2026].",
    ]
    for ref in references:
        p = doc.add_paragraph()
        p.paragraph_format.space_after  = Pt(4)
        p.paragraph_format.left_indent  = Cm(0.5)
        run = p.add_run(ref)
        run.font.size = Pt(10)

    # ================================================================
    # SAVE
    # ================================================================
    doc.save(str(OUTPUT_DOCX))
    print(f"[OK] DOCX saved: {OUTPUT_DOCX}")
    return OUTPUT_DOCX


if __name__ == "__main__":
    SCREENS_DIR.mkdir(parents=True, exist_ok=True)
    output = build_report()
    print()
    print("=" * 60)
    print("  EduPredict Project Report - Generation Complete")
    print("=" * 60)
    print(f"  DOCX : {output}")
    print()

    # Verify all 13 screenshots were embedded
    total = len(SCREENSHOTS_ALL)
    missing = [f for f, _, _ in SCREENSHOTS_ALL if not (SCREENS_DIR / f).exists()]
    embedded = total - len(missing)
    print(f"  Screenshots embedded : {embedded} / {total}")
    if missing:
        print("  MISSING screenshots:")
        for f in missing:
            print(f"    - {f}")
    else:
        print("  All 13 screenshots found and embedded successfully.")
    print("=" * 60)
