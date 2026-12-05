# CodeHarnesser 文档

这个目录存放项目的产品规划、专题设计、领域术语、架构决策记录（ADR）与历史版本归档。

## 产品规划与专题设计（当前有效 · v2.0）

规划采用**“1 份顶层总规划 + 3 份专题子文档”**的分层结构：先读总规划建立全局框架，再按需深入对应专题。

| 文件 | 定位与内容 | 版本与时间 |
|---|---|---|
| [product-plan-v2.0.md](product-plan-v2.0.md) | **顶层总规划（主入口）**：背景与核心问题、产品定位与边界、目标客群与价值、对 Coding Harness 的整体框架理解、四阶段演进路线 | v2.0，2026-12-06 |
| [design/architecture-and-runtime.md](design/architecture-and-runtime.md) | **专题 1 · 目标态架构与核心运行机制**：三层生命周期解耦、`Guides / Guardrails / Sensors & Gates` 三层治理、`Harness Mapping` 与开放执行、`Workflow Toolkit`、独立验证与版本绑定、资产契约 | v2.0，2026-12-06 |
| [design/runtime-self-evolution.md](design/runtime-self-evolution.md) | **专题 2 · 运行时反思与自进化闭环**：双轨轨迹（执行链 + 思维/决策链）、任务中感测与任务后归因、Harness 健壮度四维诊断、对照评测与反向减熵、五条防失控红线 | v2.0，2026-12-06 |
| [design/validation-mvp.md](design/validation-mvp.md) | **专题 3 · 当期 MVP 详细规格**：严格对齐 ADR-0039 的零工程变更边界、两阶段静态扫描与证据纪律、渐进式双闭环交互、四大优先领域策略、改进方案交付规格与验证切片 | v2.0，2026-12-06 |

> **范围约定**：涉及当前一期 MVP 具体落地边界时，以 [design/validation-mvp.md](design/validation-mvp.md) 与 [ADR-0039](adr/0039-harness-agent-mvp-stops-at-improvement-plan.md) 为准。

## 术语与决策记录

| 文件 / 目录 | 内容 | 最近更新 |
|---|---|---|
| [CONTEXT.md](CONTEXT.md) | 领域术语表（涵盖 MVP 术语与目标态演进术语） | 2026-12-06 |
| [adr/](adr/index.md) | 39 份原子架构决策记录（ADR-0001 至 ADR-0039），逐条记录长期架构与 MVP 边界决策 | 2026-08-01 |

## 历史版本归档

旧版规划完整保留在 `archive/` 中，供回溯产品演进脉络、查阅历史示例文案与配置样例，不再作为当前主入口。历史文档中项目曾用名 **Harness Builder / Harness Agent**，即现在的 **CodeHarnesser**。

| 文件 | 内容 | 原版本与时间 |
|---|---|---|
| [archive/product-plan-v1.0.md](archive/product-plan-v1.0.md) | 早期产品整体规划：初版六大能力模块、Workflow Toolkit、成熟度模型与路线图 | v1.0，2026-05 |
| [archive/validation-consensus-v0.1.md](archive/validation-consensus-v0.1.md) | 早期 Validation 设计共识与详尽对话/配置样例 | v0.1，2026-07 至 08 |

## 说明

- 历史文档与 ADR 中出现的 `[[...]]` 形式为 Obsidian 双链，在普通仓库浏览中不可点击；指向 `docs/adr/…` 的对应 [adr/](adr/) 下同名文件，指向 `CONTEXT` 的对应 [CONTEXT.md](CONTEXT.md)。
- 历史文档与 ADR 开头 frontmatter 里的 `tags` 保持原样。
