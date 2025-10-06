from flask import Flask, jsonify
import sqlite3

app = Flask(__name__)
DB_FILE = "vehicle_counts.db"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/vehicles", methods=["GET"])
def get_vehicles():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT track_id, class_name, confidence, vehicle_count, timestamp
        FROM vehicle_crossings
        ORDER BY id DESC
        LIMIT 100
    """)
    rows = cursor.fetchall()
    conn.close()
    data = [dict(row) for row in rows]
    return jsonify({"items": data})

@app.route("/total", methods=["GET"])
def get_total_counts():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT class_name, SUM(vehicle_count) AS total_count
        FROM vehicle_crossings
        GROUP BY class_name
    """)
    class_rows = cursor.fetchall()
    cursor.execute("""
        SELECT SUM(vehicle_count) AS overall_total
        FROM vehicle_crossings
    """)
    overall_total = cursor.fetchone()["overall_total"]
    conn.close()
    result = {
        "overall_total": overall_total if overall_total else 0,
        "per_class": [dict(row) for row in class_rows]
    }
    return jsonify(result)

@app.route("/time-series", methods=["GET"])
def get_time_series():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            strftime('%Y-%m-%d %H:%M', timestamp) AS timestamp,
            class_name,
            SUM(vehicle_count) AS vehicle_count,
            ROUND(AVG(confidence), 4) AS avg_confidence
        FROM vehicle_crossings
        GROUP BY timestamp, class_name
        ORDER BY timestamp ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    data = [
        {
            "timestamp": row["timestamp"],
            "class_name": row["class_name"],
            "vehicle_count": row["vehicle_count"],
            "avg_confidence": row["avg_confidence"]
        }
        for row in rows
    ]
    return jsonify({"items": data})

@app.route("/last-hour", methods=["GET"])
def get_last_hour_count():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT class_name, SUM(vehicle_count) AS count_last_hour
        FROM vehicle_crossings
        WHERE timestamp >= datetime('now', '-1 hour')
        GROUP BY class_name
    """)
    rows = cursor.fetchall()
    cursor.execute("""
        SELECT SUM(vehicle_count) AS total_last_hour
        FROM vehicle_crossings
        WHERE timestamp >= datetime('now', '-1 hour')
    """)
    total = cursor.fetchone()["total_last_hour"]
    conn.close()
    result = {
        "total_last_hour": total if total else 0,
        "per_class_last_hour": [dict(row) for row in rows]
    }
    return jsonify(result)

@app.route("/", methods=["GET"])
def index():
    return jsonify({"status": "ok", "message": "Vehicle Counting API is running"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5500, debug=True, use_reloader=False)
