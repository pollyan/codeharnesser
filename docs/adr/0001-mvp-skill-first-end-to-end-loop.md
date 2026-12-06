---
title: "ADR-0001：重启版 MVP 采用专业向导式 Skill 端到端闭环"
created: 2026-12-06
updated: 2026-12-06
status: accepted
version: 2
tags:
  - 产品/CodeHarnesser
  - 架构决策
type: "Architecture Decision Record"
description: "确定 CodeHarnesser 重启后一期 MVP 的产品形态（跨宿主标准 Skill）、目标场景（严肃项目 1 小时内 5 阶段向导建制）、渐进式披露文档体系与 TS/Python 双栈范围。"
---

# ADR-0001：重启版 MVP 采用专业向导式 Skill 端到端闭环

CodeHarnesser 重启后以标准跨宿主 **Agent Skill** 作为唯一产品形态（不造独立分发的 CLI 产品或 Web 控制台），面向熟悉项目的 Tech Lead 与资深开发者，在连续 1 小时以内通过 5 阶段小步向导完成严肃项目的 Harness 建制与验证闭环。首批覆盖 **TypeScript / Node.js + Python** 双栈，并在编码前先通过专项行业调研沉淀专家配方库（绝不硬憋瞎编规范）。

目标仓库的规范产出遵循**渐进式披露**：`AGENTS.md`（≤150 行）承担精简总索引与全局底线，具体约束按需拆分为架构、编码约定、风险护栏、验证测试与可选领域术语等专题文档，全部随 Git 在团队间共享。MVP 能力聚焦「引导 + 护栏 + 验证」，暂不强制约束开发流程步骤（Workflow），也不单立重型规则保鲜子系统（保鲜演进留待 Phase 3 运行时反思闭环）。

## Considered Options

- **仅做只读诊断并止于 Markdown 改进方案（旧原型期路线）**：用户拿不到可直接跑起来的仓库 Harness，难以验证日常开发中的真实防错价值。
- **独立开发跨平台 CLI 产品与重型工作台**：拉长交付周期、提高接入与学习门槛，违背开放寄生主流 Coding Agent 的原则。
- **10 分钟极简速通且只写单份 `AGENTS.md`**：难以承载严肃项目的专业度、团队隐性规范吸纳与渐进式披露要求。

## Consequences

- 后续实现优先保证 Skill 对主流 Coding Agent（Claude Code / Codex / Cursor / Antigravity 等）的原生兼容性；
- 编码前必须先完成 TS/Node.js、Python 与 AI Coding 最佳实践的专项行业调研并结构化入库。
