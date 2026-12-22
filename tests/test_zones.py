from datetime import date

import pytest

from monitor_agent.state.zones import Anchor, Zone, classify_zone, distance_to_anchor, zone_change

ANCHOR = Anchor(symbol="TSM", cheap_below=280.0, expensive_above=360.0,
                basis="cost-zone rule", as_of=date(2026, 12, 22))


def test_classify_three_zones():
    assert classify_zone(270.0, ANCHOR) is Zone.CHEAP
    assert classify_zone(341.76, ANCHOR) is Zone.FAIR
    assert classify_zone(365.0, ANCHOR) is Zone.EXPENSIVE


def test_boundary_inclusive_fair():
    assert classify_zone(280.0, ANCHOR) is Zone.FAIR
    assert classify_zone(360.0, ANCHOR) is Zone.FAIR


def test_invalid_anchor_rejected():
    with pytest.raises(ValueError):
        Anchor(symbol="X", cheap_below=360.0, expensive_above=280.0, basis="b", as_of=date(2026, 12, 22))


def test_distance_to_anchor_pct():
    d = distance_to_anchor(341.76, ANCHOR)
    assert abs(d["to_cheap_pct"] - (341.76 / 280.0 - 1)) < 1e-9
    assert abs(d["to_expensive_pct"] - (360.0 / 341.76 - 1)) < 1e-9


def test_zone_change_only_on_transition():
    assert zone_change(Zone.FAIR, Zone.FAIR, ANCHOR, date(2026, 12, 22)) is None
    c = zone_change(Zone.FAIR, Zone.CHEAP, ANCHOR, date(2026, 12, 22))
    assert c.symbol == "TSM" and "cheap" in c.detail
