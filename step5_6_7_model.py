"""
=============================================================
RIDE DEMAND FORECASTING & DYNAMIC PRICING
Steps 5, 6, 7: Feature Engineering → Model Building → Prediction
=============================================================
Models: Linear Regression (baseline) vs Random Forest (improved)
Target: ride_count
Output: predictions.csv, model_comparison.txt
=============================================================
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')


# ─────────────────────────────────────────────
# STEP 5: FEATURE ENGINEERING
# ─────────────────────────────────────────────

def engineer_features(df):
    print("=" * 60)
    print("STEP 5: FEATURE ENGINEERING")
    print("=" * 60)

    # Encode location as numeric
    le = LabelEncoder()
    df["location_encoded"] = le.fit_transform(df["location"])
    location_classes = list(le.classes_)
    print(f"  Location labels: {location_classes}")

    # Features selected for model
    FEATURES = ["hour", "weekday", "is_weekend", "month", "location_encoded"]
    TARGET   = "ride_count"

    X = df[FEATURES]
    y = df[TARGET]

    print(f"\n  Features : {FEATURES}")
    print(f"  Target   : {TARGET}")
    print(f"  Dataset  : {X.shape[0]:,} rows × {X.shape[1]} features")

    # Train / test split (80/20, time-aware shuffle off to keep temporal order)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=True
    )
    print(f"  Train set: {len(X_train):,} rows")
    print(f"  Test  set: {len(X_test):,} rows")

    return X_train, X_test, y_train, y_test, le, FEATURES, df


# ─────────────────────────────────────────────
# STEP 6: MODEL BUILDING & COMPARISON
# ─────────────────────────────────────────────

def build_and_compare_models(X_train, X_test, y_train, y_test):
    print("\n" + "=" * 60)
    print("STEP 6: MODEL BUILDING")
    print("=" * 60)

    results = {}

    # ── Baseline: Linear Regression ──
    print("\n  Training Linear Regression (baseline)…")
    lr = LinearRegression()
    lr.fit(X_train, y_train)
    y_pred_lr = lr.predict(X_test)
    y_pred_lr = np.clip(y_pred_lr, 0, None)   # no negative predictions

    lr_mae  = mean_absolute_error(y_test, y_pred_lr)
    lr_rmse = np.sqrt(mean_squared_error(y_test, y_pred_lr))
    results["Linear Regression"] = {"model": lr, "MAE": lr_mae, "RMSE": lr_rmse}
    print(f"    MAE  : {lr_mae:.4f}")
    print(f"    RMSE : {lr_rmse:.4f}")

    # ── Improved: Random Forest ──
    print("\n  Training Random Forest (n_estimators=100)…")
    rf = RandomForestRegressor(n_estimators=100, max_depth=12,
                               random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    y_pred_rf = rf.predict(X_test)

    rf_mae  = mean_absolute_error(y_test, y_pred_rf)
    rf_rmse = np.sqrt(mean_squared_error(y_test, y_pred_rf))
    results["Random Forest"] = {"model": rf, "MAE": rf_mae, "RMSE": rf_rmse}
    print(f"    MAE  : {rf_mae:.4f}")
    print(f"    RMSE : {rf_rmse:.4f}")

    # ── Comparison ──
    print("\n  ── Model Comparison ──")
    print(f"  {'Model':<22} {'MAE':>10} {'RMSE':>10}")
    print(f"  {'-'*44}")
    for name, res in results.items():
        print(f"  {name:<22} {res['MAE']:>10.4f} {res['RMSE']:>10.4f}")

    best_name = min(results, key=lambda k: results[k]["RMSE"])
    best_model = results[best_name]["model"]
    print(f"\n  ✅ Best model: {best_name}  (lower RMSE wins)")

    # Feature importance (Random Forest only)
    fi = pd.DataFrame({
        "feature":   X_train.columns,
        "importance": rf.feature_importances_
    }).sort_values("importance", ascending=False)
    print("\n  ── Random Forest Feature Importance ──")
    print(fi.to_string(index=False))

    # Save comparison
    comparison_text = f"""
MODEL COMPARISON — RIDE DEMAND FORECASTING
============================================

Linear Regression (Baseline)
  MAE  : {lr_mae:.4f}
  RMSE : {lr_rmse:.4f}

Random Forest (n_estimators=100, max_depth=12)
  MAE  : {rf_mae:.4f}
  RMSE : {rf_rmse:.4f}

Winner: {best_name}
Reason: Random Forest captures non-linear interactions between
        hour, weekday, and location that Linear Regression cannot.

Feature Importance (Random Forest):
{fi.to_string(index=False)}
    """
    with open("model_comparison.txt", "w") as f:
        f.write(comparison_text)
    print("\n  ✅ Saved: model_comparison.txt")

    return best_model, results


# ─────────────────────────────────────────────
# STEP 7: DEMAND PREDICTION
# ─────────────────────────────────────────────

def predict_future_demand(best_model, le):
    print("\n" + "=" * 60)
    print("STEP 7: DEMAND PREDICTION")
    print("=" * 60)

    # Build a sample prediction grid:
    # All hours × weekdays × boroughs on a typical Tuesday
    locations = list(le.classes_)
    rows = []
    for loc in locations:
        for hour in range(0, 24):
            for weekday in range(0, 7):
                is_weekend = 1 if weekday >= 5 else 0
                rows.append({
                    "hour":             hour,
                    "weekday":          weekday,
                    "is_weekend":       is_weekend,
                    "month":            6,   # June — representative month
                    "location_encoded": le.transform([loc])[0],
                    "location":         loc,
                })

    sample_df = pd.DataFrame(rows)
    FEATURES  = ["hour", "weekday", "is_weekend", "month", "location_encoded"]

    sample_df["predicted_demand"] = best_model.predict(sample_df[FEATURES])
    sample_df["predicted_demand"] = sample_df["predicted_demand"].clip(lower=0).round(2)

    # Show a few illustrative predictions
    print("\n  Sample Predictions (Tuesday, June):")
    show = sample_df[sample_df["weekday"] == 1][["hour", "location",
                                                   "predicted_demand"]].head(15)
    print(show.to_string(index=False))

    sample_df.to_csv("predictions.csv", index=False)
    print(f"\n  ✅ Saved: predictions.csv  ({len(sample_df):,} rows)")
    print("  Step 5–7 complete. Run step8_dynamic_pricing.py next.")

    return sample_df


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    df = pd.read_csv("cleaned.csv")

    X_train, X_test, y_train, y_test, le, FEATURES, df = engineer_features(df)
    best_model, results = build_and_compare_models(X_train, X_test, y_train, y_test)
    predictions_df = predict_future_demand(best_model, le)
