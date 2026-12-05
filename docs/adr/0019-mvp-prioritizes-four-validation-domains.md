---
title: MVP 优先 Build、Code Health、Test 与 Architecture
created: 2026-07-25
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：MVP 第一优先级深度评估四类质量领域，其余三领域保留为第二优先级。适用于确认产品能力范围与优先级安排。"
---

# MVP 优先 Build、Code Health、Test 与 Architecture

Validation Capability Catalog 保留七大质量领域，并将原先的 Behaviour 正式命名为 Test，使分类更贴近用户理解和产品表达。

MVP 第一优先级只深度评估并形成改进建议以下四类：

1. Build & Type Safety。
2. Code Health。
3. Test。
4. Architecture。

Security & Supply Chain、Data & Migration、Performance & Reliability 保留在完整 Catalog 中，但作为第二优先级，待第一阶段机制在真实项目中验证后再逐步细化。

四个第一优先级领域共用静态扫描、结果校准、建议解释和改进方案等通用机制。改进方案可以提出 Agent 指令、人读策略或机器可读配置等候选产物，但 Harness Agent 不生成或修改这些工程资产。

MVP 不为第二优先级领域提前做同等深度的诊断设计，也不对任何领域承诺自动安装、配置、执行或验证。
