"""
=============================================================
RIDE DEMAND FORECASTING & DYNAMIC PRICING
Step 3: SQL Analysis (SQLite runner — works without MySQL setup)
=============================================================
Runs all SQL queries from queries.sql on cleaned.csv
Outputs results to sql_results/ folder as CSVs
=============================================================
"""

import pandas as pd
import sqlite3
import os

def run_sql_analysis(cleaned_csv="cleaned.csv"):
    print("=" * 60)
    print("STEP 3: SQL ANALYSIS")
    print("=" * 60)

    # Load cleaned.csv into an in-memory SQLite DB
    df = pd.read_csv(cleaned_csv)
    conn = sqlite3.connect(":memory:")
    df.to_sql("uber_rides", conn, index=False, if_exists="replace")
    print(f"  Loaded {len(df):,} rows into SQLite as table 'uber_rides'")

    os.makedirs("sql_results", exist_ok=True)

    queries = {
        "Q1_total_rides_per_hour": """
            SELECT
                hour,
                SUM(ride_count)           AS total_rides,
                ROUND(AVG(ride_count), 2) AS avg_rides_per_record
            FROM uber_rides
            GROUP BY hour
            ORDER BY hour
        """,

        "Q2_peak_demand_hours": """
            SELECT
                hour,
                SUM(ride_count) AS total_rides
            FROM uber_rides
            GROUP BY hour
            ORDER BY total_rides DESC
            LIMIT 5
        """,

        "Q3_rides_per_location": """
            SELECT
                location,
                SUM(ride_count)                                        AS total_rides,
                ROUND(SUM(ride_count) * 100.0 / SUM(SUM(ride_count))
                      OVER (), 2)                                      AS pct_share
            FROM uber_rides
            GROUP BY location
            ORDER BY total_rides DESC
        """,

        "Q4_avg_demand_per_weekday": """
            SELECT
                weekday,
                CASE weekday
                    WHEN 0 THEN 'Monday'
                    WHEN 1 THEN 'Tuesday'
                    WHEN 2 THEN 'Wednesday'
                    WHEN 3 THEN 'Thursday'
                    WHEN 4 THEN 'Friday'
                    WHEN 5 THEN 'Saturday'
                    WHEN 6 THEN 'Sunday'
                END                          AS day_name,
                ROUND(AVG(ride_count), 2)    AS avg_demand,
                SUM(ride_count)              AS total_rides,
                is_weekend
            FROM uber_rides
            GROUP BY weekday, is_weekend
            ORDER BY weekday
        """,

        "Q5_monthly_trends": """
            SELECT
                year,
                month,
                SUM(ride_count)           AS total_rides,
                ROUND(AVG(ride_count), 2) AS avg_hourly_demand
            FROM uber_rides
            GROUP BY year, month
            ORDER BY year, month
        """,

        "Q6_peak_hour_by_location": """
            SELECT
                location,
                hour,
                SUM(ride_count) AS total_rides
            FROM uber_rides
            GROUP BY location, hour
            ORDER BY location, total_rides DESC
        """,

        "Q7_weekday_vs_weekend": """
            SELECT
                CASE is_weekend WHEN 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
                ROUND(AVG(ride_count), 2)  AS avg_demand,
                SUM(ride_count)            AS total_rides
            FROM uber_rides
            GROUP BY is_weekend
        """,

        "Q8_top10_busiest_slots": """
            SELECT
                date,
                hour,
                location,
                SUM(ride_count) AS total_rides
            FROM uber_rides
            GROUP BY date, hour, location
            ORDER BY total_rides DESC
            LIMIT 10
        """,
    }

    for name, sql in queries.items():
        result = pd.read_sql_query(sql, conn)
        out_path = f"sql_results/{name}.csv"
        result.to_csv(out_path, index=False)
        print(f"\n  ── {name} ──")
        print(result.to_string(index=False))

    conn.close()
    print("\n  ✅ All SQL results saved to sql_results/")
    print("  Step 3 complete. Run step4_eda.py next.")


if __name__ == "__main__":
    run_sql_analysis("cleaned.csv")
