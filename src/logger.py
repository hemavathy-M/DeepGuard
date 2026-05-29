# logger.py
# DeepGuard - Threat Logger
# Saves all detections to a CSV log file

import csv
import os
import datetime

LOG_FILE = "logs/threat_log.csv"

def setup_logger():
    """Create log file with headers if it doesn't exist"""
    os.makedirs("logs", exist_ok=True)

    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                "Date",
                "Time", 
                "Threat Type",
                "Object Detected",
                "Confidence",
                "Screenshot Saved"
            ])
        print("OK - Log file created")
    else:
        print("OK - Log file ready")

def log_threat(threat_type, object_name, confidence, screenshot_name=""):
    """Write one threat detection to the log"""
    now  = datetime.datetime.now()
    date = now.strftime("%d-%m-%Y")
    time = now.strftime("%H:%M:%S")

    with open(LOG_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            date,
            time,
            threat_type,
            object_name,
            f"{confidence:.0%}",
            screenshot_name
        ])

    print(f"LOG SAVED: {threat_type} - {object_name} at {time}")