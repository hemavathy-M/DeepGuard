# register_face.py
# DeepGuard - Register Authorized Person
# Run this ONCE to save authorized person's face
# Press SPACE to capture face, Q to quit

import cv2
import os
import datetime

print("=" * 55)
print("   DeepGuard - Face Registration System")
print("=" * 55)

# ─────────────────────────────────────────────────
# SETUP AUTHORIZED FACES FOLDER
# ─────────────────────────────────────────────────
FACES_FOLDER = "authorized_faces"
if not os.path.exists(FACES_FOLDER):
    os.makedirs(FACES_FOLDER)
    print("OK - Created authorized_faces folder")

# ─────────────────────────────────────────────────
# LOAD FACE DETECTOR
# ─────────────────────────────────────────────────
# This XML file comes with OpenCV automatically
# It knows how to find faces in images
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)
print("OK - Face detector loaded!")

# ─────────────────────────────────────────────────
# ASK FOR PERSON NAME
# ─────────────────────────────────────────────────
print("")
name = input("Enter authorized person's name: ").strip()
if not name:
    name = "Person1"

print(f"Registering: {name}")
print("Look at camera and press SPACE to capture your face")
print("Take 5 photos from slightly different angles")
print("Press Q to quit")
print("=" * 55)

# ─────────────────────────────────────────────────
# OPEN WEBCAM
# ─────────────────────────────────────────────────
camera = cv2.VideoCapture(0)
if not camera.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

capture_count = 0
REQUIRED_CAPTURES = 20

while capture_count < REQUIRED_CAPTURES:
    success, frame = camera.read()
    if not success:
        break

    # Detect faces in frame
    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100)
    )

    # Draw box around detected faces
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x,y), (x+w, y+h), (0,255,0), 2)
        cv2.putText(frame, "Face Detected",
            (x, y-10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, (0,255,0), 2)

    # Top instruction bar
    cv2.rectangle(frame, (0,0), (frame.shape[1], 80), (0,0,0), -1)
    cv2.putText(frame,
        f"Registering: {name}",
        (10, 25), cv2.FONT_HERSHEY_SIMPLEX,
        0.7, (0,255,0), 2)
    cv2.putText(frame,
        f"Photos taken: {capture_count}/{REQUIRED_CAPTURES}  |  SPACE=Capture  Q=Quit",
        (10, 55), cv2.FONT_HERSHEY_SIMPLEX,
        0.5, (200,200,200), 1)

    cv2.imshow("DeepGuard - Face Registration", frame)

    key = cv2.waitKey(1) & 0xFF

    # SPACE key = capture face
    if key == ord(' '):
        if len(faces) == 0:
            print("No face detected! Come closer to camera.")
        else:
            # Save the face region only
            for (x, y, w, h) in faces:
                face_img = frame[y:y+h, x:x+w]
                # Resize to standard size
                face_img = cv2.resize(face_img, (200, 200))
                # Save with name and number
                filename = f"{name}_{capture_count+1}.jpg"
                filepath = os.path.join(FACES_FOLDER, filename)
                cv2.imwrite(filepath, face_img)
                capture_count += 1
                print(f"Captured photo {capture_count}/{REQUIRED_CAPTURES}: {filename}")
                break

    # Q = quit
    elif key == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()

if capture_count >= REQUIRED_CAPTURES:
    print("")
    print("=" * 55)
    print(f"SUCCESS! {name} registered with {capture_count} photos!")
    print(f"Photos saved in: {FACES_FOLDER}/")
    print("Now run threat_detection.py for surveillance")
    print("=" * 55)
else:
    print(f"Only {capture_count} photos taken. Run again to complete.")