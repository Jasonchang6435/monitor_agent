# monitor_agent 架构（architect 审计，2026-12-22）

心智模型：日频规则引擎 + 状态机，不是交易机器人。系统只监控/计算/报警/给选项，Jason 本人执行。

## 两种模块形状

### 形状 A：分层管道 + 单状态 owner（选定）

```
config/watchlist.yaml ──seed──▶ state.db (SQLite, 状态唯一 owner)
数据源 adapter ──Bar[]──▶ data.store (DuckDB, 行情唯一 owner)
                              │ 只读查询
              ┌───────────────┼────────────────┐
           backtest        state.engine      alerts
        (bt/vectorbt,     (纯函数: bars+rules   (去重/冷却
         离线产参数)        → StateChange[])      → 邮件)
                              │
                        state.db 回写状态/报警/否决
```

核心类型（`src/monitor_agent/types.py`）：

```python
@dataclass(frozen=True)
class Bar:            # 不复权 OHLCV + 复权因子，trade_date 为标的本地市场日期
    symbol: str; trade_date: date
    open: float; high: float; low: float; close: float
    volume: float; adj_factor: float; source: str

@dataclass(frozen=True)
class Rule:           # 决策线/三区锚，口径来源日期必填
    symbol: str; kind: str; threshold: float
    basis: str; as_of: date

@dataclass(frozen=True)
class StateChange:    # 状态层唯一产出，报警层唯一输入
    symbol: str; rule_kind: str; detail: str; trade_date: date
```

模块边界与签名：

| 模块 | owner 的状态 | 对外签名 | 调用方需知道 |
|---|---|---|---|
| `data.store.BarStore` | DuckDB 行情表 | `upsert_bars(bars)->int`、`bars(symbol, start, end)->list[Bar]`、`latest_date(symbol)->date\|None` | 只有 Bar 类型 |
| `data.sources.*` | 无（无状态 adapter） | `fetch(symbol, start)->list[Bar]` | 源差异全封装在内 |
| `state.rules` | SQLite 规则/状态/报警/日志表 | `load_rules()->list[Rule]`、`record(change)`、`already_alerted(...)` | 表结构不外泄 |
| `state.engine` | 无（纯函数） | `evaluate(bars_by_symbol, rules, prev)->list[StateChange]` | 输入输出类型 |
| `alerts.notify` | 无 | `send(changes)->None` | 邮件细节不外泄 |
| `backtest.*` | 无（离线） | 读 BarStore，产参数写回 rules | 不进日常路径 |

状态单 owner：行情只归 BarStore，规则/报警状态只归 state.rules；engine 无状态纯函数，可重放可测。每个任务一条路径：拉数只有 adapter→store，报警只有 engine→notify。

### 形状 B：单体脚本 + 全局 DataFrame（否决）

一个 `main.py` 里 pandas 全局变量串起拉数/判定/发信，SQLite/DuckDB 随手读写。

否决理由：状态多 owner（DataFrame、两库、内存去重集各一份），回测与报警共用规则表的前提被破坏（参数写在哪、谁读不明确）；engine 与 IO 缠绕无法纯函数测试；数据源替换要改主流程。短期省文件，长期每次改动都要全盘理解——调用方（未来的 Jason/agent）知道最多。

## 选定形状 A 的理由

1. 状态单 owner：行情/规则各一处真相，回测参数与报警规则同表，防漂移。
2. 调用方知道最少：下游只认 `Bar/Rule/StateChange` 三个类型，不认数据源、不认表结构。
3. 故障域隔离：backtest 挂不影响报警；adapter 挂只停该市场数据，健康检查报新鲜度。
4. 可移植：DuckDB/SQLite 文件即资产，换机拷目录。

## 阶段映射

MVP0 数据地基（data + 健康检查）→ MVP1 backtest → MVP2 决策线报警（state+alerts）→ MVP3 三区/板块强弱 → MVP 后日内警报。feature-map 见 `docs/feature-map/`。
