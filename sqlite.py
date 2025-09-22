import sqlite3

# Connect to SQLite database
conn = sqlite3.connect("vehicle_counts.db")
cursor = conn.cursor()

# Fetch data aggregated per minute per vehicle class
cursor.execute('''
    SELECT 
        strftime('%Y-%m-%d %H:%M', timestamp) AS time,
        class_name,
        SUM(vehicle_count) AS value
    FROM vehicle_crossings
    GROUP BY time, class_name
    ORDER BY time ASC
''')

rows = cursor.fetchall()

# Print in a Grafana-friendly format
for row in rows:
    print(f"time: {row[0]}, vehicle_class: {row[1]}, vehicle_count: {row[2]}")

conn.close()
