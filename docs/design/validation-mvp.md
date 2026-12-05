---
type: "Product Spec"
title: "CodeHarnesser 当期 MVP 详细规格：Validation 静态评估与改进方案"
created: 2026-12-06
updated: 2026-12-06
version: v2.0
tags:
  - 产品/CodeHarnesser
  - MVP规格
  - Validation
description: "CodeHarnesser 专题子文档 3：锁定当期 MVP（ADR-0039）的产品边界、两阶段静态扫描与证据纪律、渐进式双闭环交互、四大优先领域策略、改进方案交付规格及近期验证切片。"
---

# CodeHarnesser 当期 MVP 详细规格：Validation 静态评估与改进方案

> **上级总规划**：[product-plan-v2.0.md](../product-plan-v2.0.md)  
> **兄弟专题**：[目标态架构与核心运行机制](architecture-and-runtime.md) · [运行时反思与自进化闭环](runtime-self-evolution.md)  
> **决策依据**：本文严格对齐 [ADR-0039](../adr/0039-harness-agent-mvp-stops-at-improvement-plan.md) 及全部已生效的 Validation ADR（[adr/index.md](../adr/index.md)），领域术语详见 [CONTEXT.md](../CONTEXT.md)。

---

## 1. MVP 唯一闭环与零工程变更铁律

为确保一期在真实企业遗留代码库中低风险、高可信地跑通价值验证，MVP 严格聚焦于 **Validation 领域的只读静态评估与可交接改进方案交付**：

```text
只读静态扫描 → 用户校准现状 → 识别缺口 → 解释专家建议 → 交付独立 Markdown《Validation 改进方案》
```

**完成边界**：独立 Markdown 改进方案交付即为当前流程终点。客户完全自主决定是否采纳、何时实施、由谁实施（内部团队或另行交给 Coding Agent）以及实施到什么程度。

| MVP 负责做（只读与规划） | MVP 坚决不做（零工程变更） |
|---|---|
| 读取授权范围内的代码、测试、配置、脚本与 CI 定义 | 不安装、升级或删除任何依赖和工具 |
| 静态证据分析、现状建模与能力缺口识别 | 不创建或修改任何工程配置、`AGENT.md`、`validation.md`、`sensors.yaml`、Hook 或 CI |
| 渐进式双闭环对话校准现状与解释专家建议 | 不执行任何项目命令（含看似只读的 `lint`/`test`/`build`） |
| 交付同时面向人和 Coding Agent 的 Markdown 改进方案 | 不批量补写遗留测试，不改写业务代码 |
| 对外部平台与跨团队动作形成明确 Handoff 说明 | 不触发或编排 Coding Agent 实施，不跟踪实施结果，不做成熟度评分 |

---

## 2. 产品范围公式：Harness-Relevant Validation（ADR-0009）

为避免范围滑向泛化的企业质量管理咨询，Validation 范围严格限定为**相关并集**：

```text
Harness-Relevant Validation
=（传统工程 Validation ∪ AI Coding 特有 Validation）
∩ 与代码库或代码变更直接相关
∩ 能形成可检查的静态证据
∩ 能形成可解释的现状判断、改进建议或改进方案
∩ 能由当前责任人的 Governance Scope 处理或明确移交
```

AI Coding 特有风险聚焦于：是否遵守项目指令、是否扩大任务范围、是否修改受限路径、是否声称运行了实际未运行的验证、是否引入不存在的 API/依赖、是否在证据不足时作确定性结论，以及何时需要人工升级。

---

## 3. 扫描、证据与校准纪律

### 3.1 两阶段扫描模型
避免在大型遗留仓库中无差别深挖全部模块：
1. **第一阶段（全仓浅层拓扑扫描）**：识别代码库形态、主要模块、工程边界、语言与构建系统、标准入口、已有验证线索与外部资产声明，形成 `Repository Topology` 与 `Validation Landscape`。
2. **第二阶段（目标范围深度扫描）**：结合拓扑、风险信号与 `Governance Scope`，沿代码、测试、配置、脚本和自动化绑定做深度分析，形成 `Validation Inventory`、`Unknown Assessment` 与专家建议。

### 3.2 专家系统自主决策与证据铁律
- **扫描策略由专家系统负责（ADR-0010）**：内置 Expert Scan Policy 自主决定扫描范围与加深条件，不要求用户前置选择扫描类别或审批扫描计划；人机交互只服务于**结果校准、隐性信息补充、价值解释与建立信任**。
- **证据与状态严格区分（ADR-0002 / ADR-0016）**：
  - 用户口述外部仓库或平台测试仅记录为 `Validation Claim`，在取得并扫描可检查的 `Validation Evidence` 前保持 `Unknown Assessment`，不得视为已建立能力；
  - 严格区分 `Not Applicable`（不适用）、`Unknown Assessment`（应判但证据不足）和 `Not Assessed`（明确在评估边界外）；
  - 静态扫描只支撑 `Validation Asset Maturity` 与 `Static Coverage Assessment`，**绝不据此宣称测试通过、命令可执行或推断实际行/分支覆盖率**。

### 3.3 默认继续与 Blocking Unknown（ADR-0011）
- 校准默认非阻塞，提供 `[确认并继续（默认）] / [纠正或补充信息] / [查看详细证据] / [保存当前结果并暂时结束]`。
- 仅在命中以下 5 类 **Blocking Unknown** 时强制暂停（不提供“默认忽略”）：
  1. 目标代码库或扫描根目录不明；
  2. 模块边界冲突会实质改变 Validation 判断；
  3. 关键能力是否存在的判断强依赖尚未访问的外部测试仓库或平台；
  4. `Governance Scope` 或责任归属不明，且会实质改变建议内容或移交对象；
  5. 静态证据互相冲突，不同解释会导致明显不同的建议。

---

## 4. 渐进式双闭环对话体验（ADR-0026）

MVP 运行在 Coding Agent 对话内，不建独立重型治理工作台，交互组织为**两个连续的主题闭环**（“一次把一件事说清楚”，降低认知切换成本）：

1. **闭环一 · 其他质量保障措施**（仅为交互分组，不改变正式领域分类）：展示 `Build & Type Safety`、`Code Health`、`Architecture` 的现状与证据 → 用户校准 → 紧接着展示本组专家建议 → 累积写入改进方案。
2. **闭环二 · 测试（Test）**：展示测试分层与分类现状、基础设施与内容线索、外部声明与 Unknown → 用户校准 → 紧接着展示测试策略与建设建议 → 累积写入同一份 Markdown 改进方案 → 交付完成。

**四层渐进披露**：① 当前主题一句话焦点 → ② 专家摘要（结论/价值/风险/推荐方向/边界）→ ③ 分领域现状与分档建议（建议优先处理 / 建议后续演进 / 建议外部协同）→ ④ 证据路径、规则编号、配置草案默认折叠按需展开。对话中不设“采纳/确认落地”按钮。  
**状态保存（ADR-0015）**：MVP 暂借 Coding Agent 本地会话与文档记录保存 Pending 问题；跨会话、跨宿主与多人评审的状态持久化留待 Phase 2 的“任务与会话解耦”阶段实现。

---

## 5. 四大优先领域评估策略（ADR-0019 至 ADR-0038）

MVP 第一优先级深度评估四类领域，其余三类（`Security & Supply Chain`、`Data & Migration`、`Performance & Reliability`）保留在完整 Catalog 中作为第二优先级，仅识别明显线索并按需形成 Handoff。全交互**统一使用行业通用术语或项目已有叫法**（单元测试、Lint、Build 等），不自造替代词（ADR-0037）。

| 优先领域 | 核心策略与决策边界 |
|---|---|
| **1. Build & Type Safety** | 轻量 `Baseline Validation Observation`（ADR-0020）：静态识别 build/compile/typecheck 入口并对齐事实，不作为 Gate，不无依据建议改造构建体系。 |
| **2. Code Health** | 聚焦面向新增/修改代码的**高置信度、低误报最小规则集 Lint**（ADR-0021/0023），按风险类别解释而不要求逐条勾选规则编号；**Formatter 退出 MVP 主动建设**（已有仅记录，ADR-0024）；遵循 **Preserve-and-Complete**（保留已有工具并补齐缺口，替换/跨模块统一单列高影响建议，ADR-0027）与 **Incremental Quality Ratchet**（冻结存量不追责、零容忍新增违规、随修复逐步收紧基线，按 `工具原生 new-code/baseline → 修改行 → 修改文件 → 全量 advisory` 如实说明粒度，无法隔离增量时不建议设 Blocking Gate，ADR-0022）；诊断期不运行 Lint（ADR-0025）；方案可建议未来 Coding Agent 做 **Task-Scoped Lint Repair**（禁用批量 `--fix` 与静默 suppression，ADR-0028）并将新引入问题作为 **Agent Completion Blocker**（ADR-0030）。 |
| **3. Test** | **策略优先（Strategy-First）**而非框架安装导向（ADR-0031）：保留单元测试、组件测试、集成测试、API 测试、契约测试、端到端测试等行业分层分类（ADR-0038），按 `已建立 / 部分建立 / 未发现 / 待验证 / 不适用` 判定现状，**仅对重要且缺失/部分建立的层产生建议**（ADR-0036）；区分 `Test Infrastructure`、`Layer-level Test Content Signals` 与 `Test Layer Binding`，MVP 暂不做重点模块到测试代码的深度静态映射（ADR-0035）；不建议一次补齐遗留测试，而是先建基础能力，再以 **Forward Test Responsibility** 让后续变更承担测试责任（ADR-0033）；文档形态自适应（简单项目并入 `validation.md`，复杂项目拆出 `test-strategy.md`，ADR-0032）。 |
| **4. Architecture** | 静态识别现有分层规则、依赖方向、模块边界与检查工具（ArchUnit / dependency-cruiser / import-linter 等），围绕遏制 AI 加速下的架构腐化提出**单调收缩式存量债务棘轮**守卫建议（冻结现有架构违规基线、阻断新增越界依赖、随存量修复自动收紧基线）。 |

> **实证依据**：Scale AI（SWE-Bench Pro, 2025）与 ByteDance（Multi-SWE-bench, NeurIPS 2025）表明复杂多文件修改与架构/语义缺陷仍是前沿模型的主要瓶颈；ICSME-SCAM 2026 对 GitHub Top-100 仓库体检显示 62% 的规则文件将 Lint 职责错误塞进自然语言文档，印证 Code Health 必须由确定性工具承担而非写入提示词。

---

## 6. 《Validation 改进方案》交付规格

最终交付的一份独立 Markdown 文档需同时满足**客户内部评审**与**客户自行交给 Coding Agent 细化实施**的双重用途；采用摘要表格或分组降低阅读压力时，不得删减完整必备信息。

### 6.1 每项建议的必备内容（15 项基线 + 2 项 v2.0 治理增强）
- **15 项基线**：① 当前现状与静态证据 ② 用户校准/补充信息 ③ 问题或能力缺口 ④ 风险与改进价值 ⑤ 重要性及依据 ⑥ 实施条件及依据 ⑦ 建议顺序及依据 ⑧ 改进目标、适用范围与边界 ⑨ 行业通用实践/候选工具及理由 ⑩ 拟议文件与配置方向（标明为非约束性参考，实施前须现场复核）⑪ 建议实施步骤与依赖顺序 ⑫ 环境/数据/账号/权限与跨团队协同前提 ⑬ 建议触发时机 ⑭ 建议验收条件 ⑮ 当前 Unknown 与明确不做范围。
- **v2.0 新增两项治理标注**：
  - **建议落地层级标注**：标明该建议属于 `Guides（前置引导）`、`Guardrails（执行护栏）` 还是 `Sensors & Gates（后验验证与门禁）`，帮助客户避免把强风险红线错落成软提示；
  - **验证独立性与版本绑定建议**：区分适合 Coding Agent 快速纠偏的“本地自检”与交付准入的“独立验证（CI / 受保护检查）”，并建议验收条件明确绑定代码变更快照（二次修改后旧验证结果失效）。

### 6.2 三类实施场景与三类后续候选资产
- **三类实施场景**：`Repo-local`（仓库内确定性较强）、`Semantic`（需业务语义与人工确认）、`Platform`（依赖企业 CI、SonarQube、远程环境与管理员权限，输出明确 Handoff）。涉及共享 CI、强制 Gate、外部平台、Secret、管理员权限或跨团队 `Governance Scope` 的建议必须作为 `High-Impact Recommendation` 单独标明。
- **三类后续候选资产（MVP 不创建，仅说明建议职责）**：
  1. **Agent 顶层指令文件**（最小化原则，ADR-0029，建议控制在 150 行以内）：不复述工具可自动检查的 Lint/格式规则；建议内置**“文档与现存代码冲突时以代码为准并汇报差异”**的冲突仲裁条款（及必要的刻意迁移覆写声明）；面向特定子模块的规则优先建议按**目录路径自动挂载**（而非堆积依赖模型主动点开的被动文档），并优先采用直接指令与简短正反代码示例，少用纯否定禁令或复杂条件从句；
  2. **`validation.md`（及按需拆分的 `test-strategy.md`）**（人与 Agent 共享的策略与现状说明）；
  3. **`sensors.yaml`**（机器可读的标准命令、适用范围与平台无关的 `Trigger Intent`）。

> **实证依据**：ETH Zurich（2026，438 任务）证实朴素自动生成的冗长上下文文件非但无助于提升解决率，反增 10%–22% 推理开销；ICLR 2025（*Curse of Instructions*）证实并发指令超阈值后遵循率陡降；MSR 2026 揭示 50% 开源规范文件从未更新导致文档腐化，而 ICSE JAWs 2026 证实精简维护的 `AGENTS.md` 可将中位任务耗时缩短 28.64%、输出 Token 减少 16.58%。

### 6.3 内部知识引擎：Open-World Recipe Model（ADR-0017）
Validation Recipe 是版本化、可审查的专家经验参考库，而非封闭式规则映射表。模型结合代码库证据按 `完整适配 / 部分适配 / 没有适配` 灵活复用、组合、调整或定制方案；定制建议必须明确说明与成熟模式的偏离、不确定性与新增风险。

---

## 7. 当前未决问题与近期验证切片

### 7.1 近期优先验证切片
暂停横向扩概念，先用真实遗留代码库跑通两条纵向切片，检验扫描准确性、建议专业度与方案可交接性：
1. **第一切片（Python）**：`Build & Type Safety` + `Code Health` + `单元测试` 评估与改进方案交付；
2. **第二切片（Java + Maven + JUnit）**：检验这套方法与 Recipe 模型的跨技术栈复用能力。

### 7.2 待细化实现问题
1. MVP 首批具体支持的语言、构建系统与工具 Recipe 范围；
2. 《Validation 改进方案》正式 Markdown 模板、保存位置与交接约定；
3. `Validation Inventory` 正式数据结构与各类 Observation 的证据充分性/置信度判定规则；
4. 对话式双闭环校准的正式交互文案与按需展开规范；
5. 在不实际修改工程的前提下，如何把拟议配置方向与建议验收条件写得足够具体、可被下游 Coding Agent 准确承接。
