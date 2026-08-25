# ============================================================
# 1. INITIAL EVENT DATA GENERATION
# ============================================================
# Create the initial experiment event dataset from reusable session patterns.
import random
import uuid
import json
from datetime import datetime, timedelta

from database import connection, cursor


def fetch_ids(table_name, id_column):
    # Load dimension IDs so generated events reference existing entities.
    cursor.execute(f"SELECT {id_column} FROM {table_name}")
    return [row[0] for row in cursor.fetchall()]



user_ids = fetch_ids("dim_users", "user_id")
device_ids = fetch_ids("dim_devices", "device_id")
country_ids = fetch_ids("dim_country", "country_id")
workspace_ids = fetch_ids("dim_workspaces", "workspace_id")
project_ids = fetch_ids("dim_projects", "project_id")
task_ids = fetch_ids("dim_tasks", "task_id")
experiment_ids = fetch_ids("dim_experiments", "experiment_id")



SESSION_TYPES = {

    "normal": [
# Generate the initial event volume used to evaluate the AI feature workflow.
        "login",
        "project_opened",
        "task_created",
        "task_completed",
        "logout"
    ],

    "ai_user": [
        "login",
        "project_opened",
        "ai_recommendation_shown",
        "ai_recommendation_accepted",
        "task_completed",
        "logout"
    ],

    "search_user": [
        "login",
        "search",
        "search",
        "project_opened",
        "logout"
    ],

    "premium_conversion": [
        "login",
        "subscription_started",
        "payment_success",
        "logout"
    ]
}



NUMBER_OF_SESSIONS = 18000



for _ in range(NUMBER_OF_SESSIONS):

# Choose a representative user journey and attach it to synthetic product context.
    session = random.choice(list(SESSION_TYPES.values()))

    session_id = str(uuid.uuid4())

    user_id = random.choice(user_ids)

    device_id = random.choice(device_ids)

    country_id = random.choice(country_ids)

    workspace_id = random.choice(workspace_ids)

    project_id = random.choice(project_ids)

    task_id = random.choice(task_ids)

    experiment_id = random.choice(experiment_ids)

    app_version = random.choice([
    "1.0.0",
    "1.1.0",
    "1.2.0",
    "2.0.0"
])

    start_time = datetime(2025,1,1) + timedelta(
        days=random.randint(0,1095),
        hours=random.randint(0,23),
        minutes=random.randint(0,59)
    )





for step, event in enumerate(session):

# Translate each journey step into a timestamped event with analytical properties.
    timestamp = start_time + timedelta(
        seconds=step * random.randint(20,90)
    )

    date_id = int(timestamp.strftime("%Y%m%d"))






properties = json.dumps({

    "screen": random.choice([
        "Dashboard",
        "Projects",
        "Tasks"
    ]),

    "clicked_ai": event == "ai_recommendation_accepted"

})





revenue = 0

# Revenue is simulated only for successful payment events.
if event == "payment_success":
    revenue = random.choice([29.99,49.99])



query = """
INSERT INTO fact_events (
    event_timestamp,
    user_id,
    session_id,
    event_name,
    experiment_id,
    workspace_id,
    project_id,
    task_id,
    device_id,
    country_id,
    app_version,
    date_id,
    event_properties,
    session_duration,
    revenue
)
VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
"""

session_duration = random.randint(60, 3600)

cursor.execute(
    query,
    (
        timestamp,
        user_id,
        session_id,
        event,
        experiment_id,
        workspace_id,
        project_id,
        task_id,
        device_id,
        country_id,
        app_version,
        date_id,
        properties,
        session_duration,
        revenue
    )
)

# Persist the generated events for downstream engagement, funnel, and A/B analysis.
connection.commit()

print("Events generated successfully!")

cursor.close()
connection.close()