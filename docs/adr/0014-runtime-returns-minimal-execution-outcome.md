---
title: Runtime 只返回最小目标级结果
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
description: "定义 Runtime 向 Harness Agent 返回的目标级最小 Execution Outcome 合同，不包含内部执行细节；已被 ADR-0039 移出 MVP，供历史决策参考。"
---

# Runtime 只返回最小目标级结果

> 本决策已由 ADR-0039 移出 MVP，保留为长期规划候选；进入实施前需要结合真实场景重新验证。

Coding Agent Runtime 向 Harness Agent 返回最小 Execution Outcome，包括 Adoption Goal 状态、实际变更、剩余缺口、实际执行的验证，以及继续工作是否需要新的授权。

通用合同不包含 Runtime checkpoint、重试次数、内部命令步骤、事务或恢复实现。不同 Coding Agent 可以采用不同的执行机制，也可以在自己的界面中向用户展示更详细的日志，但 Harness Agent 不依赖这些内部细节。

这一结果合同使 Harness Agent 能够准确说明目标是否达到，并避免把 Runtime 编排机制复制进 Skill。`verification_performed` 只记录真实执行过的验证，未执行项不得表示为通过。
