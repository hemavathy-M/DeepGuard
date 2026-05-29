# test_custom_model.py
# DeepGuard - Test Custom Trained Weapon Model
# This uses YOUR trained model instead of default YOLOv8
# Press Q to quit

import cv2
from ultralytics import YOLO
import datetime
import threading
import winsound
import time

print("=" * 55)
print("   DeepGuard - Custom Weapon Model Test")
print("=" * 55)

# Load YOUR custom trained model
# This model specifically knows weapons!
print("Loading custom weapon model...")
model = YOLO("models/best_weapon_model.pt")
print("OK - Custom model loaded!")
print(f"Classes: {model.names}")

# Open webcam
camera = cv2.VideoCapture(0)
if not camera.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

print("OK - Webcam opened!")
print("Testing custom weapon detection...")
print("Press Q to quit")
print("=" * 55)

last_beep = 0

while True:
    success, frame = camera.read()
    if not success:
        break

    # Run YOUR custom model
    results = model(frame, verbose=False)

    now      = time.time()
    time_str = datetime.datetime.now().strftime("%H:%M:%S")
    date_str = datetime.datetime.now().strftime("%d-%m-%Y")

    weapons_found = []

    for box in results[0].boxes:
        class_id   = int(box.cls[0])
        class_name = model.names[class_id]
        confidence = float(box.conf[0])

        if confidence < 0.60:
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0])

        # All detections from custom model are weapons/threats
        weapons_found.append(class_name)

        # Color based on class
        if class_name.lower() in ['knife', 'pistol', 'handgun', 'rifle', 'gun']:
            color = (0, 0, 255)    # Red for weapons
        elif class_name.lower() == 'person':
            color = (255, 100, 0)  # Blue for person
        else:
            color = (0, 165, 255)  # Orange for others

        cv2.rectangle(frame, (x1,y1), (x2,y2), color, 3)
        cv2.putText(frame,
            f"{class_name.upper()} {confidence:.0%}",
            (x1, y1-10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7, color, 2)

    # Top bar
    cv2.rectangle(frame, (0,0), (frame.shape[1], 80), (0,0,0), -1)
    cv2.putText(frame, "DeepGuard - Custom Model",
        (10, 25), cv2.FONT_HERSHEY_SIMPLEX,
        0.7, (0,255,0), 2)
    cv2.putText(frame, f"{date_str}  {time_str}",
        (10, 55), cv2.FONT_HERSHEY_SIMPLEX,
        0.55, (200,200,200), 1)

    # Bottom alert bar
    if weapons_found:
        cv2.rectangle(frame,
            (0, frame.shape[0]-50),
            (frame.shape[1], frame.shape[0]),
            (0,0,255), -1)
        cv2.putText(frame,
            f"DETECTED: {', '.join(set(weapons_found)).upper()}",
            (10, frame.shape[0]-15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (255,255,255), 2)

        if now - last_beep > 3:
            threading.Thread(
                target=lambda: winsound.Beep(1500, 800),
                daemon=True
            ).start()
            last_beep = now
            print(f"DETECTED [{time_str}]: {weapons_found}")
    else:
        cv2.rectangle(frame,
            (0, frame.shape[0]-50),
            (frame.shape[1], frame.shape[0]),
            (0,100,0), -1)
        cv2.putText(frame,
            "CUSTOM MODEL ACTIVE - MONITORING",
            (10, frame.shape[0]-15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65, (255,255,255), 2)

    cv2.imshow("DeepGuard - Custom Weapon Model", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()
print("Test complete!")