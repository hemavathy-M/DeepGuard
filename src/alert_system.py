# alert_system.py
# DeepGuard - Sound Alert System
# This creates a beep sound when threat is detected
# Works without any sound file needed!

import winsound  # Built into Windows - no install needed!
import threading
import time

def play_alert_sound():
    """Play beeping alert sound using Windows built-in sound"""
    # winsound.Beep(frequency, duration_ms)
    # frequency = pitch of sound (Hz)
    # duration = how long in milliseconds
    for i in range(3):  # beep 3 times
        winsound.Beep(1000, 200)  # 1000Hz for 200ms
        time.sleep(0.1)

def play_critical_alert():
    """Play urgent alarm for critical threats"""
    for i in range(5):
        winsound.Beep(1500, 300)
        time.sleep(0.05)
        winsound.Beep(800, 300)
        time.sleep(0.05)

def trigger_alert(threat_type="normal"):
    """
    Trigger alert in background thread
    so it doesn't freeze the video
    """
    if threat_type == "critical":
        t = threading.Thread(target=play_critical_alert)
    else:
        t = threading.Thread(target=play_alert_sound)
    t.daemon = True
    t.start()

# Test the sound when file is run directly
if __name__ == "__main__":
    print("Testing normal alert sound...")
    play_alert_sound()
    time.sleep(1)
    print("Testing critical alert sound...")
    play_critical_alert()
    print("✅ Sound system working!")