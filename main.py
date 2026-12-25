"""Writes a report about a test log: python3 main.py examples/tests.log"""

import argparse
from pathlib import Path

from analyzer import FailureRate, failure_rates, parse_log, unusual_durations


def table(title: str, rates: list[FailureRate], rows: int = 5) -> list[str]:
    lines = [f"## {title}", "", "| Name | Failed | Runs | Failure rate |", "|---|---|---|---|"]
    lines += [f"| {rate.name} | {rate.failed} | {rate.total} | {rate.rate:.0%} |" for rate in rates[:rows]]
    return lines + [""]


def make_report(lines: list[str]) -> str:
    runs, broken_lines = parse_log(lines)
    failed = sum(not run.passed for run in runs)
    report = ["# Test report", "", f"{len(runs)} test runs, {failed} failed.", ""]
    report += table("Worst devices", failure_rates(runs, "device"))
    report += table("Worst tests, by software version", failure_rates(runs, "test", "version"))

    report += ["## Unusual durations", ""]
    unusual = unusual_durations(runs)
    report += [f"- {run.time}: {run.test} on {run.device} took {run.duration:.1f} s, normal is {normal:.1f} s"
               for run, normal in unusual] or ["None"]
    if broken_lines:
        report += ["", "## Lines that could not be read", "", ", ".join(map(str, broken_lines))]
    return "\n".join(report) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", default="examples/tests.log")
    parser.add_argument("--output", default="examples/report.md")
    arguments = parser.parse_args()

    report = make_report(Path(arguments.log).read_text().splitlines())
    Path(arguments.output).write_text(report)
    print(report)
    print(f"Saved {arguments.output}")


if __name__ == "__main__":
    main()
