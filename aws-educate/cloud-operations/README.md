# Getting Started with Cloud Operations — a local operations room

A monitoring room with no cloud in it: a synthetic metrics file, a dashboard, five alert rules, and one incident walked through its five stages.

## What is in the box

| file | what it is |
| --- | --- |
| `src/make_metrics.py` | writes the synthetic CSV, one row a minute, with two planted incidents and a disk that creeps up |
| `src/ops.py` | dashboard over the CSV plus the five alert rules, with an exit code a pipeline can use |
| `src/incident.py` | walks an incident timeline through detect, acknowledge, mitigate, resolve, review |
| `data/metrics.csv` | 30 rows, generated with seed 7, so it is the same file on every machine |
| `data/incident.json` | the incident used in the walk |
| `tests/test_ops.py` | 15 tests on the rules, the dashboard and the timeline |

## Run it

```bash
python3 src/make_metrics.py --minutes 30 --seed 7
python3 src/ops.py            # exit 1 when a CRITICAL alert fires
python3 src/incident.py
```

Real output:

```
metrics: metrics.csv, 30 samples, 2026-12-29T09:00:00+00:00 -> 2026-12-29T09:29:00+00:00

metric                last       min       max      mean
--------------------------------------------------------
requests              63.0      40.0      70.0      54.4
cpu_pct               22.5      18.0      95.0      34.9
mem_pct               52.4      40.7      95.0      50.5
disk_pct              82.3      62.0      82.3      72.2
latency_p95_ms       101.3      91.6    1194.9     241.0
error_rate_pct         0.0       0.0       9.5       1.0

alerts (first 12):
  CRITICAL 09:10  CPU_SATURATION   cpu above 85% for 3 samples
  CRITICAL 09:11  CPU_SATURATION   cpu above 85% for 3 samples
  CRITICAL 09:18  MEMORY_PRESSURE  memory 94.8% > 90%
  CRITICAL 09:18  LATENCY_SLO      p95 1194.9 ms > 800 ms
  CRITICAL 09:18  ERROR_BUDGET     errors 9.53% > 5%
  CRITICAL 09:19  MEMORY_PRESSURE  memory 93.2% > 90%
  CRITICAL 09:19  LATENCY_SLO      p95 1004.3 ms > 800 ms
  CRITICAL 09:19  ERROR_BUDGET     errors 7.17% > 5%
  CRITICAL 09:20  MEMORY_PRESSURE  memory 95.0% > 90%
  CRITICAL 09:20  LATENCY_SLO      p95 867.7 ms > 800 ms
  CRITICAL 09:20  ERROR_BUDGET     errors 7.59% > 5%
  WARNING  09:26  DISK_PRESSURE    disk 80.2% > 80%
  ... 3 more

15 alerts (11 critical): CPU_SATURATION x2, DISK_PRESSURE x4, ERROR_BUDGET x3, LATENCY_SLO x3, MEMORY_PRESSURE x3
exit=1
```

## The five rules

| rule | fires when | severity |
| --- | --- | --- |
| `CPU_SATURATION` | CPU above 85% for three samples in a row | CRITICAL |
| `MEMORY_PRESSURE` | memory above 90% | CRITICAL |
| `DISK_PRESSURE` | disk above 80% | WARNING |
| `LATENCY_SLO` | p95 above 800 ms | CRITICAL |
| `ERROR_BUDGET` | errors above 5% | CRITICAL |

A single noisy sample should not page anyone, which is why CPU needs three samples in a row and a dip resets the window. The tests pin that behaviour down.

## What this project taught

- An alert is a rule with a threshold **and** a duration. Without the duration, every spike becomes a page and people stop reading the pages.
- A dashboard answers "what is happening now"; the alert list answers "what needs a person". Mixing them is how an on-call engineer misses the second one.
- An incident timeline with times on each stage turns the review into arithmetic: the detect-to-acknowledge gap here was 3 minutes, the acknowledge-to-mitigate gap 13.

## Tests

```bash
python3 -m unittest discover -s tests    # 15 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**Your alert rules exit with a status code a pipeline can read. Why does a dashboard need an exit code at all?**

A dashboard is for a person, an exit code is for a machine, and the same rules have to serve both or they drift. If the only consumer is a human looking at a screen, the rules are never checked automatically and a broken threshold is discovered during an incident. The exit code lets CI run the rules against a known metrics file, so the alerting logic is tested like any other code.
