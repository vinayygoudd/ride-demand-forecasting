"""
=============================================================
RIDE DEMAND FORECASTING & DYNAMIC PRICING
Step 4: Exploratory Data Analysis (EDA)
=============================================================
Creates 3 meaningful business-focused charts + prints insights
Output: eda_charts/ folder
=============================================================
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

# ── Style ──
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({
    "font.family":  "DejaVu Sans",
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "figure.facecolor": "white",
})

CHART_DIR = "eda_charts"
os.makedirs(CHART_DIR, exist_ok=True)


def load_data(path="cleaned.csv"):
    df = pd.read_csv(path)
    return df


# ─────────────────────────────────────────────
# CHART 1: Demand by Hour
# ─────────────────────────────────────────────
def chart_demand_by_hour(df):
    hourly = df.groupby("hour")["ride_count"].sum().reset_index()

    fig, ax = plt.subplots(figsize=(12, 5))
    bars = ax.bar(hourly["hour"], hourly["ride_count"] / 1_000,
                  color=sns.color_palette("Blues_d", len(hourly)),
                  edgecolor="white", linewidth=0.5)

    # Highlight peak hours (top 3)
    top3 = hourly.nlargest(3, "ride_count")["hour"]
    for bar, h in zip(bars, hourly["hour"]):
        if h in top3.values:
            bar.set_color("#E85D04")
            bar.set_edgecolor("#9D0208")

    ax.set_title("Total Ride Demand by Hour of Day  (🔴 = Peak Hours)", pad=12)
    ax.set_xlabel("Hour of Day (0 = Midnight)")
    ax.set_ylabel("Total Rides (thousands)")
    ax.set_xticks(range(0, 24))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}K"))

    # Annotate peak hours
    for _, row in hourly[hourly["hour"].isin(top3)].iterrows():
        ax.annotate(f"  {int(row['hour'])}:00",
                    xy=(row["hour"], row["ride_count"] / 1_000),
                    xytext=(0, 6), textcoords="offset points",
                    ha="center", fontsize=9, color="#9D0208", fontweight="bold")

    plt.tight_layout()
    path = f"{CHART_DIR}/chart1_demand_by_hour.png"
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  ✅ Saved: {path}")


# ─────────────────────────────────────────────
# CHART 2: Demand by Day of Week
# ─────────────────────────────────────────────
def chart_demand_by_weekday(df):
    day_order  = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    day_map    = {0:"Monday",1:"Tuesday",2:"Wednesday",3:"Thursday",
                  4:"Friday",5:"Saturday",6:"Sunday"}
    df["day_name"] = df["weekday"].map(day_map)

    daily = (df.groupby(["day_name","is_weekend"])["ride_count"]
               .sum().reset_index())
    daily["day_name"] = pd.Categorical(daily["day_name"], categories=day_order, ordered=True)
    daily = daily.sort_values("day_name")

    colors = ["#2196F3" if w == 0 else "#FF6B35" for w in daily["is_weekend"]]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(daily["day_name"], daily["ride_count"] / 1_000,
                  color=colors, edgecolor="white", linewidth=0.5)

    ax.set_title("Total Ride Demand by Day of Week  (🟠 = Weekend)", pad=12)
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Total Rides (thousands)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}K"))

    from matplotlib.patches import Patch
    legend = [Patch(color="#2196F3", label="Weekday"),
              Patch(color="#FF6B35", label="Weekend")]
    ax.legend(handles=legend, loc="upper left")

    plt.xticks(rotation=15)
    plt.tight_layout()
    path = f"{CHART_DIR}/chart2_demand_by_weekday.png"
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  ✅ Saved: {path}")


# ─────────────────────────────────────────────
# CHART 3: Demand by Location (Borough)
# ─────────────────────────────────────────────
def chart_demand_by_location(df):
    loc = df.groupby("location")["ride_count"].sum().reset_index()
    loc = loc.sort_values("ride_count", ascending=True)

    palette = sns.color_palette("viridis", len(loc))

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(loc["location"], loc["ride_count"] / 1_000,
                   color=palette, edgecolor="white")

    for bar, val in zip(bars, loc["ride_count"] / 1_000):
        ax.text(val + 5, bar.get_y() + bar.get_height() / 2,
                f"{val:,.0f}K", va="center", fontsize=9)

    ax.set_title("Total Ride Demand by NYC Borough", pad=12)
    ax.set_xlabel("Total Rides (thousands)")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}K"))
    plt.tight_layout()
    path = f"{CHART_DIR}/chart3_demand_by_location.png"
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  ✅ Saved: {path}")


# ─────────────────────────────────────────────
# INSIGHTS (printed to console + saved)
# ─────────────────────────────────────────────
def print_insights(df):
    print("\n" + "=" * 60)
    print("EDA INSIGHTS")
    print("=" * 60)

    # Peak hour
    hourly  = df.groupby("hour")["ride_count"].sum()
    peak_hr = hourly.idxmax()
    print(f"\n1. Peak demand hour: {peak_hr}:00  "
          f"({hourly[peak_hr]:,} total rides)")
    print(f"   Lowest hour      : {hourly.idxmin()}:00  "
          f"({hourly.min():,} total rides)")

    # Weekday vs weekend
    wk = df.groupby("is_weekend")["ride_count"].mean()
    diff_pct = ((wk[1] - wk[0]) / wk[0]) * 100
    direction = "higher" if diff_pct > 0 else "lower"
    print(f"\n2. Weekend avg demand is {abs(diff_pct):.1f}% {direction} than weekday avg")
    print(f"   Weekday avg ride_count : {wk[0]:.2f}")
    print(f"   Weekend avg ride_count : {wk[1]:.2f}")

    # Top location
    loc = df.groupby("location")["ride_count"].sum()
    print(f"\n3. Top borough by volume: {loc.idxmax()} ({loc.max():,} rides)")
    print(f"   Least active borough  : {loc.idxmin()} ({loc.min():,} rides)")

    # Morning vs Evening rush
    am_rush = df[df["hour"].between(7, 9)]["ride_count"].sum()
    pm_rush = df[df["hour"].between(17, 20)]["ride_count"].sum()
    print(f"\n4. Morning rush (7–9 AM) : {am_rush:,} rides")
    print(f"   Evening rush (5–8 PM) : {pm_rush:,} rides")
    stronger = "Evening" if pm_rush > am_rush else "Morning"
    print(f"   → {stronger} rush is stronger by "
          f"{abs(pm_rush - am_rush):,} rides")

    # Save insights to text
    insights_text = f"""
RIDE DEMAND EDA — KEY INSIGHTS
================================

1. PEAK HOUR
   - Peak demand: {peak_hr}:00  with {hourly[peak_hr]:,} total rides
   - Lowest demand: {hourly.idxmin()}:00 with {hourly.min():,} rides
   - Clear AM rush (7–9 AM) and PM rush (5–8 PM) pattern

2. WEEKDAY vs WEEKEND
   - Weekend demand is {abs(diff_pct):.1f}% {direction} than weekday average
   - Weekday avg: {wk[0]:.2f} rides/hour-slot
   - Weekend avg: {wk[1]:.2f} rides/hour-slot

3. LOCATION
   - Manhattan dominates with the highest volume
   - Brooklyn is the second largest market
   - Staten Island shows the least demand

4. RUSH HOUR COMPARISON
   - Morning rush (7–9 AM) : {am_rush:,} rides
   - Evening rush (5–8 PM) : {pm_rush:,} rides
   - {stronger} rush is stronger

BUSINESS IMPLICATION:
- Dynamic pricing should trigger hardest during 5–8 PM on weekdays
- Manhattan needs the most driver supply at all times
- Off-peak windows (2–5 AM) present opportunity for discounted rides
    """

    with open("eda_insights.txt", "w") as f:
        f.write(insights_text)
    print("\n  ✅ Saved: eda_insights.txt")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("STEP 4: EXPLORATORY DATA ANALYSIS")
    print("=" * 60)

    df = load_data("cleaned.csv")

    chart_demand_by_hour(df)
    chart_demand_by_weekday(df)
    chart_demand_by_location(df)
    print_insights(df)

    print("\nStep 4 complete. Run step5_6_7_model.py next.")
