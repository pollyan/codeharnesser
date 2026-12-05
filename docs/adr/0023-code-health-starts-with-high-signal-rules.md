---
title: Code Health 从高信号规则开始
created: 2026-07-25
updated: 2026-07-26
status: accepted
version: 3
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：新引入 Code Health 工具时默认推荐高置信、低误报的最小规则集合，不默认建议主观风格或强制重构规则。适用于规则推荐策略。"
---

# Code Health 从高信号规则开始

Harness Builder 建议新引入 Code Health 工具时，MVP 默认推荐高置信度、低误报、与潜在 Bug 风险直接相关且容易解释的最小规则集合。

规则必须与项目已有语言、框架和代码约定兼容。Lint 和基础静态检查优先发现明确错误，不以规则数量或严格程度证明专家性。

MVP 不默认建议高争议的主观风格偏好、极严格的复杂度阈值、大量需要人工语义判断的规则、Unsafe Auto-fix，或会迫使团队大规模重构的规则组合。

第一阶段建议目标是建立稳定、可信并且团队愿意保留的反馈。是否扩大规则范围和治理强度，由客户在后续实施和治理中决定。
