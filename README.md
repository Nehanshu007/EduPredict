# EduPredict – AI-Based Student Performance Prediction System

> **IBM SkillsBuild AI/ML Internship Project**  
> Python · Scikit-learn · Streamlit · UCI Student Performance Dataset

---

## Overview

EduPredict is a complete, GitHub-ready AI/ML project that predicts a student's
final Mathematics grade (G3, scale 0–20) using background and behavioural data —
**without relying on previous exam grades (G1, G2)**.

The system trains four regression models, evaluates them rigorously on a held-out
test set, and presents all results through a professional five-page Streamlit
dashboard with an interactive live prediction form.

---

## Key Features

| Feature | Description |
|---|---|
| 4 ML Models | DummyRegressor (baseline), Linear Regression, Random Forest, Gradient Boosting |
| Proper ML Engineering | Full sklearn Pipelines — preprocessor and model saved together, preventing data leakage |
| Fairness-Aware | `sex` and `address` excluded from all models to avoid demographic bias |
| No Hardcoded Values | All evaluation metrics computed from actual model testing |
| Interactive Dashboard | 5-page Streamlit app with Plotly charts and live prediction form |
| Prediction Disclaimer | Prominent warnings that predictions are estimates, not judgments |

---

## Tech Stack

- **Python 3.10+**
- **Pandas / NumPy** — data loading and manipulation
- **Scikit-learn** — Pipelines, ColumnTransformer, all models
- **Plotly / Matplotlib / Seaborn** — interactive and static charts
- **Streamlit** — multi-page web dashboard
- **Joblib** — model serialisation
- **Statsmodels** — OLS trendlines in Plotly scatter charts

---

## Project Structure

```
EduPredict/
├── data/
│   └── student-mat.csv           # UCI dataset (Math, 395 students)
├── models/
│   ├── dummy.joblib              # Trained DummyRegressor Pipeline
│   ├── linear_regression.joblib  # Trained Linear Regression Pipeline
│   ├── random_forest.joblib      # Trained Random Forest Pipeline
│   └── gradient_boosting.joblib  # Trained Gradient Boosting Pipeline
├── src/
│   ├── __init__.py
│   ├── data_loader.py            # Load CSV + compute dataset stats
│   ├── preprocessor.py           # ColumnTransformer pipeline builder
│   ├── trainer.py                # Build and train all Pipelines
│   ├── evaluator.py              # Metrics + feature importance
│   └── predictor.py              # Single-student grade prediction
├── app/
│   ├── main.py                   # Streamlit entry point (home page)
│   ├── utils.py                  # Shared loaders, CSS injector, constants
│   └── pages/
│       ├── 1_Overview.py         # Dataset EDA + fairness section
│       ├── 2_Visualizations.py   # Interactive Plotly charts
│       ├── 3_Model_Training.py   # Model evaluation + comparison
│       ├── 4_Feature_Importance.py # Feature importances + coefficients
│       └── 5_Predict.py          # Live student prediction form
├── assets/
│   └── style.css                 # IBM-inspired professional CSS
├── train.py                      # Standalone model training script
├── requirements.txt
├── setup_guide.md                # Step-by-step setup for a fresh machine
└── README.md
```

---

## Setup and Installation

### Prerequisites

- Python 3.10 or higher
- Git

### Step 1 — Clone the repository

```bash
git clone https://github.com/your-username/EduPredict.git
cd EduPredict
```

### Step 2 — Create a virtual environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Train all models (run once)

```bash
python train.py
```

This will:
- Load `data/student-mat.csv`
- Split data 80/20 (training/test)
- Train 4 Pipelines (Dummy, Linear Regression, Random Forest, Gradient Boosting)
- Save each Pipeline to `models/`
- Print an evaluation table in the terminal

### Step 5 — Launch the dashboard

```bash
streamlit run app/main.py
```

The browser opens at `http://localhost:8501`.

---

## Dataset

**Source:** [UCI Machine Learning Repository — Student Performance](https://archive.ics.uci.edu/ml/datasets/student+performance)  
**Subject:** Mathematics  
**Records:** 395 students, 33 columns  
**Missing values:** None  

### Excluded Features

| Feature | Reason |
|---|---|
| `G1`, `G2` | Intermediate exam grades — excluded to predict purely from background data |
| `sex` | Sensitive demographic attribute — excluded to prevent gender bias |
| `address` | Urban/rural indicator — excluded to prevent socioeconomic bias |

---

## Models and Evaluation

All metrics are computed on the held-out test set (20% of data). No values are hardcoded.

| Model | Purpose |
|---|---|
| Dummy (Baseline) | Always predicts the training mean — sets the performance floor |
| Linear Regression | Simple parametric model — interpretable baseline |
| Random Forest | Ensemble of decision trees — handles non-linear patterns |
| Gradient Boosting | Sequential boosted trees — typically best performer on tabular data |

**Run `python train.py` to see the actual computed metrics for your environment.**

---

## Fairness and Limitations

- `sex` and `address` are excluded to avoid encoding gender and socioeconomic bias.
- The dataset was collected from two Portuguese secondary schools in 2005–2006.
  Predictions may not generalise to other countries, school systems, or time periods.
- The model learns statistical patterns from 395 historical records — it cannot
  account for individual circumstances, mental health, teacher quality, or other
  factors not in the dataset.
- **All predictions are estimates, not verdicts.** They should never be used to
  label, limit, or judge an individual student's potential.

---

## Usage

### Train models

```bash
python train.py
```

### Launch dashboard

```bash
streamlit run app/main.py
```

### Dashboard pages

| Page | Description |
|---|---|
| Home | Project overview and feature summary |
| Dataset Overview | EDA, G3 distribution, correlation heatmap, fairness section |
| Visualizations | Interactive Plotly charts with sidebar feature selectors |
| Model Evaluation | Side-by-side metric comparison, Actual vs Predicted plots |
| Feature Importance | Top-15 importances for tree models, LR coefficients |
| Predict | Live student prediction form with disclaimer |

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

## Acknowledgements

- UCI Machine Learning Repository for the Student Performance dataset
- IBM SkillsBuild AI/ML Internship Programme
- Scikit-learn, Streamlit, and Plotly open-source communities

---

*Built as part of the IBM SkillsBuild AI/ML Internship Programme.*
