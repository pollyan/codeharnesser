---
title: 建议后续代码变更承担测试责任
created: 2026-07-26
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Decision Record"
description: "架构决策：建议未来 Coding Agent 修改代码时对新增或修改行为承担测试责任，按变更性质决定测试类型，MVP 不建设施。适用于查阅增量测试责任的设计约定。"
---

# 建议后续代码变更承担测试责任

Harness Agent MVP 只评估现状并交付改进方案，不建立 Test Infrastructure、Test Strategy、标准入口或机器触发，也不生成遗留业务测试。

改进方案可以建议：客户未来使用 Coding Agent 修改代码时，由该 Coding Agent 对本次新增或修改的可观察行为承担测试责任。Agent 应判断变更影响的重点模块或风险、适用测试层次以及已有 Test Content 是否足以保护该变化，并据此建议或执行适当测试。

新增业务逻辑通常需要相应单元测试；Bug 修复应形成能够复现问题的回归测试；公共 API 或状态转换变化应更新对应的 API、Contract 或状态场景测试。纯重构可以只运行现有相关测试，文档或无行为影响的变更可以明确判定 Test Not Applicable。

是否新增测试应由 Test Strategy 和变更性质决定，不采用“每次修改文件都机械增加测试”的规则。测试依赖共享环境、外部凭证或跨团队能力时，建议 Coding Agent 说明限制并由客户决定后续处理。

当策略明确要求测试、相应基础设施已经具备，而 Coding Agent 没有增加或更新必要 Test Content 时，可以建议 Agent 不把任务表述为完整完成。这属于客户后续 Coding Task 的增量责任，不属于 Harness 工作流或完成标准。
