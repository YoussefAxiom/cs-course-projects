# Getting Started with Serverless — a queue and a function, simulated locally

A queue, a function and a dead letter queue, all in one process. Ten synthetic events go in, and the run ends with a count that proves every event was either processed or moved to the dead letter queue. Then six failure cases run through the same simulator to show the behaviours a real queue has to get right.

## What is in the box

| file | what it is |
| --- | --- |
| `configs/app.json` | the function, the queue, the batch size, the visibility timeout, the max receive count and the DLQ |
| `src/queue_sim.py` | the simulator: events, retries, dead lettering, and a report that accounts for every event |
| `src/failure_matrix.py` | six failure cases with the expected behaviour of each |
| `tests/test_queue_sim.py` | 10 tests |

## Run it

```bash
python3 src/queue_sim.py                 # 10 events, two that always fail, one that is flaky
python3 src/failure_matrix.py            # the six cases
```

Real output:

```
processed: 8   dead-lettered: 2   retried at least once: 3
accounted for: 10 of 10
RESULT: PASS - every event is either processed or in the dead letter queue
```

```
happy path: 10 events, handler never fails                  10     0  yes
one poison message                                           9     1  yes
handler fails twice then works                              10     0  yes
handler is down for everything                               0     6  yes
max receive count of 1 kills on the first failure            4     1  yes
batch size larger than the queue                             2     1  yes

6/6 cases behave the way a queue must
```

## The rule the whole project is about

An event is processed, retried, or dead-lettered. It is never silently dropped. The simulator keeps the queue as a plain list and re-appends a failed event, which is exactly what a visibility timeout does in a real queue, and the run ends with `accounted_for == len(events)` as an assertion rather than a hope.

## What this project taught

- The interesting part of serverless is not the function, it is what happens to the event the function could not handle. A dead letter queue with a max receive count is the difference between a bug you can see and a bug you cannot.
- A batch bigger than the queue, a max receive count of 1, and a handler that fails every time are all cases worth writing down before they happen in production.

## Tests

```bash
python3 -m unittest discover -s tests    # 10 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**Why must the run end with a count that accounts for every event?**

Because a queue's failure mode is a lost message, and a lost message does not raise an error. Counting in (events produced) against out (processed plus dead-lettered) is the only way to notice that an event vanished during a retry or a visibility timeout. Any test that only checks "the handler worked" would pass while quietly dropping the events that never reached it.
