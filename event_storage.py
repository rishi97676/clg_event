import os
import hashlib
from datetime import datetime

import pandas as pd

DATA_DIR = "data"
STUDENTS_FILE = os.path.join(DATA_DIR, "students.csv")
EVENTS_FILE = os.path.join(DATA_DIR, "events.csv")
REG_FILE = os.path.join(DATA_DIR, "registrations.csv")

STUDENT_COLS = ["reg_no", "full_name", "email", "department", "password"]
EVENT_COLS = ["event_id", "title", "category", "description", "event_date", "event_time", "venue", "capacity"]
REG_COLS = ["reg_id", "event_id", "reg_no", "registered_at"]

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def hash_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


def load(path, cols):
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(path):
        pd.DataFrame(columns=cols).to_csv(path, index=False)
    return pd.read_csv(path, dtype=str).fillna("")


def save(df, path):
    df.to_csv(path, index=False)


def load_students():
    return load(STUDENTS_FILE, STUDENT_COLS)


def load_events():
    return load(EVENTS_FILE, EVENT_COLS)


def load_regs():
    return load(REG_FILE, REG_COLS)


def next_id(df, col):
    if df.empty:
        return "1"
    return str(int(df[col].astype(int).max()) + 1)


def event_label(row):
    return f"{row['title']} ({row['event_date']})"


def seats_taken(event_id):
    regs = load_regs()
    return int((regs["event_id"] == str(event_id)).sum())


def add_registration(event_id, reg_no):
    events = load_events()
    regs = load_regs()
    already = ((regs["event_id"] == event_id) & (regs["reg_no"] == reg_no)).any()
    if already:
        return False, "Already registered for this event."
    capacity = int(events[events["event_id"] == event_id].iloc[0]["capacity"] or 0)
    if capacity and seats_taken(event_id) >= capacity:
        return False, "This event is full."
    new_row = pd.DataFrame([{
        "reg_id": next_id(regs, "reg_id"),
        "event_id": event_id,
        "reg_no": reg_no,
        "registered_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }])
    save(pd.concat([regs, new_row], ignore_index=True), REG_FILE)
    return True, "Registered successfully."
