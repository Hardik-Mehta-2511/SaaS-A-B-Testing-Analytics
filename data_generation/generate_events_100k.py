# ============================================================
# 1. SCALED EVENT DATASET SETUP
# ============================================================
# Generate events for the added 100K-scale population using explicit experiment assumptions.
import bisect
import json
import random
import uuid
from datetime import datetime, time, timedelta

from database import connection, cursor


SEED = 20250820
EXISTING_USER_MAX = 10000
TARGET_USER_MAX = 100000
BATCH_SIZE = 5000
APP_VERSIONS = ["1.0.0", "1.1.0", "1.2.0", "2.0.0"]
SCREENS = ["Dashboard", "Projects", "Tasks"]

AI_SHOWN_PROBABILITY = 0.32
AI_ACCEPTANCE_PROBABILITY = 0.42
BASE_TASK_COMPLETION_PROBABILITY = 0.55
ACCEPTED_AI_COMPLETION_LIFT = 0.06
BASE_FREE_CONVERSION_PROBABILITY = 0.018
ACCEPTED_AI_CONVERSION_LIFT = 0.008

SESSION_COUNT_OPTIONS = [1, 1, 1, 2, 2, 2, 3, 3, 4, 5, 6]


# Confirm that the database contains exactly one Control and one Treatment experiment.
def fetch_experiment_ids():
    cursor.execute("""
        SELECT experiment_id, variant
        FROM dim_experiments
        WHERE variant IN ('Control', 'Treatment')
        ORDER BY experiment_id
    """)

    experiment_ids = {}
    for row in cursor.fetchall():
        variant = row[1]
        if variant in experiment_ids:
            raise RuntimeError(f"Multiple {variant} experiments found")
        experiment_ids[variant] = row[0]

    if set(experiment_ids) != {"Control", "Treatment"}:
        raise RuntimeError("Both Control and Treatment experiments are required")

    return experiment_ids


def fetch_new_users():
    # Load only the users added by the 100K extension and verify the expected ID range.
    cursor.execute("""
        SELECT user_id, signup_date, subscription_plan, experiment_id
        FROM dim_users
        WHERE user_id BETWEEN %s AND %s
        ORDER BY user_id
    """, (EXISTING_USER_MAX + 1, TARGET_USER_MAX))
    users = cursor.fetchall()

    expected_count = TARGET_USER_MAX - EXISTING_USER_MAX
    expected_ids = range(EXISTING_USER_MAX + 1, TARGET_USER_MAX + 1)
    actual_ids = [row[0] for row in users]
    if len(users) != expected_count or actual_ids != list(expected_ids):
        raise RuntimeError(
            "The new-user range is incomplete; run generate_users_100k.py first"
        )

    return users


def fetch_ids(table_name, column_name):
    # Restrict lookups to approved dimensions used to enrich generated events.
    allowed_tables = {
        "dim_devices": "device_id",
        "dim_country": "country_id",
    }
    if allowed_tables.get(table_name) != column_name:
        raise ValueError("Unsupported dimension lookup")

    cursor.execute(f"SELECT {column_name} FROM {table_name}")
    ids = [row[0] for row in cursor.fetchall()]
    if not ids:
        raise RuntimeError(f"{table_name} is empty")
    return ids


def fetch_projects_and_tasks():
    # Build valid project and task relationships for realistic session context.
    cursor.execute("""
        SELECT project_id, workspace_id
        FROM dim_projects
        WHERE workspace_id IS NOT NULL
        ORDER BY project_id
    """)
    projects = cursor.fetchall()
    if not projects:
        raise RuntimeError("No projects with valid workspaces found")

    cursor.execute("""
        SELECT task_id, project_id
        FROM dim_tasks
        WHERE project_id IS NOT NULL
        ORDER BY task_id
    """)
    tasks_by_project = {}
    for task_id, project_id in cursor.fetchall():
        tasks_by_project.setdefault(project_id, []).append(task_id)

    return projects, tasks_by_project


def fetch_dates():
    # Load the shared date dimension covering the synthetic experiment period.
    cursor.execute("""
        SELECT date_id, full_date
        FROM dim_date
        WHERE full_date BETWEEN '2025-01-01' AND '2027-12-31'
        ORDER BY full_date
    """)
    dates = cursor.fetchall()
    if not dates:
        raise RuntimeError("No valid dates found in dim_date")
    return dates


def as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str):
        return datetime.strptime(value, "%Y-%m-%d").date()
    return value


def build_session_events(user, variant, random_generator, project_id, task_id):
    # Simulate a product journey; these probabilities are assumptions, not real findings.
    _, _, subscription_plan, _ = user
    events = ["login"]

    if random_generator.random() < 0.22:
        events.append("search")

    events.append("project_opened")

    accepted_ai = False
    if variant == "Treatment" and random_generator.random() < AI_SHOWN_PROBABILITY:
        # The Treatment branch models exposure to the synthetic AI recommendation feature.
        events.append("ai_recommendation_shown")
        accepted_ai = random_generator.random() < AI_ACCEPTANCE_PROBABILITY
        if accepted_ai:
            events.append("ai_recommendation_accepted")

    if random_generator.random() < 0.55:
        events.append("task_created")
        completion_probability = BASE_TASK_COMPLETION_PROBABILITY
        if accepted_ai:
            completion_probability += ACCEPTED_AI_COMPLETION_LIFT
        if random_generator.random() < completion_probability:
            events.append("task_completed")

    if subscription_plan == "Free":
        conversion_probability = BASE_FREE_CONVERSION_PROBABILITY
        if accepted_ai:
            conversion_probability += ACCEPTED_AI_CONVERSION_LIFT
        if random_generator.random() < conversion_probability:
            events.append("subscription_started")
            if random_generator.random() < 0.92:
                events.append("payment_success")

    events.append("logout")
    return events


def main():
    # Use a fixed seed so the scaled event population can be regenerated consistently.
    random_generator = random.Random(SEED)
    experiment_ids = fetch_experiment_ids()
    users = fetch_new_users()

    cursor.execute("""
        SELECT COUNT(*)
        FROM fact_events
        WHERE user_id BETWEEN %s AND %s
    """, (EXISTING_USER_MAX + 1, TARGET_USER_MAX))
    existing_new_user_events = cursor.fetchone()[0]
    # Avoid duplicating events if this 100K generation step has already run.
    if existing_new_user_events:
        raise RuntimeError(
            f"Refusing to run: {existing_new_user_events} events already exist for new users"
        )

    device_ids = fetch_ids("dim_devices", "device_id")
    country_ids = fetch_ids("dim_country", "country_id")
    projects, tasks_by_project = fetch_projects_and_tasks()
    dates = fetch_dates()
    date_values = [as_date(row[1]) for row in dates]

    rows = []
    total_sessions = 0
    total_events = 0

# Generate sessions for the new users and retain their assigned experiment variants.
    for user in users:
        user_id, signup_date, _, experiment_id = user
        if experiment_id == experiment_ids["Control"]:
            variant = "Control"
        elif experiment_id == experiment_ids["Treatment"]:
            variant = "Treatment"
        else:
            raise RuntimeError(f"User {user_id} has an unknown experiment ID")

        signup_date = as_date(signup_date)
        first_date_index = bisect.bisect_left(date_values, signup_date)
        if first_date_index == len(dates):
            raise RuntimeError(f"User {user_id} signed up after the date dimension")

        session_count = random_generator.choice(SESSION_COUNT_OPTIONS)
        for session_number in range(session_count):
            project_id, workspace_id = random_generator.choice(projects)
            project_tasks = tasks_by_project.get(project_id, [])
            task_id = random_generator.choice(project_tasks) if project_tasks else None
            session_id = str(uuid.UUID(int=random_generator.getrandbits(128)))
            date_index = random_generator.randint(first_date_index, len(dates) - 1)
            date_id = dates[date_index][0]
            start_time = datetime.combine(
                date_values[date_index],
                time(
                    hour=random_generator.randint(0, 22),
                    minute=random_generator.randint(0, 59),
                    second=random_generator.randint(0, 59),
                ),
            )
            session_duration = random_generator.randint(60, 3600)
            session_events = build_session_events(
                user,
                variant,
                random_generator,
                project_id,
                task_id,
            )
            total_sessions += 1

            for step, event_name in enumerate(session_events):
                # Convert each simulated journey step into an event row for KPI analysis.
                timestamp = start_time + timedelta(
                    seconds=step * random_generator.randint(30, 120)
                )
                is_ai_acceptance = event_name == "ai_recommendation_accepted"
                revenue = (
                    random_generator.choice([29.99, 49.99])
                    if event_name == "payment_success"
                    else 0.00
                )
                event_value = 1.00 if event_name == "task_completed" else None
                properties = json.dumps({
                    "screen": random_generator.choice(SCREENS),
                    "clicked_ai": is_ai_acceptance,
                    "variant": variant,
                })

                rows.append((
                    timestamp,
                    user_id,
                    session_id,
                    event_name,
                    workspace_id,
                    project_id,
                    task_id,
                    random_generator.choice(device_ids),
                    random_generator.choice(country_ids),
                    random_generator.choice(APP_VERSIONS),
                    event_value,
                    date_id,
                    experiment_id,
                    properties,
                    session_duration,
                    revenue,
                ))
                total_events += 1

                if len(rows) >= BATCH_SIZE:
                    # Flush events in batches for scalable database loading.
                    cursor.executemany("""
                        INSERT INTO fact_events (
                            event_timestamp,
                            user_id,
                            session_id,
                            event_name,
                            workspace_id,
                            project_id,
                            task_id,
                            device_id,
                            country_id,
                            app_version,
                            event_value,
                            date_id,
                            experiment_id,
                            event_properties,
                            session_duration,
                            revenue
                        )
                        VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s, %s, %s, %s
                        )
                    """, rows)
                    connection.commit()
                    rows.clear()

    if rows:
        # Insert the final partial batch after the main generation loop.
        cursor.executemany("""
            INSERT INTO fact_events (
                event_timestamp,
                user_id,
                session_id,
                event_name,
                workspace_id,
                project_id,
                task_id,
                device_id,
                country_id,
                app_version,
                event_value,
                date_id,
                experiment_id,
                event_properties,
                session_duration,
                revenue
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s
            )
        """, rows)
        connection.commit()

    print(f"Inserted approximately {total_sessions} sessions and {total_events} events.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()
