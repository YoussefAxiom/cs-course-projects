#!/usr/bin/env python3
"""Six ways a queue consumer goes wrong, each run through the simulator.

    python3 src/failure_matrix.py

Each row is a scenario, what the simulation did, and whether that matches what a
queue is supposed to do. This is the table the project asks for.
"""

from __future__ import annotations

from pathlib import Path

from queue_sim import Event, failing_handler, load_config, make_events, simulate


def run_case(name: str, config: dict, events: list[Event], handler, expect) -> dict:
    result = simulate(events, config, handler)
    ok = expect(result, events)
    return {"case": name, "processed": len(result.processed), "dead": len(result.dead), "ok": ok}


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    config = load_config(root / "configs" / "app.json")
    no_events_expected = lambda result, events: result.accounted_for == len(events)  # noqa: E731

    cases = []

    # 1. a handler that always succeeds
    events = make_events(10, 1)
    cases.append(run_case("happy path: 10 events, handler never fails", config, events,
                          failing_handler(set()), no_events_expected))

    # 2. one event always fails -> it must end in the dead letter queue
    events = make_events(10, 2)
    cases.append(run_case("one poison message", config, events,
                          failing_handler({"evt-04"}),
                          lambda result, events: result.dead == ["evt-04"] and len(result.processed) == 9))

    # 3. a flaky handler -> the event is retried, then processed
    events = make_events(10, 3)
    cases.append(run_case("handler fails twice then works", config, events,
                          failing_handler(set(), {"evt-02": 2}),
                          lambda result, events: result.processed.count("evt-02") == 1
                          and result.attempts["evt-02"] == 3))

    # 4. every event fails -> all of them dead-lettered, none lost
    events = make_events(6, 4)
    cases.append(run_case("handler is down for everything", config, events,
                          failing_handler({event.id for event in events}),
                          lambda result, events: len(result.dead) == len(events)))

    # 5. a smaller max receive count -> the same poison message dies sooner
    strict = dict(config, max_receive_count=1)
    events = make_events(5, 5)
    cases.append(run_case("max receive count of 1 kills on the first failure", strict, events,
                          failing_handler({"evt-01"}),
                          lambda result, events: result.attempts["evt-01"] == 1 and result.dead == ["evt-01"]))

    # 6. a batch size larger than the queue -> one batch, still no loss
    events = make_events(3, 6)
    cases.append(run_case("batch size larger than the queue", dict(config, batch_size=10), events,
                          failing_handler({"evt-02"}),
                          lambda result, events: result.accounted_for == len(events)))

    print(f"{'case':<52}{'processed':>10}{'dead':>6}{'ok':>5}")
    print("-" * 73)
    for case in cases:
        print(f"{case['case']:<52}{case['processed']:>10}{case['dead']:>6}{'yes' if case['ok'] else 'NO':>5}")
    failures = [case for case in cases if not case["ok"]]
    print()
    print(f"{len(cases) - len(failures)}/{len(cases)} cases behave the way a queue must")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
