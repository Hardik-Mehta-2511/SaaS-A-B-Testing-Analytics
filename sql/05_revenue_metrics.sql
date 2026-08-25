-- Revenue Metrics

-- Attribute payment activity to users, plans, channels, countries, time periods, and variants.

/*
===============================================================================
Project : Digital Product Telemetry & A/B Testing Analytics
Module  : 05 - Revenue Metrics
Database: product_telemetry

Objective:
Analyze revenue, premium conversions, and monetization performance.

Author: Hardik Mehta
===============================================================================
*/


-- =============================================================================
-- KPI 1: Total Revenue
-- Business Question:
-- How much total revenue has the platform generated?
-- =============================================================================

SELECT
    ROUND(SUM(revenue),2) AS total_revenue
FROM fact_events;



-- =============================================================================
-- KPI 2: Total Paying Users
-- Business Question:
-- How many unique users have made a payment?
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS paying_users
FROM fact_events
WHERE revenue > 0;



-- =============================================================================
-- KPI 3: Average Revenue Per Paying User (ARPPU)
-- Business Question:
-- How much revenue does each paying user generate on average?
-- =============================================================================

SELECT
    ROUND(
        SUM(revenue) /
        COUNT(DISTINCT user_id),
        2
    ) AS arppu
FROM fact_events
WHERE revenue > 0;



-- =============================================================================
-- KPI 4: Average Revenue Per User (ARPU)
-- Business Question:
-- What is the average revenue generated per registered user?
-- =============================================================================

SELECT
    ROUND(
        SUM(f.revenue) /
        COUNT(DISTINCT u.user_id),
        2
    ) AS arpu
FROM dim_users u
LEFT JOIN fact_events f
ON u.user_id = f.user_id;



-- =============================================================================
-- KPI 5: Revenue by Subscription Plan
-- Business Question:
-- Which subscription plan contributes the most revenue?
-- =============================================================================

SELECT
    u.subscription_plan,
    ROUND(SUM(f.revenue),2) AS total_revenue
FROM fact_events f
JOIN dim_users u
ON f.user_id = u.user_id
GROUP BY u.subscription_plan
ORDER BY total_revenue DESC;



-- =============================================================================
-- KPI 6: Revenue by Acquisition Channel
-- Business Question:
-- Which marketing channels generate the highest revenue?
-- =============================================================================

SELECT
    u.acquisition_channel,
    ROUND(SUM(f.revenue),2) AS total_revenue
FROM fact_events f
JOIN dim_users u
ON f.user_id = u.user_id
GROUP BY u.acquisition_channel
ORDER BY total_revenue DESC;



-- =============================================================================
-- KPI 7: Revenue by Country
-- Business Question:
-- Which countries generate the most revenue?
-- =============================================================================

SELECT
    c.country_name,
    ROUND(SUM(f.revenue),2) AS total_revenue
FROM fact_events f
JOIN dim_country c
ON f.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_revenue DESC
LIMIT 10;



-- =============================================================================
-- KPI 8: Monthly Revenue Trend
-- Business Question:
-- How has revenue changed over time?
-- =============================================================================

SELECT
    DATE_FORMAT(event_timestamp,'%Y-%m') AS revenue_month,
    ROUND(SUM(revenue),2) AS monthly_revenue
FROM fact_events
GROUP BY revenue_month
ORDER BY revenue_month;



-- =============================================================================
-- KPI 9: Premium Conversion Rate
-- Business Question:
-- What percentage of registered users became paying customers?
-- =============================================================================

SELECT
    ROUND(
        COUNT(DISTINCT CASE
            WHEN revenue > 0
            THEN user_id
        END)
        *100.0
        /
        (SELECT COUNT(*) FROM dim_users),
        2
    ) AS premium_conversion_rate;



-- =============================================================================
-- KPI 10: Top 10 Highest Revenue Users
-- Business Question:
-- Which users generate the highest revenue?
-- =============================================================================

SELECT
    user_id,
    ROUND(SUM(revenue),2) AS total_revenue
FROM fact_events
GROUP BY user_id
HAVING total_revenue > 0
ORDER BY total_revenue DESC
LIMIT 10;