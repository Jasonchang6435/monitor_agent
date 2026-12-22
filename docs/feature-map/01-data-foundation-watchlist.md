# 数据地基与自选池

MVP0，2–4 天。所有功能的地基：口径一致、可复现的日线库 + SQLite 状态表。

## Sub-features

- 自选池表（SQLite）：标的代码/市场/名称/加入理由，宁小勿大先跑通（种子：SOXX、TSM、ANT、SPCX、000831 及决策线涉及指数）
- 日线增量拉取：yfinance 拉美/港、AKShare 拉 A股，systemd timer 按各市场收盘后触发，幂等 upsert + 断点续传
- 落库口径：DuckDB/Parquet 存 OHLCV，**不复权价 + 复权因子分开存**，含源标记与拉取时间；全库固定一个源+一种口径
- SQLite 状态表：自选池、决策线、报警状态/去重、任务日志（先建空表定 schema）

## How to get to it (user POV)

- Jason 给第一批自选池清单（或确认种子清单），之后加标的只需往自选池表加一行
- 日常无感：timer 每日自动增量，Jason 只在健康检查告警时介入（见 10-health-check）
- 查数据时直接跑 DuckDB 查询，不需要打开行情软件对数

## Driving it with <harness>

- 计划命令：`python scripts/pull_daily.py --symbol SOXX` 与 `--symbol 000831` 各拉全历史落库
- 终态证据：一条 DuckDB 查询答出「SOXX 近三年日线、复权口径、数据截至哪天」
- 对拍：抽查一个分红/拆股日前后价格与复权因子自洽、交易日对齐、与现有监控数字（如 000831 近期收盘）一致
- 幂等验证：同一脚本重跑两次行数不变、无重复；断网时任务日志有记录、退出码非零

## Gotchas

- 直接存前复权价会被每次分红重写历史，污染回测可复现性——必须不复权+因子分开存
- yfinance 非官方、429 动态限流，随时可能坏；AKShare 是爬虫封装，上游改版即失效，批量全 A 易封 IP（自选池量级压力小）
- Tiingo 免费层存储条款未核实，落库前须亲自读现行条款；Tiingo 港股覆盖未核实
- 不同源复权基准有微差，混源会让回测与报警对不上；阶段 0 数据对拍最容易超时，预留缓冲
- 数据过期时状态层不基于过期数据报警（策略为按报告精神推断，待确证）

## Code map

- `src/monitor_agent/data/store.py`
- `src/monitor_agent/types.py`
- `config/watchlist.yaml`
- `tests/test_store.py`
- `scripts/demo_stage0.py`
- 状态：已实现骨架，数据源 adapter 未建
