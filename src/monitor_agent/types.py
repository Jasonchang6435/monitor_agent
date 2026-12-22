from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Bar:
    """不复权 OHLCV + 复权因子。trade_date 为标的本地市场日期。"""
    symbol: str
    trade_date: date
    open: float
    high: float
    low: float
    close: float
    volume: float
    adj_factor: float = 1.0
    source: str = "synthetic"

    @property
    def adj_close(self) -> float:
        return self.close * self.adj_factor


@dataclass(frozen=True)
class Rule:
    symbol: str
    kind: str
    threshold: float
    basis: str
    as_of: date


@dataclass(frozen=True)
class StateChange:
    symbol: str
    rule_kind: str
    detail: str
    trade_date: date
