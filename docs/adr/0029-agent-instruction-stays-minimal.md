---
title: 建议的 Agent 顶层指令保持最小化
created: 2026-07-26
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "ADR（架构决策记录）"
description: "决策建议顶层Agent规则文件只写最小指令，具体策略与命令分层由validation.md、项目配置和工具配置维护。"
---

# 建议的 Agent 顶层指令保持最小化

当改进方案建议客户未来在 Coding Agent 宿主识别的顶层规则文件中加入 Validation 约束时，应保持内容最小化，不把完整 Validation 流程、项目命令或工具规则复制进该文件。Harness Agent MVP 不创建或修改该文件。

建议的 Minimal Agent Instruction 只说明何时考虑项目 Validation、到哪里读取项目策略、Agent 应执行或如实披露什么，以及哪些越界行为需要客户确认。

改进方案可以建议由 `validation.md` 维护具体质量策略和解释，由项目配置维护命令、路径和触发方式，由 Ruff、ESLint 等工具配置维护规则编号和参数。这样的分工减少顶层上下文噪声，也避免同一约定在多个文件中漂移。

是否采用这些文件、最终文案长度、宿主文件名、客户已有规则的合并方式和不同 Coding Agent 的适配，均由客户在后续实施阶段结合真实宿主进一步细化。
