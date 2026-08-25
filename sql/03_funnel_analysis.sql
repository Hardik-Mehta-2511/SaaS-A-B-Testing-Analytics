-- Funnel Analysis

-- Trace unique users through the product journey to identify conversion and drop-off.

/*
===============================================================================
Project : Digital Product Telemetry & A/B Testing Analytics
Module  : 03 - Funnel Analysis
Database: product_telemetry

Objective:
Analyze user journey, conversion rates, and drop-off points
throughout the product funnel.

Author: Hardik Mehta
===============================================================================
*/


-- =============================================================================
-- KPI 1: Login Users
-- Business Question:
-- How many unique users logged into the application?
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS login_users
FROM fact_events
WHERE event_name = 'login';



-- =============================================================================
-- KPI 2: Users Who Opened a Project
-- Business Question:
-- How many users opened at least one project?
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS project_users
FROM fact_events
WHERE event_name = 'project_opened';



-- =============================================================================
-- KPI 3: Users Who Created a Task
-- Business Question:
-- How many users created at least one task?
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS task_created_users
FROM fact_events
WHERE event_name = 'task_created';



-- =============================================================================
-- KPI 4: Users Who Completed a Task
-- Business Question:
-- How many users completed a task?
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS task_completed_users
FROM fact_events
WHERE event_name = 'task_completed';



-- =============================================================================
-- KPI 5: Users Who Started a Subscription
-- Business Question:
-- How many users started a subscription?
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS subscription_users
FROM fact_events
WHERE event_name = 'subscription_started';



-- =============================================================================
-- KPI 6: Paying Users
-- Business Question:
-- How many users completed a payment?
-- =============================================================================

SELECT
    COUNT(DISTINCT user_id) AS paying_users
FROM fact_events
WHERE event_name = 'payment_success';



-- =============================================================================
-- KPI 7: Overall Funnel Summary
-- Business Question:
-- How many users reached each funnel stage?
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
-- KPI 8: Login to Project Conversion
-- Business Question:
-- What percentage of logged-in users opened a project?
-- =============================================================================

SELECT
ROUND(
(
COUNT(DISTINCT CASE
WHEN event_name='project_opened'
THEN user_id
END)

*100.0/

COUNT(DISTINCT CASE
WHEN event_name='login'
THEN user_id
END)

),2) AS login_to_project_conversion
FROM fact_events;



-- =============================================================================
-- KPI 9: Task Completion Rate
-- Business Question:
-- What percentage of users who created a task completed it?
-- =============================================================================

SELECT
ROUND(
(
COUNT(DISTINCT CASE
WHEN event_name='task_completed'
THEN user_id
END)

*100.0/

COUNT(DISTINCT CASE
WHEN event_name='task_created'
THEN user_id
END)

),2) AS task_completion_rate
FROM fact_events;



-- =============================================================================
-- KPI 10: Premium Conversion Rate
-- Business Question:
-- What percentage of logged-in users became paying customers?
-- =============================================================================

SELECT
ROUND(
(
COUNT(DISTINCT CASE
WHEN event_name='payment_success'
THEN user_id
END)

*100.0/

COUNT(DISTINCT CASE
WHEN event_name='login'
THEN user_id
END)

),2) AS premium_conversion_rate
FROM fact_events;