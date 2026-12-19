"""Quick end-to-end validation script."""
import sys

# Force UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, ".")
sys.path.insert(0, "app")

print("--- Checking src modules ---")
from src.data_loader import load_data, get_basic_stats
print("  src.data_loader        OK")
from src.preprocessor import build_preprocessor, split_data, get_feature_names_out
print("  src.preprocessor       OK")
from src.trainer import build_pipelines, load_pipeline
print("  src.trainer            OK")
from src.evaluator import evaluate_all, get_feature_importance, get_best_model_name, get_predictions
print("  src.evaluator          OK")
from src.predictor import predict, grade_category
print("  src.predictor          OK")

print()
print("--- Checking model files ---")
from pathlib import Path
for name in ["dummy", "linear_regression", "random_forest", "gradient_boosting"]:
    p = Path("models") / f"{name}.joblib"
    status = "OK" if p.exists() else "MISSING"
    print(f"  {name}.joblib: {status}")

print()
print("--- Quick end-to-end pipeline test ---")
df = load_data("data/student-mat.csv")
X_train, X_test, y_train, y_test = split_data(df)
print(f"  Dataset shape : {df.shape}")
print(f"  X_train shape : {X_train.shape}")
print(f"  X_test shape  : {X_test.shape}")

for name in ["dummy", "linear_regression", "random_forest", "gradient_boosting"]:
    pl = load_pipeline(name)
    preds = pl.predict(X_test)
    print(f"  {name:25s}  first_pred={preds[0]:.2f}  n={len(preds)}")

print()
print("--- Metrics test ---")
pipelines = {n: load_pipeline(n) for n in ["dummy", "linear_regression", "random_forest", "gradient_boosting"]}
metrics_df = evaluate_all(pipelines, X_test, y_test)
display_df = metrics_df.drop(columns=["_key"], errors="ignore")
print(display_df.to_string())
best = get_best_model_name(metrics_df)
print(f"\n  Best model: {best}")

print()
print("--- Feature importance test ---")
rf_pl = load_pipeline("random_forest")
imp = get_feature_importance(rf_pl, "random_forest")
print(f"  Top feature: {imp.index[0]}  importance={imp.iloc[0]:.4f}")

print()
print("--- Predictor test ---")
sample = {
    "school": "GP", "famsize": "GT3", "Pstatus": "T",
    "Medu": 3, "Fedu": 2,
    "Mjob": "teacher", "Fjob": "other", "reason": "course", "guardian": "mother",
    "traveltime": 2, "studytime": 2, "failures": 0,
    "schoolsup": "no", "famsup": "yes", "paid": "no",
    "activities": "yes", "nursery": "yes", "higher": "yes",
    "internet": "yes", "romantic": "no",
    "famrel": 4, "freetime": 3, "goout": 2,
    "Dalc": 1, "Walc": 2, "health": 3,
    "absences": 4, "age": 17,
}
gb_pl = load_pipeline("gradient_boosting")
grade = predict(sample, gb_pl)
cat, emoji = grade_category(grade)
print(f"  Predicted G3: {grade:.2f}  ({emoji} {cat})")

# Also test grade_category edge cases
assert grade_category(0)[0] == "Poor (Fail)"
assert grade_category(9.9)[0] == "Poor (Fail)"
assert grade_category(10)[0] == "Average (Pass)"
assert grade_category(13.9)[0] == "Average (Pass)"
assert grade_category(14)[0] == "Good"
assert grade_category(16.9)[0] == "Good"
assert grade_category(17)[0] == "Excellent"
assert grade_category(20)[0] == "Excellent"
print("  grade_category edge cases: OK")

print()
print("=" * 50)
print("  ALL CHECKS PASSED")
print("=" * 50)
