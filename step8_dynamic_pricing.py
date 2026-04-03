"""
=============================================================
RIDE DEMAND FORECASTING & DYNAMIC PRICING
Step 8: Dynamic Pricing Logic
=============================================================
Rules:
  - If predicted demand > 1.5× average → surge 30%
  - If predicted demand > average      → surge 20%
  - If predicted demand < 0.5× average → discount 10%
  - Else                               → base price

Output: pricing_output.csv
=============================================================
"""

import pandas as pd
import numpy as np

# ─────────────────────────────────────────────
# DYNAMIC PRICING FUNCTION
# ─────────────────────────────────────────────

def apply_dynamic_pricing(predictions_csv="predictions.csv"):
    print("=" * 60)
    print("STEP 8: DYNAMIC PRICING")
    print("=" * 60)

    df = pd.read_csv(predictions_csv)

    # ── Pricing Config ──
    BASE_PRICE      = 8.00   # USD — base fare for a typical short NYC Uber ride
    SURGE_HIGH      = 1.30   # +30% when demand is very high
    SURGE_MED       = 1.20   # +20% when demand is above average
    DISCOUNT        = 0.90   # -10% when demand is low (incentivise rides)

    AVG_DEMAND      = df["predicted_demand"].mean()
    HIGH_THRESHOLD  = AVG_DEMAND * 1.5
    LOW_THRESHOLD   = AVG_DEMAND * 0.5

    print(f"\n  Base price         : ${BASE_PRICE:.2f}")
    print(f"  Average demand     : {AVG_DEMAND:.2f} rides/slot")
    print(f"  High surge trigger : > {HIGH_THRESHOLD:.2f}  → +30%")
    print(f"  Medium surge trigger: > {AVG_DEMAND:.2f}  → +20%")
    print(f"  Discount trigger   : < {LOW_THRESHOLD:.2f}  → -10%")

    # ── Apply pricing logic ──
    def price_logic(demand):
        if demand > HIGH_THRESHOLD:
            multiplier = SURGE_HIGH
            tier       = "HIGH SURGE (+30%)"
        elif demand > AVG_DEMAND:
            multiplier = SURGE_MED
            tier       = "SURGE (+20%)"
        elif demand < LOW_THRESHOLD:
            multiplier = DISCOUNT
            tier       = "DISCOUNT (-10%)"
        else:
            multiplier = 1.0
            tier       = "BASE PRICE"
        return round(BASE_PRICE * multiplier, 2), multiplier, tier

    pricing = df["predicted_demand"].apply(price_logic)
    df["suggested_price"] = pricing.apply(lambda x: x[0])
    df["multiplier"]      = pricing.apply(lambda x: x[1])
    df["pricing_tier"]    = pricing.apply(lambda x: x[2])

    # ── Summary ──
    tier_summary = df["pricing_tier"].value_counts()
    print("\n  ── Pricing Tier Distribution ──")
    print(tier_summary.to_string())

    print("\n  ── Sample: Manhattan on a Weekday ──")
    sample = (df[(df["location"] == "Manhattan") & (df["weekday"] == 1)]
               [["hour", "predicted_demand", "suggested_price", "pricing_tier"]]
               .sort_values("hour"))
    print(sample.to_string(index=False))

    # ── Business insight ──
    max_price_hour = df.loc[df["suggested_price"].idxmax()]
    print(f"\n  💡 Highest fare window: {max_price_hour['location']} at "
          f"{int(max_price_hour['hour'])}:00  "
          f"→  ${max_price_hour['suggested_price']:.2f} "
          f"({max_price_hour['pricing_tier']})")

    # ── Save ──
    df.to_csv("pricing_output.csv", index=False)
    print(f"\n  ✅ Saved: pricing_output.csv  ({len(df):,} rows)")
    print("  Step 8 complete!")

    return df


# ─────────────────────────────────────────────
# QUICK SINGLE-RIDE PRICE ESTIMATOR
# (useful for demo / portfolio presentation)
# ─────────────────────────────────────────────

def estimate_price(hour: int, location: str, weekday: int,
                   all_predictions_csv: str = "predictions.csv") -> dict:
    """
    Given a specific hour, location, and weekday,
    return the suggested dynamic price.
    """
    df = pd.read_csv(all_predictions_csv)
    row = df[(df["hour"] == hour) &
             (df["location"] == location) &
             (df["weekday"] == weekday)]

    if row.empty:
        return {"error": "No matching prediction found"}

    demand  = row["predicted_demand"].values[0]
    avg_dem = df["predicted_demand"].mean()

    if demand > avg_dem * 1.5:
        mult, tier = 1.30, "HIGH SURGE (+30%)"
    elif demand > avg_dem:
        mult, tier = 1.20, "SURGE (+20%)"
    elif demand < avg_dem * 0.5:
        mult, tier = 0.90, "DISCOUNT (-10%)"
    else:
        mult, tier = 1.00, "BASE PRICE"

    price = round(8.00 * mult, 2)
    return {
        "location":         location,
        "hour":             hour,
        "weekday":          weekday,
        "predicted_demand": round(demand, 2),
        "suggested_price":  price,
        "pricing_tier":     tier,
    }


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    pricing_df = apply_dynamic_pricing("predictions.csv")

    # Demo: single price estimate
    print("\n── Single Ride Price Estimate ──")
    result = estimate_price(hour=18, location="Manhattan", weekday=1)
    for k, v in result.items():
        print(f"  {k:<22}: {v}")
