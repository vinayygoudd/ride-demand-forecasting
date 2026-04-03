-- =============================================================
-- RIDE DEMAND FORECASTING & DYNAMIC PRICING
-- Step 3: SQL Analysis (MySQL)
-- =============================================================
-- Run this AFTER step1_2 generates cleaned.csv
-- Import cleaned.csv into MySQL as table: uber_rides
--
-- To import in MySQL:
--   CREATE DATABASE uber_demand;
--   USE uber_demand;
--   Then use MySQL Workbench Import Wizard or LOAD DATA INFILE
-- =============================================================

-- Create the table first
CREATE TABLE IF NOT EXISTS uber_rides (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    date        DATE,
    hour        INT,
    weekday     INT,
    is_weekend  INT,
    month       INT,
    year        INT,
    location    VARCHAR(50),
    ride_count  INT
);


-- ─────────────────────────────────────────────
-- QUERY 1: Total rides per hour (across all data)
-- Business use: Understand overall hourly demand patterns
-- ─────────────────────────────────────────────
SELECT
    hour,
    SUM(ride_count)                          AS total_rides,
    ROUND(AVG(ride_count), 2)                AS avg_rides_per_record,
    COUNT(*)                                 AS records
FROM uber_rides
GROUP BY hour
ORDER BY hour;


-- ─────────────────────────────────────────────
-- QUERY 2: Peak demand hours (Top 5)
-- Business use: Know when to surge-price and pre-position drivers
-- ─────────────────────────────────────────────
SELECT
    hour,
    SUM(ride_count) AS total_rides
FROM uber_rides
GROUP BY hour
ORDER BY total_rides DESC
LIMIT 5;


-- ─────────────────────────────────────────────
-- QUERY 3: Rides per location (Borough-level)
-- Business use: Identify high-demand zones for driver allocation
-- ─────────────────────────────────────────────
SELECT
    location,
    SUM(ride_count)                                          AS total_rides,
    ROUND(SUM(ride_count) * 100.0 / SUM(SUM(ride_count)) OVER (), 2) AS pct_share
FROM uber_rides
GROUP BY location
ORDER BY total_rides DESC;


-- ─────────────────────────────────────────────
-- QUERY 4: Average demand per day of week
-- Business use: Weekday vs weekend pricing strategy
-- ─────────────────────────────────────────────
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
ORDER BY weekday;


-- ─────────────────────────────────────────────
-- QUERY 5: Monthly ride trends
-- Business use: Seasonal demand shifts over the year
-- ─────────────────────────────────────────────
SELECT
    year,
    month,
    SUM(ride_count)           AS total_rides,
    ROUND(AVG(ride_count), 2) AS avg_hourly_demand
FROM uber_rides
GROUP BY year, month
ORDER BY year, month;


-- ─────────────────────────────────────────────
-- QUERY 6: Peak hour demand by location
-- Business use: Location-specific surge pricing windows
-- ─────────────────────────────────────────────
SELECT
    location,
    hour,
    SUM(ride_count) AS total_rides
FROM uber_rides
GROUP BY location, hour
ORDER BY location, total_rides DESC;


-- ─────────────────────────────────────────────
-- QUERY 7: Weekday vs Weekend average demand
-- Business use: Flat comparison for pricing policy
-- ─────────────────────────────────────────────
SELECT
    CASE is_weekend WHEN 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    ROUND(AVG(ride_count), 2)   AS avg_demand,
    SUM(ride_count)             AS total_rides
FROM uber_rides
GROUP BY is_weekend;


-- ─────────────────────────────────────────────
-- QUERY 8: Top 10 busiest date-hour combinations
-- Business use: Exact historical surge moments
-- ─────────────────────────────────────────────
SELECT
    date,
    hour,
    location,
    SUM(ride_count) AS total_rides
FROM uber_rides
GROUP BY date, hour, location
ORDER BY total_rides DESC
LIMIT 10;
