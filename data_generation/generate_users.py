# ============================================================
# 1. SETUP
# ============================================================
# Import the standard-library tools used to create dates and random attributes.
import random
from datetime import datetime, timedelta

from database import connection, cursor

# The user count controls the size of the synthetic population loaded below.
# This script does not set a random seed, so it does not explicitly configure reproducibility.
NUMBER_OF_USERS = 10000

subscription_plans = ["Free", "Premium"]

acquisition_channels = [
    "Organic",
    "Google Ads",
    "LinkedIn",
    "Facebook",
    "Referral",
    "YouTube"
]

start_date = datetime(2025, 1, 1)
end_date = datetime(2027, 12, 31)

# Define the database insert used to store each generated user's attributes as one record.
query = """
INSERT INTO dim_users (
    user_id,
    signup_date,
    subscription_plan,
    acquisition_channel,
    experiment_id
)
VALUES (%s, %s, %s, %s, %s)
"""

# ============================================================
# 2. USER POPULATION
# ============================================================
# Create the synthetic SaaS user population and generate one record per user.
for user_id in range(1, NUMBER_OF_USERS + 1):

# ============================================================
# 3. EXPERIMENT ASSIGNMENT
# ============================================================
# Randomly place users into the two A/B test groups represented by experiment IDs 1 and 2.

# ============================================================
# 4. USER / BEHAVIOR ATTRIBUTES
# ============================================================
# Generate signup timing, subscription plan, and acquisition channel for each user.
    signup_date = start_date + timedelta(
        days=random.randint(0, (end_date - start_date).days)
    )

    subscription = random.choices(
        subscription_plans,
        weights=[85, 15]
    )[0]

    acquisition_channel = random.choice(acquisition_channels)

# Assign the user to the A/B test after generating the baseline user attributes.
    experiment_id = random.choice([1, 2])

# ============================================================
# 5. DATASET ASSEMBLY
# ============================================================
# Persist the generated attributes and experiment assignment as one dimension-table row.
    cursor.execute(
    query,
    (
        user_id,
        signup_date.date(),
        subscription,
        acquisition_channel,
        experiment_id
    )
)

# ============================================================
# 6. EXPORT / PERSISTENCE
# ============================================================
# Commit all 10K generated records so they remain available for downstream analysis.
connection.commit()

print(f"Inserted {NUMBER_OF_USERS} users.")

cursor.close()
connection.close()