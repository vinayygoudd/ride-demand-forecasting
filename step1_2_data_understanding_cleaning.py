"""
=============================================================
RIDE DEMAND FORECASTING & DYNAMIC PRICING
Step 1 & 2: Data Understanding + Data Cleaning
=============================================================
Dataset: Uber Pickups in New York City (Kaggle - fivethirtyeight)
Files: uber-raw-data-apr14.csv through sep14.csv + uber-raw-data-janjune-15.csv
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# STEP 1: DATA LOADING & UNDERSTANDING
# ─────────────────────────────────────────────

def load_uber_data(data_folder="."):
    """
    Load all Uber CSV files from the dataset folder.
    Handles both 2014 monthly files and 2015 combined file.
    """
    print("=" * 60)
    print("STEP 1: DATA UNDERSTANDING")
    print("=" * 60)

    dfs = []

    # 2014 monthly files (Apr–Sep)
    files_2014 = [
        "uber-raw-data-apr14.csv",
        "uber-raw-data-may14.csv",
        "uber-raw-data-jun14.csv",
        "uber-raw-data-jul14.csv",
        "uber-raw-data-aug14.csv",
        "uber-raw-data-sep14.csv",
    ]

    for fname in files_2014:
        fpath = os.path.join(data_folder, fname)
        if os.path.exists(fpath):
            df = pd.read_csv(fpath)
            dfs.append(df)
            print(f"  Loaded: {fname}  →  {len(df):,} rows")

    # 2015 file (different column structure)
    file_2015 = "uber-raw-data-janjune-15.csv"
    fpath_2015 = os.path.join(data_folder, file_2015)
    if os.path.exists(fpath_2015):
        df15 = pd.read_csv(fpath_2015)
        # Rename columns to match 2014 structure
        df15 = df15.rename(columns={
            "Pickup_date": "Date/Time",
            "locationID":  "Base"
        })
        dfs.append(df15)
        print(f"  Loaded: {file_2015}  →  {len(df15):,} rows")

    if not dfs:
        raise FileNotFoundError(
            "No Uber CSV files found. Make sure the CSVs are in the folder "
            "you pass as data_folder (default = current directory)."
        )

    df = pd.concat(dfs, ignore_index=True)
    print(f"\n  Combined dataset: {len(df):,} rows × {df.shape[1]} columns")

    # ── Basic info ──
    print("\n── Column Names ──")
    print(df.columns.tolist())

    print("\n── Data Types ──")
    print(df.dtypes)

    print("\n── First 5 Rows ──")
    print(df.head())

    print("\n── Missing Values ──")
    missing = df.isnull().sum()
    print(missing[missing > 0] if missing.any() else "  No missing values found.")

    print("\n── Duplicate Rows ──")
    dupes = df.duplicated().sum()
    print(f"  {dupes:,} duplicate rows")

    print("\n── Dataset Shape ──")
    print(f"  Rows: {df.shape[0]:,}  |  Columns: {df.shape[1]}")

    return df


# ─────────────────────────────────────────────
# STEP 2: DATA CLEANING & FEATURE ENGINEERING
# ─────────────────────────────────────────────

def clean_and_engineer(df):
    """
    Clean data and create time-based features.
    Returns cleaned DataFrame and saves cleaned.csv.
    """
    print("\n" + "=" * 60)
    print("STEP 2: DATA CLEANING & FEATURE ENGINEERING")
    print("=" * 60)

    # ── Standardise column names ──
    df.columns = df.columns.str.strip().str.lower().str.replace("/", "_").str.replace(" ", "_")
    # Expected columns after rename: date_time, lat, lon, base

    # ── Handle missing values ──
    before = len(df)
    df = df.dropna(subset=["date_time"])   # datetime is required
    df["lat"]  = df["lat"].fillna(df["lat"].median())
    df["lon"]  = df["lon"].fillna(df["lon"].median())
    df["base"] = df["base"].fillna("UNKNOWN")
    after = len(df)
    print(f"  Rows after dropping null datetime: {after:,}  (removed {before - after:,})")

    # ── Convert datetime ──
    df["date_time"] = pd.to_datetime(df["date_time"], format="mixed", dayfirst=False)
    print(f"  Date range: {df['date_time'].min()}  →  {df['date_time'].max()}")

    # ── Remove duplicates ──
    before_dedup = len(df)
    df = df.drop_duplicates()
    print(f"  Removed {before_dedup - len(df):,} duplicate rows")

    # ── Feature Engineering ──
    df["date"]       = df["date_time"].dt.date
    df["hour"]       = df["date_time"].dt.hour
    df["day"]        = df["date_time"].dt.day
    df["month"]      = df["date_time"].dt.month
    df["year"]       = df["date_time"].dt.year
    df["weekday"]    = df["date_time"].dt.dayofweek          # 0=Mon … 6=Sun
    df["weekday_name"] = df["date_time"].dt.day_name()
    df["is_weekend"] = df["weekday"].isin([5, 6]).astype(int) # 1=weekend, 0=weekday

    # ── Location binning using NYC borough bounding boxes ──
    # (Rough bounding boxes — good enough for demand analysis)
    def assign_borough(lat, lon):
        if   40.70 <= lat <= 40.80 and -74.02 <= lon <= -73.90:
            return "Manhattan"
        elif 40.63 <= lat <= 40.74 and -73.96 <= lon <= -73.70:
            return "Brooklyn"
        elif 40.70 <= lat <= 40.80 and -73.95 <= lon <= -73.70:
            return "Queens"
        elif 40.78 <= lat <= 40.92 and -73.95 <= lon <= -73.75:
            return "Bronx"
        elif 40.50 <= lat <= 40.65 and -74.26 <= lon <= -74.05:
            return "Staten Island"
        else:
            return "Other/NJ"

    print("  Assigning NYC borough labels (this may take a moment)…")
    df["location"] = df.apply(lambda r: assign_borough(r["lat"], r["lon"]), axis=1)

    # ── Aggregate to hourly ride counts per location ──
    # This creates a ride_count column — the target variable for ML
    hourly = (
        df.groupby(["date", "hour", "weekday", "is_weekend", "month", "year", "location"])
          .size()
          .reset_index(name="ride_count")
    )

    print(f"\n  Cleaned individual rides : {len(df):,}")
    print(f"  Aggregated hourly records: {len(hourly):,}")
    print(f"\n  Location distribution:\n{df['location'].value_counts().to_string()}")

    # ── Save cleaned datasets ──
    df.to_csv("cleaned_rides.csv", index=False)
    hourly.to_csv("cleaned.csv", index=False)
    print("\n  ✅ Saved: cleaned_rides.csv  (raw cleaned records)")
    print("  ✅ Saved: cleaned.csv         (hourly aggregated — used for ML)")

    return df, hourly


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    # ── Change this path to the folder containing the Uber CSV files ──
    DATA_FOLDER = r"C:\Users\vinay\Downloads\archive (6)"          # e.g., r"C:\Users\Tony\Downloads\uber-nyc"

    raw_df          = load_uber_data(DATA_FOLDER)
    rides_df, hourly_df = clean_and_engineer(raw_df)

    print("\n── Final Cleaned Dataset Summary ──")
    print(hourly_df.describe())
    print("\nStep 1 & 2 complete. Run step3_sql_analysis.py next.")
