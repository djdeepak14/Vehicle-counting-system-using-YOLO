import cv2
from ultralytics import YOLO
from collections import defaultdict
import sqlite3
import datetime


# YOLO Model Setup

model = YOLO('yolo11n.pt')
class_list = model.names
print("Vehicle Classes:", class_list)

# -----------------------------
# Video Capture
# -----------------------------
cap = cv2.VideoCapture('/Users/deepakkhanal/traffic/vedio.mp4')
line_Y_red = 1400

# -----------------------------
# Vehicle Tracking & Counting
# -----------------------------
class_count = defaultdict(int)  # running total in memory
crossed_ids = set()             # track already counted vehicles

custom_id_map = {}
next_custom_id = 1

# -----------------------------
# Database Setup
# -----------------------------
conn = sqlite3.connect("vehicle_counts.db", check_same_thread=False)
cursor = conn.cursor()

# Create table if not exists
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
        cv2.putText(frame, "Vehicle cross", (690, line_Y_red - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

        for box, track_id, class_idx, confidence in zip(boxes, tracks_ids, class_indices, confidences):
            # Map YOLO ID to custom ID
            if track_id not in custom_id_map:
                custom_id_map[track_id] = next_custom_id
                next_custom_id += 1
            custom_track_id = custom_id_map[track_id]

            # Bounding box center
            x1, y1, x2, y2 = map(int, box)
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
            class_name = class_list[class_idx]
            confidence_val = float(confidence)
            confidence_display = f"{confidence_val*100:.2f}%"

            # Draw info
            cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)
            cv2.putText(frame, f"ID:{custom_track_id} {class_name} {confidence_display}", (x1, y1 - 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)

            # Count vehicle if crosses line
            if cy > line_Y_red and custom_track_id not in crossed_ids:
                crossed_ids.add(custom_track_id)
                class_count[class_name] += 1

                # Insert into DB
                timestamp = datetime.datetime.now().isoformat()
                cursor.execute('''
                    INSERT INTO vehicle_crossings (track_id, class_name, confidence, vehicle_count, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                ''', (custom_track_id, class_name, confidence_val, 1, timestamp))
                conn.commit()

        # Display live counts
        y_offset = 50
        for cls, cnt in class_count.items():
            cv2.putText(frame, f"{cls}: {cnt}", (30, y_offset),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            y_offset += 30

    cv2.imshow("YOLO Vehicle Counting", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# -----------------------------
# Cleanup
# -----------------------------
cap.release()
conn.close()
cv2.destroyAllWindows()
