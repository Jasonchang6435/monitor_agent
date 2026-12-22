# DCA 回测

MVP1，2–3 天。bt 做组合账本，表达 SOXX 逆势 DCA，先把账算对。

## Sub-features

- bt Algo 栈：调度→选股→赋权→再平衡；`CapitalFlow` 原生模拟每月外部入金且不计入收益
- 逆势加码自定义 Algo：按回撤/估值分位调定投金额（分档阈值来自规则表）
- 三基准对比：无脑定投、一次性买入、现金停车 SGOV
- 输出：XIRR、最大回撤、现金拖累；产出物是写回 SQLite 规则表的参数，不只是报告

## How to get to it (user POV)

- Jason 定 DCA 规则（定额、分档条件、标的），离线跑回测看报告
- 回测回答不了三验收问题就不进入报警阶段——这是 Jason 的决策门，不是自动晋升

## Driving it with <harness>

- 计划命令：`python scripts/backtest_dca.py --symbol SOXX --config rules/dca_soxx.yaml`
- 终态证据：回测报告含三验收答案——逆势分档 vs 无脑定投的收益/回撤差、现金拖累大小、参数 ±一档是否稳健（稳健性由 03 扫描佐证）
- 账本对拍：手工验算一小段入金/份额/XIRR 与 bt 输出一致

## Gotchas

- 低频样本天然少：月度 DCA 十年只有 120 个点，结论默认打折，防过拟合靠规则先于数据
- bt 不模拟订单簿/涨跌停/整手，A股标的回测结果与可成交性有差距
- 幸存者偏差：美股自备数据缺退市股，选股类回测收益系统性虚高
- 现金拖累容易被忽略：逆势加码的现金等待成本必须与 SGOV 停车收益同口径比较

## Code map

- `src/monitor_agent/backtest/（空包）`
- 状态：未建
