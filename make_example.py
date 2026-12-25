"""Writes examples/tests.log with invented devices and three hidden problems."""

import random
from datetime import datetime, timedelta

random.seed(3)
TESTS = {"self_test": 2.0, "voltage_check": 5.0, "signal_quality": 12.0, "network_connection": 4.0}
time = datetime(2026, 1, 12, 8, 0)

with open("examples/tests.log", "w") as file:
    for run in range(12):
        for number in range(1, 9):
            version = "2.1" if run >= 6 else "2.0"
            for test, normal_duration in TESTS.items():
                duration = random.gauss(normal_duration, normal_duration * 0.05)
                result = "FAIL" if random.random() < 0.02 else "PASS"
                if test == "signal_quality" and version == "2.1" and random.random() < 0.4:
                    result = "FAIL"          # problem 1: the new version broke this test
                if number == 5 and random.random() < 0.3:
                    result = "FAIL"          # problem 2: this device is broken
                if test == "network_connection" and number == 2 and run == 9:
                    duration *= 6            # problem 3: one run took far too long
                file.write(f"{time:%Y-%m-%d %H:%M:%S} device=D{number:02} version={version} "
                           f"test={test} result={result} duration={duration:.2f}s\n")
                time += timedelta(seconds=round(duration) + 1)
    file.write("this line is broken on purpose\n")
print("Saved examples/tests.log")
