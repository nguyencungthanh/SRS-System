"""What a scenario is: initial fleet, virtual passengers, scripted inputs, network rules."""

from dataclasses import dataclass, replace

from contracts.config import DEFAULT_PASSENGER_KG, DEFAULT_POLICY, WEAR_MONTH_S, Policy
from contracts.enums import Direction
from contracts.messages import CabinInit, Message

DROP = "drop"
DELAY = "delay"


@dataclass(frozen=True, kw_only=True)
class PassengerIntent:
    """One virtual passenger: presses the Hall Call at ``t`` and rides to ``destination`` (D-56)."""

    t: float
    passenger_id: str
    origin: int
    destination: int
    weight_kg: float = DEFAULT_PASSENGER_KG

    @property
    def direction(self) -> Direction:
        return Direction.UP if self.destination > self.origin else Direction.DOWN


@dataclass(frozen=True, kw_only=True)
class NetworkRule:
    """Drop or delay the ``nth`` module output matching ``msg_type`` / ``car_id`` (D-57)."""

    msg_type: str  # message class name, e.g. "RouteReply"
    action: str  # DROP or DELAY
    car_id: str | None = None
    nth: int = 1
    delay_s: float = 0.0


@dataclass(frozen=True, kw_only=True)
class Scenario:
    name: str
    fleet: tuple[CabinInit, ...]
    duration_s: float
    description: str = ""
    passengers: tuple[PassengerIntent, ...] = ()
    inputs: tuple[Message, ...] = ()  # scripted inputs (faults, missions, LOADED, ...)
    policy: Policy = DEFAULT_POLICY
    network: tuple[NetworkRule, ...] = ()
    # Wear NFR (D-76, D-79): the length of a "month"; trip counters reset every
    # WEAR_RESET_MONTHS months. Wear studies shorten it to cover months in hours.
    wear_month_s: float = WEAR_MONTH_S
    manual_mode: bool = False

    def for_manual_play(self) -> "Scenario":
        """Use the scenario's fleet layout and policy for an open-ended manual session."""
        return replace(
            self,
            fleet=tuple(CabinInit(car_id=car.car_id, floor=car.floor) for car in self.fleet),
            duration_s=float("inf"),
            passengers=(),
            inputs=(),
            network=(),
            wear_month_s=WEAR_MONTH_S,
            manual_mode=True,
        )
