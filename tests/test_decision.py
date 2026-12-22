from datetime import date

from monitor_agent.state.decision import DecisionLine, check_decision_lines

D = date(2026, 12, 22)
LINES = [
    DecisionLine("SPX", "support", 7240.0, "below", tier="warn"),
    DecisionLine("SPX", "support", 6910.39, "below", tier="critical"),
    DecisionLine("000831", "target", 55.0, "above", tier="info"),
]


def test_no_trigger_inside_range():
    assert check_decision_lines({"SPX": 7300.0, "000831": 44.04}, LINES, D, set()) == []


def test_below_trigger_fires():
    out = check_decision_lines({"SPX": 7200.0}, LINES, D, set())
    assert len(out) == 1 and out[0].rule_kind == "support" and "warn" in out[0].detail


def test_same_tier_same_day_not_repeated():
    fired = {("SPX", "support", "warn", D)}
    assert check_decision_lines({"SPX": 7200.0}, LINES, D, fired) == []
    # 次日可再报
    assert len(check_decision_lines({"SPX": 7200.0}, LINES, date(2026, 12, 23), fired)) == 1


def test_deeper_tier_still_fires():
    fired = {("SPX", "support", "warn", D)}
    out = check_decision_lines({"SPX": 6900.0}, LINES, D, fired)
    assert len(out) == 1 and "critical" in out[0].detail


def test_above_trigger_and_missing_price_skipped():
    out = check_decision_lines({"000831": 55.2}, LINES, D, set())
    assert len(out) == 1 and out[0].symbol == "000831"
