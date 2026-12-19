"""
EduPredict – train.py
======================
Standalone training script. Run this once before launching the Streamlit app.

Usage:
    python train.py

What this script does:
  1. Loads student-mat.csv from data/
  2. Splits the data into training and test sets (80/20, random_state=42)
  3. Builds four Scikit-learn Pipelines (DummyRegressor, LinearRegression,
     RandomForest, GradientBoosting)
  4. Fits each pipeline on the training data
  5. Saves each fitted pipeline to models/<name>.joblib
  6. Evaluates all models on the test set
  7. Prints a formatted results table and identifies the best model by R²

After this script completes successfully, launch the dashboard with:
    streamlit run app/main.py
"""

import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Force UTF-8 output on Windows so Unicode characters print without errors.
# reconfigure() is available on Python 3.7+ and only affects this process.
# ---------------------------------------------------------------------------
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Make sure the project root is on sys.path so `src` is importable
# whether the script is run from the project root or from another directory.
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_loader import load_data, get_basic_stats
from src.preprocessor import split_data
from src.trainer import build_pipelines, train_all
from src.evaluator import evaluate_all, get_best_model_name


def main() -> None:
    print("=" * 60)
    print("  EduPredict - Model Training Pipeline")
    print("=" * 60)

    # ------------------------------------------------------------------
    # Step 1: Load dataset
    # ------------------------------------------------------------------
    print("\n[1/4] Loading dataset...")
    data_path = PROJECT_ROOT / "data" / "student-mat.csv"
    df = load_data(data_path)
    stats = get_basic_stats(df)
    print(f"      Loaded {stats['shape'][0]} students x {stats['shape'][1]} columns")
    print(f"      Missing values: {stats['total_nulls']}")
    print(f"      G3 mean: {stats['target_stats']['mean']:.2f}  "
          f"std: {stats['target_stats']['std']:.2f}  "
          f"range: [{int(stats['target_stats']['min'])}, {int(stats['target_stats']['max'])}]")
    print(f"      Pass rate (G3 >= 10): {stats['pass_rate']:.1%}")

    # ------------------------------------------------------------------
    # Step 2: Split data
    # ------------------------------------------------------------------
    print("\n[2/4] Splitting data (80% train / 20% test, random_state=42)...")
    X_train, X_test, y_train, y_test = split_data(df)
    print(f"      Training samples : {len(X_train)}")
    print(f"      Test samples     : {len(X_test)}")
    print(f"      Features used    : {X_train.shape[1]} columns")

    # ------------------------------------------------------------------
    # Step 3: Build and train pipelines
    # ------------------------------------------------------------------
    print("\n[3/4] Building and training model pipelines...")
    pipelines = build_pipelines()
    trained_pipelines = train_all(pipelines, X_train, y_train)

    # ------------------------------------------------------------------
    # Step 4: Evaluate
    # ------------------------------------------------------------------
    print("\n[4/4] Evaluating on test set...")
    metrics_df = evaluate_all(trained_pipelines, X_test, y_test)

    print("\n" + "=" * 60)
    print("  Evaluation Results (Test Set)")
    print("=" * 60)
    print(metrics_df.to_string())
    print("=" * 60)

    best_model = get_best_model_name(metrics_df)
    best_r2 = metrics_df.loc[best_model, "R2"]
    print(f"\n  Best model by R2: {best_model}  (R2 = {best_r2:.4f})")
    print("\n[OK]  Training complete. Models saved to models/")
    print("   Launch the dashboard with: streamlit run app/main.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
