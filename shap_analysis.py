import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import shap

# ── Load data ────────────────────────────────────────────────────
df = pd.read_csv("threads_tempo_sales.csv")

FEATURES = ["category", "discount_pct", "unit_price", "quantity"]
TARGET = "revenue"

X = df[FEATURES].copy()
y = df[TARGET]

# ── Encode categoricals ──────────────────────────────────────────
le = LabelEncoder()
X["category"] = le.fit_transform(X["category"])

# ── Train RandomForest ───────────────────────────────────────────
model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
model.fit(X, y)

print("=" * 60)
print("THREADS TEMPO — SHAP Feature Importance Analysis")
print("=" * 60)

# ── Sklearn feature importances (baseline) ───────────────────────
print("\n── Sklearn Built-in Feature Importances (MDI) ──\n")
importances = pd.Series(model.feature_importances_, index=FEATURES)
for feat, imp in importances.sort_values(ascending=False).items():
    bar = "█" * int(imp * 40)
    print(f"  {feat:<14} {imp:.4f}  {bar}")

# ── SHAP values ──────────────────────────────────────────────────
print("\n── SHAP Mean Absolute Values (feature impact on revenue) ──\n")
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X)

mean_abs_shap = pd.Series(
    np.abs(shap_values).mean(axis=0),
    index=FEATURES
).sort_values(ascending=False)

for feat, val in mean_abs_shap.items():
    bar = "█" * int(val / mean_abs_shap.max() * 40)
    print(f"  {feat:<14} mean|SHAP| = {val:.4f}  {bar}")

# ── SHAP directional breakdown ───────────────────────────────────
print("\n── SHAP Directional Summary (how each feature pushes revenue) ──\n")
shap_df = pd.DataFrame(shap_values, columns=FEATURES)

for feat in mean_abs_shap.index:
    pos = (shap_df[feat] > 0).sum()
    neg = (shap_df[feat] < 0).sum()
    mean_pos = shap_df.loc[shap_df[feat] > 0, feat].mean() if pos else 0
    mean_neg = shap_df.loc[shap_df[feat] < 0, feat].mean() if neg else 0
    print(f"  {feat}")
    print(f"    pushes revenue UP   in {pos:>3} rows  (avg +{mean_pos:.2f})")
    print(f"    pushes revenue DOWN in {neg:>3} rows  (avg {mean_neg:.2f})")

# ── High-discount interaction ────────────────────────────────────
print("\n── Discount SHAP vs Discount Level (pattern check) ──\n")
discount_shap = pd.DataFrame({
    "discount_pct": df["discount_pct"],
    "shap_value":   shap_df["discount_pct"],
    "quantity":     df["quantity"],
})
summary = (
    discount_shap.groupby("discount_pct")
    .agg(mean_shap=("shap_value", "mean"), mean_qty=("quantity", "mean"), n=("shap_value", "count"))
    .reset_index()
)
print(summary.to_string(index=False))
print("\n  Negative SHAP = discount is pulling revenue down vs baseline")
print("  Positive SHAP = discount-driven volume is pushing revenue up")
print("\n" + "=" * 60)
