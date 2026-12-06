# CodeHarnesser 文档

这个目录存放项目的产品规划、专题设计、领域术语、架构决策记录（ADR）与历史版本归档。

## 产品规划与专题设计（当前有效 · v2.0）

规划采用**“1 份顶层总规划 + 3 份专题子文档”**的分层结构：先读总规划建立全局框架，再按需深入对应专题。

| 文件 | 定位与内容 | 版本与时间 |
|---|---|---|
| [product-plan-v2.0.md](product-plan-v2.0.md) | **顶层总规划（主入口）**：背景与核心问题、产品定位与边界、目标客群与价值、对 Coding Harness 的整体框架理解、四阶段演进路线 | v2.0，2026-12-06 |
| [design/architecture-and-runtime.md](design/architecture-and-runtime.md) | **专题 1 · 目标态架构与核心运行机制**：三层生命周期解耦、`Guides / Guardrails / Sensors & Gates` 三层治理、`Harness Mapping` 与开放执行、`Workflow Toolkit`、独立验证与版本绑定、资产契约 | v2.0，2026-12-06 |
| [design/runtime-self-evolution.md](design/runtime-self-evolution.md) | **专题 2 · 运行时反思与自进化闭环**：双轨轨迹（执行链 + 思维/决策链）、任务中感测与任务后归因、Harness 健壮度四维诊断、对照评测与反向减熵、五条防失控红线 | v2.0，2026-12-06 |
| [design/mvp-spec.md](design/mvp-spec.md) | **专题 3 · 当期 MVP 详细规格**：对齐 [ADR-0001](adr/0001-mvp-skill-first-end-to-end-loop.md) 与 [ADR-0002](adr/0002-reuse-native-verification-and-cicd.md) 的 5 阶段专业向导 Skill、行业调研配方库、渐进式披露文档体系、复用开源工具与既有 CI/CD 闭环及验收标准 | v2.1，2026-12-06 |

> **范围约定**：重启后的 MVP 范围与核心架构决策以 [design/mvp-spec.md](design/mvp-spec.md) 及 [adr/](adr/README.md)（[ADR-0001](adr/0001-mvp-skill-first-end-to-end-loop.md)、[ADR-0002](adr/0002-reuse-native-verification-and-cicd.md)）为准；`archive/legacy-adr/` 中的 39 份旧 ADR 仅作历史参考。

## 术语与决策记录

| 文件 / 目录 | 内容 | 最近更新 |
|---|---|---|
| [CONTEXT.md](CONTEXT.md) | 领域术语表（涵盖评估术语与目标态演进术语） | 2026-12-06 |
| [adr/](adr/README.md) | **新项目架构决策记录（ADR）**：重启后从 `0001` 重新起号，聚焦核心架构抉择 | 2026-12-06 |

## 历史版本归档

旧版规划与早期原型阶段的 Validation 专项 ADR 完整保留在 `archive/` 中，供回溯演进脉络与参考设计直觉，**不自动约束重启后的新项目**。历史文档中项目曾用名 **Harness Builder / Harness Agent**，即现在的 **CodeHarnesser**。

| 文件 / 目录 | 内容 | 原版本与时间 |
|---|---|---|
| [archive/product-plan-v1.0.md](archive/product-plan-v1.0.md) | 早期产品整体规划：初版六大能力模块、Workflow Toolkit、成熟度模型与路线图 | v1.0，2026-05 |
| [archive/validation-consensus-v0.1.md](archive/validation-consensus-v0.1.md) | 早期 Validation 设计共识与详尽对话/配置样例 | v0.1，2026-07 至 08 |
| [archive/legacy-adr/](archive/legacy-adr/index.md) | 早期 Validation 专项的 39 份历史 ADR（ADR-0001 至 ADR-0039） | 2026-07 至 08 |

## 说明

- 历史归档与旧 ADR 中出现的 `[[...]]` 形式为 Obsidian 双链，在普通仓库浏览中不可点击；指向 `docs/adr/…` 的对应 [archive/legacy-adr/](archive/legacy-adr/) 下同名文件，指向 `CONTEXT` 的对应 [CONTEXT.md](CONTEXT.md)。
