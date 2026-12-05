---
title: 建议新增 Lint 问题阻止 Coding Agent 宣称完成
created: 2026-07-26
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "ADR（架构决策记录）"
description: "决策建议新增Lint问题作为Agent Completion Blocker，阻止宣称完成，MVP不执行Lint，供设计质量约束时参考。"
---

# 建议新增 Lint 问题阻止 Coding Agent 宣称完成

Harness Builder 可以在改进方案中建议 Code Health 遵循“存量不追责、增量不恶化”的 Incremental Quality Ratchet。无关历史 Lint 问题只作为 Advisory 报告，不要求当前任务修复；由本次 Coding Task 引入的高置信度问题，建议由客户后续使用的 Coding Agent 定向修正并重新检查。

如果 Coding Agent 无法在既有任务目标内修正新增问题，建议将其作为 Agent Completion Blocker：Agent 不应把任务表述为已经成功完成，而应说明未解决问题和需要的客户决定。

Agent Completion Blocker 只约束 Coding Agent 的完成声明，不等于 Repository Gate。Harness Builder MVP 不执行 Lint，也不自动阻止 commit、push 或 merge；客户仍然可以决定是否采用这一约束。

客户后续实施时，如果 Lint 无法运行，应标记为 Unverified，不能声称通过。具体任务范围、文件范围和确认机制由客户的 Coding Agent 工作流决定，不属于 Harness 工作流或完成标准。
