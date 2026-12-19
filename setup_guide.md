# EduPredict – Setup Guide

Step-by-step instructions for setting up EduPredict on a fresh machine.

---

## Requirements

- Python 3.10 or higher installed ([python.org](https://www.python.org/downloads/))
- Git installed ([git-scm.com](https://git-scm.com/))
- Internet access (to clone the repo and install packages)

---

## Step 1 — Get the Code

```bash
git clone https://github.com/your-username/EduPredict.git
cd EduPredict
```

---

## Step 2 — Create a Virtual Environment

A virtual environment keeps project dependencies isolated from your system Python.

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

You should see `(.venv)` in your terminal prompt after activation.

---

## Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

This installs: pandas, numpy, scikit-learn, plotly, streamlit, joblib, seaborn, statsmodels, and matplotlib.

---

## Step 4 — Verify the Dataset

Check that `data/student-mat.csv` exists:

```bash
# Windows
dir data\

# macOS / Linux
ls data/
```

You should see `student-mat.csv` (395 rows, 33 columns, semicolon-separated).

If the file is missing, download it from:
https://archive.ics.uci.edu/ml/machine-learning-databases/00320/student.zip

Extract the zip and place `student-mat.csv` in the `data/` folder.

---

## Step 5 — Train the Models

Run the training script once to generate the saved model files:

```bash
python train.py
```

Expected output:
```
============================================================
  EduPredict - Model Training Pipeline
============================================================

[1/4] Loading dataset...
      Loaded 395 students x 33 columns
      ...

[3/4] Building and training model pipelines...
  Training dummy... saved -> dummy.joblib
  Training linear_regression... saved -> linear_regression.joblib
  Training random_forest... saved -> random_forest.joblib
  Training gradient_boosting... saved -> gradient_boosting.joblib

[4/4] Evaluating on test set...
  ...

[OK]  Training complete. Models saved to models/
```

After this step, the `models/` folder will contain 4 `.joblib` files.

---

## Step 6 — Launch the Dashboard

```bash
streamlit run app/main.py
```

Streamlit will start a local web server and open your browser at:
```
http://localhost:8501
```

---

## Step 7 — Explore the Dashboard

Navigate using the sidebar:

| Page | What you can do |
|---|---|
| Home | Read the project overview |
| Dataset Overview | Explore the data, see the fairness notice |
| Visualizations | Interactive charts — change features with the sidebar controls |
| Model Evaluation | Compare all 4 models, see Actual vs Predicted plots |
| Feature Importance | See which features matter most |
| Predict | Fill in a student's details and get a predicted grade |

---

## Troubleshooting

**"Model files not found" error in the dashboard:**
- Run `python train.py` first. The dashboard loads from saved `.joblib` files.

**"Dataset not found" error:**
- Make sure `data/student-mat.csv` exists in the project folder.

**Import errors:**
- Make sure the virtual environment is activated (you should see `(.venv)` in the prompt).
- Run `pip install -r requirements.txt` again.

**Streamlit not found:**
- Activate the virtual environment first, then run the command.

**OLS trendline error on Visualizations page:**
- Run `pip install statsmodels` — it may not have installed correctly.

---

## Retraining Models

You can retrain all models at any time:

```bash
python train.py
```

This overwrites the existing `.joblib` files in `models/`. Restart Streamlit after
retraining to load the new models (or clear the cache with the top-right menu in Streamlit).
