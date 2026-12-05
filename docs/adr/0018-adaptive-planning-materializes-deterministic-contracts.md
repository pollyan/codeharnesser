---
title: 开放式规划收敛为确定性 Contract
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
type: "Architecture Decision Record"
description: "历史决策：规划阶段灵活复用 Recipe，批准后收敛为可重复执行的 Validation Contract。已被 ADR-0039 移出 MVP，仅作长期候选，参考时需注意。"
---

# 开放式规划收敛为确定性 Contract

> 本决策已由 ADR-0039 移出 MVP，保留为长期规划候选；进入实施前需要结合真实场景重新验证。

Harness Agent 在扫描和 Recommendation 阶段可以结合代码库证据灵活复用、组合、调整或绕过 Validation Recipe。用户批准 Adoption Goal 与 Execution Preview 后，批准结果收敛为具体、可重复执行的 Validation Contract。

机器可读资产只保存当前项目已经采纳的检查、Capability、适用范围、稳定入口、执行前提、Trigger Intent、治理强度和结果语义，不保存“项目类型必须映射到某个工具”的扫描规则。

Coding Agent Runtime 按已批准 Contract 稳定执行，不在执行时自行改变工具、范围、触发或治理强度。Contract 发生实质变化时，Harness Agent 重新生成 Recommendation 与 Execution Preview，并经过 Human Gate 后更新。

这一决策把大模型的适应能力保留在规划阶段，同时让项目落库后的 Validation 可以被 Coding Agent、未来 Hook 和其他 Adapter 稳定消费。
