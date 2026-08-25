# Product A/B Testing Dashboard

This project generates synthetic SaaS product data and analyzes engagement,
funnel, revenue, and Control versus Treatment experiment metrics using MySQL.

## Local Database Configuration

The Python generators import `src/database.py` for the MySQL connection. This
file is intentionally ignored by Git because it contains local database
credentials and must be created separately on each machine.

1. Create `src/database.py` locally.
2. Configure the connection for the `product_telemetry` MySQL database.
3. Keep the password outside source control, preferably in an environment
	variable or another local secret store.
4. Never commit `src/database.py`, `.env` files, passwords, API keys, or other
	credentials.

Example connection pattern:

```python
import os

import mysql.connector

connection = mysql.connector.connect(
	 host=os.getenv("DB_HOST", "localhost"),
	 user=os.getenv("DB_USER"),
	 password=os.getenv("DB_PASSWORD"),
	 database=os.getenv("DB_NAME", "product_telemetry"),
)

cursor = connection.cursor()
```

Set the required local variables before running any generator. Do not place
real credentials in this README or in any tracked project file.

## Project Workflow

1. Load the dimension tables and experiment metadata from `src/`.
2. Generate the initial 10K user and event population.
3. Optionally extend the experiment to the 100K workflow.
4. Run the SQL analysis modules in `sql/` for user, engagement, funnel,
	A/B testing, revenue, and executive metrics.

The treatment effects in the synthetic data are modeling assumptions for
portfolio analysis, not real-world experimental findings.
