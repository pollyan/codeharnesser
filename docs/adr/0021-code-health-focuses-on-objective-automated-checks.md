---
title: Code Health 聚焦客观自动检查
created: 2026-07-25
updated: 2026-07-26
status: accepted
version: 3
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：Code Health MVP 收敛为面向新增或修改代码的高置信度 Lint 检查，不含 Formatter、复杂度治理等。适用于界定 Code Health 范围。"
---

# Code Health 聚焦客观自动检查

Code Health MVP 收敛为面向新增或修改代码的高置信度 Lint／基础静态代码检查。两者在产品上作为一个核心能力，不为 Formatter、复杂度或重复代码另设独立的 MVP 能力。

Harness Builder 扫描代码库已有工具、配置、脚本、适用范围和触发方式。已有成熟工具时优先识别并说明可复用部分；缺少相应能力时，可以提出项目级工具、配置、标准入口和 AI Coding 触发建议。

Code Health 不承担 Formatter 主动建设、复杂度与重复代码专项治理、全面技术债治理、大规模历史问题修复、主观代码评审、代码质量评分、SonarQube 等企业平台建设，也不为了通过新规则而未经授权批量重构遗留代码。

Harness Agent 只交付 Code Health 现状判断与改进建议，不安装工具、不修改配置，也不运行检查。客户未来即使完成工具和配置建设，也只能说明相应基础设施已经准备，不能据此宣称代码质量已经提高。
