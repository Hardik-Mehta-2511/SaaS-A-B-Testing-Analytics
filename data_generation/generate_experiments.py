# ============================================================
# 1. EXPERIMENT DESIGN SETUP
# ============================================================
# Define the synthetic AI feature experiment with equal Control and Treatment rollout.
from database import connection, cursor

experiments = [
    (
        "AI Smart Task Recommendations",
        "Control",
        50.00
    ),
    (
        "AI Smart Task Recommendations",
        "Treatment",
        50.00
    )
]

query = """
INSERT IGNORE INTO dim_experiments
(
    experiment_name,
    variant,
    rollout_percentage
)
VALUES (%s,%s,%s)
"""

# Persist the A/B test design so users and events can reference the group definitions.
cursor.executemany(query, experiments)

# Commit the experiment metadata before generating dependent records.
connection.commit()

print(f"Inserted {cursor.rowcount} experiments.")

cursor.close()
connection.close()