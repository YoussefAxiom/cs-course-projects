#!/usr/bin/env python3
"""A queue and a function, simulated locally: no cloud, no network, no loss.

    python3 src/queue_sim.py
    python3 src/queue_sim.py --config configs/app.json --events 10 --seed 5

The point of the simulation is the rule every queue makes and every hand-written
worker breaks: an event is either processed, retried, or moved to the dead letter
queue. It is never dropped. The run ends with a count check that says so.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Event:
    id: str
    payload: dict
    receives: int = 0
    state: str = "queued"      # queued | processed | dead


@dataclass
class Result:
    processed: list[str] = field(default_factory=list)
    dead: list[str] = field(default_factory=list)
    attempts: dict[str, int] = field(default_factory=dict)

    @property
    def accounted_for(self) -> int:
        return len(self.processed) + len(self.dead)


def load_config(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def make_events(count: int, seed: int) -> list[Event]:
    rng = random.Random(seed)
    return [
        Event(id=f"evt-{index:02d}", payload={"size_kb": rng.randint(80, 4000), "format": rng.choice(["jpg", "png"])})
        for index in range(1, count + 1)
    ]


def failing_handler(fail_ids: set[str], fail_times: dict[str, int] | None = None):
    """A handler that always fails for some events and a few times for others."""
    seen: Counter = Counter()

    def handler(event: Event) -> bool:
        seen[event.id] += 1
        if event.id in fail_ids:
            return False
        if fail_times and seen[event.id] <= fail_times.get(event.id, 0):
            return False
        return True

    return handler


def simulate(events: list[Event], config: dict, handler) -> Result:
    result = Result()
    queue = list(events)
    batch_size = config.get("batch_size", 5)
    max_receives = config.get("max_receive_count", 3)

    while queue:
        batch, queue = queue[:batch_size], queue[batch_size:]
        for event in batch:
            event.receives += 1
            if handler(event):
                event.state = "processed"
                result.processed.append(event.id)
            elif event.receives >= max_receives:
                event.state = "dead"
                result.dead.append(event.id)
            else:
                queue.append(event)          # back on the queue, exactly like a retry
            result.attempts[event.id] = event.receives
    return result


def report(events: list[Event], result: Result, config: dict) -> list[str]:
    lines = [
        f"function: {config['function']}   queue: {config['queue']}   dlq: {config['dead_letter_queue']}",
        f"batch {config['batch_size']}   visibility {config['visibility_timeout_s']}s   max receives {config['max_receive_count']}",
        "",
        f"{'event':<10}{'receives':<10}{'state'}",
        "-" * 34,
    ]
    for event in events:
        lines.append(f"{event.id:<10}{event.receives:<10}{event.state}")
    retried = [event.id for event in events if event.receives > 1]
    lines += [
        "",
        f"processed: {len(result.processed)}   dead-lettered: {len(result.dead)}   retried at least once: {len(retried)}",
        f"accounted for: {result.accounted_for} of {len(events)}",
        "RESULT: " + ("PASS - every event is either processed or in the dead letter queue" if result.accounted_for == len(events) else "FAIL - events went missing"),
    ]
    return lines


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Simulate a queue and a function locally.")
    parser.add_argument("--config", type=Path, default=root / "configs" / "app.json")
    parser.add_argument("--events", type=int, default=10)
    parser.add_argument("--seed", type=int, default=5)
    parser.add_argument("--fail", default="evt-03,evt-07", help="comma separated ids that always fail")
    parser.add_argument("--flaky", default="evt-05", help="comma separated ids that fail twice then succeed")
    args = parser.parse_args()

    config = load_config(args.config)
    events = make_events(args.events, args.seed)
    fail_ids = {value for value in args.fail.split(",") if value}
    flaky = {value for value in args.flaky.split(",") if value}
    handler = failing_handler(fail_ids, {event_id: 2 for event_id in flaky})

    result = simulate(events, config, handler)
    print("\n".join(report(events, result, config)))
    return 0 if result.accounted_for == len(events) else 1


if __name__ == "__main__":
    raise SystemExit(main())
