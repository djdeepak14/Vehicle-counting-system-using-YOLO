from flask import Flask, jsonify, make_response
import sqlite3

app = Flask(__name__)
DB_FILE = "vehicle_counts.db"

# -----------------------------
# Database connection helper
# -----------------------------
def get_db_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # Return dict-like rows
    return conn

# -----------------------------
# API: Raw vehicle records
# -----------------------------
@app.route("/vehicles", methods=["GET"])
def get_vehicles():
    """Return recent vehicle records from database (raw fields)."""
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

    response = make_response(jsonify(data))
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# -----------------------------
# API: Grafana-friendly total counts
# -----------------------------
@app.route("/grafana", methods=["GET"])
def get_grafana_data():
    """
    Return total vehicle counts per class for Grafana bar chart.
    Format: [{"metric": "car", "value": 123}, ...]
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT class_name, SUM(vehicle_count) AS total
        FROM vehicle_crossings
        GROUP BY class_name
    """)
    rows = cursor.fetchall()
    conn.close()

    data = [{"metric": row["class_name"], "value": row["total"]} for row in rows]

    return jsonify(data)

# -----------------------------
# Root: Health check
# -----------------------------
@app.route("/", methods=["GET"])
def index():
    return jsonify({"status": "ok", "message": "Vehicle Counting API running"})

# -----------------------------
# Run Flask server
# -----------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5500, debug=True, use_reloader=False)
