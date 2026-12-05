---
title: 人工批准 Validation Contract，Runtime 在批准边界内自动执行
created: 2026-07-25
updated: 2026-07-26
status: deferred
scope: long-term-roadmap
deferred_by: ADR-0039
version: 3
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Reference"
description: "Harness Builder的架构决策记录，界定人工批准与Runtime自动执行的边界；已被移出MVP，属长期规划候选的历史材料，供规划参考。"
---

# 人工批准 Validation Contract，Runtime 在批准边界内自动执行

> 本决策已由 ADR-0039 移出 MVP，保留为长期规划候选；进入实施前需要结合真实场景重新验证。

Harness Builder 可以自动扫描代码库并在隔离环境中生成候选建议，但由项目责任人掌握仓库变更、Validation Contract 建立与变更、Sensor 首次启用、门禁强度升级和外部平台访问的决定权；Harness Runtime 可以在已批准的 Validation Contract 内自动、重复地执行检查。这个边界既避免第三方 Agent 替客户承担治理决策，也避免把每一次确定性的机械执行变成低价值的人工确认。
