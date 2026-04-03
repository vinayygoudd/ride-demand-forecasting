"""
=============================================================
RIDE DEMAND FORECASTING & DYNAMIC PRICING
Master Run Script — executes all steps in order
=============================================================
Usage:
    python run_all.py
    python run_all.py --data-folder "C:/Users/Tony/Downloads/uber-nyc"
=============================================================
"""

import subprocess
import sys
import argparse
import os

STEPS = [
    ("Step 1 & 2 — Data Understanding & Cleaning", "step1_2_data_understanding_cleaning.py"),
    ("Step 3   — SQL Analysis",                    "step3_sql_analysis.py"),
    ("Step 4   — EDA & Visualisations",            "step4_eda.py"),
    ("Step 5–7 — Feature Eng → Model → Predict",  "step5_6_7_model.py"),
    ("Step 8   — Dynamic Pricing",                 "step8_dynamic_pricing.py"),
]

def run_step(label, script, data_folder="."):
    print(f"\n{'='*60}")
    print(f"▶  {label}")
    print(f"{'='*60}")

    # Inject DATA_FOLDER env variable so step1_2 knows where to look
    env = os.environ.copy()
    env["UBER_DATA_FOLDER"] = data_folder

    result = subprocess.run(
        [sys.executable, script],
        env=env,
        capture_output=False
    )
    if result.returncode != 0:
        print(f"\n❌ {script} failed with exit code {result.returncode}")
        sys.exit(result.returncode)
    print(f"\n✅ {label} — DONE")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data-folder",
        default=".",
        help="Path to folder containing Uber CSV files (default: current directory)"
    )
    args = parser.parse_args()

    print("\n" + "🚖 " * 20)
    print("  RIDE DEMAND FORECASTING & DYNAMIC PRICING")
    print("  Running all 8 steps end-to-end")
    print("🚖 " * 20)

    # Patch DATA_FOLDER into step1_2 script at runtime
    # (Simpler than env vars: just update the variable in the script)
    step1_path = "step1_2_data_understanding_cleaning.py"
    with open(step1_path) as f:
        content = f.read()
    patched = content.replace(
        'DATA_FOLDER = "."',
        f'DATA_FOLDER = r"{args.data_folder}"'
    )
    with open(step1_path, "w") as f:
        f.write(patched)

    for label, script in STEPS:
        run_step(label, script, data_folder=args.data_folder)

    print("\n" + "✅ " * 20)
    print("  ALL STEPS COMPLETE")
    print("\n  Output files:")
    outputs = [
        "cleaned.csv", "cleaned_rides.csv", "predictions.csv",
        "pricing_output.csv", "model_comparison.txt",
        "eda_insights.txt", "eda_charts/", "sql_results/"
    ]
    for o in outputs:
        print(f"    📄 {o}")
    print("\n  Next: Open Power BI → follow step9_powerbi_guide.md")
    print("✅ " * 20)
