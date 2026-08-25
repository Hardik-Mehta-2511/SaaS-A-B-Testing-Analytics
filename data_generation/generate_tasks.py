# ============================================================
# 1. TASK POPULATION SETUP
# ============================================================
# Generate task records to support productivity and task-completion analysis.
import random
from datetime import datetime, timedelta

from database import connection, cursor

NUMBER_OF_TASKS = 50000

priorities = ["Low", "Medium", "High"]
priority_weights = [50, 35, 15]

start_date = datetime(2025, 1, 1)
end_date = datetime(2027, 12, 31)

query = """
INSERT INTO dim_tasks (
    project_id,
    task_priority,
    due_date
)
VALUES (%s, %s, %s)
"""

# Create tasks with weighted priorities, project relationships, and synthetic due dates.
for _ in range(NUMBER_OF_TASKS):

    project_id = random.randint(1, 5000)

    priority = random.choices(
        priorities,
        weights=priority_weights
    )[0]

    due_date = start_date + timedelta(
        days=random.randint(0, (end_date - start_date).days)
    )

    cursor.execute(
        query,
        (
            project_id,
            priority,
            due_date.date()
        )
    )

connection.commit()

print(f"Inserted {NUMBER_OF_TASKS} tasks.")

cursor.close()
connection.close()