# ============================================================
# 1. SCALED USER DATASET SETUP
# ============================================================
# Extend the initial experiment population to increase sample size for analysis.
import random
from datetime import date, timedelta

from database import connection, cursor


SEED = 20250819
EXISTING_USER_MAX = 10000
TARGET_USER_MAX = 100000
BATCH_SIZE = 5000


# Resolve the Control and Treatment IDs so new users follow the existing experiment design.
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


def fetch_weighted_values(column_name):
    # Reuse observed 10K distributions so scaling does not introduce a new mix of attributes.
    if column_name not in {"subscription_plan", "acquisition_channel"}:
        raise ValueError(f"Unsupported distribution column: {column_name}")

    cursor.execute(f"""
        SELECT {column_name}, COUNT(*)
        FROM dim_users
        WHERE user_id BETWEEN 1 AND %s
        GROUP BY {column_name}
        ORDER BY {column_name}
    """, (EXISTING_USER_MAX,))

    rows = cursor.fetchall()
    if not rows:
        raise RuntimeError(f"No existing values found for {column_name}")

    return [row[0] for row in rows], [row[1] for row in rows]


def fetch_existing_signup_dates():
    # Reuse initial signup dates to keep the scaled population aligned to the experiment period.
    cursor.execute("""
        SELECT signup_date
        FROM dim_users
        WHERE user_id BETWEEN 1 AND %s
          AND signup_date IS NOT NULL
        ORDER BY user_id
    """, (EXISTING_USER_MAX,))

    signup_dates = [row[0] for row in cursor.fetchall()]
    if not signup_dates:
        raise RuntimeError("No existing signup dates found")
    return signup_dates


def main():
    # A fixed seed makes the 100K extension reproducible for portfolio analysis.
    random_generator = random.Random(SEED)
    experiment_ids = fetch_experiment_ids()

    cursor.execute("""
        SELECT COUNT(*)
        FROM dim_users
        WHERE user_id BETWEEN %s AND %s
    """, (EXISTING_USER_MAX + 1, TARGET_USER_MAX))
    existing_target_users = cursor.fetchone()[0]
    # Prevent duplicate generation in the target ID range.
    if existing_target_users:
        raise RuntimeError(
            f"Refusing to run: {existing_target_users} users already exist in the target ID range"
        )

    subscription_values, subscription_weights = fetch_weighted_values(
        "subscription_plan"
    )
    acquisition_values, acquisition_weights = fetch_weighted_values(
        "acquisition_channel"
    )
    signup_dates = fetch_existing_signup_dates()

    new_user_ids = list(range(EXISTING_USER_MAX + 1, TARGET_USER_MAX + 1))
    random_generator.shuffle(new_user_ids)
    control_count = len(new_user_ids) // 2
    control_ids = set(new_user_ids[:control_count])

# Generate users 10,001-100,000 with matched distributions and an even A/B split.
    rows = []
    for user_id in new_user_ids:
        signup_date = random_generator.choice(signup_dates)
        subscription_plan = random_generator.choices(
            subscription_values,
            weights=subscription_weights,
            k=1,
        )[0]
        acquisition_channel = random_generator.choices(
            acquisition_values,
            weights=acquisition_weights,
            k=1,
        )[0]
        variant = "Control" if user_id in control_ids else "Treatment"

        rows.append((
            user_id,
            signup_date,
            subscription_plan,
            acquisition_channel,
            experiment_ids[variant],
        ))

        if len(rows) >= BATCH_SIZE:
            # Batch inserts reduce database overhead while preserving the generated records.
            cursor.executemany("""
                INSERT INTO dim_users (
                    user_id,
                    signup_date,
                    subscription_plan,
                    acquisition_channel,
                    experiment_id
                )
                VALUES (%s, %s, %s, %s, %s)
            """, rows)
            rows.clear()

    if rows:
        cursor.executemany("""
            INSERT INTO dim_users (
                user_id,
                signup_date,
                subscription_plan,
                acquisition_channel,
                experiment_id
            )
            VALUES (%s, %s, %s, %s, %s)
        """, rows)

    connection.commit()
    print(f"Inserted {TARGET_USER_MAX - EXISTING_USER_MAX} users.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()
