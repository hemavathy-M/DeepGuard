# main.py
# DeepGuard - AI Powered Real-Time Threat Detection
# and Smart Surveillance System
# 
# Team Members:
# Member 1: Hemavathy M
# Member 2: [Teammate Name]
#
# Run this file to start the complete system
# Press Q to quit

import cv2
import os
import numpy as np
import datetime
import threading
import winsound
import time
import csv
from collections import deque
from ultralytics import YOLO

print("=" * 60)
print("   DeepGuard - AI Powered Smart Surveillance System")
print("   Real-Time Threat Detection Using Deep Learning")
print("=" * 60)
print("")

# ─────────────────────────────────────────────────────────
# SYSTEM CONFIGURATION
# ─────────────────────────────────────────────────────────
SCREENSHOT_FOLDER = "screenshots"
FACES_FOLDER      = "authorized_faces"
LOG_FILE          = "logs/threat_log.csv"
CUSTOM_MODEL      = "models/best_weapon_model.pt"
DEFAULT_MODEL     = "yolov8n.pt"

# Confidence threshold
CONFIDENCE        = 0.50

# Alert cooldowns
WEAPON_COOLDOWN   = 3
UNAUTH_COOLDOWN   = 5
SCREENSHOT_CD     = 5

# LBPH threshold
LBPH_THRESHOLD    = 100

# Weapons to detect
CRITICAL_THREATS  = [
    "knife", "Knife",
    "gun", "Gun",
    "pistol", "Pistol",
    "rifle", "Rifle",
    "handgun", "Handgun",
    "revolver"
]

# ─────────────────────────────────────────────────────────
# FOLDER SETUP
# ─────────────────────────────────────────────────────────
os.makedirs(SCREENSHOT_FOLDER, exist_ok=True)
os.makedirs(FACES_FOLDER,      exist_ok=True)
os.makedirs("logs",            exist_ok=True)
os.makedirs("models",          exist_ok=True)

# ─────────────────────────────────────────────────────────
# LOGGER SETUP
# ─────────────────────────────────────────────────────────
def setup_logger():
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                "Date", "Time", "Alert Type",
                "Object", "Person Status", "Screenshot"
            ])
        print("OK - Log file created")
    else:
        print("OK - Log file ready")

def log_event(alert_type, object_name, person_status="", screenshot=""):
    now = datetime.datetime.now()
    with open(LOG_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            now.strftime("%d-%m-%Y"),
            now.strftime("%H:%M:%S"),
            alert_type,
            object_name,
            person_status,
            screenshot
        ])

# ─────────────────────────────────────────────────────────
# SOUND FUNCTIONS
# ─────────────────────────────────────────────────────────
def play_weapon_alarm():
    winsound.Beep(1500, 800)

def play_unauth_beep():
    winsound.Beep(900, 500)

def sound_weapon():
    threading.Thread(target=play_weapon_alarm, daemon=True).start()

def sound_unauth():
    threading.Thread(target=play_unauth_beep, daemon=True).start()

# ─────────────────────────────────────────────────────────
# SCREENSHOT FUNCTION
# ─────────────────────────────────────────────────────────
def save_screenshot(frame, label):
    timestamp = datetime.datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
    clean     = label.replace(" ", "_")
    filename  = f"{clean}_{timestamp}.jpg"
    filepath  = os.path.join(SCREENSHOT_FOLDER, filename)
    cv2.imwrite(filepath, frame)
    print(f"SCREENSHOT SAVED: {filename}")
    return filename

# ─────────────────────────────────────────────────────────
# FACE DETECTOR SETUP
# ─────────────────────────────────────────────────────────
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)
print("OK - Face detector loaded!")

# ─────────────────────────────────────────────────────────
# LBPH FACE RECOGNIZER
# ─────────────────────────────────────────────────────────
recognizer  = cv2.face.LBPHFaceRecognizer_create()
faces_data  = []
labels      = []
label_names = {}
label_id    = 0
trained     = False

print("Loading authorized faces...")
all_files = [f for f in os.listdir(FACES_FOLDER)
             if f.endswith('.jpg') or f.endswith('.png')]

if len(all_files) == 0:
    print("WARNING: No faces registered!")
    print("Run src/register_face.py to register faces")
else:
    persons = {}
    for filename in all_files:
        name = filename.split('_')[0]
        if name not in persons:
            persons[name] = []
        persons[name].append(filename)

    for name, files in persons.items():
        label_names[label_id] = name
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
    print(f"OK - Authorized people: {list(label_names.values())}")

# ─────────────────────────────────────────────────────────
# LOAD YOLO MODEL
# ─────────────────────────────────────────────────────────
print("Loading weapon detection model...")
if os.path.exists(CUSTOM_MODEL):
    model = YOLO(CUSTOM_MODEL)
    print("OK - Custom weapon model loaded!")
else:
    model = YOLO(DEFAULT_MODEL)
    print("OK - Default YOLOv8 model loaded!")

# ─────────────────────────────────────────────────────────
# SOUND TEST
# ─────────────────────────────────────────────────────────
setup_logger()
print("Testing sound...")
try:
    winsound.Beep(1000, 300)
    print("OK - Sound working!")
except:
    print("WARNING - Sound not available")

# ─────────────────────────────────────────────────────────
# OPEN WEBCAM
# ─────────────────────────────────────────────────────────
camera = cv2.VideoCapture(0)
if not camera.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

print("OK - Webcam opened!")
print("")
print("DEEPGUARD SYSTEM ACTIVE!")
print("  Authorized face   = Green box")
print("  Unauthorized face = Orange box + Beep")
print("  Weapon detected   = Red box + Alarm")
print("Press Q to quit")
print("=" * 60)

# ─────────────────────────────────────────────────────────
# TIMERS AND COUNTERS
# ─────────────────────────────────────────────────────────
last_weapon_alert    = 0
last_unauth_alert    = 0
last_screenshot_time = 0
screenshot_count     = 0
face_decisions       = deque(maxlen=15)

# Authorized names list
AUTHORIZED_NAMES = list(label_names.values())

# ─────────────────────────────────────────────────────────
# MAIN DETECTION LOOP
# ─────────────────────────────────────────────────────────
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
        gray, scaleFactor=1.1,
        minNeighbors=6, minSize=(80,80)
    )

    weapon_detected    = []
    unauthorized_found = False
    authorized_found   = False
    authorized_name    = ""
    persons_count      = 0

    # ── FACE RECOGNITION ──
    for (x, y, w, h) in faces:
        persons_count += 1
        face_gray = gray[y:y+h, x:x+w]
        face_gray = cv2.resize(face_gray, (200, 200))

        if trained:
            label, confidence = recognizer.predict(face_gray)

            if confidence < LBPH_THRESHOLD:
                face_decisions.append("authorized")
            else:
                face_decisions.append("unauthorized")

            auth_votes   = face_decisions.count("authorized")
            unauth_votes = face_decisions.count("unauthorized")
            total        = len(face_decisions)

            if total < 8:
                cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,255), 2)
                cv2.putText(frame, f"CHECKING...({total}/8)",
                    (x, y-10), cv2.FONT_HERSHEY_SIMPLEX,
                    0.6, (0,255,255), 2)

            elif auth_votes > unauth_votes:
                authorized_name  = label_names.get(label, "Unknown")
                authorized_found = True
                cv2.rectangle(frame, (x,y), (x+w,y+h), (0,200,0), 2)
                cv2.putText(frame,
                    f"AUTHORIZED: {authorized_name}",
                    (x, y-10), cv2.FONT_HERSHEY_SIMPLEX,
                    0.6, (0,200,0), 2)

            else:
                unauthorized_found = True
                cv2.rectangle(frame, (x,y), (x+w,y+h), (0,140,255), 3)
                cv2.putText(frame, "UNAUTHORIZED",
                    (x, y-10), cv2.FONT_HERSHEY_SIMPLEX,
                    0.6, (0,140,255), 2)

                if now - last_unauth_alert > UNAUTH_COOLDOWN:
                    sound_unauth()
                    last_unauth_alert = now
                    print(f"UNAUTHORIZED [{time_str}]")

                if now - last_screenshot_time > SCREENSHOT_CD:
                    fname = save_screenshot(frame, "UNAUTHORIZED")
                    log_event("UNAUTHORIZED", "Unknown",
                             "Unauthorized", fname)
                    screenshot_count += 1
                    last_screenshot_time = now
        else:
            cv2.rectangle(frame, (x,y), (x+w,y+h), (0,140,255), 3)
            cv2.putText(frame, "UNKNOWN",
                (x, y-10), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0,140,255), 2)

    # ── WEAPON DETECTION ──
    for box in results[0].boxes:
        class_id   = int(box.cls[0])
        class_name = model.names[class_id]
        confidence = float(box.conf[0])

        if confidence < CONFIDENCE:
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0])

        if class_name in CRITICAL_THREATS:
            weapon_detected.append(class_name)
            cv2.rectangle(frame, (x1,y1), (x2,y2), (0,0,255), 4)
            cv2.putText(frame,
                f"WEAPON: {class_name.upper()} {confidence:.0%}",
                (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0,0,255), 2)

    # ── WEAPON ALERT ──
    if weapon_detected:
        if now - last_weapon_alert > WEAPON_COOLDOWN:
            sound_weapon()
            last_weapon_alert = now
            status = "Authorized" if authorized_found else "Unauthorized"
            print(f"WEAPON [{time_str}]: {weapon_detected} | Person: {status}")

        if now - last_screenshot_time > SCREENSHOT_CD:
            label = f"WEAPON_{weapon_detected[0]}"
            fname = save_screenshot(frame, label)
            status = "Authorized" if authorized_found else "Unauthorized"
            log_event("WEAPON", weapon_detected[0], status, fname)
            screenshot_count += 1
            last_screenshot_time = now

    # ── TOP STATUS BAR ──
    cv2.rectangle(frame, (0,0), (frame.shape[1], 80), (0,0,0), -1)
    cv2.putText(frame, "DeepGuard AI Surveillance",
        (10, 25), cv2.FONT_HERSHEY_SIMPLEX,
        0.7, (0,255,0), 2)
    cv2.putText(frame, f"{date_str}  {time_str}",
        (10, 55), cv2.FONT_HERSHEY_SIMPLEX,
        0.55, (200,200,200), 1)
    cv2.putText(frame, f"Persons: {persons_count}",
        (frame.shape[1]-200, 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6, (255,100,0), 2)
    cv2.putText(frame, f"Screenshots: {screenshot_count}",
        (frame.shape[1]-200, 55),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5, (200,200,0), 1)

    # ── BOTTOM ALERT BAR ──
    if weapon_detected:
        cv2.rectangle(frame,
            (0, frame.shape[0]-50),
            (frame.shape[1], frame.shape[0]),
            (0,0,255), -1)
        msg = f"WEAPON: {', '.join(weapon_detected).upper()}"
        if authorized_found:
            msg = "ALERT: AUTHORIZED PERSON WITH " + ', '.join(weapon_detected).upper()
        cv2.putText(frame, msg,
            (10, frame.shape[0]-15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65, (255,255,255), 2)

    elif unauthorized_found:
        cv2.rectangle(frame,
            (0, frame.shape[0]-50),
            (frame.shape[1], frame.shape[0]),
            (0,100,255), -1)
        cv2.putText(frame,
            "UNAUTHORIZED PERSON DETECTED - ALERT!",
            (10, frame.shape[0]-15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65, (255,255,255), 2)

    elif authorized_found:
        cv2.rectangle(frame,
            (0, frame.shape[0]-50),
            (frame.shape[1], frame.shape[0]),
            (0,130,0), -1)
        cv2.putText(frame,
            f"AUTHORIZED: {authorized_name} - ACCESS GRANTED",
            (10, frame.shape[0]-15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65, (255,255,255), 2)

    else:
        cv2.rectangle(frame,
            (0, frame.shape[0]-50),
            (frame.shape[1], frame.shape[0]),
            (0,80,0), -1)
        cv2.putText(frame,
            "DEEPGUARD ACTIVE - MONITORING...",
            (10, frame.shape[0]-15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65, (255,255,255), 2)

    cv2.imshow("DeepGuard - AI Smart Surveillance System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print(f"\nSystem stopped. Screenshots saved: {screenshot_count}")
        break

camera.release()
cv2.destroyAllWindows()
print("=" * 60)
print("   DeepGuard System Closed")
print("=" * 60)