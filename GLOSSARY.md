---
title: CodeHarnesser 领域术语表
created: 2026-07-25
updated: 2026-12-06
version: v2.1
tags:
  - 产品/CodeHarnesser
  - 产品规划
type: "Guide"
description: "CodeHarnesser 项目的统一领域语言定义文档，涵盖当前重启版 MVP 核心术语与目标态演进术语，供规划、设计与开发对齐使用。"
---

# CodeHarnesser

CodeHarnesser 是面向既有代码库的自进化 AI Coding Harness 工程体系。当前重启版 MVP（见 [docs/design/mvp-spec.md](docs/design/mvp-spec.md) 与 [ADR-0001](docs/adr/0001-mvp-skill-first-end-to-end-loop.md)、[ADR-0002](docs/adr/0002-reuse-native-verification-and-cicd.md)）以跨宿主专业向导式 Skill 形态落地，帮助团队在 1 小时内建起渐进式披露的行业原生 AI 工程规范与护栏，并 100% 复用开源测试/Lint 工具与既有 CI/CD 完成验证闭环。

## 核心角色与形态

**CodeHarnesser Skill**：
运行在主流 Coding Agent（Claude Code、Codex、Cursor、Antigravity 等）中的专业向导型 Skill，负责只读扫描代码库、吸纳团队隐性规范、融合行业最佳实践配方库、与 Tech Lead 分步对齐决策并受控落盘行业原生 Harness 资产。
_Avoid_: 独立 CLI 产品、重型研发平台、旧版“止于报告的 Harness Agent”

**Harness Maintainer**：
代表项目团队（通常是 Tech Lead、架构师、资深开发或工程效能负责人）参与向导校准、拍板规范与护栏决策、审核自进化演进提案并长期维护项目级 Harness 的责任角色。
_Avoid_: 普通被动使用者、文档填表员

**Coding Agent**：
开发者日常用于阅读代码、编写修改与执行工程命令的 AI 编码工具，也是 CodeHarnesser Skill 的运行宿主与项目级 Harness 资产的消费者。
_Avoid_: CodeHarnesser 本身、私有执行器

## 三层治理与渐进式披露资产

**Guides（前置引导）**：
在 AI 动手前与编码中提供项目上下文、架构边界、编码约定与测试纪律的软引导资产；采用“总索引 `AGENTS.md`（≤150 行）+ 按需展开的模块化专题文档”的渐进式披露结构，随仓库 Git 在全团队共享。
_Avoid_: 动辄数百行的单文件杂烩提示词、把 Linter 规则抄进 Markdown

**Guardrails（执行护栏）**：
用于拦截不可逆或高风险越界操作的硬边界机制，涵盖禁改目录（`restricted_paths`）、高风险业务区（`risk_zones`）审批点、权限控制、沙箱隔离及代码托管平台保护（如 `CODEOWNERS`、分支保护）。
_Avoid_: 软提示词建议、事后静态风格检查

**Sensors & Gates（后验验证与门禁）**：
在代码变更后通过客观工具与流程判断变更是否达标的验证机制，100% 复用行业成熟开源工具（构建、类型检查、Lint、分层测试、架构检查）与既有 CI/CD 流水线，不自造私有验证引擎。
_Avoid_: 自造私有验证框架、仅凭模型口头自称“已通过”

**行业原生资产（Industry-Native Assets）**：
CodeHarnesser 在目标仓库中产出的全部文件均采用开发者熟悉、无工具锁定的行业标准形态（`AGENTS.md`、标准 Markdown 专题指南、现有开源工具配置、既有 CI/CD 与 `CODEOWNERS`），确保脱离 CodeHarnesser 后仍可独立维护。
_Avoid_: 私有验证运行脚本、私有配置文件格式、黑盒控制目录

**渐进式披露（Progressive Disclosure）**：
规范组织原则：`AGENTS.md` 仅承担极简总索引、冲突仲裁条款与全局底线，具体架构、编码、风险与测试约束按主题拆分并在对应开发场景下按需读取，避免上下文膨胀与多指令衰减。
_Avoid_: 将所有规则平铺塞入单一顶层指令文件

**文档与代码冲突仲裁条款（Code-First Conflict Clause）**：
写入顶层 `AGENTS.md` 的显式规则：当文档/规范与现存健康代码冲突时，默认优先遵循现存代码并逐项汇报差异；仅当团队明确标注刻意迁移覆写声明时才以新规范覆写旧先例（且禁止顺手重构无关存量文件）。
_Avoid_: 让过时文档静默覆盖健康代码

## 扫描证据、存量治理与验证纪律

**Static Validation Evidence**：
无需执行目标仓库命令即可从代码、配置、脚本、测试文件与流水线定义中直接核查到的客观线索。
_Avoid_: 用户口述、测试通过结论、运行覆盖率

**Validation Claim**：
用户对当前无法直接访问或核验的外部测试仓库、外部 CI 或质量平台所作的陈述；在取得可检查证据前保持 `Unknown` 状态，不得按已验证能力处理。
_Avoid_: 已有能力、扫描事实

**Blocking Unknown**：
缺失或相互冲突的关键信息，若不澄清将实质改变架构判断、护栏范围或核心决策，因而必须暂停向导由人工补充或拍板的未知状态。
_Avoid_: 所有普通补充项、非关键未知项

**Preserve-and-Complete（保留并补齐）**：
面向既有代码库的治理原则：优先继承团队已经采用的工具、规则与模块差异，透明区分“继承 / 提升 / 调整”，绝不为了统一或展示价值而强推工具迁移。
_Avoid_: 推倒重来、默认替换已有工具

**Incremental Quality Ratchet（增量质量棘轮）**：
面向遗留代码库引入新质量与架构实践的通用原则：冻结存量债务不追责、零容忍本次新增或修改代码引入新违规、并随存量问题修复逐步收紧基线以防回潮。
_Avoid_: 全仓历史整改、一上来全量阻断

**Forward Test Responsibility（增量测试责任）**：
不要求初始化阶段一次性补齐遗留业务测试；团队建立基础测试策略后，由后续每一次改变可观察行为的代码变更承担相应测试的新增、更新与验证责任。
_Avoid_: 批量补齐全仓遗留测试、机械为无关重构加测试

**Open-World Recipe Model（开放世界配方库）**：
经行业调研沉淀的结构化最佳实践知识库（覆盖 AI Coding 技巧及特定技术栈/架构成熟实践），由向导结合项目真实证据与团队规范灵活复用、组合或调整，不退化为死板枚举规则表。
_Avoid_: 拍脑袋编造规则、封闭硬编码映射表

**Safe Abort（安全中止）**：
当需求存在矛盾、环境缺失导致关键检查无法运行、或触碰不可逾越的护栏边界时，要求 Coding Agent 体面中止并如实回报阻塞点与“未验证”状态，严禁通过改测、加屏蔽注释或虚报通过强行完结。
_Avoid_: 静默跳过检查、虚报任务完成

## 目标态演进术语（Phase 2–4，非 MVP 承诺）

以下术语用于 [docs/product-plan-v2.0.md](docs/product-plan-v2.0.md)、[docs/design/architecture-and-runtime.md](docs/design/architecture-and-runtime.md) 与 [docs/design/runtime-self-evolution.md](docs/design/runtime-self-evolution.md) 描述的中长期目标态架构，不属于当前 MVP 承诺范围。

**独立验证（Independent Verification）**：
在独立于代码生成 Coding Agent 的受保护环境或 CI/CD 流水线中执行的交付准入校验，防止代码生成者同时充当最终验收裁判。
_Avoid_: Agent 口头完成声明、无复核的本地自检

**双轨运行轨迹（Dual-Track Execution & Reasoning Trace）**：
Phase 3 运行时反思采集的两类互补过程数据，包含客观工程动作序列（执行链 / Action Trace）与宿主可获取的思考摘要、计划、意图说明和纠偏日志（思维/决策链 / Reasoning Trajectory），与压缩后的推理对话视图物理分离。
_Avoid_: 仅记录最终成败日志、拿压缩对话当审计事实

**运行时反思（Runtime Reflection）**：
在任务进行时（In-Flight）早期感测 Harness 失灵与异常摩擦信号（仅做记录、补充加载已有 Guide 或升级人工，严禁中途修改正式规则），并在任务结束后（Post-Task）由独立视角经前置三元分诊与错误生命周期过滤进行根因诊断的机制。
_Avoid_: 执行期模型自动改写正式规则、单轮裸读超长日志猜根因

**Harness 健壮度（Harness Robustness）**：
衡量项目级 Harness 在真实任务中是否达到设计预期的四维评估口径：规则覆盖与命中度、护栏防绕过强度、反馈信噪比与流程摩擦、以及设计预期一致性。
_Avoid_: 静态工具安装数量、单一成熟度总分、未控难度的裸步数对比

**演进提案与反向减熵（Evolution Proposal & De-bloat）**：
基于运行时健壮度诊断生成的可审查候选改进，既涵盖补齐缺口、加固护栏与调优规则，也涵盖定期及在基座模型大版本升级后主动识别并废弃零命中、高误报或已内化冗余规则的反向瘦身动作；须经多任务对照评测与 `Harness Maintainer` 审核后版本化生效。
_Avoid_: 只加不减的规则堆砌、凭单次案例直接改全仓规则
