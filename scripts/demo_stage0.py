"""阶段0验收演示：合成样本（数据源实测见 docs/interrogate）落库+查询。"""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from monitor_agent.data.store import BarStore
from monitor_agent.types import Bar

store = BarStore()
sample = [
    Bar("SOXX", date(2026, 12, 18), 99, 101, 98, 100, 1e6, 0.99),
    Bar("SOXX", date(2026, 12, 19), 100, 103, 100, 102, 1.2e6, 0.99),
    Bar("000831", date(2026, 12, 22), 43.85, 45.45, 43.70, 44.04, 5e7, 1.0),
]
store.upsert_bars(sample)
store.upsert_bars(sample)  # 幂等重跑
for sym in ("SOXX", "000831"):
    print(store.summary(sym))
