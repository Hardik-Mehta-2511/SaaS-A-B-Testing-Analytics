#Project : Digital Product Telemetry & A/B Testing Analytics
#Module  : 01 - User Metrics
USE  product_telemetry ; 

-- These queries establish the user-population and experiment-allocation baseline.
/* Objective:
Analyze user acquisition, subscription distribution, experiment allocation,
and user growth.

Author: Hardik Mehta
===============================================================================
*/


-- =============================================================================
-- KPI 1: Total Registered Users
-- Business Question:
-- How many users have signed up for FlowDesk AI?
-- =============================================================================

SELECT
    COUNT(*) AS total_users
FROM dim_users;



-- =============================================================================
-- KPI 2: Users by Subscription Plan
-- Business Question:
-- What percentage of users are Free vs Premium?
-- =============================================================================

SELECT
    subscription_plan,
    COUNT(*) AS total_users,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM dim_users),
        2
    ) AS percentage
FROM dim_users
GROUP BY subscription_plan
ORDER BY total_users DESC;



-- =============================================================================
-- KPI 3: User Acquisition Channels
-- Business Question:
-- Which acquisition channels bring the most users?
-- =============================================================================

SELECT
    acquisition_channel,
    COUNT(*) AS total_users
FROM dim_users
GROUP BY acquisition_channel
ORDER BY total_users DESC;



-- =============================================================================
-- KPI 4: Experiment Distribution
-- Business Question:
-- Is the A/B experiment evenly split between Control and Treatment?
-- =============================================================================

SELECT
    e.variant,
    COUNT(*) AS total_users,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM dim_users),
        2
    ) AS percentage
FROM dim_users u
JOIN dim_experiments e
    ON u.experiment_id = e.experiment_id
GROUP BY e.variant
ORDER BY total_users DESC;



-- =============================================================================
-- KPI 5: Monthly User Growth
-- Business Question:
-- How many users signed up every month?
-- =============================================================================

SELECT
    DATE_FORMAT(signup_date,'%Y-%m') AS signup_month,
    COUNT(*) AS new_users
FROM dim_users
GROUP BY signup_month
ORDER BY signup_month;



-- =============================================================================
-- KPI 6: Active Users by Country
-- Business Question:
-- Which countries have the highest number of active users?
-- =============================================================================

SELECT
    c.country_name,
    COUNT(DISTINCT f.user_id) AS active_users
FROM fact_events f
JOIN dim_country c
    ON f.country_id = c.country_id
GROUP BY c.country_name
ORDER BY active_users DESC
LIMIT 10;



-- =============================================================================
-- KPI 7: Active Users by Region
-- Business Question:
-- Which regions are the most active?
-- =============================================================================

SELECT
    c.region,
    COUNT(DISTINCT f.user_id) AS active_users
FROM fact_events f
JOIN dim_country c
    ON f.country_id = c.country_id
GROUP BY c.region
ORDER BY active_users DESC;