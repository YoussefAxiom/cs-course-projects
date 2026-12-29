# Getting Started with Compute — a local instance simulation

A small model of a compute instance: the states it can be in, the moves between them, three configurations, and a run log that shows what a day of start/stop actually costs.

## What is in the box

| file | what it is |
| --- | --- |
| `src/instance.py` | the state machine: `pending -> running -> stopped -> terminated`, with the moves that are allowed |
| `src/simulate.py` | runs a config through a scripted day and prints the run log |
| `configs/small.json`, `medium.json`, `large.json` | three machine sizes with a workload written next to each |
| `scenario.json` | the day: start, stop, start, stop, terminate |
| `tests/test_instance.py` | 11 tests on the state machine and the simulation |

## Run it

```bash
python3 src/simulate.py configs/small.json
python3 src/simulate.py configs/large.json scenario.json --out run-log.txt
```

Real output for the small configuration:

```
config: small: 2 vCPU, 4 GiB RAM, 20 GiB disk, 0.023/h, state=pending, running=0s, cost=0.0
workload: A static site and a cron job that rebuilds it twice a day.

step 1: start     -> running    running_total=900s cost=0.0057
step 2: stop      -> stopped    running_total=900s cost=0.0057
step 3: start     -> running    running_total=2700s cost=0.0173
step 4: stop      -> stopped    running_total=2700s cost=0.0173
step 5: terminate -> terminated running_total=2700s cost=0.0173

final state: terminated
running time: 2700s (0.75 h)
cost: 0.0173
if it had run all day: 0.552
```

## The model, and why it is this small

Four states and three actions are enough to make the point the course makes: you pay for the time an instance is **running**, not for the time it exists. The simulation refuses a move that is not in the table (`stop` on a pending instance, `start` after `terminate`), and a refused step is logged instead of crashing the run, because a real runbook has to survive a wrong click.

`seconds` on each event is how long the instance stays in the state that event moves it into. That is why a `stop` costs nothing and a `start` costs everything.

## What this project taught

- The expensive part of compute is idle time. The same workload costs 0.0173 on the small size and 0.276 on the large one for identical usage, and running either all day would cost 0.552 and 8.832.
- A state machine written down as a table is easier to review than a chain of `if`s, and it makes the illegal moves obvious.

## Tests

```bash
python3 -m unittest discover -s tests    # 11 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**Why model instance states as an explicit state machine instead of calling start and stop?**

Because the interesting bugs live in the transitions, not in the verbs. `terminated` cannot go back to `running`, `pending` cannot be stopped before it exists, and a double start should not create a second instance - none of that is expressible if the code is a set of functions that each do one thing. The machine makes the illegal moves impossible to write and the legal ones testable.
