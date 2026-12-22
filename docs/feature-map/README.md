# 量化 MVP Feature Map（建前版，2026-12-22）

按 pstack feature-map 形状：一个用户功能一个文件，四段固定——Sub-features / How to get to it (user POV) / Driving it with <harness> / Gotchas。
系统尚未建成，Driving 段写的是**计划中的验证方式**（可观察的终态证据），不是已跑通的步骤。
依据：`量化MVP骨架-how-why-2026-12-22.md`、`个人量化平台选型调研-2026-12-22.md`、`sim_investment_system/SKILL.md`。

一句话心智模型：日频规则引擎 + 状态机，不是交易机器人。系统只监控、计算、报警、给选项，交易由 Jason 本人执行。

## 功能全景

| 功能 | 文件 | 所属层 | 阶段 | 状态 | 验证方式（一句话） |
|---|---|---|---|---|---|
| 数据地基与自选池 | [01-data-foundation-watchlist.md](01-data-foundation-watchlist.md) | 数据层 | MVP0 | 骨架已实现 | 一条 DuckDB 查询答出标的日线/复权口径/数据截至日 |
| DCA 回测 | [02-dca-backtest.md](02-dca-backtest.md) | 回测层 | MVP1 | 未建 | bt 回测报告回答三验收问题（分档差/现金拖累/参数稳健） |
| 参数扫描 | [03-parameter-scan.md](03-parameter-scan.md) | 回测层 | MVP1 | 未建 | vectorbt 敏感性网格图，参数 ±一档结论不变 |
| 估值锚三区状态 | [04-valuation-anchor-zones.md](04-valuation-anchor-zones.md) | 状态/agent 层 | MVP3 | 未建 | 每日「离锚距离」清单与人工抽查一致 |
| 决策线报警 | [05-decision-line-alerts.md](05-decision-line-alerts.md) | 状态/agent 层 | MVP2 | 未建 | 触发样本邮件 + 与旧 cron 并行一周零漏报 |
| 板块强弱横截面 | [06-sector-relative-strength.md](06-sector-relative-strength.md) | 状态/agent 层 | MVP3-5 | 未建 | 创新药/CXO 排名表与行情软件人工对拍 |
| 日内波动与止盈止损警报 | [07-intraday-tpsl-alerts.md](07-intraday-tpsl-alerts.md) | 状态/agent 层 | MVP 后 | 未建 | 盘中触发样本邮件，同档同日只报一次 |
| 叙事监控汇总 | [08-narrative-monitoring.md](08-narrative-monitoring.md) | 状态/agent 层 | MVP3 | 未建 | 周汇总样本：叙事标注与量价状态合并呈现 |
| 确认/否决回写 | [09-confirm-reject-feedback.md](09-confirm-reject-feedback.md) | 状态/agent 层 | MVP2-4 | 未建 | 否决理由落 SQLite 并能在影子运行复盘中查到 |
| 健康检查防静默失效 | [10-health-check.md](10-health-check.md) | 调度报警层 | MVP0 | 未建 | 人为停一个任务，健康检查邮件在当日内到达 |


## 文件夹 ↔ 功能对应表（2026-12-22 更新）

| 功能 | src 模块 | config | tests | scripts | 状态 |
|---|---|---|---|---|---|
| 01 数据地基与自选池 | `src/monitor_agent/data/store.py`、`types.py` | `config/watchlist.yaml` | `tests/test_store.py` | `scripts/demo_stage0.py` | 已实现骨架（存储/幂等/审计；数据源 adapter 未建） |
| 02 DCA 回测 | `src/monitor_agent/backtest/`（空包） | — | — | — | 未建 |
| 03 参数扫描 | `src/monitor_agent/backtest/`（空包） | — | — | — | 未建 |
| 04 估值锚三区状态 | `src/monitor_agent/state/zones.py` | `config/watchlist.yaml`（锚规则备注） | `tests/test_zones.py` | — | 纯函数已实现（未接数据源/调度） |
| 05 决策线报警 | `src/monitor_agent/state/decision.py`；`alerts/` 空包 | — | `tests/test_decision.py` | — | 触发判定纯函数已实现（报警通道未建） |
| 06 板块强弱横截面 | `src/monitor_agent/state/strength.py` | — | `tests/test_strength.py` | — | 排名纯函数已实现（板块数据/调度未建） |
| 07 日内波动与止盈止损 | — | — | — | — | 未建 |
| 08 叙事监控汇总 | — | — | — | — | 未建 |
| 09 确认/否决回写 | — | — | — | — | 未建 |
| 10 健康检查 | — | — | — | — | 未建 |

目录总览：`src/monitor_agent/{data,backtest,state,alerts}` 四层包 + `types.py` 共享类型；`config/` 配置；`tests/` pytest；`scripts/` 演示/运维脚本；`docs/` architecture、interrogate、feature-map。

## 依赖关系

- **01 数据地基**是一切的地基：02/03 回测、04/05/06/07 状态计算都只读它产出的日线表与 SQLite 状态表；数据源可替换的前提是下游只认这张表。
- **10 健康检查**与 01 同阶段上线（MVP0），监控其余所有功能的任务心跳与数据新鲜度；没有它，其他功能的「没报警」不可信。
- **02 DCA 回测 → 03 参数扫描**：bt 先把账算对，vectorbt 再扫分档参数敏感性；两者产出是写回 SQLite 规则表的参数，喂给 04/05。
- **05 决策线报警**是第一个上线给 Jason 用的功能（MVP2），依赖 01 的数据与 10 的心跳；与现有 cron 并行一周验证后切换。
- **04 三区状态**依赖 01 + 锚表；**06 板块强弱**依赖 01 的板块/成分股日线，算法参数待 MVP3 定义、MVP5 挂 Qlib 打分。
- **07 日内警报**依赖 05 的报警通道与去重机制，额外依赖未定的延迟行情源（见该文件 Gotchas），不在 MVP 关键路径。
- **08 叙事监控**先人工标注积累样本，与 04 的趋势四项叙事项共用标注表。
- **09 确认/否决回写**横切 04/05/06/07 所有报警：报警是它的输入，否决理由是规则校准与影子运行（MVP4）复盘的数据来源。
- 执行层（下单）不在本 map 内：Jason 是执行层；远期 ib_async 只读同步/vn.py 属阶段 6，未立项。

## 维护约定

这是**建前 feature map**：功能建成后，按 pstack maintain-verification-skill 维护——Driving 段改写成实际跑通的验证步骤与终态证据，Gotchas 增补真实踩坑，状态列随阶段更新。
