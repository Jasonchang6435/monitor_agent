import pytest

from monitor_agent.state.strength import relative_strength


def test_rank_by_excess_return():
    # 创新药板块内：CXO vs 其他，基准为医药二级板块均值
    ranks = relative_strength({"CXO": 0.06, "INNOV_A": 0.02, "INNOV_B": -0.01}, benchmark_return=0.01)
    assert [r.symbol for r in ranks] == ["CXO", "INNOV_A", "INNOV_B"]
    assert ranks[0].rank == 1 and abs(ranks[0].excess - 0.05) < 1e-9


def test_ties_share_rank():
    ranks = relative_strength({"A": 0.03, "B": 0.03, "C": 0.01}, benchmark_return=0.0)
    assert [r.rank for r in ranks] == [1, 1, 3]


def test_empty_rejected():
    with pytest.raises(ValueError):
        relative_strength({}, benchmark_return=0.0)
