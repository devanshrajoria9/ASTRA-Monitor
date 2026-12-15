import random
import time
import json
import urllib.request

import os

BASE = os.getenv("ASTRA_API_BASE", "http://localhost:8080").rstrip("/") + "/api"
MISSION = "Artemis II (simulation)"

astronauts = {
    1: {
        "name": "AST-001",
        "heart_rate": 80,
        "spo2": 98,
        "temperature": 36.8,
        "stress_level": 25
    },

    2: {
        "name": "AST-002",
        "heart_rate": 75,
        "spo2": 97,
        "temperature": 36.7,
        "stress_level": 30
    },

    3: {
        "name": "AST-003",
        "heart_rate": 84,
        "spo2": 99,
        "temperature": 36.9,
        "stress_level": 20
    },

    4: {
        "name": "AST-004",
        "heart_rate": 78,
        "spo2": 98,
        "temperature": 36.8,
        "stress_level": 35
    }
}


def api(path, body=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(BASE + path, data=data,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def demo_ids():
    roster = sorted(api("/astronauts"), key=lambda row: row["id"])
    names = [person["name"] for person in astronauts.values()]
    if ([row["name"] for row in roster] != names[:len(roster)]
            or any(row["mission"] != MISSION for row in roster)):
        raise RuntimeError("Unexpected crew. Refusing to modify non-demo data.")
    for name in names[len(roster):]:
        roster.append(api("/astronauts", {"name": name, "mission": MISSION,
                                          "status": "ACTIVE"}))
    return [person["id"] for person in roster]


def send_reading(astronaut_id, astronaut):
    astronaut["heart_rate"] += random.randint(-2, 2)

    astronaut["spo2"] += random.choice([-1, 0, 0, 0, 1])

    astronaut["temperature"] += random.uniform(-0.1, 0.1)

    astronaut["stress_level"] += random.randint(-2, 2)

    astronaut["heart_rate"] = max(
        60, min(100, astronaut["heart_rate"])
    )

    astronaut["spo2"] = max(
        94, min(100, astronaut["spo2"])
    )

    astronaut["temperature"] = max(
        36.0, min(38.0, astronaut["temperature"])
    )

    astronaut["stress_level"] = max(
        0, min(100, astronaut["stress_level"])
    )

    health_data = {
        "astronautId": astronaut_id,
        "heartRate": astronaut["heart_rate"],
        "spo2": astronaut["spo2"],
        "temperature": round(
            astronaut["temperature"], 1
        ),
        # API uses 0-10; the dashboard multiplies this by ten.
        "stressLevel": (astronaut["stress_level"] + 5) // 10
    }

    api("/health-readings", health_data)


def main():
    rounds = max(1, min(240, int(os.getenv("ASTRA_ROUNDS", "1"))))
    interval = max(10, int(os.getenv("ASTRA_INTERVAL_SECONDS", "60")))
    ids = demo_ids()
    for number in range(rounds):
        for astronaut_id, astronaut in zip(ids, astronauts.values()):
            send_reading(astronaut_id, astronaut)
        print("ASTRA demo round", number + 1, "of", rounds, flush=True)
        if number + 1 < rounds:
            time.sleep(interval)


if __name__ == "__main__":
    main()
