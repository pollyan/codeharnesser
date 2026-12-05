---
title: CodeHarnesser（原 Harness Builder）领域术语
created: 2026-07-25
updated: 2026-12-06
version: 持续演进
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品/CodeHarnesser
  - 产品规划
type: "Guide"
description: "CodeHarnesser（原 Harness Builder）项目的领域语言定义文档，界定 MVP 能力边界、质量保障评估术语以及 v2.0 目标态演进术语，供项目讨论与设计对齐时查阅使用。"
---

# CodeHarnesser（原 Harness Builder）

CodeHarnesser（历史文档与 ADR 中亦称 Harness Builder / Harness Agent）面向既有代码库提供项目级 AI Coding 质量保障评估、工程控制与自进化 Harness 体系。本文件只定义项目讨论中使用的领域语言。

当前 MVP 通过 Harness Agent 静态扫描代码库、校准现状、解释专家建议并交付 `Validation 改进方案`。它不安装工具、不生成或修改工程配置、不修改业务代码、不执行项目命令、不触发 Coding Agent，也不等待或判断后续实施结果。客户是否采纳、何时实施以及使用什么方式实施，完全由客户自行决定。

长期规划仍可逐步探索工具安装、配置生成、项目级 Validation 资产、Coding Agent 辅助实施、Hook、Workflow、CI 和外部平台接入，但需要按 Validation 类型和真实客户环境逐项验证。这些方向不是当前 MVP 能力或承诺。

## Language

**Harness-Relevant Validation**：
传统工程 Validation 与 AI Coding 特有 Validation 中，和代码库或代码变更直接相关、能形成可检查证据及 Harness 资产，并能由当前责任人处理或明确移交的部分。
_Avoid_: 企业全部质量保障、传统 Validation 与 AI Validation 的无条件并集

**Validation Observation**：
Harness Builder 基于可检查证据形成的、关于项目质量保障现状的解释；用户可以校准其含义和适用范围。
_Avoid_: 扫描事实、最终结论

**Baseline Validation Observation**：
在扫描流程早期对代码库既有基础能力形成的轻量现状描述；它用于对齐事实并继续后续分析，不等于 Gate，也不默认产生改造建议。
_Avoid_: Blocking Gate、成熟度评分、Infrastructure Recommendation

**Code Health Validation**：
MVP 静态评估代码库已有的 Lint 及其基础静态分析能力，并可在 Validation 改进方案中建议下游优先约束增量代码；它不启用或运行 Lint，也不承担代码格式化、全面技术债治理、主观代码评审或质量评分。
_Avoid_: 独立 Formatter 建设、SonarQube 平台建设、全仓历史整改

**Incremental Quality Ratchet**：
Validation 改进方案采用的建议原则：下游实施新增质量实践时，默认不追责无关存量问题，优先约束新增或修改代码不继续增加同类问题，再由客户团队自行决定是否逐步扩大范围或治理强度。
_Avoid_: 全仓历史整改、立即启用 Blocking Gate

**Incremental Enforcement Scope**：
Validation 改进方案需要如实说明下游可采用的增量范围，例如工具原生 new-code、修改行、修改文件或全量 advisory；不同粒度不能互相冒充，Harness Agent 不负责配置或启用这些范围。
_Avoid_: 一律等同于新代码、扫描目录

**High-Signal Rule Set**：
Validation 改进方案建议下游新接入 Code Health 工具时，优先考虑高置信度、低误报、与潜在 Bug 风险直接相关且结果容易解释的最小规则集合；Harness Agent 不负责启用规则。
_Avoid_: 规则大全、严格度评分、主观风格偏好

**Lint Static Observation**：
初始诊断阶段通过依赖声明、配置、规则、适用范围、忽略项、标准入口和触发绑定形成的 Lint 现状判断；它不通过运行仓库命令证明 Lint 可执行或当前代码没有违规。
_Avoid_: Lint 执行结果、零违规声明、已经生效的质量门禁

**Preserve-and-Complete**：
Validation 改进方案采用的建议原则：下游实施 Code Health 改进时，优先保留代码库已经采用的 Lint 工具、规则和模块差异，只建议补齐缺失的依赖声明、配置、标准入口、适用范围或触发方式；替换、升级和跨模块统一必须作为独立的高影响建议。
_Avoid_: 借基础设施接入迁移工具、默认统一规则、为了推荐新工具否定已有实践

**Task-Scoped Lint Repair**：
Validation 改进方案可以给下游 Coding Agent 提出的实施建议：如果客户选择实施，Coding Agent 只根据高置信度 Lint 结果修正由本次任务引入的问题并重新检查，不借此整改无关存量代码、静默放宽规则或添加 suppression。Harness Agent 不触发或监督这一过程。
_Avoid_: Linter 批量 Auto-fix、全仓整改、超出任务目标的语义修改

**Agent Completion Blocker**：
Validation 改进方案可以给下游 Coding Agent 提出的行为建议：如果客户选择采用，由本次 Coding Task 引入的高置信度 Validation 失败时，Coding Agent 不应把任务表述为已经成功完成。它不等于阻止 commit、push 或 merge 的 Repository Gate，也不是 Harness Agent 当前执行的门禁。
_Avoid_: CI Gate、历史问题阻塞、静默失败

**Validation Claim**：
用户对系统当前无法访问或验证的质量保障现状所作的陈述；它会被保留并推动后续取证，但不等同于已验证能力。
_Avoid_: 已有能力、扫描结论

**Validation Evidence**：
可由 Harness Builder 静态检查并用于支持 Validation Observation 的代码、测试、配置、脚本、流水线定义或代码库内已有报告。
_Avoid_: 用户口述、无来源结论

**Static Validation Evidence**：
无需执行被评估项目即可检查的测试代码、断言、跳过标记、质量工具配置、依赖声明、脚本和流水线定义。
_Avoid_: 测试通过、运行有效

**Runtime Validation Evidence**：
由实际执行产生的测试结果、质量报告、稳定性记录和问题拦截记录；Harness Agent MVP 不主动执行项目来产生或验证这类证据。
_Avoid_: 测试代码、静态配置

**Validation Inventory**：
经过用户校准的项目质量保障现状描述，包括目标代码库内的能力，以及用户披露的外部测试、流水线和质量平台资产。
_Avoid_: 扫描报告、工具清单

**Repository Topology**：
通过全仓浅层扫描形成的代码库形态、主要模块、工程边界、技术栈和运行入口地图；专家系统据此选择后续深度分析范围，用户可以纠正扫描误判或补充缺失信息。
_Avoid_: 完整架构设计、目录树清单

**Validation Landscape**：
全仓浅层扫描形成的 Validation 能力分布概览，记录各模块已有质量保障线索、共享入口、明显空白和尚未验证的外部声明。
_Avoid_: 深度质量诊断、Validation Inventory

**Deep Validation Scan**：
对专家系统依据代码库证据和 Governance Scope 确定的目标范围，沿代码、测试、配置、脚本和自动化绑定进行的证据化深度分析，用于形成 Validation Inventory、Unknown Assessment、Validation Recommendation 和 Validation 改进方案；用户可以纠正范围误判，但不负责设计扫描方法。
_Avoid_: 全仓无差别扫描、运行测试

**Expert Scan Policy**：
Harness Builder 内置的 Validation 扫描方法，规定各质量领域的基础检查、适用性规则、证据要求和自动加深条件；它由专家系统执行，不要求用户选择扫描类别或审批扫描计划。
_Avoid_: 用户选择的检查清单、Recommendation 采纳决定

**Calibration Default**：
扫描结果展示后的低风险默认动作；通常为继续生成专家建议。用户可以直接接受，也可以纠正、补充或查看证据，但继续分析不等于客户同意实施建议。
_Avoid_: 自动采纳 Recommendation、静默修改代码库

**Progressive Assessment Conversation**：
MVP 在对话中依次完成两个主题闭环：其他质量保障措施完成“现状确认 → 专家建议 → 写入改进方案”后，再进入 Test 的同类闭环。每个主题内一次把现状、判断和建议说清楚，证据和判断依据按需展开，避免在不同主题和认知任务之间反复切换。两个主题的结果默认累积到同一份 Markdown 改进方案中；方案交付即为当前流程终点，不要求建议采纳或落地确认，也不包含执行触发或结果回传。
_Avoid_: 独立重型治理工作台、一次展示全部扫描细节、逐条规则勾选、实施工作流

**其他质量保障措施**：
MVP 用户交互中用于集中处理 Build & Type Safety、Code Health 和 Architecture 的主题分组；该组先完成现状确认，再紧接着展示专家建议并写入改进方案。它只用于降低交互信息量和上下文切换成本，不是新的 Validation Capability，也不合并三类能力的判断和建议。
_Avoid_: 非测试 Validation 类型、正式质量领域、Test 的对立概念

**Minimal Agent Instruction**：
Validation 改进方案可向下游建议写入宿主顶层规则文件的最小 Validation 触发与行为红线；详细策略、命令和工具规则可建议分别保留在 `validation.md`、机器配置和工具配置中。Harness Agent MVP 不创建或修改这些文件。
_Avoid_: 把完整 Validation 手册、命令清单或规则编号复制进 Agent 顶层指令

**Blocking Unknown**：
缺少或冲突的信息会实质改变扫描范围、事实判断、Governance Scope、专家建议或 Validation 改进方案，因而必须暂停并由用户补充或决定的未知状态。
_Avoid_: 所有 Unknown Assessment、普通补充问题

**Not Applicable**：
根据项目类型、技术栈和代码证据，可以判断某项 Validation 能力不适用于当前目标范围的评估结论。
_Avoid_: Not Assessed、Unknown Assessment、缺失

**Unknown Assessment**：
现有 Validation Evidence 不足以判断某项质量保障能力是否存在或有效的评估结论；它不会提高已验证成熟度。
_Avoid_: Pending、没有、已存在

**Not Assessed**：
某个方面明确处于当前评估边界之外，因而没有形成判断；它不同于本应判断但证据不足的 Unknown Assessment。
_Avoid_: Unknown、没有、失败

**Validation Asset Maturity**：
根据 Static Validation Evidence 评估的质量保障资产完备程度和设计就绪程度，可以包含对 Validation Content 与 Validation Coverage 的静态评价，但不代表这些资产的实际运行效果。
_Avoid_: Validation Effectiveness、代码质量评分

**Validation Effectiveness**：
Validation 在真实执行中发现问题、约束变更并持续稳定运行的实际效果；不能仅由 Validation Asset Maturity 推断。
_Avoid_: Validation Asset Maturity、测试代码数量

**Validation Infrastructure**：
使项目能够逐步建设和调用某类质量保障手段的依赖、工具配置、标准入口和 Harness 接入资产；Harness Agent 可以静态评估现状并提出建设建议，但不负责创建或修改这些资产。
_Avoid_: Validation Coverage、测试完成

**Validation Content**：
表达具体质量要求并直接检查项目行为或结构的测试用例、断言、架构规则和质量策略。
_Avoid_: 工具安装、运行器配置

**Validation Coverage**：
Validation Content 对项目模块、业务风险和变更场景形成的实际保护范围。
_Avoid_: 工具已安装、配置文件已存在

**Static Coverage Assessment**：
根据测试分布、目标代码映射、断言、跳过标记和静态配置形成的覆盖完整度判断；它不是工具执行产生的精确覆盖率百分比。
_Avoid_: 行覆盖率、分支覆盖率、Runtime Coverage Metric

**Runtime Coverage Metric**：
覆盖率工具实际执行后产生的行覆盖率、分支覆盖率等测量结果。
_Avoid_: Static Coverage Assessment、静态推断百分比

**Governance Scope**：
当前责任人有权审查、批准和改变的代码库、模块、流程与质量策略范围。
_Avoid_: 仓库全部范围、扫描范围

**Validation Recommendation**：
针对 Validation Inventory 中能力缺口提出的单项可解释建议，说明判断依据、需要保护的风险或逻辑、建议能力、可选工具、建议运行时机和实施前提。
_Avoid_: 工具名称、产品推销、自动决策

**Validation 改进方案**：
Harness Agent 默认以一份独立 Markdown 文档交付的非实施性方案；每项建议必须说明静态证据、当前问题、改进价值、重要性、实施条件、建议顺序、目标与边界、建议验收条件和 Unknown，候选工具、文件及步骤只能作为需要后续确认的实施方向。完整信息不能因界面采用摘要表格、分组或按需展开而被删减；方案交付也不代表客户已经采纳或授权实施。
_Avoid_: 自动实施计划、变更授权、执行结果

**Open-World Recipe Model**：
以稳定的 Capability Goal 为目标，把 Recipe 作为成熟实践、安全约束和验收方法的参考库，由大模型结合真实代码库复用、组合、调整或绕过；没有预置适配项时仍可生成定制方案。
_Avoid_: 穷举式映射表、固定命令规则引擎

**Recipe Applicability**：
Recipe 与当前代码库证据、技术栈和约束的适配程度，可以是完整适配、部分适配或没有适配；它用于指导规划，不直接决定执行。
_Avoid_: 布尔规则命中、自动授权

**Test Strategy**：
描述项目测试目标、覆盖边界、测试层级分工、测试点选择原则和演进方向。Harness Agent 可以在 Validation 改进方案中建议其内容和文件形态，但不在 MVP 中创建、修改或执行对应资产。
_Avoid_: 测试脚本、测试执行结果、已经实施的工程资产

**Strategy-First Test Assessment**：
MVP 保留测试分层和分类，先使用单元测试、组件测试、集成测试、API 测试、契约测试和端到端测试等行业通用名称，判断哪些测试层级或类型适用及其职责，再检查可见的 Test Infrastructure 与 Test Content 线索；工具和框架只是落地手段，不是评估起点。
_Avoid_: 是否安装 pytest/JUnit、测试文件数量统计、框架清单

**测试分层与分类现状**：
MVP 基于依赖、配置、目录、注解、命名、代表性测试文件和触发入口，使用项目已有或行业通用的测试层级和类型名称，判断各层、各类测试是否适用，当前是已建立、部分建立、未发现、待验证还是不适用。
_Avoid_: 重点模块覆盖判断、场景级保护地图、运行时覆盖率

**Adaptive Test Strategy Asset**：
Validation 改进方案可根据项目复杂度给出下游文件组织建议：简单项目可把 Test Strategy 作为 `validation.md` 章节，复杂或多模块项目可拆为独立 `test-strategy.md` 并由统一入口链接。Harness Agent MVP 不创建这些文件。
_Avoid_: 所有项目强制新增独立文档、把完整测试策略复制到 Agent 顶层指令

**Forward Test Responsibility**：
Validation 改进方案可以给下游 Coding Agent 提出的实施建议：不要求一次性补齐遗留业务测试；客户后续采用 Test Strategy 后，未来 Coding Agent 应对本次新增或修改的可观察行为增加、更新或运行适当 Test Content，并对不适用或无法执行给出理由。Harness Agent 不触发或监督这一过程。
_Avoid_: 初始化阶段补齐全仓测试、每次改文件都机械新增测试、无理由跳过测试

**Harness Maintainer**：
代表客户项目团队校准现状、审查 Validation Recommendation 和接收 Validation 改进方案的责任角色；是否采纳以及如何实施由客户自行决定。
_Avoid_: Harness Builder、普通开发者

**Harness Agent**：
运行在 Coding Agent 中的 Skill 化专家能力，负责静态扫描代码库、形成并校准现状、解释专家建议和交付 Validation 改进方案。它不安装或配置工具，不修改工程文件，不执行项目命令，不触发 Coding Agent 实施，也不等待或判断实施结果。
_Avoid_: Coding Agent、工程实施 Agent、独立执行器

**Coding Agent**：
为开发人员提供代码修改、命令执行等工程能力的 AI Coding Agent，也是 Harness Agent 的宿主环境。客户收到 Validation 改进方案后，可以自行决定是否把方案作为一个独立任务交给 Coding Agent 进一步细化和实施；Harness Agent 不替客户作出这个决定，也不触发、控制或跟踪该任务。
_Avoid_: Harness Agent、Harness Agent 的自动下游

**High-Impact Recommendation**：
可能改变共享 CI、强制 Gate、外部平台、Secret、管理员权限或跨团队 Governance Scope 的建议；Validation 改进方案必须独立标明其影响、依赖和所需责任人，不把它描述为 Harness Agent 可以直接实施的事项。
_Avoid_: 所有 Recommendation、普通项目级配置

**Instruction Trigger**：
Validation 改进方案可以向下游建议，通过 Agent 顶层指令提醒模型在适当阶段读取并遵循 Validation Strategy；它是软触发，不保证像 Hook 一样稳定执行，Harness Agent MVP 不写入该指令。
_Avoid_: Hook、Hard Gate、Sensor 执行

**Trigger Intent**：
Validation 改进方案中对某项 Validation 建议未来在什么事件、范围和治理强度下运行的说明；它不等于已经生成 Hook、CI 或其他平台配置。
_Avoid_: Hook 配置、CI 配置、固定平台格式

## Target-State Language（目标态演进术语，非 MVP 承诺）

以下术语用于 CodeHarnesser v2.0 目标态架构（Phase 2–4）讨论，详见 [product-plan-v2.0.md](product-plan-v2.0.md)、[design/architecture-and-runtime.md](design/architecture-and-runtime.md) 与 [design/runtime-self-evolution.md](design/runtime-self-evolution.md)；它们不属于当前 MVP 承诺范围。

**Guardrails（执行护栏）**：
与前置引导（Guides）和后验验证（Sensors & Gates）并列的执行期硬边界机制，用于在代码修改或命令执行发生前拦截不可逆的高风险动作（如 `restricted_paths`、权限控制、沙箱隔离、`command_guardrails`）。
_Avoid_: 软提示词规范、事后代码扫描、主观风格建议

**独立验证（Independent Verification）**：
在独立于代码生成 Coding Agent 的受保护环境或 CI 中执行的交付准入校验，用于防止编写代码的 Agent 自行充当最终裁判（如删改测试断言、静默加 suppression 或虚报通过）；与开发期用于快速纠偏的“Agent 本地自检”严格区分。
_Avoid_: Agent 口头完成声明、仅本地运行且无复核的检查

**变更版本绑定验证（Version-Bound Sensor Report）**：
每一份 `Sensor Report` 必须显式绑定当前被测代码变更快照（commit 或 diff）及执行来源；代码一旦发生二次修改，旧验证绿灯自动失效，不得沿用作为新变更的通过依据。
_Avoid_: 跨改动复用旧绿灯、无版本标识的通用通过结论

**双轨运行轨迹（Dual-Track Execution & Reasoning Trace）**：
运行时反思采集的两类互补过程数据，包含客观工程动作序列（执行链 / Action Trace）与宿主可获取的思考摘要、计划、意图说明和纠偏日志（思维/决策链 / Reasoning Trajectory），用于发现单看最终测试结果无法暴露的假健康、过度摩擦与规则腐化。
_Avoid_: 仅记录最终成败日志、强假设所有模型暴露底层原始 CoT

**运行时反思（Runtime Reflection）**：
在任务进行时（In-Flight）实时感测 Harness 失灵与异常摩擦信号（仅做记录、补充加载已有 Guide 或升级人工，严禁中途修改正式规则），并在任务结束后（Post-Task）由独立视角综合轨迹、独立验证结果与人工 Review 反馈进行根因诊断的机制。
_Avoid_: 执行期模型自动改写正式规则、仅靠人工主观事后总结

**Harness 健壮度（Harness Robustness）**：
衡量一套项目级 Harness 在真实任务运行中是否达到设计预期的四维评估口径，包括规则覆盖与命中度、护栏防绕过强度、反馈信噪比与流程摩擦、以及设计预期一致性。
_Avoid_: 静态工具安装数量、单一成熟度总分

**演进提案与反向减熵（Evolution Proposal & De-bloat）**：
基于运行时健壮度诊断生成的可审查候选改进，既涵盖补齐缺口、加固护栏与调优规则，也涵盖主动识别并提议废弃零命中、高误报或过期冗余规则的反向瘦身动作；需经多任务对照评测（Eval）与 `Harness Maintainer` 审核后版本化生效。
_Avoid_: 只加不减的规则堆砌、未经对照验证直接全仓生效
