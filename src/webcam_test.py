# webcam_test.py
# DeepGuard Phase 2 - First Webcam Program
# Press Q to quit

import cv2

print("Starting webcam... Press Q to quit")

# Connect to webcam (0 = built-in laptop camera)
camera = cv2.VideoCapture(0)

# Check if webcam opened
if not camera.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

print("Webcam opened successfully!")

while True:
    # Read one frame from webcam
    success, frame = camera.read()

    if not success:
        print("Failed to read frame")
        break

    # Add green text on video
    cv2.putText(
        frame,
        "DeepGuard - Webcam Active",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),  # Green color
        2
    )

    # Show live video window
    cv2.imshow("DeepGuard Webcam", frame)

    # Press Q to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Clean up
camera.release()
cv2.destroyAllWindows()
print("Webcam closed")