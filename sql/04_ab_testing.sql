-- A/B Testing

-- Compare Control and Treatment outcomes by joining event activity to experiment metadata.

/*
===============================================================================
Project : Digital Product Telemetry & A/B Testing Analytics
Module  : 04 - A/B Testing Analysis
Database: product_telemetry

Objective:
Evaluate whether the new AI feature improves engagement,
productivity, and revenue.

Author: Hardik Mehta
===============================================================================
*/


-- =============================================================================
-- KPI 1: Users in Each Experiment Group
-- Business Question:
-- How many users belong to the Control and Treatment groups?
-- =============================================================================

SELECT
    e.variant,
    COUNT(*) AS total_users
FROM dim_users u
JOIN dim_experiments e
    ON u.experiment_id = e.experiment_id
GROUP BY e.variant;



-- =============================================================================
-- KPI 2: Total Events by Experiment Group
-- Business Question:
-- Which experiment group generated more product activity?
-- =============================================================================

SELECT
    e.variant,
    COUNT(*) AS total_events
FROM fact_events f
JOIN dim_experiments e
    ON f.experiment_id = e.experiment_id
GROUP BY e.variant;



-- =============================================================================
-- KPI 3: Average Events Per User
-- Business Question:
-- Which group is more engaged?
-- =============================================================================

SELECT
    e.variant,
    ROUND(
        COUNT(*) /
        COUNT(DISTINCT f.user_id),
        2
    ) AS avg_events_per_user
FROM fact_events f
JOIN dim_experiments e
    ON f.experiment_id = e.experiment_id
GROUP BY e.variant;



-- =============================================================================
-- KPI 4: Average Session Duration
-- Business Question:
-- Which group spends more time using the application?
-- =============================================================================

SELECT
    e.variant,
    ROUND(
        AVG(session_duration),
        2
    ) AS avg_session_duration_seconds
FROM fact_events f
JOIN dim_experiments e
    ON f.experiment_id = e.experiment_id
GROUP BY e.variant;



-- =============================================================================
-- KPI 5: Task Completion by Experiment
-- Business Question:
-- Which experiment group completed more tasks?
-- =============================================================================

SELECT
    e.variant,
    COUNT(*) AS completed_tasks
FROM fact_events f
JOIN dim_experiments e
    ON f.experiment_id = e.experiment_id
WHERE event_name = 'task_completed'
GROUP BY e.variant;



-- =============================================================================
-- KPI 6: AI Recommendation Usage
-- Business Question:
-- Which group interacted more with AI recommendations?
-- =============================================================================

SELECT
    e.variant,
    COUNT(*) AS ai_events
FROM fact_events f
JOIN dim_experiments e
    ON f.experiment_id = e.experiment_id
WHERE event_name IN
(
    'ai_recommendation_shown',
    'ai_recommendation_accepted'
)
GROUP BY e.variant;



-- =============================================================================
-- KPI 7: AI Recommendation Acceptance
-- Business Question:
-- Which experiment group accepted more AI recommendations?
-- =============================================================================

SELECT
    e.variant,
    COUNT(*) AS accepted_recommendations
FROM fact_events f
JOIN dim_experiments e
    ON f.experiment_id = e.experiment_id
WHERE event_name='ai_recommendation_accepted'
GROUP BY e.variant;



-- =============================================================================
-- KPI 8: Revenue by Experiment Group
-- Business Question:
-- Did the Treatment group generate more revenue?
-- =============================================================================

SELECT
    e.variant,
    ROUND(
        SUM(revenue),
        2
    ) AS total_revenue
FROM fact_events f
JOIN dim_experiments e
    ON f.experiment_id = e.experiment_id
GROUP BY e.variant;



-- =============================================================================
-- KPI 9: Paying Users by Experiment
-- Business Question:
-- Which experiment group produced more paying customers?
-- =============================================================================

SELECT
    e.variant,
    COUNT(DISTINCT user_id) AS paying_users
FROM fact_events f
JOIN dim_experiments e
    ON f.experiment_id = e.experiment_id
WHERE revenue > 0
GROUP BY e.variant;



-- =============================================================================
-- KPI 10: Executive Recommendation
-- Business Question:
-- Compare all major KPIs between the Control and Treatment groups.
-- =============================================================================

SELECT
    e.variant,
    COUNT(DISTINCT f.user_id) AS users,
    COUNT(*) AS total_events,
    ROUND(AVG(session_duration),2) AS avg_session_duration,
    ROUND(SUM(revenue),2) AS revenue,
    SUM(
        CASE
            WHEN event_name='task_completed'
            THEN 1
            ELSE 0
        END
    ) AS completed_tasks
FROM fact_events f
JOIN dim_experiments e
ON f.experiment_id = e.experiment_id
GROUP BY e.variant;