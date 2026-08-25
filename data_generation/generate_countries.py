# ============================================================
# 1. COUNTRY DIMENSION SETUP
# ============================================================
# Provide stable country and region labels for geographic analysis of product activity.
from database import connection, cursor

countries = [
    ("United States", "North America"),
    ("Canada", "North America"),
    ("Mexico", "North America"),
    ("Brazil", "South America"),
    ("Argentina", "South America"),
    ("United Kingdom", "Europe"),
    ("Germany", "Europe"),
    ("France", "Europe"),
    ("Spain", "Europe"),
    ("Italy", "Europe"),
    ("Netherlands", "Europe"),
    ("Sweden", "Europe"),
    ("Norway", "Europe"),
    ("India", "Asia"),
    ("China", "Asia"),
    ("Japan", "Asia"),
    ("South Korea", "Asia"),
    ("Singapore", "Asia"),
    ("Australia", "Oceania"),
    ("New Zealand", "Oceania"),
    ("South Africa", "Africa"),
    ("Nigeria", "Africa"),
    ("Egypt", "Africa"),
    ("United Arab Emirates", "Middle East"),
    ("Saudi Arabia", "Middle East")
]

query = """
INSERT IGNORE INTO dim_country
(country_name, region)
VALUES (%s, %s)
"""

# Load the reference values in bulk; INSERT IGNORE keeps repeated setup runs idempotent.
cursor.executemany(query, countries)

# Commit the dimension records for use by downstream event and regional metrics.
connection.commit()

print(f"Inserted {cursor.rowcount} countries.")

cursor.close()
connection.close()