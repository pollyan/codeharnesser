---
title: Validation Recipe 采用开放世界模型
created: 2026-07-25
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：Validation Recipe 不做固定规则映射，由 Harness Agent 结合代码库证据判断适用性。适用于理解 Recipe 复用与建议生成边界。"
---

# Validation Recipe 采用开放世界模型

Validation Recipe 不作为“技术栈特征匹配到固定规则”的封闭映射表。质量目标定义稳定的改进方向和成功条件，Recipe 只提供成熟实践、适用与不适用信号、工具变体、实施前提、验收建议和常见失败模式。

Harness Agent 结合真实代码库证据判断 Recipe Applicability。完整适配时可以复用成熟 Recipe 形成建议；部分适配时复用目标和原则并调整建议；没有适配项时，仍可基于质量目标生成项目专属改进方向。

大模型可以复用、组合、调整或绕过 Recipe。定制建议必须说明与成熟模式的偏离、不确定性、实施依赖和新增风险，不能把 Recipe 命中理解成自动选型或自动实施。

工具建议优先复用代码库已有实践。补全已有工具优先于引入新工具；迁移或统一已有框架必须作为独立建议说明影响。Recipe 不驱动命令执行，也不把具体命令当成不可调整的目标。
