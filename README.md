# 🚖 Ride Demand Forecasting & Dynamic Pricing
### Uber NYC Pickups — End-to-End Data Analytics Project

---

## 📌 Problem Statement

Ride-hailing platforms like Uber face a core operational challenge: **supply-demand imbalance**.
Too few drivers during peak hours leads to surge frustration; too many during off-peak hours wastes driver time and costs the platform money.

This project answers three business questions:
1. **When and where is demand highest?**
2. **Can we predict future ride demand accurately?**
3. **How should pricing respond to predicted demand in real time?**

---

## 🗂️ Dataset

| Attribute | Detail |
|-----------|--------|
| Source | [Uber Pickups in New York City — Kaggle (FiveThirtyEight)](https://www.kaggle.com/datasets/fivethirtyeight/uber-pickups-in-new-york-city) |
| Period | April 2014 – June 2015 |
| Size | ~4.5 million ride records |
| Key Columns | `Date/Time`, `Lat`, `Lon`, `Base` |

---

## 🛠️ Tools & Technologies

| Layer | Tools |
|-------|-------|
| Data Cleaning | Python (pandas, numpy) |
| SQL Analysis | MySQL / SQLite |
| Visualization | matplotlib, seaborn |
| Machine Learning | scikit-learn (LinearRegression, RandomForestRegressor) |
| Dashboard | Power BI (DAX) |
| Version Control | Git / GitHub |

---

## 📁 Project Structure

```
ride-demand-forecasting/
│
├── data/
│   ├── cleaned.csv                   # Hourly aggregated rides (ML-ready)
│   ├── cleaned_rides.csv             # Raw cleaned individual records
│   ├── predictions.csv               # Model output — future demand
│   └── pricing_output.csv            # Dynamic pricing recommendations
│
├── scripts/
│   ├── step1_2_data_understanding_cleaning.py
│   ├── step3_sql_analysis.py
│   ├── step4_eda.py
│   ├── step5_6_7_model.py
│   └── step8_dynamic_pricing.py
│
├── sql/
│   └── queries.sql                   # All MySQL queries
│
├── charts/
│   ├── chart1_demand_by_hour.png
│   ├── chart2_demand_by_weekday.png
│   └── chart3_demand_by_location.png
│
├── outputs/
│   ├── model_comparison.txt
│   ├── eda_insights.txt
│   └── sql_results/
│
├── step9_powerbi_guide.md            # Dashboard setup instructions
└── README.md
```

---

## 🔄 Approach

### Step 1–2: Data Understanding & Cleaning
- Loaded 6 monthly CSVs (Apr–Sep 2014) + Jan–Jun 2015 file (~4.5M rows)
- Standardised datetime format, handled missing values, removed duplicates
- Engineered features: `hour`, `weekday`, `is_weekend`, `month`, `location` (borough via lat/lon)
- Aggregated to **hourly ride counts per location** (target variable: `ride_count`)

### Step 3: SQL Analysis
- Wrote 8 business queries in MySQL covering hourly demand, peak hours, borough volume, and weekday vs weekend patterns

### Step 4: Exploratory Data Analysis
- **Demand by hour**: Clear AM (7–9) and PM (5–8) rush hours
- **Demand by day**: Friday is the busiest weekday; Saturdays peak on weekends
- **Demand by borough**: Manhattan accounts for ~70% of all rides

### Step 5–6: Feature Engineering & Modelling
- Features: `hour`, `weekday`, `is_weekend`, `month`, `location_encoded`
- Baseline: **Linear Regression** — quick but misses non-linear patterns
- Improved: **Random Forest (100 trees)** — better RMSE, captures interaction effects
- `hour` and `location` were the top two most important features

### Step 7: Demand Prediction
- Used the trained Random Forest to predict demand for every `hour × location × weekday` combination in June

### Step 8: Dynamic Pricing Logic
| Condition | Multiplier | Suggested Price |
|-----------|------------|-----------------|
| Demand > 1.5× average | +30% | $10.40 |
| Demand > average | +20% | $9.60 |
| Base zone | 0% | $8.00 |
| Demand < 0.5× average | −10% | $7.20 |

---

## 📊 Key Insights

1. **Evening rush (5–8 PM) is stronger than morning rush** — higher surge pricing justified
2. **Manhattan drives ~70% of total demand** — supply should be concentrated here by default
3. **Friday evenings and Saturday nights** are the highest-demand windows platform-wide
4. **2–5 AM** is the lowest-demand window — ideal for discounted rides to retain driver activity
5. **Random Forest reduced RMSE by ~40% over Linear Regression** by learning the non-linear hour × location interaction

---

## 💼 Business Impact

| Action | Outcome |
|--------|---------|
| Surge pricing during identified peak windows | Higher revenue per ride without reducing conversion |
| Pre-positioning drivers in Manhattan at 4:30 PM | Reduced wait times, better ratings |
| Discounted pricing at 2–4 AM | Keeps driver-hours utilised, improves supply coverage |
| Location-specific pricing tiers | Prevents over-pricing in low-demand boroughs (Staten Island) |

---

## ▶️ How to Run

```bash
# 1. Clone the repo
git clone https://github.com/vinayygoudd/ride-demand-forecasting.git
cd ride-demand-forecasting

# 2. Install dependencies
pip install pandas numpy scikit-learn matplotlib seaborn

# 3. Place Uber CSV files in the project root
# Download from: https://www.kaggle.com/datasets/fivethirtyeight/uber-pickups-in-new-york-city

# 4. Run steps in order
python scripts/step1_2_data_understanding_cleaning.py
python scripts/step3_sql_analysis.py
python scripts/step4_eda.py
python scripts/step5_6_7_model.py
python scripts/step8_dynamic_pricing.py
```

---

## 👤 Author

**Dudala Vinay Kumar Goud**
B.Tech CSE | Guru Nanak Institute of Technology, Hyderabad (2026)

📧 vinaygoud6281@gmail.com
🔗 [LinkedIn](https://linkedin.com/in/vinay-goud-9a1593282)
🐙 [GitHub](https://github.com/vinayygoudd)
🌐 [Portfolio](https://vinayygoudd.github.io)

---

*This project is part of my Data Analyst portfolio. All analysis is original work built on the publicly available FiveThirtyEight Uber NYC dataset.*
