"""横截面相对强弱排名（纯函数：个股/板块收益减基准，按超额排名）。"""
from dataclasses import dataclass


@dataclass(frozen=True)
class StrengthRank:
    symbol: str
    excess: float
    rank: int


def relative_strength(returns: dict, benchmark_return: float) -> list:
    if not returns:
        raise ValueError("returns must not be empty")
    ordered = sorted(returns.items(), key=lambda kv: kv[1], reverse=True)
    out, prev_ret, prev_rank = [], None, 0
    for i, (symbol, ret) in enumerate(ordered, start=1):
        rank = prev_rank if ret == prev_ret else i
        out.append(StrengthRank(symbol, ret - benchmark_return, rank))
        prev_ret, prev_rank = ret, rank
    return out
