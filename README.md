# 🚗 Vehicle Counting System using YOLO

<p align="center">
  Real‑time vehicle detection and counting using Python, OpenCV & YOLOv4 — perfect for traffic analysis & smart city applications.
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/djdeepak14/Vehicle-counting-system-using-YOLO/main/demo.gif" alt="Vehicle Counting Demo" width="700">
</p>

---

## 📌 Project Overview

This project uses **YOLOv4** (You Only Look Once) for vehicle detection and counting in real‑time video feeds.

It can:
- Detect vehicles (cars, trucks, buses, motorbikes, etc.)
- Count vehicles across a defined line
- Log counts to CSV
- Draw bounding boxes with labels & confidence scores

It’s excellent for **traffic monitoring, smart city analytics, road usage studies, and real‑time dashboards.**

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| 🐍 Python | Core programming language |
| 📸 OpenCV | Video processing & visualization |
| 🧠 YOLOv4 | Real‑time object detection model |
| ☁ NumPy | Array & image handling |
| 🗂 CSV | Saving vehicle count logs |

---

## 🚀 Features

✔ Real‑time detection and counting  
✔ Line crossing counter  
✔ Bounding boxes with class labels & confidence  
✔ Saves count logs to `.csv` file  
✔ Works with webcam or video file input  
✔ Easy to extend and integrate

---

## 📂 Project Structure

```text
Vehicle‑counting‑system‑using‑YOLO/
│
├── config/                     # Configuration files
│   ├── yolov4.cfg              # YOLOv4 model config
│   ├── yolov4.weights          # Trained YOLOv4 weights
│   └── obj.names               # Classes (vehicle labels)
│
├── utils/                      # Helper functions
│   ├── detection_utils.py
│   └── counting_utils.py
│
├── data/                       # Sample videos / test files
│   └── traffic_video.mp4
│
├── main.py                     # Vehicle counting script
├── requirements.txt            # Python dependencies
└── README.md
