# ============================================================
# 1. DEVICE DIMENSION SETUP
# ============================================================
# Define the device, operating-system, and browser combinations used for segmentation.
from database import connection, cursor

devices = [
    ("Desktop", "Windows", "Chrome"),
    ("Desktop", "Windows", "Edge"),
    ("Desktop", "macOS", "Safari"),
    ("Desktop", "macOS", "Chrome"),
    ("Desktop", "Linux", "Firefox"),

    ("Mobile", "Android", "Chrome"),
    ("Mobile", "Android", "Samsung Internet"),
    ("Mobile", "iOS", "Safari"),
    ("Mobile", "iOS", "Chrome"),

    ("Tablet", "iPadOS", "Safari"),
    ("Tablet", "Android", "Chrome"),
]

query = """
INSERT IGNORE INTO dim_devices
(device_type, operating_system, browser)
VALUES (%s, %s, %s)
"""

# Load device reference data in bulk for efficient reuse by generated events.
cursor.executemany(query, devices)

# Commit the dimension records for downstream device-usage analysis.
connection.commit()

print(f"Inserted {cursor.rowcount} device records.")

cursor.close()
connection.close()