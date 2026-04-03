# Step 9: Power BI Dashboard Setup Guide
## Ride Demand Forecasting & Dynamic Pricing

---

## Files to Import into Power BI

| File | Purpose |
|------|---------|
| `cleaned.csv` | Historical rides — for demand trends |
| `predictions.csv` | Predicted future demand — for forecast visual |
| `pricing_output.csv` | Suggested prices with tier labels |

---

## How to Import

1. Open **Power BI Desktop**
2. Click **Get Data → Text/CSV**
3. Import all three files above
4. In the **Power Query Editor**, verify data types:
   - `date` → Date
   - `hour`, `weekday`, `ride_count` → Whole Number
   - `suggested_price` → Decimal Number
   - `location`, `pricing_tier` → Text

---

## Dashboard Layout (4 Visuals)

### Visual 1 — Demand Trends (Line Chart)
- **X-axis**: `hour`
- **Y-axis**: Sum of `ride_count`
- **Legend**: `location`
- **Source**: `cleaned.csv`
- **Title**: "Hourly Ride Demand by Borough"

### Visual 2 — Peak Hours (Bar Chart)
- **X-axis**: `hour`
- **Y-axis**: Sum of `ride_count`
- **Source**: `cleaned.csv`
- **Sort**: Descending by ride_count
- **Title**: "Peak Demand Hours"
- **Add conditional formatting**: Color bars red above average

### Visual 3 — Predicted Demand Heatmap (Matrix)
- **Rows**: `location`
- **Columns**: `hour`
- **Values**: Average of `predicted_demand`
- **Source**: `predictions.csv`
- **Title**: "Predicted Demand Heatmap (Location × Hour)"
- **Apply**: Color scale (white → dark blue)

### Visual 4 — Dynamic Pricing Table (Table Visual)
- **Columns**: `location`, `hour`, `predicted_demand`, `suggested_price`, `pricing_tier`
- **Source**: `pricing_output.csv`
- **Add**: Conditional column color on `pricing_tier`:
  - HIGH SURGE → Red
  - SURGE → Orange
  - BASE PRICE → Green
  - DISCOUNT → Blue
- **Title**: "Dynamic Pricing Recommendations"

---

## Slicers to Add

- **Location** slicer (from `pricing_output.csv`)
- **Weekday** slicer (0=Mon to 6=Sun)
- **Pricing Tier** slicer

---

## DAX Measures

Paste these in the DAX editor (Modeling → New Measure):

```dax
-- Average Demand
Avg Demand = AVERAGE(cleaned[ride_count])

-- Total Rides
Total Rides = SUM(cleaned[ride_count])

-- Above Average Flag
Is Peak Hour =
    IF(
        AVERAGE(cleaned[ride_count]) > [Avg Demand],
        "Peak",
        "Normal"
    )

-- Avg Suggested Price
Avg Suggested Price = AVERAGE(pricing_output[suggested_price])

-- Revenue Estimate (simplified: price × demand)
Est Revenue =
    SUMX(
        pricing_output,
        pricing_output[suggested_price] * pricing_output[predicted_demand]
    )
```

---

## KPI Cards to Add (Top of Dashboard)

| Card | Measure |
|------|---------|
| Total Historical Rides | `Total Rides` |
| Average Hourly Demand | `Avg Demand` |
| Average Suggested Price | `Avg Suggested Price` |
| Estimated Revenue | `Est Revenue` |

---

## Design Tips

- Use a **dark background** (`#1E1E2E`) for a professional analytics feel
- Accent color: **#EE9E64** (matches your Olist project — consistent portfolio branding)
- Font: **Segoe UI** throughout
- Add your name + "Ride Demand Forecasting Dashboard" in the title bar

---

## Export

Once the dashboard is ready:
- **File → Export → Export to PDF** (for portfolio PDF)
- **Publish to Power BI Service** (for shareable link on your resume/LinkedIn)
