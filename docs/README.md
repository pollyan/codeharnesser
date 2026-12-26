# CodeHarnesser 文档

这个目录存放项目的产品规划、专题设计、领域术语、架构决策记录（ADR）与历史版本归档。

从[试用说明](../README.md)开始，按需查阅[五阶段向导](../skills/codeharnesser/SKILL.md)和[验收用例](design/mvp-acceptance.md)。

## 产品规划与专题设计

规划采用**“1 份顶层总规划 + 3 份专题子文档”**的分层结构：先读总规划建立全局框架，再按需深入对应专题。

| 文件 | 定位与内容 | 版本与时间 |
|---|---|---|
| [product-plan-v2.0.md](product-plan-v2.0.md) | **顶层总规划（主入口）**：背景与核心问题、产品定位与边界、目标客群与价值、对 Coding Harness 的整体框架理解、四阶段演进路线 | v2.0，2026-12-06 |
| [design/architecture-and-runtime.md](design/architecture-and-runtime.md) | **专题 1 · 目标态架构与核心运行机制**：三层生命周期解耦、`Guides / Guardrails / Sensors & Gates` 三层治理、`Harness Mapping` 与开放执行、`Workflow Toolkit`、独立验证与版本绑定、资产契约 | v2.0，2026-12-06 |
| [design/runtime-self-evolution.md](design/runtime-self-evolution.md) | **专题 2 · 运行时反思与自进化闭环**：双轨轨迹（执行链 + 思维/决策链）、任务中感测与任务后归因、Harness 健壮度四维诊断、对照评测与反向减熵、五条防失控红线 | v2.0，2026-12-06 |
| [design/mvp-spec.md](design/mvp-spec.md) | **专题 3 · 当期 MVP 详细规格**。五阶段向导、扫描证据、既有规则保护、原生验证与验收标准 | v2.2，2026-12-26 |

> **范围约定**：重启后的 MVP 范围与核心架构决策以 [design/mvp-spec.md](design/mvp-spec.md) 及 [adr/](adr/README.md)（[ADR-0001](adr/0001-mvp-skill-first-end-to-end-loop.md)、[ADR-0002](adr/0002-reuse-native-verification-and-cicd.md)）为准；`archive/legacy-adr/` 中的 39 份旧 ADR 仅作历史参考。

## 维护者评测

- [四仓十题操作说明](../evals/README.md)涵盖离线校准、原生故障复现、可选的真实宿主对照和逐题复查。
- [首轮验收记录](design/evaluation-pilot-acceptance.md)列出实测范围、结果和限制。[回归工作流](../.github/workflows/regression.yml)在 PR 与推送到 main 时执行无模型检查。

## 行业调研与向导配方

调研记录保留当时的来源和备选方案。向导运行时只读当前任务需要的配方，具体采纳范围以规格和 ADR 为准。

| 调研 | 向导中的应用 |
|---|---|
| [AI Coding 指令与 Skill 标准](research/ai-coding-harness-and-skills.md) | [宿主桥接](../skills/codeharnesser/references/host-bridging-guide.md)与[总索引模板](../skills/codeharnesser/assets/AGENTS.md.template) |
| [TypeScript / Node.js](research/typescript-nodejs-best-practices.md) | [工作区、类型检查、Lint 和测试配方](../skills/codeharnesser/references/ts-node-recipes.md) |
| [Python](research/python-best-practices.md) | [环境、类型检查、Lint 和测试配方](../skills/codeharnesser/references/python-recipes.md) |
| [开源 Harness 项目源码拆解](research/open-source-harness-benchmarks.md) | [只读扫描与 12 项规则体检](../skills/codeharnesser/references/stage1-scanner-probes.md)、增量更新与行为验收 |

## 术语与决策记录

| 文件 / 目录 | 内容 | 最近更新 |
|---|---|---|
| [GLOSSARY.md](../GLOSSARY.md) | 领域术语表（涵盖评估术语与目标态演进术语） | 2026-12-06 |
| [adr/](adr/README.md) | **新项目架构决策记录（ADR）**：重启后从 `0001` 重新起号，聚焦核心架构抉择 | 2026-12-06 |

## 历史版本归档

旧版规划与早期原型阶段的 Validation 专项 ADR 完整保留在 `archive/` 中，供回溯演进脉络与参考设计直觉，**不自动约束重启后的新项目**。历史文档中项目曾用名 **Harness Builder / Harness Agent**，即现在的 **CodeHarnesser**。

历史图解中，[产品全景图](diagrams/01-product-overview-and-roadmap.jpg)的第一阶段和[旧版 MVP 图](diagrams/04-validation-mvp-spec.jpg)沿用 ADR-0039，仅交付改进方案。当前向导按[现行规格](design/mvp-spec.md)在批准后写入指南。[目标态架构图](diagrams/02-target-architecture-and-runtime.jpg)和[运行时反思图](diagrams/03-runtime-self-evolution.jpg)描述后续阶段。

| 文件 / 目录 | 内容 | 原版本与时间 |
|---|---|---|
| [archive/product-plan-v1.0.md](archive/product-plan-v1.0.md) | 早期产品整体规划：初版六大能力模块、Workflow Toolkit、成熟度模型与路线图 | v1.0，2026-05 |
| [archive/validation-consensus-v0.1.md](archive/validation-consensus-v0.1.md) | 早期 Validation 设计共识与详尽对话/配置样例 | v0.1，2026-07 至 08 |
| [archive/legacy-adr/](archive/legacy-adr/index.md) | 早期 Validation 专项的 39 份历史 ADR（ADR-0001 至 ADR-0039） | 2026-07 至 08 |

## 说明

- 历史归档与旧 ADR 中出现的 `[[...]]` 形式为 Obsidian 双链，在普通仓库浏览中不可点击；指向 `docs/adr/…` 的对应 [archive/legacy-adr/](archive/legacy-adr/) 下同名文件，指向 `CONTEXT` 的对应 [GLOSSARY.md](../GLOSSARY.md)。
