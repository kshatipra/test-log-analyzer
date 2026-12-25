import pytest

from analyzer import TestRun, failure_rates, parse_log, unusual_durations

GOOD_LINE = "2026-01-12 08:00:00 device=D01 version=2.0 test=self_test result=PASS duration=2.05s"


def run(device="D01", version="2.0", test="self_test", passed=True, duration=2.0):
    return TestRun("2026-01-12 08:00:00", device, version, test, passed, duration)


def test_reads_a_line():
    runs, broken = parse_log([GOOD_LINE])
    assert runs == [run(duration=2.05)]
    assert broken == []


@pytest.mark.parametrize("line", [
    "nonsense",
    GOOD_LINE.replace("PASS", "MAYBE"),
    GOOD_LINE.replace("2.05s", "fast"),
    GOOD_LINE.replace("device=D01 ", ""),
])
def test_reports_broken_lines_instead_of_crashing(line):
    runs, broken = parse_log([GOOD_LINE, "", line])
    assert len(runs) == 1
    assert broken == [3]


def test_worst_group_comes_first():
    rates = failure_rates([run("D01"), run("D02", passed=False), run("D02")], "device")
    assert [(rate.name, rate.rate) for rate in rates] == [("D02", 0.5), ("D01", 0.0)]


def test_can_group_by_two_fields():
    rates = failure_rates([run(version="2.0"), run(version="2.1", passed=False)], "test", "version")
    assert rates[0].name == "self_test, 2.1"


def test_finds_the_slow_run():
    slow = run(duration=12.0)
    runs = [run(duration=d) for d in (1.9, 2.0, 2.0, 2.1, 1.95, 2.05)] + [slow]
    assert [found for found, _ in unusual_durations(runs)] == [slow]


def test_identical_durations_are_not_unusual():
    assert unusual_durations([run(), run(), run()]) == []
