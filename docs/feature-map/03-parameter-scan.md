# 参数扫描

MVP1，与 02 同阶段。vectorbt 做扫描器，只做敏感性、不做最优化。

## Sub-features

- 向量化批量跑「跌幅阈值 × 加码倍数」网格，看参数敏感性地形
- 决策线阈值扫描：线画在哪一档结论开始翻转
- 输出敏感性网格图/表，标注平台区（结论稳定区）而非单点最优

## How to get to it (user POV)

- Jason 看敏感性地形选参数：选平台区中间值，不选峰值
- 参数定版后写回 SQLite 规则表，04/05 按同一组参数运行——回测与报警不漂移

## Driving it with <harness>

- 计划命令：`python scripts/scan_params.py --grid drawdown:5,10,15,20 --mult:1,1.5,2,3`
- 终态证据：网格热力图 + 一句话结论「参数 ±一档结论不变/翻转」，翻转即过拟合信号、参数作废
- 前视检查：信号 shift 一期后重跑，结论不塌陷

## Gotchas

- 网格最优必然过拟合（120 个月度点），只报最优点是温床——只做敏感性
- vectorbt 默认同 bar 收盘成交，信号必须 shift 一期防前视
- 社区版无现金存取模拟，定投口径自己处理；账本归 bt，它只当扫描器
- vectorbt Apache2+Commons Clause：个人自用无影响，对外收费需换引擎或买授权

## Code map

- `src/monitor_agent/backtest/（空包）`
- 状态：未建
