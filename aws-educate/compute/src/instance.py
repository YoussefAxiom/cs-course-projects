"""A tiny model of a compute instance: the states it can be in and the moves between them."""

from __future__ import annotations

from dataclasses import dataclass, field

STATES = ("pending", "running", "stopped", "terminated")

# action -> (allowed source states, resulting state)
TRANSITIONS: dict[str, tuple[tuple[str, ...], str]] = {
    "start": (("pending", "stopped"), "running"),
    "stop": (("running",), "stopped"),
    "terminate": (("pending", "running", "stopped"), "terminated"),
}


class InvalidTransition(RuntimeError):
    """Raised when an action is asked for in a state that does not allow it."""


@dataclass
class Instance:
    name: str
    vcpu: int
    memory_gb: int
    disk_gb: int
    price_per_hour: float
    state: str = "pending"
    running_seconds: int = 0
    history: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.state not in STATES:
            raise ValueError(f"unknown state {self.state!r}")
        self.history.append(f"created in {self.state}")

    def apply(self, action: str, seconds: int = 0) -> str:
        """Apply one action and return the new state.

        ``seconds`` is how long the instance stays in the resulting state before
        the next event, so only a move into ``running`` adds to the bill.
        """
        if action not in TRANSITIONS:
            raise InvalidTransition(f"unknown action {action!r}")
        allowed, result = TRANSITIONS[action]
        if self.state not in allowed:
            raise InvalidTransition(f"cannot {action} an instance that is {self.state}")
        if result == "running":
            self.running_seconds += seconds
        self.state = result
        self.history.append(f"{action} -> {result} (+{seconds}s)")
        return self.state

    @property
    def hourly_cost(self) -> float:
        return round(self.price_per_hour, 4)

    @property
    def cost(self) -> float:
        """What the running time so far costs, in the currency of the price list."""
        return round(self.running_seconds / 3600 * self.price_per_hour, 4)

    def describe(self) -> str:
        return (
            f"{self.name}: {self.vcpu} vCPU, {self.memory_gb} GiB RAM, {self.disk_gb} GiB disk, "
            f"{self.hourly_cost}/h, state={self.state}, running={self.running_seconds}s, cost={self.cost}"
        )
