---
title: Harness Validation 采用传统工程与 AI Coding Validation 的相关并集
created: 2026-07-25
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "ADR（架构决策记录）"
description: "界定 Harness-Relevant Validation 为传统工程手段与 AI Coding 风险控制中可直接静态评估的相关子集，防止产品扩张为完整质量治理，用于范围界定决策查阅。"
---

# Harness Validation 采用传统工程与 AI Coding Validation 的相关并集

Harness-Relevant Validation 不是传统软件质量保障和 AI Coding 风险控制的无条件全集，而是两者中与代码库或代码变更直接相关、能形成静态可检查证据，并能转化为清晰现状判断或改进建议的部分。

这个边界允许 Harness Builder 评估 build、lint、test、architecture 和 security 等成熟工程手段，也纳入 AI 越界修改、规则违反和虚假验证声明等特有风险，同时避免产品扩张成 QA 组织、测试管理、生产运营和企业完整质量治理咨询。无法通过当前代码库静态评估的事项，可以记录为 Unknown 或后续建议，但不扩张 Harness MVP 的职责。
