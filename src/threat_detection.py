# threat_detection.py
# DeepGuard - Complete System with LBPH + Per-Face Smoothing
# Authorized face = Green, No sound
# Unauthorized face = Orange + Beep
# Weapon = Red + Loud alarm
# Press Q to quit

import cv2
import os
import numpy as np
import datetime
import threading
import winsound
import time
from collections import deque, Counter
from ultralytics import YOLO

# ── CHANGE 1: Import logger ──────────────────────
import sys
sys.path.append("src")
from logger import setup_logger, log_threat
# ─────────────────────────────────────────────────

print("=" * 55)
print("   DeepGuard - Smart Surveillance System")
print("=" * 55)

# ─────────────────────────────────────────────────
# ★ YOUR NAME EXACTLY AS YOU TYPED IN register_face.py
# ─────────────────────────────────────────────────
AUTHORIZED_NAMES = ["Hemavathy M"]   # ← must match filename prefix exactly

# ─────────────────────────────────────────────────
# FOLDERS
# ─────────────────────────────────────────────────
SCREENSHOT_FOLDER = "screenshots"
FACES_FOLDER      = "authorized_faces"
os.makedirs(SCREENSHOT_FOLDER, exist_ok=True)
os.makedirs(FACES_FOLDER, exist_ok=True)

# ─────────────────────────────────────────────────
# FACE DETECTOR
# ─────────────────────────────────────────────────
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)
print("OK - Face detector loaded!")

# ─────────────────────────────────────────────────
# LBPH FACE RECOGNIZER
# ─────────────────────────────────────────────────
recognizer  = cv2.face.LBPHFaceRecognizer_create()
faces_data  = []
labels      = []
label_names = {}
label_id    = 0
trained     = False

print("Loading and training face recognizer...")

all_files = [f for f in os.listdir(FACES_FOLDER)
             if f.endswith('.jpg') or f.endswith('.png')]

if len(all_files) == 0:
    print("WARNING: No authorized faces found! Run register_face.py first!")
else:
    persons = {}
    for filename in all_files:
        name = filename.split('_')[0]
        if name not in persons:
            persons[name] = []
        persons[name].append(filename)

    for name, files in persons.items():
        label_names[label_id] = name
        print(f"   Loading {name}: {len(files)} photos")
        for filename in files:
            filepath = os.path.join(FACES_FOLDER, filename)
            img = cv2.imread(filepath)
            if img is not None:
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                gray = cv2.resize(gray, (200, 200))
                faces_data.append(gray)
                labels.append(label_id)
        label_id += 1

    recognizer.train(faces_data, np.array(labels))
    trained = True
    print(f"OK - Trained! All registered: {list(label_names.values())}")
    print(f"OK - Only AUTHORIZED to enter: {AUTHORIZED_NAMES}")

# ─────────────────────────────────────────────────
# PER-FACE TRACKERS
# Each face gets its own deque based on screen position
# Prevents votes from different people mixing together
# ─────────────────────────────────────────────────
face_trackers = {}   # key = (grid_x, grid_y), value = deque(maxlen=25)

# ─────────────────────────────────────────────────
# LBPH THRESHOLD  (lower = stricter match required)
# ─────────────────────────────────────────────────
LBPH_THRESHOLD = 55

# ─────────────────────────────────────────────────
# SOUND FUNCTIONS
# ─────────────────────────────────────────────────
def play_weapon_alarm():
    for _ in range(5):
        winsound.Beep(1500, 200)
        time.sleep(0.05)
        winsound.Beep(800, 200)
        time.sleep(0.05)

def play_unauthorized_beep():
    winsound.Beep(1000, 300)
    time.sleep(0.1)
    winsound.Beep(1000, 300)

def sound_weapon():
    threading.Thread(target=play_weapon_alarm,      daemon=True).start()

def sound_unauthorized():
    threading.Thread(target=play_unauthorized_beep, daemon=True).start()

# ─────────────────────────────────────────────────
# SCREENSHOT FUNCTION
# ─────────────────────────────────────────────────
def save_screenshot(frame, label):
    timestamp = datetime.datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
    clean     = label.replace(" ", "_")
    filename  = f"{clean}_{timestamp}.jpg"
    filepath  = os.path.join(SCREENSHOT_FOLDER, filename)
    cv2.imwrite(filepath, frame)
    print(f"SCREENSHOT SAVED: {filename}")

# ─────────────────────────────────────────────────
# TEST SOUND
# ─────────────────────────────────────────────────
print("Testing sound...")
try:
    winsound.Beep(1000, 300)
    print("OK - Sound working!")
except Exception as e:
    print(f"Sound error: {e}")

# ── CHANGE 2: Setup logger ───────────────────────
setup_logger()
# ─────────────────────────────────────────────────

# ─────────────────────────────────────────────────
# LOAD YOLO
# ─────────────────────────────────────────────────
print("Loading YOLOv8 model...")
model = YOLO("yolov8s.pt")   # upgraded: small model detects weapons better than nano
print("OK - YOLOv8 loaded!")

# YOLOv8 COCO class names for weapons — covers knife, gun, bat etc.
CRITICAL_THREATS = [
    "knife", "baseball bat",
    "gun", "pistol", "rifle", "handgun", "revolver",  # gun variants
    "sword", "axe", "hammer",                          # bladed/blunt
    "fork",                                            # sometimes misclassified
]

# ─────────────────────────────────────────────────
# OPEN WEBCAM
# ─────────────────────────────────────────────────
camera = cv2.VideoCapture(0)
if not camera.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

print("")
print("SYSTEM RULES:")
print(f"  {AUTHORIZED_NAMES} face  = Green,  No sound")
print("  Any other face          = Orange, BEEP + screenshot")
print("  Weapon detected         = Red,    LOUD ALARM + screenshot")
print("Press Q to quit")
print("=" * 55)

# ─────────────────────────────────────────────────
# TIMERS
# ─────────────────────────────────────────────────
last_weapon_alert    = 0
last_unauth_alert    = 0
last_screenshot_time = 0
WEAPON_COOLDOWN      = 3
UNAUTH_COOLDOWN      = 5
SCREENSHOT_COOLDOWN  = 5
screenshot_count     = 0

# ─────────────────────────────────────────────────
# MAIN LOOP
# ─────────────────────────────────────────────────
while True:
    success, frame = camera.read()
    if not success:
        break

    now      = time.time()
    time_str = datetime.datetime.now().strftime("%H:%M:%S")
    date_str = datetime.datetime.now().strftime("%d-%m-%Y")

    results = model(frame, verbose=False)

    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=6,
        minSize=(80, 80)
    )

    weapon_detected    = []
    unauthorized_found = False
    authorized_found   = False
    authorized_name    = ""
    persons_count      = 0

    # Track which grid keys are active this frame
    active_keys = set()

    # ─────────────────────────────────────────
    # FACE RECOGNITION — each face has its own deque
    # ─────────────────────────────────────────
    for (x, y, w, h) in faces:
        persons_count += 1

        # ── Give each face its own tracker based on screen position ──
        grid_key = (x // 100, y // 100)
        active_keys.add(grid_key)
        if grid_key not in face_trackers:
            face_trackers[grid_key] = deque(maxlen=25)
        face_decisions = face_trackers[grid_key]   # THIS face's own vote history

        face_gray = gray[y:y+h, x:x+w]
        face_gray = cv2.resize(face_gray, (200, 200))

        if trained and len(faces_data) > 0:
            label, confidence = recognizer.predict(face_gray)
            recognized_name   = label_names.get(label, "Unknown")
            print(f"Recognized: {recognized_name} | Confidence: {confidence:.1f}")

            # Step 1: Is the face a close enough match?
            if confidence < LBPH_THRESHOLD:
                face_decisions.append(recognized_name)
            else:
                face_decisions.append("unknown")

            total_votes = len(face_decisions)

            if total_votes < 8:
                # Still collecting frames — yellow box
                cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,255), 2)
                cv2.putText(frame, f"CHECKING... ({total_votes}/8)",
                    (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,255), 2)

            else:
                # Find most voted name for THIS face only
                vote_counts             = Counter(face_decisions)
                top_name, top_votes     = vote_counts.most_common(1)[0]

                # Step 2: Is that name in the authorized list?
                if top_name in AUTHORIZED_NAMES and top_votes > total_votes * 0.65:
                    # ✅ AUTHORIZED — Green box, no sound
                    authorized_found = True
                    authorized_name  = top_name
                    cv2.rectangle(frame, (x,y), (x+w,y+h), (0,200,0), 2)
                    cv2.rectangle(frame, (x, y-30), (x+w, y), (0,200,0), -1)
                    cv2.putText(frame, f"AUTHORIZED: {top_name}",
                        (x+4, y-8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)

                else:
                    # 🔶 UNAUTHORIZED — Orange box + beep + screenshot
                    unauthorized_found = True
                    display_name = top_name if top_name != "unknown" else "Unknown"
                    cv2.rectangle(frame, (x,y), (x+w,y+h), (0,140,255), 3)
                    cv2.rectangle(frame, (x, y-30), (x+w, y), (0,140,255), -1)
                    cv2.putText(frame, f"UNAUTHORIZED: {display_name}",
                        (x+4, y-8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)

                    if now - last_unauth_alert > UNAUTH_COOLDOWN:
                        sound_unauthorized()
                        last_unauth_alert = now
                        log_threat("UNAUTHORIZED", display_name, 1.0)  # ── CHANGE 3
                        print(f"UNAUTHORIZED [{time_str}]: {display_name}")

                    if now - last_screenshot_time > SCREENSHOT_COOLDOWN:
                        save_screenshot(frame, f"UNAUTHORIZED_{display_name}")
                        screenshot_count += 1
                        last_screenshot_time = now
        else:
            # No training data
            cv2.rectangle(frame, (x,y), (x+w,y+h), (0,140,255), 3)
            cv2.putText(frame, "UNKNOWN - Register faces first!",
                (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,140,255), 2)

    # ── Remove trackers for faces no longer on screen ──
    face_trackers = {k: v for k, v in face_trackers.items() if k in active_keys}

    # ─────────────────────────────────────────
    # WEAPON DETECTION (YOLO)
    # ─────────────────────────────────────────
    for box in results[0].boxes:
        class_id   = int(box.cls[0])
        class_name = model.names[class_id]
        confidence = float(box.conf[0])

        # Print everything YOLO sees — helps debug what knife is being called
        if confidence >= 0.20:
            print(f"YOLO sees: {class_name} ({confidence:.2f})")

        if confidence < 0.25:   # lowered from 0.40 — catches weapons more reliably
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0])

        if class_name in CRITICAL_THREATS:
            weapon_detected.append(class_name)
            cv2.rectangle(frame, (x1,y1), (x2,y2), (0,0,255), 4)
            cv2.rectangle(frame, (x1, y1-32), (x2, y1), (0,0,255), -1)
            cv2.putText(frame, f"WEAPON: {class_name.upper()} {confidence:.0%}",
                (x1+4, y1-8), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255,255,255), 2)

    if weapon_detected:
        if now - last_weapon_alert > WEAPON_COOLDOWN:
            sound_weapon()
            last_weapon_alert = now
            log_threat("WEAPON", class_name, confidence)  # ── CHANGE 4
            print(f"CRITICAL [{time_str}]: WEAPON — {weapon_detected}")
        if now - last_screenshot_time > SCREENSHOT_COOLDOWN:
            label = f"WEAPON_{'_'.join(weapon_detected)}"
            save_screenshot(frame, label)
            screenshot_count += 1
            last_screenshot_time = now

    # ─────────────────────────────────────────
    # TOP STATUS BAR
    # ─────────────────────────────────────────
    cv2.rectangle(frame, (0,0), (frame.shape[1], 80), (0,0,0), -1)
    cv2.putText(frame, "DeepGuard AI Surveillance",
        (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
    cv2.putText(frame, f"{date_str}  {time_str}",
        (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200,200,200), 1)
    cv2.putText(frame, f"Persons: {persons_count}",
        (frame.shape[1]-200, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,100,0), 2)
    cv2.putText(frame, f"Screenshots: {screenshot_count}",
        (frame.shape[1]-200, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200,200,0), 1)

    # ─────────────────────────────────────────
    # BOTTOM ALERT BAR
    # ─────────────────────────────────────────
    bar_y = frame.shape[0] - 50
    if weapon_detected:
        bar_color = (0, 0, 200)
        msg = f"WEAPON DETECTED: {', '.join(weapon_detected).upper()} — ALARM!"
    elif unauthorized_found:
        bar_color = (0, 100, 255)
        msg = "UNAUTHORIZED PERSON DETECTED — ALERT!"
    elif authorized_found:
        bar_color = (0, 130, 0)
        msg = f"AUTHORIZED: {authorized_name} — ACCESS GRANTED"
    else:
        bar_color = (0, 80, 0)
        msg = "SYSTEM ACTIVE — MONITORING..."

    cv2.rectangle(frame, (0, bar_y), (frame.shape[1], frame.shape[0]), bar_color, -1)
    cv2.putText(frame, msg, (10, bar_y + 33),
        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255,255,255), 2)

    cv2.imshow("DeepGuard - Smart Surveillance", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print(f"System stopped. Screenshots: {screenshot_count}")
        break

camera.release()

cv2.destroyAllWindows()
print("DeepGuard closed cleanly")