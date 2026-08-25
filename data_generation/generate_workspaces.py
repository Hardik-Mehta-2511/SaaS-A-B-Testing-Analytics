# ============================================================
# 1. WORKSPACE POPULATION SETUP
# ============================================================
# Generate workspace records that provide scale context for projects and user activity.
import random

from database import connection, cursor

NUMBER_OF_WORKSPACES = 500

query = """
INSERT INTO dim_workspaces (
    workspace_name,
    workspace_size
)
VALUES (%s, %s)
"""

workspace_sizes = ["Small", "Medium", "Large"]

weights = [70, 20, 10]

# Create the synthetic workspace population using the intended size distribution.
for i in range(1, NUMBER_OF_WORKSPACES + 1):

    workspace_name = f"Workspace {i}"

    workspace_size = random.choices(
        workspace_sizes,
        weights=weights
    )[0]

    cursor.execute(
        query,
        (
            workspace_name,
            workspace_size
        )
    )

connection.commit()

print(f"Inserted {NUMBER_OF_WORKSPACES} workspaces.")

cursor.close()
connection.close()