---
title: Lint 保留已有工具并补齐缺口
created: 2026-07-26
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：已有 Lint 采用保留并补齐原则，不默认替换升级或统一多模块工具，必要时形成独立高影响建议。适用于 Lint 建议生成策略。"
---

# Lint 保留已有工具并补齐缺口

Harness Builder Code Health MVP 对已有 Lint 采用 Preserve-and-Complete 建议原则：优先保留代码库已经使用的工具、规则、包管理方式和模块差异，只建议补齐缺失的项目级依赖声明、配置、标准入口、适用范围、Validation Strategy 或 AI Coding 触发方式。

未发现 Lint 时，Harness Builder 可以建议建立最小、高置信度的增量 Lint Infrastructure。已有工具但缺少统一入口或 AI Coding 触发时，只建议补充相应部分；已有完整能力且没有实际缺口时，只形成现状确认，不为了展示价值而提出工具改造；多个模块使用不同工具时，分别记录，不擅自建议统一。

MVP 不建议默认替换或升级客户已有 Lint，也不默认统一多模块的工具和规则。工具迁移可能改变历史违规集合、团队规则共识以及 IDE、Hook 和 CI 配置，并可能超出当前用户的责任范围。

如果现有工具过旧、明显失效或与当前技术栈不兼容，可以形成独立的高影响 Recommendation，说明迁移价值、影响范围、协同责任和实施前提，但不得把迁移包装成低成本的默认建议。
