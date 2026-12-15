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


# Synthetic exercise only. Each tuple is (heart rate, oxygen, temperature,
# stress on the API's 0-10 scale). Risk labels come from Spring Boot.
def sample(person, phase):
    base = person["heart_rate"]
    if phase == 0:  # back to baseline after the exercise
        return base + random.randint(-2, 2), 98, 36.8, 3
    if phase == 1:  # rising workload
        return random.randint(95, 105), 96, 37.2, random.randint(8, 9)
    if phase == 2:  # oxygen dip
        return random.randint(106, 117), random.randint(86, 89), 37.4, 7
    if phase == 3:  # combined excursion
        return random.randint(124, 138), random.randint(83, 87), 38.8, 9
    return (base + random.randint(-4, 4),
            min(100, person["spo2"] + random.randint(-1, 1)),
            round(person["temperature"] + random.uniform(-0.2, 0.2), 1),
            round(person["stress_level"] / 10) + random.randint(-1, 1))


def send_reading(astronaut_id, person, phase):
    hr, oxygen, temp, stress = sample(person, phase)
    api("/health-readings", {
        "astronautId": astronaut_id, "heartRate": hr, "spo2": oxygen,
        "temperature": temp, "stressLevel": stress
    })


def main():
    rounds = max(1, min(240, int(os.getenv("ASTRA_ROUNDS", "1"))))
    interval = max(3, int(os.getenv("ASTRA_INTERVAL_SECONDS", "3")))
    ids = demo_ids()
    crew = list(zip(ids, astronauts.values()))
    # Start with four distinct scenarios. Rotate every five ticks (15 seconds by default).
    # Hold high readings between transitions to avoid duplicate alert rows.
    for number in range(rounds):
        start = time.monotonic()
        for index, (astronaut_id, person) in enumerate(crew):
            phase = (index + number // 5) % 4
            final = rounds > 1 and number == rounds - 1
            if final or rounds == 1:
                phase = 0
            elif number % 5 and phase in (2, 3):
                continue
            elif number % 5 and phase == 0:
                phase = 4
            send_reading(astronaut_id, person, phase)
        print("ASTRA demo round", number + 1, "of", rounds, flush=True)
        if number + 1 < rounds:
            time.sleep(max(0, interval - (time.monotonic() - start)))


if __name__ == "__main__":
    main()
