---
title: Validation 采纳以目标驱动并受执行边界约束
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
description: "已移出MVP的历史决策：Validation执行以批准目标为依据并在Execution Envelope内调整，越界须重新进入Human Gate。"
---

# Validation 采纳以目标驱动并受执行边界约束

> 本决策已由 ADR-0039 移出 MVP，保留为长期规划候选；进入实施前需要结合真实场景重新验证。

Validation 的 Delegated Execution 以用户批准的 Adoption Goal 为执行依据，命令和步骤只是实现目标的当前手段。Coding Agent Runtime 可以根据项目环境、执行反馈和用户中途输入在 Execution Envelope 内调整实施路径，但不得因目标已获批准而无限扩展文件、网络、系统环境、Secret 或外部平台权限；需要越界时必须生成新的 Execution Preview 并重新进入 Human Gate。
