"""决策线触发判定（纯函数；同档同日不重复由调用方传入已报集合）。"""
from dataclasses import dataclass
from datetime import date

from monitor_agent.types import StateChange


@dataclass(frozen=True)
class DecisionLine:
    symbol: str
    kind: str
    threshold: float
    direction: str  # "below" | "above"
    tier: str = "info"

    def __post_init__(self):
        if self.direction not in ("below", "above"):
            raise ValueError(f"bad direction {self.direction}")


def check_decision_lines(prices: dict, lines: list, trade_date: date, already_fired: set) -> list:
    out = []
    for line in lines:
        price = prices.get(line.symbol)
        if price is None:
            continue
        hit = price < line.threshold if line.direction == "below" else price > line.threshold
        key = (line.symbol, line.kind, line.tier, trade_date)
        if hit and key not in already_fired:
            out.append(StateChange(
                line.symbol, line.kind,
                f"{line.tier}: {price} {line.direction} {line.threshold}", trade_date))
    return out
