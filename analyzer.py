"""Reads test logs and finds out where the failures come from."""

import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from statistics import median

LINE = re.compile(
    r"(?P<time>\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) device=(?P<device>\S+) version=(?P<version>\S+) "
    r"test=(?P<test>\S+) result=(?P<result>PASS|FAIL) duration=(?P<duration>\d+(\.\d+)?)s\s*$")


@dataclass(frozen=True)
class TestRun:
    __test__ = False  # tells pytest that this is not a test class

    time: str
    device: str
    version: str
    test: str
    passed: bool
    duration: float


@dataclass(frozen=True)
class FailureRate:
    name: str
    failed: int
    total: int

    @property
    def rate(self) -> float:
        return self.failed / self.total


def parse_log(lines: Iterable[str]) -> tuple[list[TestRun], list[int]]:
    """Returns all test runs, and the numbers of the lines that could not be read."""
    runs, broken_lines = [], []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        match = LINE.match(line)
        if match is None:
            broken_lines.append(number)
            continue
        runs.append(TestRun(match["time"], match["device"], match["version"], match["test"],
                            match["result"] == "PASS", float(match["duration"])))
    return runs, broken_lines


def failure_rates(runs: list[TestRun], *fields: str) -> list[FailureRate]:
    """Groups the runs, for example by "device" or by "test" and "version". Worst group first."""
    groups = defaultdict(list)
    for run in runs:
        groups[", ".join(getattr(run, field) for field in fields)].append(run)
    rates = [FailureRate(name, sum(not run.passed for run in group), len(group))
             for name, group in groups.items()]
    return sorted(rates, key=lambda rate: (-rate.rate, rate.name))


def unusual_durations(runs: list[TestRun], limit: float = 8.0) -> list[tuple[TestRun, float]]:
    """Finds runs that took much longer or shorter than the same test normally does.

    Uses the median and not the average, because one extreme value would pull the average
    towards itself and so hide the very problem we are looking for.
    """
    by_test = defaultdict(list)
    for run in runs:
        by_test[run.test].append(run)

    unusual = []
    for group in by_test.values():
        normal = median(run.duration for run in group)
        usual_distance = median(abs(run.duration - normal) for run in group)
        unusual += [(run, normal) for run in group
                    if usual_distance > 0 and abs(run.duration - normal) > limit * usual_distance]
    return unusual
