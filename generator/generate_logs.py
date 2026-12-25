import json
import os
import random
from datetime import datetime, timedelta, timezone

USERS = ["u101", "u102", "u103"]
IPS = {"u101": "192.0.2.10", "u102": "192.0.2.11", "u103": "192.0.2.12"}

def normal_event(rng, ts):
    user = rng.choice(USERS)
    return {
        "timestamp": ts.isoformat(),
        "src_ip": IPS[user],
        "user_id": user,
        "method": "GET",
        "path": f"/api/users/{user}/orders",
        "resource_owner_id": user,
        "status": 200,
        "user_agent": "Mozilla/5.0",
        "label": "normal",
    }
    
def brute_force(rng, ts):
    target = rng.choice(USERS)
    events = []
    for attempt in range(1, 9):   # 8 attempts
        if attempt <= 5:
            status = 401              # TODO: use 429 after attempt 5
        else:
            status = 429
        events.append({
                "timestamp": ts.isoformat(),
                "src_ip": "203.0.113.50",
                "user_id": target,    # the account being targeted
                "method": "POST",
                "path": "/api/login",
                "resource_owner_id": None,
                "status": status,
                "user_agent": "python-requests/2.32",
                "label": "brute_force",
            })
        ts += timedelta(seconds=rng.randint(1, 3))
    return events

def idor_probe(rng, ts):
    attacker = rng.choice(USERS)
    events = []
    for number in range(104, 110):
        victim = f"u{number}"
        if rng.random() < 0.1:        # TODO 1
            status = 200
        else:
            status = 403
        status = 403                  # TODO 1: sometimes 200
        events.append({
            "timestamp": ts.isoformat(),
            "src_ip": IPS[attacker],
            "user_id": attacker,           # TODO 2
            "method": "GET",
            "path": f"/api/users/{victim}/orders",   # TODO 3
            "resource_owner_id": victim, # TODO 4
            "status": status,
            "user_agent": "Mozilla/5.0",
            "label": "idor_probe",
        })
        ts += timedelta(seconds=rng.randint(1, 5))   # TODO 5
    return events

def generate(seed=42, n=500):
    rng = random.Random(seed)
    ts = datetime(2026, 1, 1, tzinfo=timezone.utc)
    events = []

    while len(events) < n:
        kind = rng.choices(["normal", "brute", "idor"], weights=[94, 3, 3])[0]

        if kind == "normal":
            events.append(normal_event(rng, ts))
        elif kind == "brute":
            events.extend(brute_force(rng, ts))   # TODO 1
        else:
            events.extend(idor_probe(rng, ts))   # TODO 2

        last = datetime.fromisoformat(events[-1]["timestamp"])
        ts = last + timedelta(seconds=rng.randint(1, 30))

    return events[:n]

os.makedirs("sample_logs", exist_ok=True)
with open("sample_logs/auth_api.jsonl", "w", newline="\n") as file:
    for event in generate():
        file.write(json.dumps(event) + "\n")

print("Saved sample_logs/auth_api.jsonl")