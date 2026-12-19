# EduPredict – AI-Based Student Performance Prediction System
## Development Plan (Revised)

---

## Top-Level Overview

**Goal:** Build a complete, GitHub-ready AI/ML project that predicts a student's final grade (G3) using the UCI Student Performance (Math) Dataset. The system trains four models (including a DummyRegressor baseline), evaluates them rigorously, and serves results through a professional multi-page Streamlit dashboard with an interactive live prediction form.

**Scope:**
- Dataset: UCI Student Performance – Math (student-mat.csv)
- Target variable: G3 (final grade, 0–20)
- Models: DummyRegressor (baseline), Linear Regression, Random Forest Regressor, Gradient Boosting Regressor
- Preprocessing: Scikit-learn Pipeline + ColumnTransformer — fitted on training data only, to prevent data leakage
- Output: Saved full Pipeline objects (.joblib), computed evaluation metrics, feature importance charts, Streamlit web app

**Key Design Decisions:**
- G1 and G2 (previous period grades) are EXCLUDED from all features — predicts from background and behavioural data only
- Sensitive demographic columns `sex` and `address` are EXCLUDED from model features — the app includes a fairness and limitations section explaining why
- No expected accuracy values are hardcoded anywhere — all metrics are computed from actual model testing at runtime
- The prediction pipeline saved to disk is the FULL sklearn Pipeline (preprocessor + model), not just the model — the prediction form uses this same pipeline object to guarantee identical preprocessing
- All predictions include a visible disclaimer that results are estimates and not judgments of a student's ability

**Non-Goals:**
- No deployment to cloud (Heroku, AWS, etc.) — local run only
- No database integration
- No Portuguese Language dataset support

---

## Project Architecture

```
EduPredict/
├── data/
│   └── student-mat.csv                # Raw UCI dataset (semicolon-separated)
├── models/
│   └── (full Pipeline .joblib files saved here after training)
├── src/
│   ├── __init__.py
│   ├── data_loader.py                 # Load CSV and compute dataset statistics
│   ├── preprocessor.py                # Build ColumnTransformer preprocessing pipeline
│   ├── trainer.py                     # Build and train full sklearn Pipelines
│   ├── evaluator.py                   # Compute metrics and extract feature importances
│   └── predictor.py                   # Load saved Pipeline and predict from raw input dict
├── app/
│   ├── main.py                        # Streamlit entry point with page config and sidebar
│   ├── utils.py                       # Shared helpers: pipeline loader, data loader, CSS injector
│   └── pages/
│       ├── 1_Overview.py              # Dataset overview, EDA, fairness notice
│       ├── 2_Visualizations.py        # Interactive Plotly charts
│       ├── 3_Model_Training.py        # Model evaluation and comparison
│       ├── 4_Feature_Importance.py    # Feature importance with explanations
│       └── 5_Predict.py              # Live student prediction form with disclaimer
├── assets/
│   └── style.css                      # Custom professional CSS
├── train.py                           # Standalone script: run full training pipeline
├── requirements.txt                   # All dependencies
├── README.md                          # Full project documentation
├── setup_guide.md                     # Beginner step-by-step setup instructions
├── .gitignore
└── edupredict-plan.md                 # This plan file
```

---

## Feature Set

### Included Features (used for training and prediction)

| Category | Features |
|---|---|
| Family Background | Medu, Fedu (parent education 0–4), Mjob, Fjob, famsize, Pstatus, guardian |
| Study Habits | studytime, failures, schoolsup, famsup, paid, higher, nursery |
| Social Behaviour | activities, romantic, goout, freetime |
| Health and Lifestyle | health, Dalc, Walc, absences |
| School Choice | school, reason, internet |
| Demographics | age, traveltime |

### Excluded Features (and why)

| Feature | Reason for Exclusion |
|---|---|
| G1, G2 | These are intermediate grades — excluding them makes the prediction genuinely useful before exams happen |
| sex | Sensitive demographic attribute — including it risks encoding gender bias into predictions |
| address | Sensitive demographic attribute (urban/rural) — risks encoding socioeconomic bias |

---

## Sub-Tasks

---

### Sub-Task 1 — Project Scaffolding and Dataset Setup

**Status:** [x] done

**Intent:**
Create the full folder structure, write dependency files, and place the dataset. No machine learning code is written here. This sub-task is the foundation for everything else.

**Expected Outcomes:**
- All folders from the architecture above exist
- requirements.txt lists all dependencies
- README.md has the project title, description, and run instructions as a placeholder (to be completed in Sub-Task 10)
- data/student-mat.csv is present and readable
- .gitignore excludes __pycache__, *.joblib, .venv, .streamlit/

**Todo List:**
1. Create the full folder structure: data/, models/, src/, app/pages/, assets/
2. Write requirements.txt with: pandas, numpy, scikit-learn, matplotlib, plotly, streamlit, joblib, seaborn
3. Write a placeholder README.md with the project title and a note that documentation is in progress
4. Create .gitignore covering Python cache, virtual environments, Streamlit cache, and model files
5. Download and place student-mat.csv in data/ — the file is semicolon-separated, 395 rows, 33 columns from the UCI ML Repository

**Relevant Context:**
- UCI dataset URL: https://archive.ics.uci.edu/ml/datasets/student+performance
- The CSV uses semicolons as separators, not commas — read with sep=';' in pandas

---

### Sub-Task 2 — Data Loading and Preprocessing Module

**Status:** [x] done

**Intent:**
Build the core data pipeline. This sub-task introduces the Scikit-learn Pipeline and ColumnTransformer approach. The key principle is that all encoders and scalers are defined here but fitted ONLY on training data — preventing data leakage. The full preprocessing pipeline is saved as part of the model pipeline in Sub-Task 3.

**What is data leakage?** (beginner note)
Data leakage happens when information from the test set accidentally influences the model during training. For example, if you fit a StandardScaler on the entire dataset before splitting into train/test, the scaler has already "seen" the test data. The fix: always split first, then fit transformers on the training set only.

**Expected Outcomes:**
- src/data_loader.py loads the raw CSV and returns a clean DataFrame with no transformations applied
- src/preprocessor.py defines a ColumnTransformer that handles each feature type correctly
- The preprocessor is returned as an unfitted sklearn object — it is fitted inside the Pipeline in Sub-Task 3
- Functions are importable with no Streamlit dependencies

**Todo List:**
1. Write src/__init__.py (empty package marker)
2. Write src/data_loader.py:
   - load_data(path) — reads student-mat.csv with sep=';', returns raw DataFrame
   - get_basic_stats(df) — returns dict with keys: shape, dtypes, null_counts, target_stats (describe on G3)
3. Write src/preprocessor.py:
   - Define FEATURES_TO_DROP = ['G1', 'G2', 'sex', 'address'] at the top of the file as a named constant
   - Define three column groups: BINARY_COLS (yes/no columns), ONEHOT_COLS (multi-class categorical), NUMERIC_COLS (all remaining numerical features)
   - build_preprocessor() — returns a ColumnTransformer with:
     * BinaryMapper (custom or OrdinalEncoder) for BINARY_COLS mapping yes->1, no->0
     * OneHotEncoder(handle_unknown='ignore', sparse_output=False) for ONEHOT_COLS
     * StandardScaler() for NUMERIC_COLS
   - get_feature_names(preprocessor, input_df) — returns list of output feature names after transformation (used for feature importance labelling)
   - split_data(df, target='G3') — drops FEATURES_TO_DROP, separates X and y, returns X_train, X_test, y_train, y_test with test_size=0.2, random_state=42

**Relevant Context:**
- BINARY_COLS (yes/no): school, famsize, Pstatus, schoolsup, famsup, paid, activities, nursery, higher, internet, romantic
  (sex and address removed from this list as they are excluded)
- ONEHOT_COLS: Mjob, Fjob, reason, guardian
- NUMERIC_COLS: age, Medu, Fedu, traveltime, studytime, failures, famrel, freetime, goout, Dalc, Walc, health, absences
- Target: G3
- ColumnTransformer with remainder='drop' ensures only the defined columns pass through

---

### Sub-Task 3 — Model Training and Saving

**Status:** [x] done

**Intent:**
Build four complete sklearn Pipelines (preprocessor + model) and train them. By including the preprocessor inside each Pipeline, the entire transform-predict chain is saved as a single .joblib file. This is the correct ML engineering practice — it guarantees the prediction form in Sub-Task 9 uses exactly the same preprocessing as training.

**What is a sklearn Pipeline?** (beginner note)
A Pipeline chains multiple steps together: step 1 is the preprocessor (ColumnTransformer), step 2 is the model. When you call pipeline.fit(X_train, y_train), the preprocessor is fitted on X_train and then the transformed data is passed to the model. When you call pipeline.predict(X_new), the new data is first transformed using the already-fitted preprocessor, then passed to the model.

**Expected Outcomes:**
- src/trainer.py creates four Pipelines and trains them on X_train (raw, unprocessed)
- Each full Pipeline is saved to models/ as a .joblib file
- src/evaluator.py computes metrics by calling pipeline.predict(X_test) on raw test data
- train.py runs the entire pipeline end-to-end from the command line

**Todo List:**
1. Write src/trainer.py:
   - build_pipelines() — imports build_preprocessor() from preprocessor.py and returns a dict of four Pipelines:
     * 'dummy': Pipeline([('preprocessor', build_preprocessor()), ('model', DummyRegressor(strategy='mean'))])
     * 'linear_regression': Pipeline([('preprocessor', build_preprocessor()), ('model', LinearRegression())])
     * 'random_forest': Pipeline([('preprocessor', build_preprocessor()), ('model', RandomForestRegressor(n_estimators=100, random_state=42))])
     * 'gradient_boosting': Pipeline([('preprocessor', build_preprocessor()), ('model', GradientBoostingRegressor(n_estimators=100, random_state=42))])
   - train_all(pipelines_dict, X_train, y_train) — fits each Pipeline on raw X_train and y_train, saves each to models/{name}.joblib using joblib.dump(), returns the fitted dict
2. Write src/evaluator.py:
   - evaluate_all(pipelines_dict, X_test, y_test) — calls pipeline.predict(X_test) for each, computes MAE, MSE, RMSE, R2 Score, returns a pandas DataFrame with model names as index
   - NOTE: No expected or hardcoded metric values anywhere — all values come from actual computation
   - get_feature_importance(pipeline, input_df) — extracts feature importances from the model step of a Pipeline; uses get_feature_names() from preprocessor.py to label them; returns a sorted pandas Series; raises a clear ValueError for models without feature_importances_ (DummyRegressor, LinearRegression — use coef_ for LR instead)
3. Write root-level train.py:
   - Calls load_data(), split_data(), build_pipelines(), train_all(), evaluate_all() in order
   - Prints a formatted results table to the terminal
   - Prints which model achieved the best R2 Score (determined at runtime)

**Relevant Context:**
- Each Pipeline is saved as a single file: models/dummy.joblib, models/linear_regression.joblib, models/random_forest.joblib, models/gradient_boosting.joblib
- DummyRegressor always predicts the mean of the training set — its metrics set the floor; any real model must beat it
- random_state=42 used for all stochastic models

---

### Sub-Task 4 — Streamlit App Structure and Shared Utilities

**Status:** [x] done

**Intent:**
Set up the multi-page Streamlit app skeleton, establish shared utilities, and inject the global CSS. This sub-task creates the professional shell that all five pages live inside.

**Expected Outcomes:**
- streamlit run app/main.py launches with no errors, shows a branded sidebar and welcome page
- assets/style.css is loaded globally on every page
- app/utils.py provides cached loaders that all five pages use — loading happens once and is reused
- All five page stub files exist and appear in the sidebar without errors

**Todo List:**
1. Write app/main.py:
   - st.set_page_config(page_title='EduPredict', page_icon='🎓', layout='wide')
   - Call apply_custom_css() from utils.py
   - Display a welcome hero section: project title, one-line description, and a grid of feature highlights
   - Sidebar: EduPredict logo/title, short description, and navigation hint
2. Write assets/style.css:
   - IBM-inspired colour palette: primary #0F62FE (blue), background #161616 (dark), accent #42BE65 (green), warning #F1C21B (yellow)
   - Metric card styling with border, shadow, and hover effect
   - Custom header styles
   - Disclaimer/warning box style (yellow background, left border)
3. Write app/utils.py:
   - MODELS_DIR and DATA_PATH path constants defined once here
   - load_pipeline(model_name) — loads models/{model_name}.joblib using st.cache_resource
   - load_raw_data() — loads student-mat.csv using st.cache_data, returns raw DataFrame
   - get_processed_splits() — calls src functions, returns X_train, X_test, y_train, y_test using st.cache_data
   - apply_custom_css() — reads assets/style.css and injects via st.markdown unsafe_allow_html=True
   - DISCLAIMER_TEXT — a module-level string constant used by any page that shows predictions
4. Create stub pages in app/pages/ — each file just imports utils, calls apply_custom_css(), and shows an st.title()

**Relevant Context:**
- Streamlit multi-page apps: pages/ subdirectory files are auto-detected; number prefixes control sidebar order
- st.cache_resource is for objects that cannot be serialised (models); st.cache_data is for DataFrames and arrays

---

### Sub-Task 5 — Page 1: Dataset Overview and EDA

**Status:** [x] done

**Intent:**
Build the first dashboard page. It gives any viewer — including an internship evaluator — an immediate understanding of the dataset, what features are available, which features were excluded and why, and the distribution of the target variable.

**Expected Outcomes:**
- Four KPI metric cards at the top: total students, number of features used, average G3, pass rate
- G3 grade distribution histogram
- Correlation heatmap of numerical features (excluding sex, address, G1, G2)
- Top features correlated with G3 shown as a bar chart (computed from actual data)
- Fairness and Limitations section explaining why sex and address are excluded
- Raw data preview table (showing original data before preprocessing)

**Todo List:**
1. Write app/pages/1_Overview.py:
   - Load raw data with load_raw_data() from utils.py
   - Compute and display four metric cards using st.metric() inside st.columns()
   - Plot G3 distribution histogram with plotly.express.histogram, x-axis label 'Final Grade (G3)', colour by pass/fail status
   - Compute correlation matrix on numerical columns (after dropping G1, G2, sex, address, G3-excluded columns), plot with plotly.express.imshow
   - Extract and plot top-5 absolute correlations with G3 as a horizontal bar chart (values computed at runtime)
   - Add a styled expander section titled 'Fairness and Limitations' that explains: (a) sex and address are excluded to avoid encoding demographic bias, (b) predictions are statistical estimates not individual assessments, (c) the model is trained on Portuguese secondary school data from 2005–2006 and may not generalise to other contexts
   - Show raw dataframe preview with st.dataframe(df.head(20))

**Relevant Context:**
- Do not filter or clean the display data — show the original CSV contents so the viewer understands the raw dataset
- The fairness section must reference the actual excluded columns by name

---

### Sub-Task 6 — Page 2: Interactive Visualizations

**Status:** [x] done

**Intent:**
Build a dedicated exploration page where the user can interactively compare any feature against G3. All charts are computed from actual data — no hardcoded values.

**Expected Outcomes:**
- Sidebar controls to select features for comparison
- Scatter plot with OLS trend line for numerical features vs G3
- Box plot for categorical features vs G3 distribution
- Bar chart comparing average G3 by parent education level (Medu, Fedu)
- Pass vs Fail pie chart
- Note on the page that sex and address are not shown because they are excluded from the model

**Todo List:**
1. Write app/pages/2_Visualizations.py:
   - Load raw data with load_raw_data()
   - Define NUMERIC_FEATURES and CATEGORICAL_FEATURES lists based on what is actually in the dataset (excluding G1, G2, sex, address, G3)
   - Sidebar st.selectbox for choosing a numerical feature; plot scatter vs G3 with trendline='ols' using plotly.express.scatter
   - Sidebar st.selectbox for choosing a categorical feature; plot box plot vs G3 using plotly.express.box
   - Plot grouped bar chart of average G3 by Medu and by Fedu as two side-by-side columns
   - Plot pass/fail pie chart: pass if G3 >= 10, fail otherwise, using plotly.express.pie
   - Add a small st.info() box noting that sex and address are not shown here because they have been excluded from the prediction model for fairness reasons

**Relevant Context:**
- All chart values come from actual data computation, not hardcoded numbers
- plotly.express.scatter with trendline='ols' requires statsmodels to be installed — add to requirements.txt

---

### Sub-Task 7 — Page 3: Model Training and Evaluation

**Status:** [x] done

**Intent:**
Build the model comparison page. This is the centrepiece ML results page. It shows all four models side-by-side, clearly highlights which performs best, and shows the DummyRegressor baseline to give context. All metric values displayed are computed from actual model predictions on the held-out test set.

**Expected Outcomes:**
- Metric comparison table for all four models (Dummy, Linear Regression, Random Forest, Gradient Boosting)
- Bar chart comparing R2 scores — DummyRegressor should visibly score lowest, establishing the baseline
- Actual vs Predicted scatter plot per model (accessible via tabs)
- Best performing model (highest R2) is highlighted — determined at runtime, not hardcoded
- A note explaining what DummyRegressor is and why it is included
- No hardcoded metric values anywhere on this page

**Todo List:**
1. Write app/pages/3_Model_Training.py:
   - Load all four pipelines using load_pipeline() from utils.py
   - Load X_test, y_test using get_processed_splits()
   - Call evaluate_all() from src/evaluator.py to get the metrics DataFrame
   - Display metrics table with st.dataframe(); use pandas Styler to highlight the best value in each column (green for best, no hardcoded thresholds)
   - Plot R2 comparison bar chart with plotly.express.bar; colour the DummyRegressor bar differently to visually distinguish the baseline
   - Create st.tabs() with one tab per model; each tab shows Actual vs Predicted scatter plot (actual on x-axis, predicted on y-axis, diagonal reference line)
   - Dynamically determine best model by finding max R2 from the metrics DataFrame and show in st.success()
   - Add st.expander('What is the DummyRegressor?') with a plain-English explanation: it always predicts the average grade; it represents the minimum acceptable performance; a model is only useful if it beats this baseline

**Relevant Context:**
- Pipelines are loaded and predictions run here — the page does not retrain models, only evaluates saved ones
- The best model label must be determined from actual metrics, not assumed

---

### Sub-Task 8 — Page 4: Feature Importance

**Status:** [x] done

**Intent:**
Build the feature importance page that shows which background and behavioural factors most influence predicted G3. Because sex and address are excluded, this page helps demonstrate that the model's decisions are driven by educational and social factors rather than demographics.

**Expected Outcomes:**
- Horizontal bar chart of top-15 feature importances for Random Forest
- Horizontal bar chart for Gradient Boosting
- Model selector toggle between the two
- Linear Regression coefficients shown separately (not importances) with a clear label
- DummyRegressor correctly shown as 'N/A — baseline model has no feature importances'
- Plain-English explanation panel for the top 3 features shown
- Note that because sex and address are excluded, the importances reflect study habits, family support, and social behaviour

**Todo List:**
1. Write app/pages/4_Feature_Importance.py:
   - Load Random Forest and Gradient Boosting pipelines using load_pipeline()
   - Call get_feature_importance() from src/evaluator.py for each tree model
   - Plot horizontal bar chart for top-15 features using plotly.express.bar with orientation='h'
   - Add st.radio() selector to toggle between Random Forest and Gradient Boosting importance charts
   - Separately load linear_regression pipeline; extract coef_ from pipeline['model']; label section as 'Linear Regression — Feature Coefficients (not importances)'
   - Add st.expander('What do these mean?') with a text explanation of the top 3 features shown in the current chart (computed dynamically from actual importance values)
   - Add a note: since sex and address are excluded, importances here reflect educational behaviours and family factors only

**Relevant Context:**
- get_feature_importance() in src/evaluator.py must use get_feature_names() to retrieve correctly labelled feature names after one-hot encoding
- For tree models: use pipeline['model'].feature_importances_
- For LinearRegression: use pipeline['model'].coef_
- Feature names come from pipeline['preprocessor'].get_feature_names_out() after fitting

---

### Sub-Task 9 — Page 5: Live Student Prediction Form

**Status:** [x] done

**Intent:**
Build the interactive prediction form. The critical engineering requirement here is that the form passes raw input (the same format as the original CSV) directly into the saved Pipeline object — which handles all preprocessing internally. This guarantees byte-for-byte identical preprocessing between training and prediction, with zero risk of a mismatch.

**Expected Outcomes:**
- Form inputs for all included features (no G1, G2, sex, address fields shown)
- Uses the saved full Pipeline for prediction — the form does not manually apply any encoding or scaling
- Predicted G3 shown with grade category (computed from actual prediction, not lookup table)
- Visible prediction disclaimer shown prominently before and after the result
- Model selector allows the user to choose which of the four trained models to use

**Todo List:**
1. Write src/predictor.py:
   - predict(input_dict, pipeline) — takes a raw dict of feature:value pairs (no preprocessing needed), creates a one-row pandas DataFrame, calls pipeline.predict(df), clamps output to [0, 20], returns a float
   - The function accepts the pipeline object itself (not a name string) so it is testable without file I/O
2. Write app/pages/5_Predict.py:
   - Display DISCLAIMER_TEXT from utils.py at the top of the page using st.warning()
   - Add st.selectbox() in sidebar for model selection among the four trained models
   - Load the selected pipeline using load_pipeline()
   - Organise form into two st.columns(): left column for Family and Background inputs, right column for School and Behaviour inputs
   - Input widgets by type:
     * st.slider() for: age (15–22), studytime (1–4), failures (0–4), absences (0–93), traveltime (1–4), Dalc (1–5), Walc (1–5), health (1–5), goout (1–5), freetime (1–5), famrel (1–5), Medu (0–4), Fedu (0–4)
     * st.selectbox() for: school ('GP','MS'), famsize ('LE3','GT3'), Pstatus ('T','A'), Mjob, Fjob, reason, guardian (using actual UCI value lists)
     * st.checkbox() or st.selectbox(yes/no) for: schoolsup, famsup, paid, activities, nursery, higher, internet, romantic
   - Collect all inputs into a plain Python dict (no manual encoding)
   - On 'Predict Grade' button click: call predictor.predict(input_dict, pipeline), display result
   - Result display: st.metric() showing predicted G3, a grade category label (Poor/Average/Good/Excellent derived from actual prediction value), st.progress() bar scaled to 20
   - Display DISCLAIMER_TEXT again below the result using st.warning()

**Relevant Context:**
- The dict key names MUST match the original CSV column names exactly (e.g. 'studytime', 'Medu', 'schoolsup') — the Pipeline's ColumnTransformer uses these names for column selection
- predict() must clamp negative or above-20 predictions since regression can extrapolate outside the valid range
- Grade category thresholds: Poor = 0–9, Average = 10–13, Good = 14–16, Excellent = 17–20 (labels only — the numeric prediction is always shown)
- DISCLAIMER_TEXT must state clearly: 'This is a statistical estimate based on aggregated historical data. It is not a definitive assessment of any individual student's ability or potential.'

---

### Sub-Task 10 — Final Polish, README, and GitHub Readiness

**Status:** [x] done

**Intent:**
Complete all documentation, verify every file, and ensure the project is clean, well-commented, and ready for GitHub and IBM SkillsBuild submission.

**Expected Outcomes:**
- README.md fully complete: project description, tech stack, folder structure, setup instructions, run commands, model comparison section (with note that values are computed at runtime), fairness section, and screenshots placeholder
- All Python files have module-level docstrings and inline comments on non-obvious lines
- requirements.txt verified: covers all imports including statsmodels (for Plotly trendlines)
- .gitignore is complete
- Project runs cleanly end-to-end: python train.py then streamlit run app/main.py

**Todo List:**
1. Add module-level docstrings to all src/ files and app/ pages
2. Write the final README.md with sections: Overview, Features, Tech Stack, Folder Structure, Setup Instructions, Usage, Fairness and Limitations, Contributing, License
3. Verify requirements.txt: add statsmodels if not already present (needed for OLS trendlines in Page 2)
4. Write setup_guide.md with step-by-step instructions for a fresh machine: clone → create venv → pip install -r requirements.txt → python train.py → streamlit run app/main.py
5. Final integration check: confirm all 5 pages render without errors, prediction form returns a result, model evaluation page shows all 4 models

---

## Dependency Order

```
Sub-Task 1 (scaffolding)
    ↓
Sub-Task 2 (data loading + preprocessor definition)
    ↓
Sub-Task 3 (pipeline training + saving)
    ↓
Sub-Task 4 (Streamlit shell + utilities)
    ↓
Sub-Tasks 5, 6, 7, 8, 9  ← implement one at a time, in order
    ↓
Sub-Task 10 (polish + documentation)
```

Sub-Tasks 5–9 each depend on Sub-Tasks 1–4 being complete. They build on each other's understanding of the codebase but are technically independent (each loads from saved pipelines).

---

## Summary of All Improvements Applied

| # | Improvement | Where Applied |
|---|---|---|
| 1 | sklearn Pipeline + ColumnTransformer, fit on training data only | Sub-Tasks 2 and 3 |
| 2 | G1 and G2 excluded from all features | Sub-Tasks 2, 3, 9 |
| 3 | sex and address excluded; fairness section added | Sub-Tasks 2, 5, 8, 9 |
| 4 | DummyRegressor added as baseline model | Sub-Tasks 3, 7 |
| 5 | No hardcoded metric values anywhere | Sub-Tasks 3, 7 |
| 6 | Prediction form uses same saved Pipeline as training | Sub-Tasks 3, 9 |
| 7 | Prediction disclaimer shown prominently | Sub-Tasks 4, 9 |
| 8 | Five-page dashboard and overall architecture preserved | All sub-tasks |
