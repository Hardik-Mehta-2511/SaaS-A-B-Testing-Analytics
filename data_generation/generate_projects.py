# ============================================================
# 1. PROJECT POPULATION SETUP
# ============================================================
# Generate project records that provide realistic product context for user activity.
import random

from database import connection, cursor

NUMBER_OF_PROJECTS = 5000

query = """
INSERT INTO dim_projects (
    workspace_id,
    project_name,
    project_status
)
VALUES (%s, %s, %s)
"""

statuses = ["Active", "Archived"]

weights = [90, 10]

# Create the synthetic project population with workspace assignments and status mix.
for i in range(1, NUMBER_OF_PROJECTS + 1):

    workspace_id = random.randint(1, 500)

    project_name = f"Project {i}"

    project_status = random.choices(
        statuses,
        weights=weights
    )[0]

    cursor.execute(
        query,
        (
            workspace_id,
            project_name,
            project_status
        )
    )

connection.commit()

print(f"Inserted {NUMBER_OF_PROJECTS} projects.")

cursor.close()
connection.close()