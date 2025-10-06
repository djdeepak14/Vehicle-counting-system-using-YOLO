import cv2
from ultralytics import YOLO
from collections import defaultdict
import sqlite3
import datetime



# -----------------------------
# YOLO Model Setup
# -----------------------------
model = YOLO('yolov8n.pt')
class_list = model.names



# -----------------------------
# Video Capture
# -----------------------------

cap = cv2.VideoCapture ('/Users/deepakkhanal/traffic/vedio.mp4')
line_Y_red = 1400

# -----------------------------
# Vehicle Tracking & Counting
# -----------------------------
class_count = defaultdict(int)  # per-class counts
crossed_ids = set()             # track already counted vehicles
custom_id_map = {}
next_custom_id = 1
total_vehicles = 0
cross_times = []  # store crossing timestamps for time-based analysis

# -----------------------------
# Database Setup
# -----------------------------
conn = sqlite3.connect("vehicle_counts.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS vehicle_crossings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    track_id INTEGER,
    class_name TEXT,
    confidence REAL,
    vehicle_count INTEGER,
    timestamp TEXT
)
''')
conn.commit()

# -----------------------------
# Main Loop
# -----------------------------
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # YOLO Tracking (only vehicles)
    results = model.track(frame, persist=True, classes=[1, 2, 3, 5, 6, 7])

    if results[0].boxes.data is not None:
        boxes = results[0].boxes.xyxy.cpu()
        tracks_ids = results[0].boxes.id.int().cpu().tolist()
        class_indices = results[0].boxes.cls.int().cpu().tolist()
        confidences = results[0].boxes.conf.cpu()

        # Draw counting line
        cv2.line(frame, (3700, line_Y_red), (690, line_Y_red), (0, 0, 255), 3)
        cv2.putText(frame, "Vehicle cross", (690, line_Y_red - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

        # Aggregate vehicles per class in this frame
        frame_counts = defaultdict(list)  # class_name -> list of confidences

        for box, track_id, class_idx, confidence in zip(boxes, tracks_ids, class_indices, confidences):
            if track_id not in custom_id_map:
                custom_id_map[track_id] = next_custom_id
                next_custom_id += 1
            custom_track_id = custom_id_map[track_id]

            x1, y1, x2, y2 = map(int, box)
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
            class_name = class_list[class_idx]
            confidence_val = float(confidence)
            confidence_display = f"{confidence_val*100:.2f}%"

            # Draw bounding box & info
            cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)
            cv2.putText(frame, f"ID:{custom_track_id} {class_name} {confidence_display}",
                        (x1, y1 - 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)

            # Count vehicle if crosses line
            if cy > line_Y_red and custom_track_id not in crossed_ids:
                crossed_ids.add(custom_track_id)
                class_count[class_name] += 1
                total_vehicles += 1
                cross_times.append(datetime.datetime.now())
                frame_counts[class_name].append(confidence_val)

        # Insert aggregated counts per class into database
        now = datetime.datetime.now().replace(second=0, microsecond=0).isoformat()  # round to minute
        for cls, conf_list in frame_counts.items():
            vehicle_count = len(conf_list)
            avg_conf = sum(conf_list) / vehicle_count
            cursor.execute('''
                INSERT INTO vehicle_crossings (track_id, class_name, confidence, vehicle_count, timestamp)
                VALUES (?, ?, ?, ?, ?)
            ''', (0, cls, avg_conf, vehicle_count, now))
        conn.commit()

        # Display live counts
        y_offset = 50
        for cls, cnt in class_count.items():
            cv2.putText(frame, f"{cls}: {cnt}", (30, y_offset),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            y_offset += 35

        cv2.putText(frame, f"TOTAL VEHICLES: {total_vehicles}", (30, y_offset + 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 255), 3)

        one_hour_ago = datetime.datetime.now() - datetime.timedelta(hours=1)
        vehicles_last_hour = sum(1 for t in cross_times if t > one_hour_ago)
        cv2.putText(frame, f"LAST 1 HOUR: {vehicles_last_hour}", (30, y_offset + 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 0), 3)

    cv2.imshow("YOLO Vehicle Counting", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
conn.close()
cv2.destroyAllWindows()
