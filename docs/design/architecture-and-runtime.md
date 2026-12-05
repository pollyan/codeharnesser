---
type: "Architecture Spec"
title: "CodeHarnesser 目标态架构与核心运行机制"
created: 2026-12-06
updated: 2026-12-06
version: v2.0
tags:
  - 产品/CodeHarnesser
  - 架构设计
description: "CodeHarnesser 专题子文档 1：详述目标态三层生命周期解耦、Guides/Guardrails/Sensors 三层治理机制、Harness Mapping 与开放执行、Workflow Toolkit、独立验证与资产契约。"
---

# CodeHarnesser 目标态架构与核心运行机制

> **上级总规划**：[product-plan-v2.0.md](../product-plan-v2.0.md)  
> **兄弟专题**：[运行时反思与自进化闭环](runtime-self-evolution.md) · [当期 MVP 规格：Validation 静态评估与改进方案](validation-mvp.md)  
> **适用范围**：本文定义 Phase 2–4 的目标态工程架构与运行机制。当前 MVP 阶段的严格边界以 [validation-mvp.md](validation-mvp.md) 和 [ADR-0039](../adr/0039-harness-agent-mvp-stops-at-improvement-plan.md) 为准。

---

## 1. 总体架构与三层生命周期解耦

```text
┌────────────────────────────────────────────────────────────────────────────┐
│                     一、项目级 Harness 资产层（独立版本化）                    │
│   Guides（前置引导） · Guardrails（执行护栏） · Sensors（验证定义）             │
│   Workflow Toolkit（默认脚手架） · Validation Recipes（开放专家参考库）        │
└────────────────────────────────────┬───────────────────────────────────────┘
                                     │ Harness Mapping（开放探索 × 确定性锁定）
                                     ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                  二、任务级 Core Harness 运行闭环（脱离单次会话）              │
│   外部需求/Spec ──► 任务级契约（Harness Map / Validation Contract）            │
│                         │                                 │                │
│                         ▼                                 ▼                │
│         [开放执行：兼容主流 Coding Agent]          [独立验证与准入]            │
│         宏观阶段 × 微观 Agent Loop                受保护环境 / CI 校验       │
│         按需加载 Guides · 触发 Guardrails   ───►   Sensor Report（绑定变更） │
│         本地自检 · Repair Loop · 人工升级         Hard Gate / 人工审批       │
└─────────────────────────┬───────────────────────────────┬──────────────────┘
                          │ 双轨运行轨迹（执行链 + 思维/决策链）│ 独立验证结果
                          └───────────────┬───────────────┘
                                          ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                三、运行时反思与自进化闭环（详见 runtime-self-evolution.md）     │
└────────────────────────────────────────────────────────────────────────────┘
```

为避免“对话关闭状态丢失”“改动全局规范波及在途任务”“业务需求与工程要求耦合混乱”，架构强制实行三项解耦：

1. **项目资产与单次任务解耦**  
   `Guides`、`Guardrails`、`Sensors`、`Workflow Toolkit` 片段与 `Recipes` 作为独立版本化资产维护，记录来源证据、路径作用域（`paths`）、置信度、Owner、生效状态（`candidate / active / deprecated`）与最近核验时间（`last_verified_at`）。框架升级严禁覆盖客户项目资产。
2. **业务需求目标与代码库工程契约解耦**  
   外部需求文档或 Spec 框架定义“本次要交付什么功能与业务验收标准”；`Harness Map` / `Validation Contract` 定义“在该既有代码库中实施该任务必须遵守哪些工程约束、触发哪些护栏与验证”。两者独立演进，执行时锁定明确版本。
3. **任务运行状态与单次 Agent 会话解耦**  
   扫描基线、校准记录、任务契约、验证报告与反思日志必须脱离单次 Coding Agent 对话持久化存在，支持中断续跑、跨宿主切换、多人评审与审计追溯（解决 [ADR-0015](../adr/0015-mvp-relies-on-coding-agent-session-state.md) 中 MVP 依赖本地会话的已知限制）。

---

## 2. 三层治理机制：Guides、Guardrails 与 Sensors & Gates

把所有规范一股脑塞进 `AGENTS.md` 或系统提示词，既会造成上下文噪声，也无法阻止高风险违规。CodeHarnesser 按风险性质将所有工程约束映射到三层互补机制：

| 层级 | 作用时机 | 确定性要求 | 典型载体 | 不应错放的内容 |
|---|---|---|---|---|
| **Guides（前置引导）** | 动手前 / 编码中 | 软引导，允许 Agent 结合现场判断 | 项目上下文、架构说明、领域术语、编码约定、任务模板、Skills | 不可逆安全红线、生产权限边界 |
| **Guardrails（执行护栏）** | 执行前 / 操作瞬间 | 硬约束，阻止越界动作发生 | `restricted_paths`、工具权限策略、沙箱隔离、`command_guardrails` | 琐碎风格偏好、可由事后 Lint 发现的小问题 |
| **Sensors & Gates（后验验证与门禁）** | 代码变更后 / 交付准入前 | 客观证据驱动准入 | 构建/类型检查、高置信度 Lint、分层测试、架构检查、独立 CI 门禁、人工审批 | 依赖执行前阻断的敏感数据外发或生产写操作 |

### 2.1 分层文件与最小顶层指令原则（延续 ADR-0029）
- **顶层 Agent 指令文件**只保留最小内容：何时触发校验、去哪读项目级策略与契约、哪些行为必须如实披露或升级人工。
- 详细策略、规则与命令分别下沉到 `validation.md` / `.ai/guides/**`、`sensors.yaml` 与各工具原生配置中，按任务影响路径动态按需加载，防止多处漂移和上下文膨胀。

---

## 3. Sensors、独立验证与变更版本绑定

### 3.1 七大质量领域目录与控制类型

验证体系覆盖七大质量领域（`Validation Capability Catalog`）：
1. **Build & Type Safety**：构建、编译、依赖解析、类型检查。
2. **Code Health**：高置信度 Lint 与基础静态缺陷检查。
3. **Test**：单元测试、组件测试、集成测试、API 测试、契约测试、端到端测试。
4. **Architecture**：分层约束、依赖方向、循环依赖、模块边界、API 兼容性。
5. **Security & Supply Chain**：Secret 扫描、依赖漏洞、SAST、危险 API、权限规则。
6. **Data & Migration**：Schema 变更、迁移脚本、向后兼容、回滚演练。
7. **Performance & Reliability**：性能预算、基准测试、超时重试、资源风险、可观测性。

同时区分两类控制方式：
- **计算型（Computational）**：确定性、工具化、可重复执行（Lint、Typecheck、测试、依赖图检查、Schema Diff），作为客观验证主力；
- **语义型（Inferential）**：依赖模型语义判断（AI 架构评审、需求一致性检查、过度设计检查），主要作为 `Soft Signal` 或辅助审查，不冒充确定性门禁。

### 3.2 本地自检 vs 独立验证，以及版本强绑定

代码生成者不能同时充当最终交付的唯一裁判。运行期验证严格分为两级：

| 验证层级 | 执行主体与定位 | 处理机制 | 信任边界 |
|---|---|---|---|
| **开发期本地自检** | 宿主 Coding Agent 本地运行受影响范围的 Sensors | 经 `Result Parser` 生成结构化修复摘要，联动 `on_failure_load_guide` 进入定向 `Repair Loop`；只重跑失败项；超重试次数上限则终止并触发 `Human Escalation` | 仅用于快速纠偏，不作为最终交付凭证（防范模型删改断言、静默加 suppression 或虚报通过） |
| **交付期独立验证** | 独立于代码生成过程的受保护环境 / CI / 独立校验器 | 按任务锁定的 `Validation Contract` 执行 `Hard Gate` 与专项检查，结合必要的人工审批决定准入 | 输出可审计的 `Sensor Report` 作为交付依据 |

**版本强绑定铁律**：每一份 `Sensor Report` 必须显式记录**验证项、执行来源（本地自检 / 独立 CI）、绑定的代码变更版本（commit / diff 快照）及结果**。代码只要发生任何二次修改，上一轮验证绿灯即自动失效，严禁沿用旧回执放行新改动。

### 3.3 Sensor 处理分级
- **Hard Gate**：必须通过，失败则任务不得宣称完成；本地重试超限或独立验证不通过时进入人工升级。
- **Soft Signal**：非阻断型风险提示（如复杂度变化、AI 架构评审意见），汇总入 `Handoff Summary` 供评审关注。
- **Human Escalation**：机器无法独立拍板的事项（如兼容破坏、安全例外、命中 `restricted_paths`、跳过 flaky test），暂停执行并记录 `Decision Log`。

---

## 4. Harness Mapping、Workflow Toolkit 与开放执行

### 4.1 Harness Mapping：开放探索 × 确定性锁定（延续 ADR-0017 / ADR-0018）

每次任务启动前，由 `Harness Mapping` 将代码库资产动态映射为本次任务的执行契约（`Harness Map` / `Validation Contract`），分成两步：
1. **开放探索与识别**：允许大模型结合需求意图和代码库现状灵活分析受影响模块、风险特征、适用 `Guides` 与候选验证范围，低置信度判断交由人类确认。
2. **确定性锁定**：一旦任务事实与影响范围确认，由确定性规则结合项目已发布策略编译出本次任务的锁定契约（必读 `Guides`、必守 `Guardrails`、必跑 `Hard Gate`、是否需要 `Prototype Preview` 或人工审批）。**模型可以提出候选和解释，但绝不允许在执行过程中自行豁免或降级已锁定的强制约束。**

### 4.2 宏观阶段与微观 Agent Loop 分离

为了避免流程过重束缚开发者，架构将两层循环解耦：
- **宏观任务协议**：只定义必要的阶段产物（如需求对齐、技术方案、变更实现、验证报告、交付摘要）和人工确认点；
- **微观 Agent Loop**：在单个阶段内部，如何检索代码、拆解修改、调试排错与重试，完全交由 Coding Agent 自身与开发者协作决定。

### 4.3 Workflow Toolkit：默认脚手架而非强制牢笼

`Workflow Toolkit` 汇总行业验证过的流程片段，按任务复杂度和风险自动路由：
- **Lightweight Workflow**：适用于影响明确、低风险的小改，跳过重型设计步骤，保留核心护栏与必要验证；
- **Standard Workflow**：适用于复杂功能、跨模块改造或命中 `risk_zones`（如金额、权限、数据迁移）的高风险任务，包含方案设计与完整验证闭环；
- **Bugfix Workflow**：聚焦复现、根因定位、最小修复与回归验证；
- **Prototype Preview（可选片段）**：涉及复杂 UI 交互、不确定业务流程或外部接口时，在完整实现前先做低成本方向验证。

任务途中若发现影响面扩大或命中高风险区域，允许自动从 `Lightweight` 升级到 `Standard`。

### 4.4 多形态开放兼容（适配开发者，而非强迫切换平台）

针对不同成熟度的开发者与团队环境，CodeHarnesser 通过三种开放形态接入，共享同一套底线与验收口径：

1. **宿主内嵌（Skill / IDE 插件）**：直接寄生于开发者日常使用的 Coding Agent 或 IDE，提供 `Harness Mapping`、按需加载 `Guides` 与本地自检触发；
2. **结构化交接（改进方案 / 任务配置包）**：以标准 Markdown 方案或版本化配置包的形式交付，可交由任意外部 Coding Agent 或开发团队按自身习惯执行；
3. **流水线集成（CI / PR Gate）**：在代码合并节点以独立于个人开发工具的方式执行 `Hard Gate` 校验与审计归档，确保无论前端用什么工具写代码，交付底线完全一致。

---

## 5. 资产契约与分层复用边界

### 5.1 三类资产契约原则
- **影响执行的内容必须结构化**（YAML / JSON，带版本号与稳定 Schema，如 `harness-config.yaml`、`sensors.yaml`、`harness-map.yaml`、`sensor-report.yaml`）；
- **影响理解与审查的内容必须人类可读**（Markdown，完整呈现证据、理由与边界，如 `Validation 改进方案`、`validation.md`、`decision-log.md`、`handoff-summary.md`）；
- **同时影响执行与审查的采用混合型资产**（Markdown 正文 + YAML Frontmatter，记录 `id`、`scope.paths`、`source.evidence`、`confidence`、`owner`、`status`、`last_verified_at`）。

### 5.2 瓶颈驱动演进与按需平台化
- **不以静态成熟度总分考核团队**：通过交付痛点（返工率、架构违规、验证漏检、重复人工解释）定位最紧迫的短板，决定下一笔工程投入放在哪里；进入运行态后用真实趋势指标追踪健康度。
- **跨项目复用按痛点触发**：单仓跑通前不建设重型组织平台；只有多项目出现重复维护相同 `Guides / Guardrails / Sensors / Recipes` 的共性成本时，才上浮为跨项目 `Harness Pattern Library`（默认项目隔离，跨项目迁移须显式脱敏与人工审批）。

---

## 6. 运行期关键风险与降级红线

| 失败场景 | 强制降级与处理策略 |
|---|---|
| `Harness Mapping` 对影响范围判断低置信度 | 暂停自动执行，要求人工确认影响范围与风险等级 |
| 命中 `restricted_paths` | 禁止自动修改，仅输出建议并触发人工确认 |
| Coding Agent 试图通过加 suppression / 删减断言绕过检查 | 本地规则明令禁止；交付期由独立验证面兜底拦截，并记入反思异常信号 |
| `Repair Loop` 超过最大重试次数 | 立即终止循环并升级人工，附上失败摘要与历史修复记录 |
| Sensor 日志过长 / 不稳定（flaky） | 截断原始日志交 `Result Parser` 提取关键上下文；长期不稳定检查标记为 `unstable` 并交由人工决策，不静默忽略 |
| 依赖外部环境的检查在本地无法运行 | 标记为 `deferred` 或 `unverified`，如实披露未执行项与原因，交由独立 CI 阶段补齐，严禁宣称通过 |
| 框架升级 | 严禁覆盖客户项目级 `Guides`、`experience` 与自定义策略目录 |
