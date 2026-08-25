# ============================================================
# 1. DATE DIMENSION SETUP
# ============================================================
# Build the calendar used to group events consistently by day, month, quarter, and year.
from datetime import datetime, timedelta

from database import connection, cursor

start_date = datetime(2025, 1, 1)
end_date = datetime(2027, 12, 31)

# Generate one analytical calendar row for every date covered by the synthetic experiment.
current_date = start_date

while current_date <= end_date:

    date_id = int(current_date.strftime("%Y%m%d"))

    full_date = current_date.strftime("%Y-%m-%d")

    day_of_week = current_date.strftime("%A")

    month_name = current_date.strftime("%B")

    month_number = current_date.month

    quarter_number = (current_date.month - 1) // 3 + 1

    year_number = current_date.year

    is_weekend = current_date.weekday() >= 5

# Store derived calendar attributes so event queries can use a shared date dimension.
    cursor.execute("""
        INSERT INTO dim_date (
            date_id,
            full_date,
            day_of_week,
            month_name,
            month_number,
            quarter_number,
            year_number,
            is_weekend
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        date_id,
        full_date,
        day_of_week,
        month_name,
        month_number,
        quarter_number,
        year_number,
        is_weekend
    ))

    current_date += timedelta(days=1)

connection.commit()

print("Date dimension loaded successfully!")

cursor.close()
connection.close()