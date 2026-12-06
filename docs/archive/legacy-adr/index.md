<!-- okf-navigation:start -->
# legacy-adr（历史归档）

> **归档说明**：本目录收录早期原型阶段（2026-07 至 08）围绕 Validation 单项沉淀的 39 份历史 ADR，保留用于回溯设计直觉与边界思考，**不自动作为 CodeHarnesser 重启后的现行约束**。新项目的正式 ADR 请见 [../../adr/README.md](../../adr/README.md)。

本目录按现有业务或主题归属维护；按以下说明选择资料，再回读原文。

- [0001-humans-authorize-validation-contracts.md](0001-humans-authorize-validation-contracts.md) — Harness Builder的架构决策记录，界定人工批准与Runtime自动执行的边界；已被移出MVP，属长期规划候选的历史材料，供规划参考。
- [0002-unverified-validation-claims-remain-unknown.md](0002-unverified-validation-claims-remain-unknown.md) — 架构决策记录，规定未经静态证据验证的用户能力声明保持未知评估状态，不得视为已建立能力，供评估设计时遵循。
- [0003-maturity-scores-static-validation-assets.md](0003-maturity-scores-static-validation-assets.md) — 架构决策记录，说明成熟度评估不属于MVP，未来如加入只能依据静态扫描证据，不得推断运行覆盖率或实际质量效果，属候选约束。
- [0004-harness-agent-plans-coding-agent-executes.md](0004-harness-agent-plans-coding-agent-executes.md) — 架构决策记录，划分计划生成与执行环境的责任边界及授权方式，已被移出MVP保留为长期规划候选，属历史决策材料。
- [0005-recommendations-are-explained-adoption-decisions.md](0005-recommendations-are-explained-adoption-decisions.md) — 规定 Harness Builder 的 Validation 建议必须完整包含现状、证据、边界与验收条件，采纳与否由客户决定，适用于建议生成规范查阅。
- [0006-validation-adoption-is-goal-driven.md](0006-validation-adoption-is-goal-driven.md) — 已移出MVP的历史决策：Validation执行以批准目标为依据并在Execution Envelope内调整，越界须重新进入Human Gate。
- [0007-phase-one-provisions-validation-infrastructure.md](0007-phase-one-provisions-validation-infrastructure.md) — 限定一期实施范围为 Validation Infrastructure，不含大规模补写测试；已被 ADR-0039 移出 MVP 保留为长期规划候选，适用于历史边界决策查阅。
- [0008-three-layer-validation-trigger-assets.md](0008-three-layer-validation-trigger-assets.md) — 决定一期同时生成 Agent 顶层指令、validation.md 与 sensors.yaml 三层互补触发资产，各层信息归属单一，已被 ADR-0039 移出 MVP，供历史规划参考。
- [0009-validation-uses-a-relevance-filtered-union.md](0009-validation-uses-a-relevance-filtered-union.md) — 界定 Harness-Relevant Validation 为传统工程手段与 AI Coding 风险控制中可直接静态评估的相关子集，防止产品扩张为完整质量治理，用于范围界定决策查阅。
- [0010-expert-system-owns-validation-scan-policy.md](0010-expert-system-owns-validation-scan-policy.md) — 决定扫描目录、规则与算法由 Harness Builder 专家系统自主维护，用户仅参与结果校准与信息补充，用于了解扫描阶段人机分工的正式决策。
- [0011-calibration-defaults-and-blocking-unknowns.md](0011-calibration-defaults-and-blocking-unknowns.md) — 规定扫描结果默认可继续生成建议，非关键 Unknown 可保留，关键边界或证据冲突升级为 Blocking Unknown 暂停判断，适用于扫描交互流程设计参考。
- [0012-recommendations-use-adoption-bundles.md](0012-recommendations-use-adoption-bundles.md) — 规定同目标低风险建议组成 Adoption Bundle 供整体授权，高影响变更须独立展示；已被 ADR-0039 移出 MVP，作为历史规划候选保留查阅。
- [0013-coding-agent-runtime-owns-execution-recovery.md](0013-coding-agent-runtime-owns-execution-recovery.md) — 规定授权后执行、重试与回滚由 Coding Agent Runtime 负责，Harness Agent 不建第二套恢复引擎；已被 ADR-0039 移出 MVP，作历史规划候选保留。
- [0014-runtime-returns-minimal-execution-outcome.md](0014-runtime-returns-minimal-execution-outcome.md) — 定义 Runtime 向 Harness Agent 返回的目标级最小 Execution Outcome 合同，不包含内部执行细节；已被 ADR-0039 移出 MVP，供历史决策参考。
- [0015-mvp-relies-on-coding-agent-session-state.md](0015-mvp-relies-on-coding-agent-session-state.md) — 决定 MVP 不为待确认问题建持久化状态机，仅在会话与改进方案中记录 Pending 与未知状态，用于了解第一版复杂度取舍及已知风险。
- [0016-infrastructure-acceptance-does-not-create-test-content.md](0016-infrastructure-acceptance-does-not-create-test-content.md) — 规定基础设施建议只能表述为已准备，不得宣称测试覆盖或质量保障已建立，Harness Agent 不创建或运行测试，用于建议表述规范查阅。
- [0017-validation-recipes-use-an-open-world-model.md](0017-validation-recipes-use-an-open-world-model.md) — 正式决策：Validation Recipe 不做固定规则映射，由 Harness Agent 结合代码库证据判断适用性。适用于理解 Recipe 复用与建议生成边界。
- [0018-adaptive-planning-materializes-deterministic-contracts.md](0018-adaptive-planning-materializes-deterministic-contracts.md) — 历史决策：规划阶段灵活复用 Recipe，批准后收敛为可重复执行的 Validation Contract。已被 ADR-0039 移出 MVP，仅作长期候选，参考时需注意。
- [0019-mvp-prioritizes-four-validation-domains.md](0019-mvp-prioritizes-four-validation-domains.md) — 正式决策：MVP 第一优先级深度评估四类质量领域，其余三领域保留为第二优先级。适用于确认产品能力范围与优先级安排。
- [0020-build-is-a-lightweight-baseline-observation.md](0020-build-is-a-lightweight-baseline-observation.md) — 正式决策：Build 优先级仅指扫描顺序，作为轻量现状观察而非深度建设，不安装工具或改造流水线。适用于理解 Build 阶段的产品边界。
- [0021-code-health-focuses-on-objective-automated-checks.md](0021-code-health-focuses-on-objective-automated-checks.md) — 正式决策：Code Health MVP 收敛为面向新增或修改代码的高置信度 Lint 检查，不含 Formatter、复杂度治理等。适用于界定 Code Health 范围。
- [0022-new-quality-practices-use-an-incremental-ratchet.md](0022-new-quality-practices-use-an-incremental-ratchet.md) — 正式决策：新质量实践统一采用存量不追责、增量不恶化的 Ratchet 原则，横跨各质量领域。适用于制定质量建议时的范围策略。
- [0023-code-health-starts-with-high-signal-rules.md](0023-code-health-starts-with-high-signal-rules.md) — 正式决策：新引入 Code Health 工具时默认推荐高置信、低误报的最小规则集合，不默认建议主观风格或强制重构规则。适用于规则推荐策略。
- [0024-formatter-is-deferred-from-mvp.md](0024-formatter-is-deferred-from-mvp.md) — 正式决策：MVP 不主动推荐或配置 Formatter，已有使用仅记录现状，未来可作为 Code Health 可选增强。适用于确认 Formatter 边界。
- [0025-lint-first-runs-after-adoption.md](0025-lint-first-runs-after-adoption.md) — 正式决策：初始诊断只静态检查 Lint 配置与声明，不运行命令，不据此宣称检查已生效。适用于理解初始诊断结论的能力边界。
- [0026-mvp-uses-progressive-decision-conversations.md](0026-mvp-uses-progressive-decision-conversations.md) — 正式决策：MVP 在对话中分两个主题闭环完成现状确认与建议交付，不建重型专家工作台。适用于了解评估对话的交互流程与信息组织。
- [0027-lint-preserves-existing-tools-and-completes-gaps.md](0027-lint-preserves-existing-tools-and-completes-gaps.md) — 正式决策：已有 Lint 采用保留并补齐原则，不默认替换升级或统一多模块工具，必要时形成独立高影响建议。适用于 Lint 建议生成策略。
- [0028-coding-agent-repairs-task-scoped-lint-findings.md](0028-coding-agent-repairs-task-scoped-lint-findings.md) — 正式决策：改进方案可建议 Coding Agent 定向修正本次任务引入的 Lint 问题，禁用批量修复与 suppression 绕过。适用于 Agent 编码修复边界。
- [0029-agent-instruction-stays-minimal.md](0029-agent-instruction-stays-minimal.md) — 决策建议顶层Agent规则文件只写最小指令，具体策略与命令分层由validation.md、项目配置和工具配置维护。
- [0030-new-lint-findings-block-agent-completion.md](0030-new-lint-findings-block-agent-completion.md) — 决策建议新增Lint问题作为Agent Completion Blocker，阻止宣称完成，MVP不执行Lint，供设计质量约束时参考。
- [0031-test-assessment-is-strategy-first.md](0031-test-assessment-is-strategy-first.md) — 架构决策：规定 Harness Builder 的 Test 评估以分层与分类策略为先，不以工具安装判断，MVP 不建测试设施。适用于查阅测试评估范围与 MVP 边界约定。
- [0032-test-strategy-uses-adaptive-document-shape.md](0032-test-strategy-uses-adaptive-document-shape.md) — 架构决策：不强制每个代码库新增独立测试策略文件，简单项目并入 validation.md，复杂项目可用独立 test-strategy.md。适用于查阅测试策略文档形态的设计建议。
- [0033-future-code-changes-own-test-responsibility.md](0033-future-code-changes-own-test-responsibility.md) — 架构决策：建议未来 Coding Agent 修改代码时对新增或修改行为承担测试责任，按变更性质决定测试类型，MVP 不建设施。适用于查阅增量测试责任的设计约定。
- [0034-test-categories-are-user-visible-protection-responsibilities.md](0034-test-categories-are-user-visible-protection-responsibilities.md) — 历史决策记录，已被 ADR-0037 取代：曾尝试用保护职责命名替代行业测试名称，因增加学习成本而废止。适用于追溯术语决策演变的历史材料。
- [0035-mvp-defers-deep-test-protection-mapping.md](0035-mvp-defers-deep-test-protection-mapping.md) — 架构决策：说明重点模块到测试内容的深度静态映射因成本与准确性风险不进入 MVP，仅做分层分类评估。适用于查阅测试扫描能力范围的历史界定。
- [0036-only-important-missing-test-layers-trigger-recommendations.md](0036-only-important-missing-test-layers-trigger-recommendations.md) — 架构决策：规定测试分层现状的判定类别，不把未发现某类测试视为缺陷，仅对重要且缺失的层给出建设建议。适用于查阅测试建议触发条件的设计。
- [0037-user-facing-validation-uses-industry-terms.md](0037-user-facing-validation-uses-industry-terms.md) — 架构决策：用户交互直接使用单元测试、Lint、Build 等行业通用名称并解释其作用与边界，废止自造分类词。适用于查阅 Harness Builder 术语使用规范。
- [0038-test-retains-industry-standard-layering-and-categories.md](0038-test-retains-industry-standard-layering-and-categories.md) — 架构决策：保留测试分层与分类组织现状扫描与建议，直接采用行业通用名称，术语重叠时说明实际范围而不造新词。适用于查阅测试分层呈现方式约定。
- [0039-harness-agent-mvp-stops-at-improvement-plan.md](0039-harness-agent-mvp-stops-at-improvement-plan.md) — 架构决策：界定 MVP 职责止于静态扫描、现状校准与交付 Markdown 改进方案，不安装工具、不执行实施，多项早期 ADR 移出 MVP。适用于确认产品边界。

<!-- okf-navigation:end -->
