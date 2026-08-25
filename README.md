# SaaS A/B Testing Project

A synthetic analytics project designed to model a SaaS product experiment for a portfolio-ready A/B testing walkthrough. The project generates realistic product telemetry, creates a Control vs. Treatment experiment structure, and analyzes user behavior, engagement, funnel conversion, and revenue through SQL-based queries.

This project is intentionally built around synthetic data rather than real customer data, which makes it useful for demonstrating data engineering, experimentation logic, and SQL analytics in a portfolio environment.

## Project Overview

1. Create `database.py` locally.
2. Configure the connection for the `product_telemetry` MySQL database.
3. Keep the password outside source control, preferably in an environment
	variable or another local secret store.
4. Never commit `src/database.py`, `.env` files, passwords, API keys, or other
	credentials.

- Data generation scripts for a synthetic SaaS product dataset
- A MySQL-based dimensional data model for users, projects, events, experiments, and dates
- SQL analysis modules covering acquisition, engagement, funnel, experimentation, revenue, and executive KPIs

The synthetic experiment models a product feature rollout, where users are assigned to a Control or Treatment group and behavioral patterns are generated to simulate the effect of a new AI-powered feature.

## What This Project Does

- Creates a synthetic user base and experiment assignment structure
- Generates product events such as logins, task creation, project interaction, AI recommendations, and payments
- Builds a dimensional data model with users, workspaces, projects, tasks, devices, countries, and dates
- Produces a simulated A/B test comparing performance of the Control and Treatment variants
- Evaluates the experiment using SQL KPIs for:
  - user metrics
  - engagement metrics
  - funnel conversion
  - A/B test comparison
  - revenue analysis
  - executive summary reporting

## Repository Structure

```text
product_ab_testing_dashboard/
├── .gitignore
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   └── processed/
├── dashboard/
├── data_generation/
│   ├── main.py
│   ├── generate_users.py
│   ├── generate_users_100k.py
│   ├── generate_events_v1.py
│   ├── generate_events_100k.py
│   ├── generate_experiments.py
│   ├── generate_projects.py
│   ├── generate_tasks.py
│   ├── generate_workspaces.py
│   ├── generate_devices.py
│   ├── generate_countries.py
│   ├── generate_date_dimension.py
│   └── ...
├── sql/
│   ├── 01_user_metrics.sql
│   ├── 02_engagement_metrics.sql
│   ├── 03_funnel_analysis.sql
│   ├── 04_ab_testing.sql
│   ├── 05_revenue_metrics.sql
│   ├── 06_executive_dashboard.sql
│   └── A_B.sql
└── .gitignore
```

## Data Generation Workflow

The project generates a synthetic product dataset in stages:

1. Setup and configuration
2. Synthetic user population creation
3. Assignment to Control or Treatment groups
4. Behavioral and demographic attribute generation
5. Outcome KPI generation
6. Simulated treatment effects for the AI feature experiment
7. Final dataset assembly for analysis
8. Validation and export to MySQL

The treatment effect is intentionally simulated and should be interpreted as a design assumption for the dataset, not as a real-world finding.

## Data Model

The project is designed around a MySQL data warehouse structure with star-schema-like dimensions and fact tables. The main analytical objects include:

- dim_users
- dim_experiments
- dim_workspaces
- dim_projects
- dim_tasks
- dim_devices
- dim_country
- dim_date
- fact_events

This makes it possible to do segmentation, cohort analysis, experiment comparison, funnel analysis, and revenue attribution in SQL.

## SQL Analysis Modules

The SQL folder includes six analysis modules:

- 01_user_metrics.sql — user counts, acquisition channels, plan mix, experiment split, and early user distribution analysis
- 02_engagement_metrics.sql — activity, session behavior, AI feature usage, and device trends
- 03_funnel_analysis.sql — conversion funnel by stage from login to payment
- 04_ab_testing.sql — Control vs Treatment comparisons across engagement and monetization KPIs
- 05_revenue_metrics.sql — revenue, ARPU, ARPPU, plan contribution, and channel performance
- 06_executive_dashboard.sql — high-level summary metrics for stakeholder reporting

## Local Setup

### Prerequisites

- Python 3.x
- MySQL database server
- Access to a local or remote MySQL instance
- Optional: a local virtual environment

### Create the database connection

This project expects a local database connection module for MySQL. Keep credentials local and do not commit them.

Example pattern:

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

The repository includes a Git ignore configuration for local secrets and generated artifacts, but the actual database credentials should still be stored outside the project directory when possible.

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the data generation scripts

Generate the dimensional tables first, then the event datasets:

```bash
python data_generation/generate_countries.py
python data_generation/generate_devices.py
python data_generation/generate_experiments.py
python data_generation/generate_workspaces.py
python data_generation/generate_projects.py
python data_generation/generate_tasks.py
python data_generation/generate_users.py
python data_generation/generate_events_v1.py
```

For the extended 100K dataset:

```bash
python data_generation/generate_users_100k.py
python data_generation/generate_events_100k.py
```

### Run the SQL analyses

Import the SQL files into MySQL and execute them in sequence to explore:

- acquisition and user behavior
- product engagement and AI adoption
- conversion funnel performance
- experiment uplift and revenue differences
- executive reporting

## Important Notes

- The synthetic data is designed for analysis and portfolio storytelling.
- The Treatment effect is simulated to demonstrate experiment logic and should not be treated as a real business conclusion.
- This project is best used for demonstrating data modeling, experimentation design, and SQL analytics workflows rather than as a production analytics system.

## Use Case

This project is useful for showcasing:

- synthetic data generation
- A/B testing setup and experiment design
- SQL-driven business analytics
- stakeholder-ready reporting
- end-to-end analytics project structure for a data portfolio

## License

This project is for educational and portfolio purposes. Use it as a template or inspiration for your own data and analytics work.

