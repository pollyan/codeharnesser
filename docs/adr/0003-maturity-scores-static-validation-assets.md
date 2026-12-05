---
title: 后续成熟度评估只使用静态 Validation 证据
created: 2026-07-25
status: proposed
version: 后续能力，MVP 不实现
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "架构决策记录，说明成熟度评估不属于MVP，未来如加入只能依据静态扫描证据，不得推断运行覆盖率或实际质量效果，属候选约束。"
---

# 后续成熟度评估只使用静态 Validation 证据

成熟度评分不属于 Harness Builder MVP，本决策只保留为后续能力的候选约束。如果未来加入成熟度评估，Harness Agent 只能依据静态代码扫描检查测试代码、断言、跳过标记、依赖、配置、脚本和流水线定义，并评价静态可见的 Validation Content 与 Validation Coverage；静态扫描可以形成 Static Coverage Assessment，却不能生成当前实际行覆盖率、分支覆盖率等 Runtime Coverage Metric，也不能推断测试是否通过、运行是否稳定或 Validation 是否实际产生质量效果。
