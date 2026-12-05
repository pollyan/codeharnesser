---
title: 改进方案建议 Coding Agent 修正任务范围内的 Lint 问题
created: 2026-07-26
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：改进方案可建议 Coding Agent 定向修正本次任务引入的 Lint 问题，禁用批量修复与 suppression 绕过。适用于 Agent 编码修复边界。"
---

# 改进方案建议 Coding Agent 修正任务范围内的 Lint 问题

Harness Builder 可以在改进方案中建议：客户未来使用 Coding Agent 编码时，应根据高置信度 Lint 结果定向修正由本次 Coding Task 引入的问题，并重新检查。该行为属于客户后续 Coding Agent 工作流，不由 Harness Agent 触发、监督或验收。

Task-Scoped Lint Repair 不等于执行 Linter 的批量 Auto-fix。改进方案默认不建议使用可能产生大范围或语义变化的 `--fix`；Coding Agent 应理解诊断结果，只在当前任务目标和文件范围内修改自己的变更。

允许的修正包括删除本次新增的无效 import 或变量，修正名称、控制流或异步使用错误，以及不扩大任务目标的其他局部修正。

建议 Coding Agent 不借 Lint 结果整改无关历史问题，不静默关闭或放宽规则，不添加 `noqa`、`eslint-disable` 等 suppression 绕过检查，也不为通过 Lint 未经客户确认地改变公共 API、架构边界或业务行为。

发现误报时，建议向客户解释原因并由客户决定是否接受例外。具体确认与实施边界由客户的 Coding Agent 工作方式决定，不属于 Harness 完成标准。
