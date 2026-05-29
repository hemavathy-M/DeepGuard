# yolo_detection.py
# DeepGuard Phase 2.2 - First YOLOv8 Real-Time Detection
# This uses AI to detect people and objects through webcam
# Press Q to quit

import cv2
from ultralytics import YOLO

print("=" * 50)
print("  DeepGuard - YOLOv8 Detection Starting...")
print("=" * 50)

# ─────────────────────────────────────────
# STEP 1: Load YOLOv8 Model
# ─────────────────────────────────────────
# yolov8n.pt = YOLOv8 Nano (smallest, fastest)
# First time: it will AUTO DOWNLOAD the model (~6MB)
# This model knows 80 different objects already!
print("Loading YOLOv8 model...")
model = YOLO("yolov8n.pt")
print("✅ YOLOv8 model loaded!")

# ─────────────────────────────────────────
# STEP 2: Open Webcam
# ─────────────────────────────────────────
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("❌ ERROR: Cannot open webcam!")
    exit()

print("✅ Webcam opened!")
print("AI Detection is now ACTIVE!")
print("Press Q to quit")
print("=" * 50)

# ─────────────────────────────────────────
# STEP 3: Detection Loop
# ─────────────────────────────────────────
while True:
    # Read frame from webcam
    success, frame = camera.read()

    if not success:
        break

    # ── Run YOLOv8 AI Detection on the frame ──
    # verbose=False means don't print results every frame
    results = model(frame, verbose=False)

    # ── Draw detection boxes on the frame ──
    # annotated_frame = frame with boxes drawn by YOLOv8
    annotated_frame = results[0].plot()

    # ── Count detections ──
    detections = results[0].boxes
    count = len(detections) if detections is not None else 0

    # ── Add DeepGuard header text ──
    cv2.putText(
        annotated_frame,
        f"DeepGuard AI - Objects Detected: {count}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    # ── Add status text ──
    cv2.putText(
        annotated_frame,
        "Press Q to quit",
        (10, 65),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 0),
        1
    )

    # ── Show the frame ──
    cv2.imshow("DeepGuard - YOLOv8 Detection", annotated_frame)

    # ── Press Q to quit ──
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("Detection stopped by user")
        break

# ─────────────────────────────────────────
# STEP 4: Cleanup
# ─────────────────────────────────────────
camera.release()
cv2.destroyAllWindows()
print("✅ DeepGuard detection closed cleanly")