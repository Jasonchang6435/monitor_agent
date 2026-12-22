# Interrogate 审计（2026-12-22）

## Intent

用对抗探针验证量化 MVP 骨架设计的前提：数据源可达、DuckDB 幂等写入成立、复权/时区处理不污染回测可复现性。只报跑出证据的 finding。

## Findings（verified）

### F1. Stooq 免费 CSV 已被反爬拦截，不能当备用源假设
- 命令：`urllib.request` GET `https://stooq.com/q/d/l/?s=soxx.us&i=d`（Mozilla UA）
- 输出：`stooq SOXX OK 796 b'<!DOCTYPE html>...<noscript>'`——返回 HTML 挑战页而非 CSV，HTTP 200 但内容不可用。
- 破坏 intent：选型报告把 Stooq 列为低成本数据源之一；若按「200=成功」写拉取脚本，会把 HTML 当数据静默落库或解析出空表。拉取层必须校验内容类型/表头，失败要显式报错进任务日志。

### F2. INSERT OR REPLACE 幂等成立，但会静默改写历史复权因子
- 命令：DuckDB 建 `bars(symbol, trade_date, close, adj_factor, PK(symbol,trade_date))`，同批 rows upsert 两次，再以修正因子 0.98 覆盖 2026-12-19 行。
- 输出：`run 1 count (2,)` / `run 2 count (2,)`（幂等 ✓）；覆盖后 `('SOXX', 2026-12-19, 102.0, 0.98)`，旧因子 0.99 无痕消失。
- 破坏 intent：设计要求「不复权价+因子分开存」保回测可复现；但无审计的 REPLACE 让源端因子修正静默重写历史，昨天的回测今天重跑结果不同且无从追溯。骨架已对策：upsert 只更新、变更写入 `bar_revisions` 审计表（见 data/store.py）。

### F3. 美股收盘日期在 CST 已是次日，trade_date 必须用市场本地日期
- 命令：`datetime(2026,12,22,16,0, America/New_York).astimezone(Asia/Shanghai)`
- 输出：`2026-12-23 05:00:00+08:00 CST`。
- 破坏 intent：若拉取脚本用本机（CST）日期打标，美股 12-22 的 bar 会被记成 12-23，与 A股同日 bar 错位一天，横截面/决策线比对全错。Bar.trade_date 定义为标的本地市场日期，adapter 负责转换。

### F4. Yahoo chart API 可达且含复权信息，但非官方
- 命令：GET `query1.finance.yahoo.com/v8/finance/chart/SOXX?range=5d&interval=1d`
- 输出：`yahoo chart OK 1797`，JSON 含 meta/indicators。
- 说明：yfinance 路径当前可达（探针时点）；非官方接口随时可能 429/改版，adapter 隔离 + 健康检查新鲜度是必要条件，不是可选。

## Dropped

- 「bt/vectorbt 与 pandas 3.x 兼容性」：未安装验证，不报（pyproject 中声明为可选依赖，MVP1 前实测）。
- 「AKShare 拉 000831 可达性」：未跑（未装 akshare），不报；骨架用合成样本验证，标注待实测。
- 「Telegram 通道连通性」：未跑，不报（报告已标注未核实）。
- 风格/命名类意见：按 interrogate 规则丢弃。
