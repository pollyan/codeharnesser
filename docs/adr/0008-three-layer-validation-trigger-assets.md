---
title: Validation 一期采用三层触发资产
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
type: "ADR（架构决策记录）"
description: "决定一期同时生成 Agent 顶层指令、validation.md 与 sensors.yaml 三层互补触发资产，各层信息归属单一，已被 ADR-0039 移出 MVP，供历史规划参考。"
---

# Validation 一期采用三层触发资产

> 本决策已由 ADR-0039 移出 MVP，保留为长期规划候选；进入实施前需要结合真实场景重新验证。

在 Workflow 尚未实现、Hooks 尚无统一宿主格式且 CI 需要团队级权限的阶段，Harness Builder 同时生成三层互补资产：Agent 顶层指令文件负责 Instruction Trigger 和路由，`validation.md` 负责现状、策略、理由、适用范围和人工确认内容，`sensors.yaml` 负责结构化命令、作用范围和平台无关的 Trigger Intent。三层在用户体验上共同工作，但同一信息只由一层拥有；未来 Hook、Workflow 或 CI Adapter 消费 `sensors.yaml`，不要求重写 Validation Strategy。
