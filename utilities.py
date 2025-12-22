import json
import re
import os
import hashlib
from datetime import datetime
import dateparser


def load_json(file, default):
    try:
        if os.path.exists(file):
            with open(file, 'r') as f:
                return json.load(f)
            return default
    except FileNotFoundError:
        print("file does not exits")

def hash_text(text):
    hashlib.sha256(text.encode()).hexdigest()

def save_json(file, data):
    try:
        with open(file, 'w') as f:
            json.dump(f, data, indent=4)
    except:
        print("can not write to fille")

def strong_password(passwd):
    return (len(passwd) >= 8 and re.search(r"[A-Z]", passwd) and
            re.search(r"[a-z]", passwd) and re.search(r"[0-9]", passwd) and
            re.search(r"[@$!%&*?]", passwd))
            

def isOverdue(task):
    if task["completed"] or task["due_date"] == "No deadline":
        return False

    due = datetime.strptime(task["due_date"], "%Y-%m-%d")
    return due < datetime.now()


CATEGORIES = {
    "Study": ["study", "exam", "assignment", "homework", "revision", "project"],
    "Work": ["meeting", "deadline", "report", "client", "email", "presentation"],
    "Finance": ["pay", "bill", "rent", "bank", "tax"]
}

BREAKDOWN_RULES = {
    "project": ["Plan requirement", "Design structure", "Implement cor logic", "Test & deploy"],
    "exam": ["Review syllabus", "Practice problems", "Revise weak areas", "Solve past question"],
    "assignment": ["Understand problem", "Write solution", "Review & submit"]
}

