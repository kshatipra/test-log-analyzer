# Test log analyzer

When hundreds of automated tests run every day, the question is rarely "did something fail?" but "is it the device, the new software version or the test?" This script reads a test log and writes a short report that helps to answer that.

The example log has 384 test runs with some problems hidden in it. The report shows them:

- Device D05 fails 38 % of its tests, the other devices 10 % or less. The device is probably broken.
- `signal_quality` fails in 46 % of the runs with version 2.1, but only 10 % with version 2.0. The update probably broke something.
- One `network_connection` test took 24 s instead of 4 s. It passed, so nobody would have noticed.

See the full report in [examples/report.md](examples/report.md).

## Run it

Python 3.10 or newer, no libraries needed.

```
python3 main.py examples/tests.log --output report.md
```

A line in the log looks like this:

```
2026-01-12 08:00:00 device=D01 version=2.0 test=self_test result=PASS duration=2.05s
```

If your logs look different, change the pattern `LINE` at the top of `analyzer.py`. Lines that don't fit are listed in the report instead of being skipped silently.

## Finding slow tests

The usual way is average and standard deviation. But one extreme value also changes the average, and can hide itself like that. So the script uses the median, and the median distance from it. A test is reported when it is more than 8 of these distances away from normal.

Tests: `pip install pytest`, then `pytest`. All data is made up by `make_example.py`.
