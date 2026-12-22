"""行情唯一 owner：DuckDB 存不复权价+复权因子，变更留审计。"""
import duckdb

from monitor_agent.types import Bar

_SCHEMA = """
CREATE TABLE IF NOT EXISTS bars (
    symbol VARCHAR NOT NULL,
    trade_date DATE NOT NULL,
    open DOUBLE, high DOUBLE, low DOUBLE, close DOUBLE,
    volume DOUBLE, adj_factor DOUBLE, source VARCHAR,
    PRIMARY KEY (symbol, trade_date)
);
CREATE TABLE IF NOT EXISTS bar_revisions (
    symbol VARCHAR, trade_date DATE,
    old_close DOUBLE, new_close DOUBLE,
    old_adj_factor DOUBLE, new_adj_factor DOUBLE,
    revised_at TIMESTAMP DEFAULT current_timestamp
);
"""


class BarStore:
    def __init__(self, path: str = ":memory:"):
        self.con = duckdb.connect(path)
        self.con.execute(_SCHEMA)

    def upsert_bars(self, bars: list[Bar]) -> int:
        """幂等 upsert；已有行数值变化时先写审计表再更新。返回处理行数。"""
        for b in bars:
            old = self.con.execute(
                "SELECT close, adj_factor FROM bars WHERE symbol=? AND trade_date=?",
                [b.symbol, b.trade_date],
            ).fetchone()
            if old and (old[0] != b.close or old[1] != b.adj_factor):
                self.con.execute(
                    "INSERT INTO bar_revisions (symbol, trade_date, old_close, new_close,"
                    " old_adj_factor, new_adj_factor) VALUES (?,?,?,?,?,?)",
                    [b.symbol, b.trade_date, old[0], b.close, old[1], b.adj_factor],
                )
            self.con.execute(
                "INSERT OR REPLACE INTO bars VALUES (?,?,?,?,?,?,?,?,?)",
                [b.symbol, b.trade_date, b.open, b.high, b.low, b.close,
                 b.volume, b.adj_factor, b.source],
            )
        return len(bars)

    def bars(self, symbol: str) -> list[Bar]:
        rows = self.con.execute(
            "SELECT symbol, trade_date, open, high, low, close, volume, adj_factor, source"
            " FROM bars WHERE symbol=? ORDER BY trade_date",
            [symbol],
        ).fetchall()
        return [Bar(*r) for r in rows]

    def latest_date(self, symbol: str):
        row = self.con.execute(
            "SELECT max(trade_date) FROM bars WHERE symbol=?", [symbol]
        ).fetchone()
        return row[0] if row else None

    def summary(self, symbol: str) -> dict:
        """验收查询：行数、数据截至日、最新复权收盘。"""
        row = self.con.execute(
            "SELECT count(*), max(trade_date), arg_max(close*adj_factor, trade_date)"
            " FROM bars WHERE symbol=?",
            [symbol],
        ).fetchone()
        return {"symbol": symbol, "rows": row[0], "latest": row[1], "adj_close": row[2]}
