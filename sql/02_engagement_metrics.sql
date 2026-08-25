-- Engagement Metrics

-- Measure product activity and AI usage from the event fact table at daily, weekly,
-- monthly, session, feature, user, and device levels.

/*
===============================================================================
Project : Digital Product Telemetry & A/B Testing Analytics
Module  : 02 - Engagement Metrics
Database: product_telemetry

Objective:
Analyze user engagement, feature usage, and session behavior.

Author: Hardik Mehta
===============================================================================
*/


-- =============================================================================
-- KPI 1: Daily Active Users (DAU)
-- Business Question:
-- How many unique users use the product each day?
-- =============================================================================

SELECT
    DATE(event_timestamp) AS activity_date,
    COUNT(DISTINCT user_id) AS daily_active_users
FROM fact_events
GROUP BY DATE(event_timestamp)
ORDER BY activity_date;



-- =============================================================================
-- KPI 2: Weekly Active Users (WAU)
-- Business Question:
-- How many unique users use the product each week?
-- =============================================================================

SELECT
    YEAR(event_timestamp) AS year,
    WEEK(event_timestamp) AS week,
    COUNT(DISTINCT user_id) AS weekly_active_users
FROM fact_events
GROUP BY
    YEAR(event_timestamp),
    WEEK(event_timestamp)
ORDER BY
    year,
    week;



-- =============================================================================
-- KPI 3: Monthly Active Users (MAU)
-- Business Question:
-- How many unique users use the product each month?
-- =============================================================================

SELECT
    DATE_FORMAT(event_timestamp,'%Y-%m') AS month,
    COUNT(DISTINCT user_id) AS monthly_active_users
FROM fact_events
GROUP BY month
ORDER BY month;



-- =============================================================================
-- KPI 4: Average Session Duration
-- Business Question:
-- What is the average duration of a user session?
-- =============================================================================

SELECT
    ROUND(AVG(session_duration),2) AS avg_session_duration_seconds
FROM fact_events;



-- =============================================================================
-- KPI 5: Average Events Per Session
-- Business Question:
-- How many events does the average session contain?
-- =============================================================================

SELECT
    ROUND(AVG(events_per_session),2) AS average_events_per_session
FROM
(
    SELECT
        session_id,
        COUNT(*) AS events_per_session
    FROM fact_events
    GROUP BY session_id
) session_summary;



-- =============================================================================
-- KPI 6: Most Frequently Used Features
-- Business Question:
-- Which product features are used the most?
-- =============================================================================

SELECT
    event_name,
    COUNT(*) AS total_usage
FROM fact_events
GROUP BY event_name
ORDER BY total_usage DESC;



-- =============================================================================
-- KPI 7: AI Feature Adoption
-- Business Question:
-- How many unique users interacted with AI recommendations?
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS ai_feature_users
FROM fact_events
WHERE event_name IN
(
    'ai_recommendation_shown',
    'ai_recommendation_accepted'
);



-- =============================================================================
-- KPI 8: AI Recommendation Acceptance Rate
-- Business Question:
-- What percentage of AI recommendations are accepted?
-- =============================================================================

SELECT
    ROUND(
        SUM(
            CASE
                WHEN event_name='ai_recommendation_accepted'
                THEN 1
                ELSE 0
            END
        ) * 100.0
        /
        SUM(
            CASE
                WHEN event_name='ai_recommendation_shown'
                THEN 1
                ELSE 0
            END
        ),
        2
    ) AS acceptance_rate_percentage
FROM fact_events;



-- =============================================================================
-- KPI 9: Top 10 Most Active Users
-- Business Question:
-- Which users generate the highest number of events?
-- =============================================================================

SELECT
    user_id,
    COUNT(*) AS total_events
FROM fact_events
GROUP BY user_id
ORDER BY total_events DESC
LIMIT 10;



-- =============================================================================
-- KPI 10: Device Usage
-- Business Question:
-- Which devices are most commonly used?
-- =============================================================================

SELECT
    d.device_type,
    COUNT(*) AS total_events
FROM fact_events f
JOIN dim_devices d
ON f.device_id = d.device_id
GROUP BY d.device_type
ORDER BY total_events DESC;