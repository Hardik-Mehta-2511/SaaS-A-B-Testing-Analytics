-- Executive Dashboard

-- Consolidate user, engagement, revenue, funnel, and experiment metrics for executive review.
/*
===============================================================================
Project : Digital Product Telemetry & A/B Testing Analytics
Module  : 06 - Executive Dashboard
Database: product_telemetry

Objective:
Provide executive-level KPIs summarizing user growth, engagement,
revenue, and A/B testing performance.

Author: Hardik Mehta
===============================================================================
*/


-- =============================================================================
-- KPI 1: Total Registered Users
-- =============================================================================

SELECT
    COUNT(*) AS total_users
FROM dim_users;



-- =============================================================================
-- KPI 2: Daily Active Users (Latest Available Day)
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS daily_active_users
FROM fact_events
WHERE DATE(event_timestamp) =
(
    SELECT MAX(DATE(event_timestamp))
    FROM fact_events
);



-- =============================================================================
-- KPI 3: Total Revenue
-- =============================================================================

SELECT
    ROUND(SUM(revenue),2) AS total_revenue
FROM fact_events;



-- =============================================================================
-- KPI 4: Total Paying Users
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS paying_users
FROM fact_events
WHERE revenue > 0;



-- =============================================================================
-- KPI 5: Premium Conversion Rate
-- =============================================================================

SELECT
    ROUND(
        COUNT(DISTINCT CASE
            WHEN revenue > 0 THEN user_id
        END) * 100.0
        /
        (SELECT COUNT(*) FROM dim_users),
        2
    ) AS premium_conversion_rate
FROM fact_events;



-- =============================================================================
-- KPI 6: Average Session Duration
-- =============================================================================

SELECT
    ROUND(AVG(session_duration),2) AS average_session_duration_seconds
FROM fact_events;



-- =============================================================================
-- KPI 7: AI Feature Adoption Rate
-- =============================================================================

SELECT
    ROUND(
        COUNT(DISTINCT CASE
            WHEN event_name IN
            (
                'ai_recommendation_shown',
                'ai_recommendation_accepted'
            )
            THEN user_id
        END) * 100.0
        /
        (SELECT COUNT(*) FROM dim_users),
        2
    ) AS ai_adoption_rate
FROM fact_events;



-- =============================================================================
-- KPI 8: Revenue by Experiment Group
-- =============================================================================

SELECT
    e.variant,
    ROUND(SUM(f.revenue),2) AS total_revenue
FROM fact_events f
JOIN dim_experiments e
    ON f.experiment_id = e.experiment_id
GROUP BY e.variant
ORDER BY total_revenue DESC;



-- =============================================================================
-- KPI 9: Overall Product Funnel
-- =============================================================================

SELECT
    event_name,
    COUNT(DISTINCT user_id) AS unique_users
FROM fact_events
WHERE event_name IN
(
    'login',
    'project_opened',
    'task_created',
    'task_completed',
    'subscription_started',
    'payment_success'
)
GROUP BY event_name
ORDER BY unique_users DESC;



-- =============================================================================
-- KPI 10: Executive KPI Summary
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS active_users,
    COUNT(*) AS total_events,
    ROUND(AVG(session_duration),2) AS average_session_duration_seconds,
    ROUND(SUM(revenue),2) AS total_revenue,
    SUM(
        CASE
            WHEN event_name = 'task_completed'
            THEN 1
            ELSE 0
        END
    ) AS tasks_completed,
    SUM(
        CASE
            WHEN revenue > 0
            THEN 1
            ELSE 0
        END
    ) AS successful_payments
FROM fact_events;