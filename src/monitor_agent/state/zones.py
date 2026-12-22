"""估值锚三区判定（纯函数，锚参数传入，不接数据源）。"""
from dataclasses import dataclass
from datetime import date
from enum import Enum

from monitor_agent.types import StateChange


class Zone(Enum):
    CHEAP = "cheap"
    FAIR = "fair"
    EXPENSIVE = "expensive"


@dataclass(frozen=True)
class Anchor:
    symbol: str
    cheap_below: float
    expensive_above: float
    basis: str
    as_of: date

    def __post_init__(self):
        if not self.cheap_below < self.expensive_above:
            raise ValueError("cheap_below must be < expensive_above")


def classify_zone(price: float, anchor: Anchor) -> Zone:
    if price < anchor.cheap_below:
        return Zone.CHEAP
    if price > anchor.expensive_above:
        return Zone.EXPENSIVE
    return Zone.FAIR


def distance_to_anchor(price: float, anchor: Anchor) -> dict:
    return {
        "to_cheap_pct": price / anchor.cheap_below - 1,
        "to_expensive_pct": anchor.expensive_above / price - 1,
    }


def zone_change(old: Zone, new: Zone, anchor: Anchor, trade_date: date):
    if old is new:
        return None
    return StateChange(anchor.symbol, "zone", f"{old.value}->{new.value}", trade_date)
