from datetime import date

from monitor_agent.data.store import BarStore
from monitor_agent.types import Bar

SAMPLE = [
    Bar("SOXX", date(2026, 12, 18), 99, 101, 98, 100, 1e6, 0.99, "synthetic"),
    Bar("SOXX", date(2026, 12, 19), 100, 103, 100, 102, 1.2e6, 0.99, "synthetic"),
    Bar("000831", date(2026, 12, 22), 43.85, 45.45, 43.70, 44.04, 5e7, 1.0, "synthetic"),
]


def test_idempotent_upsert():
    store = BarStore()
    store.upsert_bars(SAMPLE)
    store.upsert_bars(SAMPLE)  # 重跑不产生重复行
    assert store.summary("SOXX")["rows"] == 2
    assert store.summary("000831")["rows"] == 1


def test_revision_audit():
    store = BarStore()
    store.upsert_bars(SAMPLE)
    corrected = Bar("SOXX", date(2026, 12, 19), 100, 103, 100, 102, 1.2e6, 0.98, "synthetic")
    store.upsert_bars([corrected])
    revs = store.con.execute("SELECT old_adj_factor, new_adj_factor FROM bar_revisions").fetchall()
    assert revs == [(0.99, 0.98)]


def test_acceptance_query():
    store = BarStore()
    store.upsert_bars(SAMPLE)
    s = store.summary("SOXX")
    assert s["latest"] == date(2026, 12, 19)
    assert abs(s["adj_close"] - 102 * 0.99) < 1e-9
    assert store.latest_date("000831") == date(2026, 12, 22)


def test_empty_store_query():
    store = BarStore()
    s = store.summary("SOXX")
    assert s["rows"] == 0 and s["latest"] is None and s["adj_close"] is None
    assert store.latest_date("SOXX") is None
    assert store.bars("SOXX") == []


def test_market_local_date_kept_as_given():
    # 美股 12-22 收盘 = CST 12-23 凌晨，trade_date 必须是市场本地日期，不做时区平移
    store = BarStore()
    store.upsert_bars([Bar("TSM", date(2026, 12, 22), 340, 345, 338, 341.76, 1e7, 1.0, "synthetic")])
    assert store.latest_date("TSM") == date(2026, 12, 22)
    assert store.bars("TSM")[0].trade_date == date(2026, 12, 22)


def test_unchanged_rerun_writes_no_revision():
    store = BarStore()
    store.upsert_bars(SAMPLE)
    store.upsert_bars(SAMPLE)
    assert store.con.execute("SELECT count(*) FROM bar_revisions").fetchone()[0] == 0
