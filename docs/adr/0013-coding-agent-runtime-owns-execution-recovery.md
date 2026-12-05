---
title: 执行恢复由 Coding Agent Runtime 负责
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
description: "规定授权后执行、重试与回滚由 Coding Agent Runtime 负责，Harness Agent 不建第二套恢复引擎；已被 ADR-0039 移出 MVP，作历史规划候选保留。"
---

# 执行恢复由 Coding Agent Runtime 负责

> 本决策已由 ADR-0039 移出 MVP，保留为长期规划候选；进入实施前需要结合真实场景重新验证。

Validation Recommendation 获得授权后，文件修改、依赖安装、命令执行、执行断点、重试、回滚、文件一致性和跨会话恢复均由 Coding Agent Runtime 负责。Harness Agent Skill 不实现或持久化第二套执行恢复引擎。

Harness Agent 只向 Runtime 提供 Adoption Goal、Execution Envelope、必要实施上下文和重新授权条件。Runtime 可以在授权范围内调整具体手段；无法继续或需要扩大网络、权限、文件范围及其他授权时，必须暂停并回传。

Runtime 向 Harness Agent 返回目标级 Execution Outcome，说明目标是否达到、实际变更、未完成事项和是否需要新授权。该接口不要求不同 Coding Agent 使用相同 checkpoint、事务或会话恢复实现。

这一决策保留 Harness Agent 的宿主中立性，避免 Skill 与 Coding Agent 同时维护执行状态，并使恢复能力能够复用企业 AI Coding Agent 已有的工作区和会话机制。
