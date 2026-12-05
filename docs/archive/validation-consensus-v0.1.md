---
title: Harness Builder Validation 设计共识与 MVP 范围
created: 2026-07-25
updated: 2026-08-01
version: v0.1
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Proposal"
description: "截至2026-07-26的设计共识文档，定义Validation的MVP边界、扫描校准交互、改进方案交付与能力目录，是产品规格讨论的主入口。"
---

# Harness Builder Validation 设计共识与 MVP 范围

> **归档说明**：本文为 2026-07 至 2026-08 历史讨论稿，其全部有效共识已收敛并吸收进 [product-plan-v2.0.md](../product-plan-v2.0.md) 与 [design/validation-mvp.md](../design/validation-mvp.md)，保留于 `archive/` 供查阅历史样例、交互文案与演进背景。

> [!abstract]
> 本文集中记录截至 2026-07-26 关于 Harness Builder Validation 的讨论结论、MVP 边界、用户协作方式、改进方案产出、工具方向和未决问题。它是后续继续讨论和形成产品规格的主入口；单项长期决策仍由 `docs/adr/` 下的 ADR 保存，领域术语由根目录 `CONTEXT.md` 保存。

## 1. 本轮要解决的问题

Harness Builder 面向已经存在的企业代码库，尤其是规模大、历史长、由多个团队共同维护的遗留代码库。Validation 设计需要回答：

1. 如何扫描并解释代码库已经具备的质量保障手段。
2. Validation 应覆盖哪些质量风险。
3. 如何发现现有能力缺口，并给出专家级、可解释的改进建议。
4. 如何让用户校准扫描结果、补充外部代码库和团队知识。
5. 如何把建议整理成一份足够具体、可以交给客户或 Coding Agent 继续细化的改进方案。
6. Harness Agent 在哪里结束，客户后续实施从哪里开始。
7. 如何说明建议涉及的工具、文件、环境、数据、权限、协同和验收条件，而不替客户实施。

本轮不讨论成熟度评分算法。成熟度不属于 MVP，后续在 Validation 的扫描、建议和落库机制稳定后再单独设计。

---

## 2. 当前核心判断

### 2.1 Validation 的 MVP 产出是可交接的改进方案

Validation 不能停留在工具名称或泛泛而谈的质量口号。Harness Agent MVP 形成以下闭环：

```text
静态扫描
→ 用户校准现状
→ 识别缺口
→ 给出可解释建议
→ 生成具体改进方案
→ 交付给客户
```

改进方案交付即为 Harness Agent 的完成状态。客户是否采纳、何时采纳、是否交给 Coding Agent、采用什么实施路径以及最终是否完成，不属于 Harness Agent 的工作流阶段或完成条件。

### 2.2 Harness Agent 负责诊断和建议，客户掌握全部实施决定

Harness Builder MVP 可以完成：

- 只读扫描。
- 候选现状建模。
- 缺口分析。
- 建议生成。
- 改进优先级和实施前提说明。
- 可选工具、拟议文件、建议步骤和验收条件说明。
- 一份人和 Coding Agent 都可以继续使用的改进方案。

客户或具备相应责任范围的人负责：

- 对扫描现状的校准。
- 判断建议是否符合项目实际。
- 决定建议是否采纳。
- 决定是否把改进方案交给 Coding Agent 或其他团队。
- 掌握后续代码库变更、工具安装、命令执行和平台接入。
- 审查所有涉及共享 Hook、CI、门禁、网络、Secret、管理员权限和跨团队协同的动作。

Harness Agent 不建立实施授权流程，也不因为客户查看、保存或认可建议而推断客户已经决定实施。

### 2.3 扫描和建议范围可以较宽，但 MVP 不实施变更

Harness Builder 可以静态扫描并解释：

- 测试代码和测试分布。
- 断言质量。
- skip、disable 和空测试。
- lint、typecheck、build、测试和安全工具配置。
- CI、Hook、脚本和质量平台接入痕迹。
- 架构规则、迁移规则和质量策略。
- Static Coverage Assessment。

Harness Agent 可以为这些领域形成改进方向和实施方案，但 MVP 不修改 Validation Infrastructure 或 Validation Content，不安装工具，不生成工程配置，不执行项目命令，也不为了测试而改造生产代码。

### 2.4 目标方案优先，不以当前实现为设计起点

Validation 方案应首先回答“从合理性出发，理想的职责、交互、资产和执行机制应该是什么”，而不是先接受当前 HarnessKit 的文件结构、Skill 划分、数据格式或 Runner 能力，再围绕现状做增量修补。

现有代码库在本轮只承担三种作用：

1. 证明部分设想在 Coding Agent、Skill 和 CLI 组合中具有可行性。
2. 帮助发现容易遗漏的工程约束和失败模式。
3. 在目标方案确定后，作为后续迁移与实现规划的输入。

现有实现不自动成为目标方案的兼容性约束。是否复用、演进或替换某项实现，应在目标方案形成后单独判断，不进入本轮 Validation 产品设计的前提。

---

## 3. 产品边界：传统工程 Validation 与 AI Coding Harness Validation

### 3.1 当前范围问题

软件质量最终不区分代码是由人还是由 AI 生成的。传统工程中的 build、lint、typecheck、test、architecture check、security scan 等手段，同样应该约束 AI Coding 产生的代码。

同时，AI Coding 还带来一些特有风险：

- 是否遵守项目级 Instructions。
- 是否扩大了任务范围。
- 是否修改了 restricted paths。
- 是否声称运行了实际未运行的验证。
- 是否引入不存在的 API、依赖或配置。
- 是否在没有足够证据时作出确定性结论。
- 是否需要 Human Escalation。

如果简单取“所有传统质量保障手段”和“所有 AI Coding 风险控制”的全集，Harness Builder 会退化为一个覆盖研发流程、测试管理、质量平台、生产运维和组织治理的大型技术咨询系统。

### 3.2 已确认的边界公式

> [!important]
> Harness Validation 定义为传统工程 Validation 与 AI Coding 特有 Validation 的相关并集，而不是无条件并集。

```text
Harness-Relevant Validation
=（传统工程 Validation ∪ AI Coding 特有 Validation）
∩ 与代码库或代码变更直接相关
∩ 能形成可检查证据
∩ 能形成可解释的现状判断、改进建议或改进方案
∩ 能由当前责任人的 Governance Scope 处理或明确移交
```

因此，七类质量领域是 Validation Capability Catalog，用于帮助扫描和组织建议，不等于 MVP 必须把每个领域都做成深度工具链。

### 3.3 MVP 纳入范围

- 代码库中已有 Validation Infrastructure、Content 和触发机制的静态扫描。
- 与 AI Coding 产出直接相关的质量风险说明。
- 针对 Repo-local 工具、测试策略、架构约束、Agent Instruction、Hook、CI 和外部平台形成改进建议。
- 为每项建议说明证据、价值、优先级、适用工具、拟议文件、实施步骤、环境与数据前提、权限与协同要求、验收条件和未决问题。
- 生成可供客户评审，也可由客户自行交给 Coding Agent 继续细化的 Validation 改进方案。
- 对架构、安全、数据和性能等领域给出与当前仓库证据相关的建议。
- 对外部平台和跨团队动作形成明确 Handoff。

### 3.4 MVP 不纳入范围

- 企业完整质量管理体系咨询。
- QA 组织、人员、缺陷流程和测试管理平台重构。
- 为百万行遗留代码库批量补齐测试。
- 为了可测试性大规模改写业务代码。
- 运行并维护客户完整测试环境。
- 生产监控、SLO 运营和事故管理。
- 安装或升级依赖和工具。
- 创建或修改工程配置、Agent 规则、Validation Strategy、Sensor、Hook 或 CI。
- 执行 Lint、Test、Build、扫描器或其他项目命令。
- 触发 Coding Agent 实施，编排实施过程或接收实施结果。
- 自动配置客户企业级 CI、SonarQube 或安全平台管理员能力。
- 成熟度评分。

---

## 4. Harness Agent 与客户后续实施的边界

### 4.1 逻辑职责

| 角色 | 职责 |
|---|---|
| Harness Agent | 1. 静态扫描<br>2. 现状建模<br>3. 用户校准<br>4. 建议解释<br>5. 改进方案生成与交付 |
| 客户责任人 | 1. 校准现状<br>2. 审阅建议<br>3. 决定是否采纳<br>4. 决定由谁实施<br>5. 掌握共享 Hook、CI、Gate、平台和跨团队决策 |
| 客户选择的 Coding Agent 或实施团队 | 在客户另行发起后，结合当时的代码库、环境和权限细化并实施方案；其过程和结果不属于 Harness Agent MVP |

Harness Agent 即使运行在 Coding Agent 内，也不会因此自动获得工程实施职责。相同宿主只表示交互入口可以连续，不表示“方案交付”和“工程实施”是同一个产品步骤。

### 4.2 静态扫描边界

Harness Agent 的判断、建议和现状描述基于 Static Validation Evidence。

Harness Agent 不通过运行客户系统来证明：

- 测试是否通过。
- 当前实际行覆盖率或分支覆盖率。
- 测试是否 flaky。
- 性能指标是否达到目标。
- 外部环境是否稳定。

客户后续可以选择让 Coding Agent 执行命令，但该行为是客户发起的新任务。运行结果既不能反向包装成 Harness Agent 的静态扫描事实，也不是 Harness Agent 完成当前工作的必要条件。

初始诊断阶段不调用仓库中的 Lint、Test、Build 或其他项目命令。即使名为 `lint` 的脚本看似只读，其实际内容仍可能包含任意命令、自动修复、环境依赖或长时间任务。Harness Builder 只静态检查这些入口及其定义，并在改进方案中说明建议的后续验证方法。

### 4.3 后续实施完全由客户掌握

Harness Agent 不触发 Coding Agent，不编排文件修改、依赖安装、命令执行、重试、回滚或跨会话恢复，也不要求实施方回传统一结果。

客户可以：

1. 暂不采纳。
2. 内部评审后再决定。
3. 将整份或部分改进方案交给 Coding Agent。
4. 交给开发团队、平台团队、测试团队或管理员处理。
5. 根据现场情况修改、拆分或放弃方案。

如果客户选择 Coding Agent，Coding Agent 必须在实际实施时重新检查当前代码库、运行环境、数据、权限和用户意图，不能把 Harness Agent 的静态建议当成可以盲目执行的固定脚本。

---

## 5. 现状扫描与用户校准

### 5.1 扫描结果不是未经确认的最终事实

Harness Builder 首先生成 Validation Observation，并向用户展示证据：

```yaml
observation:
  capability: unit_test
  conclusion: 当前仓库未发现单元测试基础设施
  evidence:
    checked:
      - pyproject.toml
      - requirements*.txt
      - tests/**
    not_found:
      - pytest dependency
      - pytest configuration
      - unit test files
  confidence: high
```

用户可以：

- 确认判断。
- 纠正错误解释。
- 补充未扫描目录。
- 提供其他代码库。
- 提供外部流水线或质量平台信息。
- 说明当前团队没有权限决定的模块和流程。

### 5.2 外部资产的证据规则

用户声称测试位于其他代码库时：

```text
记录 Validation Claim
→ 追问代码库位置和访问方式
→ 用户提供代码或可检查证据
→ Harness Builder 继续静态扫描
→ 更新 Validation Inventory
```

在取得并扫描代码、配置或其他可检查证据之前：

- 状态保持 Unknown Assessment。
- 不把声明当作已存在能力。
- 不在现状或改进方案中表述为已经验证、可以直接使用的能力。
- 可以把建议从“新建能力”调整为“补充证据并验证外部能力”。

### 5.3 两阶段扫描模型

Validation 扫描采用“全仓浅层扫描 + 选定范围深度扫描”，避免在大型遗留代码库中无差别深挖全部模块。

#### 第一阶段：全仓浅层拓扑扫描

目标是形成可供用户校准的 Repository Topology 和 Validation Landscape，而不是立即输出每个模块的完整质量诊断。

扫描内容包括：

1. 代码库形态、主要模块和工程边界。
2. 各模块的语言、构建系统、依赖清单和标准运行入口。
3. 测试、lint、typecheck、build、安全检查、Hook、CI 和质量平台的存在性线索。
4. 跨模块共享的验证入口和基础设施。
5. 可能位于外部代码库或平台、当前无法验证的用户声明。

第一阶段输出必须允许用户：

1. 确认或纠正模块边界和技术栈判断。
2. 补充遗漏目录、外部代码库和平台信息。
3. 说明当前责任人的 Governance Scope。
4. 纠正系统对深度分析范围的错误理解。

用户不负责选择“应该扫描哪些 Validation 领域”。Harness Builder 依据内置的 Validation Capability Catalog、适用性规则和代码库证据，自主决定扫描内容。只有代码库边界、访问范围或 Governance Scope 无法从现有信息判断时，才向用户追问。

#### 第二阶段：选定范围深度扫描

Harness Builder 根据 Repository Topology、Validation Landscape、风险信号和 Governance Scope 确定深度扫描范围。用户可以纠正系统理解，但不需要设计扫描方法或逐项批准扫描领域。

深度扫描沿代码、测试、配置、脚本和自动化绑定检查相关质量领域，形成：

1. 有证据支持的 Validation Inventory。
2. Unknown Assessment 和仍需用户补充的信息。
3. Validation Infrastructure、Content 和 Coverage 的区分判断。
4. 与该范围实际风险相关的 Validation Recommendation。
5. 可以交付给客户的分阶段改进方案。

深度扫描范围不等于实施范围。即使深度分析发现大量 Validation Content 缺口，Harness Agent MVP 也只形成建议和改进方案，不修改 Validation Infrastructure 或 Validation Content。

### 5.4 扫描由专家系统自主执行，用户不审批扫描方法

Harness Builder 应表现为具有内置科学方法的专家系统，而不是把质量诊断方法反向交给用户设计。

扫描阶段默认直接执行：

1. 用统一的 Capability Catalog 检查所有基础质量领域。
2. 根据代码库证据自动激活需要加深的领域。
3. 对不适用、证据不足和超出当前边界的项目分别记录 Not Applicable、Unknown Assessment 或 Not Assessed。
4. 保存支持 Observation 的证据路径和判断依据。

扫描前不要求用户：

1. 选择要扫描的 Validation 类别。
2. 理解各种工具和质量术语。
3. 审批扫描清单。
4. 参与设计扫描算法。

扫描阶段的人机交互主要服务三个目的：

1. **结果校准**：展示系统识别出的现状和关键证据，让用户指出误判。
2. **信息补充**：当外部代码库、平台、隐性约束或 Governance Scope 无法静态获得时，请用户补充。
3. **教育与信任建立**：解释发现意味着什么、为什么值得关注、建议的质量保障手段解决什么问题，以及它能带来什么价值。

真正需要用户作决定的是扫描结论是否需要校准，以及是否认可、保存或转交改进方案。代码库变更和实施授权不属于 Harness Agent 流程。

### 5.5 默认继续与关键问题阻塞

扫描结果校准默认采用非阻塞交互。Harness Builder 展示现状摘要、关键证据和后续默认动作，同时提供多个选项：

```text
[继续生成专家建议（默认）]
[纠正或补充扫描结果]
[查看详细证据]
[保存结果并暂时结束]
```

用户选择“继续”或直接接受默认选项时，系统进入 Recommendation 生成，不重复确认扫描方法和已具备充分证据的 Observation。

默认选项只用于降低低风险交互成本，不代表系统可以静默替用户作出高影响决定：

- 扫描和建议生成可以默认继续。
- 非关键 Unknown Assessment 可以保留 Unknown 并继续。
- Recommendation 的阅读和比较可以默认进入下一步。
- 任何安装依赖、修改配置、创建工程文件、访问网络、使用 Secret 或改变 Hook、CI、Gate 的动作都不由 Harness Agent 发起。

以下 Blocking Unknown 必须暂停流程并等待用户提供信息或作出决定：

1. 目标代码库或扫描根目录不明确。
2. 模块边界冲突会实质改变 Validation 判断。
3. 外部测试代码库或平台资产是判断关键能力是否存在的必要证据。
4. Governance Scope 或责任归属不明确，且会实质改变建议内容或移交对象。
5. 证据互相冲突，且不同解释会产生明显不同的 Recommendation。

Blocking Unknown 不提供“忽略并视为已确认”的默认路径。允许用户明确选择缩小范围、保留 Unknown、补充证据或结束当前流程，但系统不得自行把缺失信息补成事实。

---

## 6. Validation Recommendation 的用户体验

### 6.1 不能只显示工具名称

错误示例：

```text
建议安装 pytest。
```

完整建议至少包含：

1. 当前现状判断及直接支持该判断的静态扫描证据。
2. 用户已经确认、纠正或补充的信息。
3. 当前问题或能力缺口。
4. 该问题带来的风险，以及为什么值得改进。
5. 重要性、实施条件、建议顺序及各自理由。
6. 建议达到的改进目标、适用范围和明确边界。
7. 推荐的行业通用实践或候选工具及选择理由。
8. 建议未来在哪些阶段运行。
9. 如果客户采纳，可能涉及的文件、配置方向和建议实施步骤。
10. 所需环境、数据、账号、权限和跨团队协同。
11. 建议的验收条件。
12. 当前仍然 Unknown 的事项和明确不处理的范围。

示例：

```text
当前现状：
当前 Python 项目未发现单元测试基础设施或业务单元测试。

扫描证据：
1. pyproject.toml 和 requirements 文件中未发现 pytest 等测试依赖
2. 未发现 pytest 配置
3. 未发现 tests 目录或符合项目命名约定的单元测试文件
4. 项目脚本、Agent Instruction 和 CI 定义中未发现单元测试入口

用户补充：
用户确认当前没有存放在其他代码库中的单元测试；如果后续提供外部测试仓库，本结论需要重新扫描和更新。

当前问题：
订单金额计算、状态转换和异常输入处理已经形成独立业务逻辑，但没有发现对应的快速自动化回归手段。

为什么值得改进：
这些逻辑容易受到边界输入和后续代码修改影响。单元测试反馈快、环境依赖少，适合作为当前项目优先建立的基础测试能力。

重要性：
高。相关逻辑直接影响核心业务结果，错误可能影响订单金额和状态。

实施条件：
部分具备。项目语言、包管理方式和目标逻辑已经能够识别，但 pytest 版本、企业依赖源和项目依赖修改权限仍需确认。

建议顺序：
优先处理。单元测试的改进价值较高，外部环境和跨团队依赖相对较少，可以在确认项目依赖约束后先行推进。

改进目标：
为当前项目建立标准单元测试能力，使后续新增或修改的核心业务逻辑可以使用单元测试验证。

适用范围与边界：
单元测试用于验证函数、类和小模块的业务逻辑、异常与边界条件，不替代 API 测试、集成测试或端到端测试；本建议不要求一次补齐全部遗留代码的测试。

候选工具及理由：
可以优先评估 pytest，因为当前项目使用 Python，pytest 是成熟、通用且与现有 Python 工具链兼容度较高的测试框架。具体版本由后续实施方结合 Python 版本和依赖约束确定。

建议的后续实施方向：
1. 增加项目级 pytest 开发依赖
2. 建立 pytest 基础配置
3. 建立统一运行入口
4. 在项目 Validation 文档中记录测试策略
5. 根据 Coding Agent 宿主能力决定是否增加 Agent Instruction 或 Hook

建议触发：
后续 AI Coding 任务完成后运行受影响范围的单元测试；commit 前运行项目约定的快速单元测试。

实施前提与协同：
1. 确认 Python 和包管理器版本
2. 确认企业依赖源和允许使用的测试框架
3. 确认现有测试目录约定
4. 确认当前团队有权修改项目依赖和 Agent 规则

建议验收条件：
1. 测试依赖和配置采用项目级、可追溯方式维护
2. 项目具有统一的单元测试执行入口
3. 测试发现机制可以识别项目约定的单元测试
4. 项目测试策略说明新增或修改业务逻辑时何时需要增加单元测试

当前未知：
具体 pytest 版本、最终配置位置、是否接入 Agent Instruction 或 Hook，需要后续实施方结合实际环境确认。

Harness Agent 本次不做：
不安装 pytest，不修改项目文件，不执行命令，也不批量为业务模块生成单元测试。
```

### 6.2 工具选择原则

- 默认选择与项目技术栈匹配的成熟行业工具。
- 优先复用代码库已经采用的包管理器、构建工具和测试框架。
- 不为了推荐而强制迁移已有工具。
- 工具升级、同类工具替换或多模块规则统一必须作为独立建议说明影响。
- 不默认推荐词元内部产品替代 pytest、JUnit 等标准框架。
- 推荐版本必须考虑语言、运行时、构建系统和已有依赖，不能盲目建议最新版。
- 改进方案默认建议使用可追溯的项目级依赖，不建议不可追溯的全局安装。

#### 6.2.1 用户交互优先使用行业通用术语

Harness Builder 不为了显得易懂而重新命名行业内已经普遍使用的概念。单元测试、组件测试、集成测试、API 测试、契约测试、端到端测试、Lint、Build 和 Architecture 等名称保持行业通用表达，同时用自然语言解释它们的作用、适用场景、价值和边界。

只有在行业没有可直接复用的概念、且该术语对产品长期协作确有必要时，才引入 Harness Builder 专有术语。内部实现模型不应自动暴露成用户必须学习的新概念；当不同技术社区对同一测试术语定义略有差异时，优先沿用当前项目已有叫法，并明确说明实际测试范围。

### 6.3 扫描结果采用分层呈现

扫描完成后，系统不先向用户展示完整扫描清单，也不逐条要求确认。用户首先看到一份面向决策的结果摘要：

#### 6.3.1 交互分成两个连续的主题闭环

为避免一次展示 Build & Type Safety、Code Health、Architecture 和 Test 的全部扫描结果，也避免用户在“校准事实”和“理解建议”之间反复切换上下文，MVP 将交互组织成两个连续的主题闭环：

1. **其他质量保障措施闭环**：先展示 Build & Type Safety、Code Health 和 Architecture 的现状、关键证据、Unknown 和需要用户纠正或补充的信息；用户确认现状后，紧接着展示这一组的专家建议，并将完整内容累积到 Validation 改进方案中。
2. **测试闭环**：完成第一个主题后，再单独展示 Test 的分层分类现状、测试基础设施与测试内容线索、外部测试资产声明和 Unknown；用户确认现状后，紧接着展示测试建议，并将完整内容累积到同一份 Validation 改进方案中。

“其他质量保障措施”只是用户交互中的展示分组，不是新的 Validation Capability。Build & Type Safety、Code Health、Architecture 和 Test 的正式分类保持不变。

两个步骤都提供：

```text
[确认并继续（默认）]
[纠正或补充信息]
[查看详细证据]
[保存当前结果并暂时结束]
```

Harness Agent 在进入交互前仍然自主完成适用范围内的静态扫描。拆分主题闭环不表示让用户选择扫描哪些领域。MVP 不要求用户在对话中对建议做出采纳、暂缓或拒绝的实施决定，也不存在“确认落地”动作。交付一份可查阅的 Markdown 改进方案即为当前流程终点。

#### 第一层：专家摘要

用自然语言说明：

1. 系统识别出了怎样的代码库和主要工程范围。
2. 当前已经具备哪些主要质量保障手段。
3. 哪些风险缺少基本保护。
4. 哪些信息仍然是 Unknown。
5. 系统接下来默认准备生成哪些建议。

#### 第二层：分领域现状

按适用的 Validation Capability 展示：

- Observation。
- 关键证据。
- 当前保护范围。
- 明显缺口。
- Unknown Assessment。
- 用户可纠正或补充的入口。

这一层用于建立可信度和提供校准机会，不要求用户逐项签字。

#### 第三层：专家建议

将建议按推荐推进方式分为：

1. **建议优先处理**：价值明确、风险可控，适合由当前团队先行评审的事项。
2. **建议后续演进**：需要逐步增加 Validation Content、跨模块协调或较大工程投入的事项。
3. **建议外部协同**：需要 CI、质量平台、测试环境、管理员权限或其他团队参与的 Handoff。

#### 第四层：证据详情

证据路径、扫描范围、未发现项和判断依据默认折叠，需要时再展开。专家感来自结论完整、证据可追溯和建议合理，而不是让用户阅读大量扫描日志。

### 6.4 建议阶段不要求采纳决定

展示 Recommendation 后，系统默认将完整建议累积到 Validation 改进方案，不要求用户决定是否采纳或开始实施。交互只保留与信息准确性、建议可理解性和方案交付相关的操作：

```text
[继续（默认）]
[补充或纠正信息]
[查看详细依据]
[保存当前方案并暂时结束]
```

如果用户的补充或纠正会改变事实判断，Harness Agent 应重新评估相关建议后再写入方案。查看或保存方案都不代表客户已经决定实施。

### 6.5 相关建议可以组合呈现

当多项 Recommendation 共同服务于同一个改进目标时，Harness Builder 可以把它们组织成一组连贯建议，避免让用户逐条理解大量工具级信息。这里的组合只是表达和规划方式，不是安装包或统一授权单元。

示例：

```text
Python 基础 Validation 改进建议

目标：
逐步建立统一、可被 Coding Agent 调用的基础质量验证入口。

包含：
1. 评估并建立 pytest 单元测试基础设施
2. 评估并建立 Ruff 高置信度 Lint
3. 设计项目统一 Validation 入口
4. 编写 Validation Strategy
5. 根据宿主能力评估 Agent Instruction 或 Hook

默认操作：
[继续]
[补充或纠正信息]
[查看详细依据]
```

同一组 Recommendation 应满足：

1. 面向同一个代码库或模块范围。
2. 具有清晰的共同目标。
3. 建议之间具有明确依赖或先后关系。
4. 能够形成一份连贯的改进方案。
5. 不把需要不同责任人决定的事项混成一个模糊动作。

以下建议必须单独提示其权限、协同和评审要求：

1. 修改共享 CI 或合并门禁。
2. 启用 Blocking Hook 或强制本地 Gate。
3. 接入外部质量、安全或测试平台。
4. 设置团队级覆盖率或质量阈值。
5. 使用 Secret、外部网络或管理员权限。
6. 跨越当前团队的 Governance Scope。

### 6.6 MVP 采用对话式推进和渐进披露

MVP 不要求建设独立、重型的治理工作台。考虑到 Harness Agent 运行在 Coding Agent 中，一期优先采用对话式推进：

```text
其他质量保障措施：现状确认
→ 本组专家建议
→ 本组内容写入改进方案
→ 测试：现状确认
→ 测试专家建议
→ 测试内容写入改进方案
→ 生成并保存完整 Markdown 文档
```

每个阶段遵循同一信息层级：

1. **当前主题焦点**：先用一句话说明用户现在需要理解、确认或补充什么，避免同时承担多个认知任务。
2. **专家摘要**：解释结论、价值、风险、推荐默认方案和明确边界。
3. **按需详情**：证据路径、Unknown、具体规则编号、配置草案、预计文件和命令默认折叠，用户需要时再展开。
4. **一致操作**：默认继续完成评估和方案生成，同时保留纠正、查看详情、保存和暂时结束等选项；不设置建议采纳或实施按钮。

Lint 建议默认按风险类别解释，例如未定义引用、明显控制流问题、异步或框架 API 误用和增量约束；不要求用户逐条勾选 ESLint、Ruff 或 SpotBugs 规则编号。Harness Builder 给出高置信度的推荐规则范围，客户可以把它作为后续评审和实施输入。

这种设计结合：

- 对话式交互的连续性、教育作用和安全感。
- “先说清楚现在要决定什么”的摘要结构。
- 证据、规则和建议步骤的可追溯性。
- 默认继续生成完整方案，同时保留人工校准、查看详情和暂时结束。

完整专家工作台可以作为未来多仓库、多责任人和长期治理场景的增强界面，不进入 MVP。当前交互方向的可点击探索稿保存在[Validation-Lint 交互原型](../原型/Validation-Lint交互原型.html)；它仍是讨论材料，不是生产 UI 实现。

---

## 7. Validation 改进方案的交付

### 7.1 一份方案同时服务于人和 Coding Agent

Harness Agent 的最终产出是一份独立、结构清楚的 Markdown 格式 Validation 改进方案。它首先要让客户理解为什么建议改变，也要足够具体，使客户未来可以把整份或其中一部分交给 Coding Agent、开发团队、测试团队或平台团队继续细化。

两个主题在对话中分别讲清楚，但它们的结果默认累积到同一份文档，并作为 Harness Agent MVP 的正式交付物保存。

方案不是已批准的实施计划，也不代表任何依赖、文件、规则或执行入口已经发生变化。

### 7.2 改进方案的最小内容

每项建议至少说明：

1. 当前现状和静态证据。
2. 用户补充或纠正的信息。
3. 当前问题或能力缺口。
4. 相关风险和改进价值。
5. 重要性及其依据。
6. 实施条件及其依据。
7. 建议顺序及其依据。
8. 改进目标、适用范围和边界。
9. 建议采用的行业通用实践或候选工具及选择理由。
10. 建议新增或修改的文件类型和配置方向。
11. 推荐的实施步骤和先后关系。
12. 所需环境、数据、账号、权限和协同责任人。
13. 建议的执行时机和触发方式。
14. 建议的验收条件。
15. 当前 Unknown 和明确不处理的范围。

证据、问题、价值、重要性、实施条件、建议顺序、目标、前提、验收条件和 Unknown 是必备内容。候选工具、文件、配置、步骤和命令可以根据证据充分程度给出，但必须标明为非约束性实施方向，不能包装成已经验证、可以盲目执行的固定脚本。实施方必须根据当时的代码库和运行环境重新确认。

#### 7.2.1 完整信息与展示密度分开处理

当建议条目较多时，不能通过删除必备信息来降低阅读压力。完整改进方案仍保存每项建议的全部依据和边界，用户界面或 Markdown 文档可以采用：

1. 用摘要表格集中展示建议名称、重要性、实施条件、建议顺序和一句话理由。
2. 将相关建议划分为若干组，避免形成一条过长的平铺列表。
3. 默认展示结论和关键理由，证据、候选文件、步骤和验收条件按需展开。
4. 多项建议共享的代码库背景、环境前提或证据只说明一次，再由各项建议引用，避免重复。

摘要负责帮助用户快速定位，详细内容负责建立信任并支持后续交接；摘要不能取代完整改进方案。

### 7.3 交付后由客户自主决定

改进方案在对话中分段展示，并最终保存为一份 Markdown 文档。除此以外，Harness Agent 不继续进入采纳确认或实施。

客户后续可以不采纳、部分采纳、内部评审、交给 Coding Agent，或者由其他团队实施。Harness Agent 不跟踪实施状态，不要求结果回传，也不把“客户是否实施”计入本次任务是否完成。

### 7.4 MVP 依赖 Coding Agent 会话保存 Pending 问题

MVP 不为扫描校准、待确认问题和暂缓建议建立独立的持久化状态机。由于 Harness Agent 运行在 Coding Agent 会话中，当前版本依赖 Coding Agent 在开发人员机器上保存并恢复会话。

当问题暂时无法解决时：

1. Harness Agent 在会话中总结当前结论、Pending 问题和恢复所需上下文。
2. 当前扫描或方案整理可以暂停。
3. 用户后续恢复同一 Coding Agent 会话后继续。
4. 不额外创建实施生命周期、checkpoint 或对话状态文件。

这只用于保存评估与方案生成过程，不保存或跟踪客户后续实施状态。会话丢失、宿主迁移、多人协作、长期评审和代码库漂移可能导致 Pending 信息失效，作为已知问题保留到后续版本评估。

---

## 8. MVP 产出与零工程变更边界

### 8.1 Harness Agent 不修改客户工程

Harness Agent MVP 可以：

- 读取当前授权范围内的代码和配置。
- 进行静态扫描和证据分析。
- 在对话中展示现状、建议和改进方案。
- 将改进方案保存为独立 Markdown 文档。

Harness Agent MVP 不会：

- 安装、升级或删除依赖和工具。
- 创建或修改项目级工具配置。
- 创建或修改标准运行入口。
- 创建或修改 Agent Instruction、Validation Strategy、Sensor、Hook、Workflow 或 CI。
- 生成业务测试、架构规则或安全例外。
- 执行任何项目命令。
- 触发或编排 Coding Agent 实施。

保存一份独立的改进方案只是在交付建议，不代表对工程行为作出改变。

### 8.2 “建议建立”不等于“已经建立”

Harness Agent 可以表达：

```text
建议后续建立 pytest 单元测试基础设施。
```

不能表达：

```text
pytest 基础设施已准备。
项目已经建立完整单元测试保障。
```

Validation Infrastructure、Validation Content 和 Validation Coverage 仍须分开描述，但 Harness Agent 只能说明扫描到的现状和建议达到的目标，不能声称建议已经落地。

### 8.3 改进方案可以定义建议验收条件

为了让方案可交接，Harness Agent 可以写明后续实施完成后应如何验收，例如：

1. 依赖或工具按项目级方式声明。
2. 配置文件可以被对应工具解析。
3. 标准命令能够被开发人员或 Coding Agent 发现。
4. 测试或检查发现机制符合项目约定。
5. 新增资产与现有构建、包管理和目录约定兼容。

这些都是建议验收条件，不是 Harness Agent 当前执行的验收，也不能支持“测试已经通过”或“质量保障已经建立”的结论。

### 8.4 改进方案建议采用 Incremental Quality Ratchet

“存量不追责、增量不恶化”是 Harness Builder 为所有新增质量实践提供建议时的通用原则，不只适用于 Code Health。

当代码库已经存在相应工具和规则时，改进方案优先建议保持团队当前约定。建议新增工具、规则或质量实践时：

1. 默认约束新增加或本次修改的代码。
2. 历史问题可以记录为现状，但不要求在当前建设阶段一并整改。
3. 不为了启用新实践而批量整改无关存量代码。
4. 初期默认 advisory，不直接升级为 Blocking Gate。
5. 扩大检查范围、收紧规则或提高治理强度由客户另行评审决定。

不同工具对“增量”的支持程度不同，实施时按以下顺序选择：

1. 工具原生的 new-code 或 baseline 能力。
2. 基于版本差异的修改行检查。
3. 基于版本差异的修改文件检查。
4. 无法安全隔离增量时，执行全量扫描但只作为 advisory。

“只检查修改文件”不等于“只检查新增代码行”。修改文件中可能存在历史问题；改进方案必须准确解释建议采用的增量策略。无法区分存量与新增问题时，不应建议直接配置成 Blocking Gate。

该原则可分别应用于：

- Code Health：不新增高置信度的 Lint 和基础静态检查问题。
- Test：优先保护本次新增或修改的关键逻辑，不要求一次补齐全部历史测试。
- Architecture：新依赖和新代码不增加已确认的架构违规。
- Security：新代码和新依赖不引入新的安全问题。
- Data、Performance 与 Reliability：后续按各领域可获得的基线设计增量约束。

主流工具已经提供不同层级的可行机制：

- [ESLint CLI](https://eslint.org/docs/latest/use/command-line-interface) 支持指定文件、缓存变更文件，以及保存既有违规的 suppression。
- [Ruff](https://docs.astral.sh/ruff/configuration/) 支持按传入路径或文件执行，并提供项目级 include、exclude 和 per-file 配置。
- [lint-staged](https://github.com/lint-staged/lint-staged) 可以把暂存文件或指定 Git diff 中的文件交给 Lint 等任务。
- [SonarQube New Code](https://docs.sonarsource.com/sonarqube-server/instance-administration/analysis-functions/setting-new-code-definition-at-global-level) 提供平台级新代码基线，但属于后续 Platform 通道。

---

## 9. 改进方案中可以建议的三类后续资产

以下文件是客户后续实施时可以考虑的资产，不是 Harness Agent MVP 自动生成或修改的固定交付物。改进方案只说明是否建议建立、建议承担什么职责，以及实施时需要注意什么。

### 9.1 Agent 顶层指令文件（后续候选）

改进方案可以建议它承担：

- 形成 Instruction Trigger。
- 要求 Agent 在代码修改前后读取 Validation Strategy。
- 要求执行适用 Validation 或明确披露未执行项。

示例：

```markdown
## Validation

修改代码前读取 `validation.md`，确认当前变更适用的验证范围。

任务完成和 commit 前：

1. 根据变更范围选择适用的 Validation。
2. 执行当前环境能够执行的检查。
3. 不得声称未执行的检查已经通过。
4. 无法执行时说明未执行项、原因和建议动作。
```

实际文件名需要由后续实施方适配 Coding Agent。现有 POC 使用 `AGENT.md`；其他宿主可能使用 `AGENTS.md`、专用规则文件或其他入口。

如果客户决定实施，方案建议顶层文件只保留：

1. 何时触发项目 Validation。
2. 到哪里读取项目级策略和已批准检查。
3. Agent 必须执行、修正或如实披露什么。
4. 哪些越界行为必须重新确认。

具体命令、规则编号、适用路径、完整修正流程和工具参数不建议复制到顶层指令，可分别由 `validation.md`、机器配置和具体工具配置维护，避免顶层文件过长、上下文噪声和多处内容漂移。最终是否建立、文案长度、宿主适配和与客户已有规则的合并方式，都由客户后续实施阶段决定。

### 9.2 `validation.md`（后续候选）

改进方案可以建议它负责：

- 已确认的 Validation Inventory。
- Validation Strategy 和 Test Strategy。
- 各类 Validation 的定位和适用边界。
- 需要保护的模块、逻辑和风险。
- 建议的运行阶段。
- 无法自动执行的外部和人工 Validation。
- 当前缺口与后续演进建议。

`validation.md` 不重复维护机器执行所需的全部结构化字段。

当项目需要正式记录 Test Strategy 时，改进方案可以建议：

- 简单、单模块项目未来可以直接在 `validation.md` 中维护 Test Strategy 章节。
- 大型、多模块或测试层次复杂的项目可以建立独立 `test-strategy.md`，由 `validation.md` 作为统一入口链接。
- 如果未来配置 Agent 顶层指令，建议只指向 `validation.md`，不直接复制测试层次、模块和场景细节。
- 是否拆分由后续实施方结合模块复杂度、测试层次数量和策略内容规模决定。

### 9.3 `sensors.yaml`（后续候选）

如果客户后续需要机器可读的执行定义，改进方案可以建议它负责：

- Sensor 标识和能力类型。
- 标准命令。
- 适用路径和范围。
- 结果格式。
- 平台无关的 Trigger Intent。
- advisory、blocking 或 human escalation 意图。

示例：

```yaml
version: 1

sensors:
  - id: python-unit-test
    capability: unit_test
    execution:
      command: python -m pytest
    scope:
      include:
        - src/**/*.py
    triggers:
      task_completed:
        mode: advisory
      before_commit:
        mode: advisory
    evidence:
      - pyproject.toml
```

是否采用 `sensors.yaml`、正式 Schema 以及如何连接 Agent Instruction、Hook、Workflow 或 CI，都属于后续实施设计。Harness Agent MVP 不创建该文件，也不承诺任何宿主已经支持它。

---

## 10. Validation Capability Catalog

当前使用七类质量领域组织扫描和建议。

| 领域 | 典型内容 | 典型工具 |
|---|---|---|
| Build & Type Safety | 1. 构建与编译<br>2. 依赖解析<br>3. 类型检查 | Maven、Gradle、TypeScript、mypy、Pyright |
| Code Health | 1. 高置信度 Lint<br>2. 基础静态代码检查<br>3. 明确的无效或危险代码模式 | ESLint、Ruff、SpotBugs、PMD |
| Test | 1. 单元测试<br>2. 组件测试<br>3. 集成测试<br>4. API 测试<br>5. 契约测试<br>6. 端到端测试 | JUnit、pytest、Jest、Newman、Playwright |
| Architecture | 1. 分层<br>2. 依赖方向<br>3. 循环依赖<br>4. 模块边界<br>5. API 兼容性 | ArchUnit、dependency-cruiser、import-linter |
| Security & Supply Chain | 1. secret<br>2. 依赖漏洞<br>3. SAST<br>4. 危险 API<br>5. 权限规则 | Gitleaks、Semgrep、Trivy、OWASP Dependency-Check |
| Data & Migration | 1. schema 变更<br>2. 迁移脚本<br>3. 向后兼容<br>4. 回滚准备 | Flyway、Liquibase、Alembic、schema diff 工具 |
| Performance & Reliability | 1. benchmark<br>2. 性能预算<br>3. 超时重试<br>4. 资源风险<br>5. 可观测性约束 | JMH、k6、pytest-benchmark、静态规则与配置检查 |

需要注意：

- CI 是触发与执行载体，不是质量领域。
- Hooks 是触发机制，不是 Validation Capability。
- SonarQube 是可以承载多个领域的聚合平台。
- AI Review 是可以用于多个领域的 Semantic Validation 机制。
- Coverage 属于 Test 的保护范围表达，不单独作为质量领域。
- 七类是能力目录，不是 MVP 必须逐项深度实现的承诺。

### 10.1 Build 采用轻量 Baseline Observation

Build & Type Safety 虽然排在 MVP 第一处理顺序，但不代表 Harness Builder 要深度诊断或改造客户的构建体系。

Harness Builder 对 Build 的一期动作是：

1. 静态识别代码库已有的 build、compile 和 typecheck 入口。
2. 展示当前 Observation 和关键证据。
3. 允许用户纠正系统误判或补充未发现的入口。
4. 把确认后的现状纳入 Validation Inventory。
5. 默认继续进入 Code Health、Test 和 Architecture。

这一阶段不称为 Gate，不要求用户逐项批准，也不默认安装构建工具、升级版本、治理依赖或改造流水线。未发现入口时先记录 Unknown Assessment 或请求必要补充，不因此停止后续静态扫描。

### 10.2 Code Health 聚焦客观、可由工具自动执行的检查

Code Health 在 MVP 中收敛为一个核心能力：面向新增或修改代码的高置信度 Lint／静态代码检查。这里的“静态代码检查”是 Lint 工具及其规则体系能够提供的基础缺陷检查，不为复杂度、重复代码或格式一致性另设独立产品能力。

Harness Builder 扫描代码库已有工具、配置、脚本、适用范围和触发方式。已有成熟工具时优先识别并建议保留或完善；没有相应能力时，可以形成工具选择、项目级配置、标准入口和 AI Coding 触发建议。

Formatter 不属于 MVP 的主动建设范围。Harness Builder 不为其生成独立 Recommendation，不主动安装、配置或形成专门交互；如果静态扫描发现代码库已经使用 Formatter，只把它作为已有质量保障手段记录并保留现状。未来如需重新引入，应作为 Code Health 下的可选增强能力，而不是新增顶层 Validation 类型。

Lint 具体采用 Preserve-and-Complete：

| 静态扫描现状 | MVP 处理方式 |
|---|---|
| 未发现 Lint | 建议建立最小、高置信度的增量 Lint Infrastructure |
| 已有工具和配置，但缺少统一入口或 AI Coding 触发 | 建议保留原工具，并在后续实施中补充标准命令、Validation Strategy 和 Harness 触发 |
| 已有完整 Lint 能力 | 作为现状确认；没有实际缺口时不提出工具改造 |
| 多模块使用不同工具或配置存在差异 | 分模块记录，并建议分别处理，不擅自建议统一 |

Harness Builder MVP 不建议为了展示价值而替换或升级客户已有 Lint，也不默认建议统一多模块工具和规则。即使专家判断另一工具可能更合适，迁移仍可能改变历史违规集合、团队规则共识、IDE、Hook 和 CI，并超出当前用户的 Governance Scope。确有必要时，应形成独立建议，说明迁移价值、影响范围和所需协同。

Code Health MVP 不包含：

1. 独立 Formatter 建设。
2. 复杂度、重复代码等代码度量专项治理。
3. 全面技术债治理。
4. 大规模修复历史 Lint 问题。
5. 主观代码评审。
6. 代码质量评分或成熟度评分。
7. SonarQube 等企业平台建设。
8. 为通过新规则而批量重构遗留代码。

Code Health 改进方案可以建议先建设 Validation Infrastructure，并逐步约束后续 AI 代码变化；不能把“建议安装工具”描述成“代码质量已经提高”，也不建议借此清理全仓历史问题。

Code Health 建议采用 Incremental Quality Ratchet：新接入规则优先约束新增或修改代码，历史问题保留为现状，初期默认 advisory。

#### 10.2.1 初始规则采用高信号、低误报原则

改进方案建议新增 Code Health 工具或规则时，默认推荐：

1. 高置信度、低误报的错误检查。
2. 与潜在 Bug 风险直接相关的规则。
3. 与项目已有语言、框架和代码约定兼容的规则。
4. 可以用明确结果解释的静态检查。

改进方案不默认推荐：

1. 高争议的主观风格偏好。
2. 极严格的复杂度和代码度量阈值。
3. 大量需要人工语义判断的规则。
4. Unsafe Auto-fix。
5. 会迫使团队大规模重构的规则组合。

规则数量和严格程度不是专家性的证明。第一阶段目标是建立稳定、可信且开发人员愿意保留的反馈，再由团队后续逐步扩大规则范围和治理强度。

#### 10.2.2 Harness Agent 诊断阶段不运行 Lint

Harness Builder 静态检查工具声明、配置文件、规则集、适用模块、忽略范围、标准命令、代码内 suppression，以及 Agent Instruction、Hook 和 CI 中的绑定关系，形成 Lint Static Observation。

初始诊断只能说明“发现了什么 Lint Infrastructure、理论上覆盖什么范围以及配置了哪些规则”，不能说明：

- Lint 命令当前可以成功运行。
- 当前代码不存在 Lint 违规。
- 已有规则实际约束了日常 AI Coding。
- Lint 已经产生代码质量效果。

改进方案可以建议客户在后续实施阶段第一次运行 Lint，以验证工具、配置和入口是否可用；是否执行、由谁执行和如何授权，均由客户决定。

#### 10.2.3 可以建议 Coding Agent 在任务范围内修正 Lint 问题

如果客户后续将 Lint 接入 AI Coding，改进方案可以建议采用以下受控修正流程：

```text
Coding Agent 修改代码
→ 执行适用范围的 Lint
→ 识别本次任务引入的高置信度问题
→ Coding Agent 定向修正
→ 重新执行 Lint
→ 回传最终结果
```

这种定向修正与 Linter Auto-fix 不同。建议 Coding Agent 理解诊断结果，只在客户授权的 Coding Task 和文件范围内修改自己的变更，不默认调用可能批量改写代码的 `--fix`。

建议允许的行为：

1. 删除本次变更引入的无效 import 或变量。
2. 修正本次代码中的名称、控制流或异步使用错误。
3. 在不扩大任务目标和文件范围的情况下完成局部修正。
4. 修正后重新运行适用 Lint。

建议禁止的行为：

1. 顺手清理无关历史 Lint 问题。
2. 静默关闭规则、放宽配置或添加 `noqa`、`eslint-disable` 等 suppression。
3. 为通过 Lint 改变公共 API、架构边界或未经确认的业务行为。
4. 修改当前 Coding Task 之外的文件或模块。

发现误报时，建议 Coding Agent 说明原因并请求确认例外，而不是静默绕过。具体授权和例外流程由客户与所选 Coding Agent 决定，不属于 Harness Agent MVP。

#### 10.2.4 可以建议新问题阻止 Agent 宣称完成，但不建立仓库硬门禁

改进方案可以建议未来的 Coding Agent 遵循 Incremental Quality Ratchet：历史问题作为报告保留，不要求当前任务立即修复；由本次 Coding Task 引入的高置信度 Lint 问题应当修正，或者作为未解决项明确交回用户。

不同结果采用不同语义：

| Lint 结果 | Coding Agent 行为 |
|---|---|
| 本次修改通过 | 正常完成并报告 |
| 本次修改引入高置信度问题 | 自动修正并重新检查；无法修正时成为 Agent Completion Blocker |
| 发现无关历史问题 | 不自动修复，作为 Advisory 报告，当前任务可以继续 |
| Lint 无法运行 | 标记为 Unverified，说明原因，不得声称通过 |
| 工具或配置接入失败 | 如实说明接入未完成 |
| 修正需要扩大任务或文件范围 | 暂停并请求客户决定 |

这项建议只约束未来 Coding Agent 的完成声明，不等于 Repository Gate。是否将其写入 Agent Instruction、Hook 或其他机制，由客户在后续实施阶段决定；Harness Agent 当前不建立或强制该规则。

### 10.3 Test 采用策略优先的现状评估

Test 不能简化为“是否安装 pytest、JUnit 或 Jest”。Harness Builder MVP 保留测试分层和分类，使用当前项目已有叫法或行业通用测试名称，先判断哪些测试层级或类型适用、各自的定位和职责，再检查是否存在基础能力线索并形成测试分层与分类现状。

初始静态扫描至少区分：

1. **Test Infrastructure**：测试框架、依赖、配置、目录、标准命令、Fixture、Mock 和触发机制。
2. **Layer-level Test Content Signals**：通过目录、注解、命名、代表性测试文件、skip 和 disable 等线索，判断哪些测试类型已经存在测试内容。
3. **Test Layer Binding**：各类测试是否具有标准入口，以及是否写入 Agent Instruction、Hook 或 CI。

Harness Builder 基于 Repository Topology 和代码证据提出测试策略建议：

1. 系统适用哪些行业通用测试类型。
2. 每类测试的定位、职责和不应承担的范围。
3. 当前各类测试存在哪些 Test Infrastructure 与 Test Content 线索、明显空白和 Unknown。
4. 建议优先补齐哪类测试及其通用建设原则。
5. 建议如何分阶段补齐 Test Infrastructure，并为后续 Test Content 建设提供策略入口。

MVP 不进行重点模块到测试代码的深度映射，也不判断某个模块是否已经覆盖正常、边界、异常和兼容场景。模块级静态测试证据、重点模块候选、场景级缺口和断言有效性分析都作为后续增强能力，待真实项目验证扫描成本和准确性后再设计。

测试分层与分类现状只能表述“发现了某层或某类测试的基础能力线索”或“未发现相关测试线索”，不能据此声称：

- 测试当前通过。
- 某个重点模块已经得到有效保护。
- 正常、边界或异常场景已经被覆盖。
- 当前实际行覆盖率或分支覆盖率达到某个数值。

所有适用测试层次都可以扫描、解释和形成 Recommendation。Harness Agent MVP 只提出 Test Infrastructure、Test Strategy、标准入口、测试内容和外部环境的分阶段建设建议，不创建这些资产，不批量生成业务测试，不建设测试环境，也不修改共享 CI。

当当前项目需要正式 Test Strategy 时，改进方案必须解释建议的测试目标、分层职责和演进方向。方案可以建议简单项目未来写入 `validation.md`，大型、多模块或层次复杂的项目未来建立独立 `test-strategy.md`，但 Harness Agent 不创建这些文件。

#### 10.3.1 改进方案不建议一次补齐历史测试

Test 的改进建议区分两个建设阶段：

1. **基础能力建设阶段**：建议先建立必要的 Test Infrastructure、Test Strategy、标准入口和触发方式，不批量补齐遗留业务测试。
2. **后续正常 AI Coding 阶段**：如果客户实施了上述策略，可以要求 Coding Agent 根据本次变更的行为和风险增加、更新或运行适当 Test Content。

改进方案可以建议后续 Coding Agent 至少判断：

1. 本次变更是否改变可观察行为。
2. 影响哪个重点模块、接口或风险。
3. 应由哪一层测试承担保护职责。
4. 已有 Test Content 是否存在相应静态保护线索。
5. 应新增、修改还是只运行现有测试。
6. 不增加测试时，是否有明确的 Not Applicable 或环境限制理由。

典型处理包括：

| 代码变更 | Test 行为 |
|---|---|
| 新增纯业务逻辑 | 按 Test Strategy 增加适用单元测试 |
| 修复 Bug | 增加能够复现问题的回归测试 |
| 修改公共 API | 更新或增加 API／Contract Test |
| 修改状态转换 | 增加正常、非法和边界状态场景 |
| 纯重构且不改变行为 | 运行现有相关测试，不机械新增测试 |
| 文档、注释或无行为影响的配置 | 可以判定 Test Not Applicable，并说明理由 |
| 测试依赖共享环境或外部凭证 | 不擅自搭建环境，说明限制并请求决定 |

如果客户未来把相应规则交给 Coding Agent，可以建议：当策略明确要求相应 Test Content、基础设施也已具备，而 Coding Agent 没有增加或更新测试时，不应把任务表述为完整完成。是否采用并实施该规则完全由客户决定。

#### 10.3.2 保留测试分层与分类，使用行业通用名称并解释作用

测试分层和分类是 Test Validation 的必要组成部分。Harness Builder 使用它们组织扫描结果、说明不同测试的职责、识别当前空白，并形成测试策略和建设建议；需要取消的是自造名称，而不是分层和分类本身。

产品界面直接使用行业通用名称：

| 测试类型 | 主要作用 | 常见适用内容 |
|---|---|---|
| 单元测试（Unit Test） | 快速验证函数、类或小模块的局部行为 | 计算、校验、状态转换、异常和边界 |
| 组件测试（Component Test） | 验证一个可独立测试组件的整体行为 | 组件内部协作、受控替身和组件入口 |
| 集成测试（Integration Test） | 验证模块、框架或基础设施之间的真实协作 | 数据访问、事务、消息、模块集成 |
| API 测试（API Test） | 验证 API 的可观察行为 | 参数、状态码、响应结构和错误处理 |
| 契约测试（Contract Test） | 验证服务或模块间约定的兼容性 | Schema、事件格式、Consumer／Provider Contract |
| 端到端测试（End-to-End Test） | 验证少量完整业务流程 | 登录、下单、支付、审批和结果通知 |

不同技术社区对 Component Test、Integration Test 和 API Test 的边界可能略有不同。Harness Builder 优先沿用当前项目的既有名称和目录约定；如果项目没有明确定义，则使用上述常见解释，并把实际测试范围说明清楚，不另造替代名称。

分层和分类不要求所有名称构成一条互斥的阶梯。单元测试、组件测试、集成测试和端到端测试通常用于说明测试范围；API 测试、契约测试可以与其中某个范围同时存在。产品仍然使用这些行业名称展示现状，只需把实际测试对象和运行范围解释清楚。

Regression Test、Smoke Test 和 Acceptance Test 同样保留行业名称，但作为测试目的或测试集合说明；commit、CI 和 Nightly 作为触发时机说明。内部可以识别这些维度之间的区别，用户不需要学习新的 Harness Builder 分类。

#### 10.3.3 只有重要且缺失的测试类型产生建议

Test MVP 对每个测试层级或类型分别判断：

1. 该层或该类测试对当前代码库是否适用、是否具有明确价值。
2. 当前是否存在相关 Test Infrastructure、Test Content 和触发入口线索。

测试分层与分类现状使用以下状态：

| 状态 | 含义 |
|---|---|
| 已建立 | 发现该层或该类测试的框架或配置、测试内容线索和标准入口 |
| 部分建立 | 存在部分能力，但配置、入口、触发或内容明显不完整 |
| 未发现 | 当前可访问仓库没有发现相关能力 |
| 待验证 | 用户说明能力位于外部仓库或平台，尚未取得可检查证据 |
| 不适用 | 根据代码库形态，该层或该类测试没有明确建设必要性 |

Recommendation 生成遵循：

| 适用性与现状 | 系统动作 |
|---|---|
| 重要且已建立 | 说明现状和层级职责，优先保留，不为了展示价值而改造 |
| 重要但部分建立 | 建议补齐缺失的策略、基础设施、入口或触发 |
| 重要但未发现 | 建议增加该类测试并解释其作用、适用范围和本期落地边界 |
| 重要但待验证 | 优先请求外部仓库或平台证据，不把用户声明当成已建立能力 |
| 不适用 | 说明理由，不产生建设建议 |

系统不要求每个代码库机械具备所有测试类型，也不把“未发现某类测试”自动视为缺陷。只有该类测试对当前仓库具有明确价值，同时当前缺失或部分缺失时，才形成 Test Strategy 和 Infrastructure Recommendation。

---

## 11. 改进建议涉及的三种实施场景

### 11.1 Repo-local

指后续主要在当前仓库内实施、确定性相对较强的建议：

- build。
- typecheck。
- lint。
- unit test framework。
- 基础 API test framework。
- Repo-local secret scan 和基础安全检查。

改进方案可以列出建议的后续产物：

- 依赖声明。
- 配置文件。
- 标准命令。
- `validation.md`。
- `sensors.yaml`。

### 11.2 Semantic

适合需要项目语义和人工确认的能力：

- 架构边界。
- 关键业务风险。
- 测试优先覆盖点。
- 安全例外。
- 数据兼容原则。
- AI Review 标准。

改进方案主要说明：

- 策略草稿。
- 候选规则。
- 待确认的覆盖方向。
- 可选工具和配置方向。

这类建议需要更多项目语义和人工判断。Harness Agent 不生成或启用高影响 Validation Content。

### 11.3 Platform

适合依赖外部环境、权限和管理员的能力：

- SonarQube。
- 企业 CI。
- 远程测试环境。
- 性能环境。
- 企业安全平台。
- 数据库迁移演练环境。

改进方案主要输出：

- 为什么建议。
- 仓库侧需要准备什么。
- 外部团队或管理员需要完成什么。
- 需要的权限、网络和环境。
- 推荐实施步骤。

三种场景都由客户决定是否推进。Repo-local 并不因为较容易实施就获得自动执行权；Platform 也不是唯一需要人工决策的场景。

---

## 12. 改进方案生成参考：Validation Recipe

> [!note]
> Validation Recipe 是 Harness Agent 内部生成专业建议时可以使用的知识参考，不是要求客户学习的产品概念，也不是自动执行脚本。该机制尚需通过真实代码库验证。

Validation Recipe 采用开放世界模型，不是“项目特征匹配表 → 命中固定规则 → 机械执行”的封闭规则引擎。

```text
代码库证据
→ 候选 Recipe 与成熟实践
→ 大模型结合项目约束调整
→ Validation 改进方案
```

Recipe 是版本化、可审查的专家经验参考，提供常见改进目标、成熟实践、适用条件、工具变体、风险和建议验收方法，但不穷举所有技术栈，也不强制唯一工具。

大模型可以：

1. 完整复用某个成熟 Recipe。
2. 根据项目约束调整 Recipe。
3. 组合多个兼容 Recipe。
4. 在没有合适 Recipe 时，基于当前证据和改进目标生成项目专属方案。
5. 明确说明定制方案与成熟模式的偏离、不确定性和新增风险。

Recipe 可以表达：

- 常见改进目标和建议验收条件。
- 常见适用证据与不适用信号。
- 已知工具、技术栈和构建系统变体。
- 推荐理由和工具选择原则。
- 建议保持的安全边界。
- 配置合并和项目级依赖建议。
- 可能涉及的 Agent Instruction、Validation Strategy、Sensor、Hook 或 CI。
- 需要网络、权限、Secret 或外部协同的条件。
- 常见失败模式和 Handoff 条件。

Recipe 不触发 Coding Agent，不拥有执行、重试或回滚机制，也不把具体命令当成不可调整的结论。

适配程度分为：

```text
完整适配
→ 复用成熟 Recipe

部分适配
→ 复用目标、原则和安全约束
→ 自适应修改实施方式

没有适配
→ 基于证据和目标生成定制方案
→ 说明不确定性和偏离点
→ 写入改进方案
```

工具选择顺序为：

1. 优先识别并复用代码库已经采用的工具。
2. 优先建议补全已有工具缺失的能力。
3. 没有现有工具时，再按语言、运行时、构建系统和依赖约束推荐成熟方案。
4. 更换已有工具或统一多个框架，必须成为单独建议并说明影响。

候选 Recipe：

- JUnit + Maven。
- JUnit + Gradle。
- pytest。
- ESLint。
- Ruff。
- ArchUnit。
- Semgrep。
- Gitleaks。
- SonarQube 仓库侧 Handoff。

### 12.1 开放式分析，输出结构化改进方案

Recipe 的选择和调整允许大模型结合现场证据灵活推理，但最终输出必须形成结构清楚、证据可追溯的改进方案。

```text
开放式静态扫描与分析
→ 用户校准现状
→ 形成结构化改进方案
→ 交付客户
```

方案应当明确建议的检查、适用范围、工具选择、文件方向、执行前提、触发时机、结果解释、实施风险和建议验收条件，但不生成当前项目的机器可执行 Contract。客户后续实施时，可以重新评估并调整这些内容。

---

## 13. 当前可行性判断

### 高可行

- 发现已有构建、测试和 lint 配置。
- 生成 Validation Inventory。
- 识别已有工具、标准入口和触发痕迹。
- 为 pytest、JUnit、ESLint、Ruff 等形成工具选择和配置方向建议。
- 输出包含证据、优先级、前提、拟议文件和建议验收条件的改进方案。

### 中等可行

- 提出架构规则和业务测试点候选。
- 提出安全和数据规则候选。
- 判断复杂已有配置应如何保留、合并或迁移。
- 针对不同 Coding Agent 提出 Agent Instruction 或 Hook 适配建议。

这些能力需要较强的人工校准和真实项目验证。

### 可以评估和建议，但依赖客户后续协同

- SonarQube 项目和质量门。
- 企业 CI。
- 远程测试环境。
- 性能环境。
- Secret 和管理员权限。
- 跨团队测试资产接入。

一期只形成详细建议和 Handoff。

所有工具安装、配置修改、文件生成和命令执行都不属于当前可行性承诺；后续是否自动化，按具体 Validation 类型逐项验证。

---

## 14. MVP 建议优先级

### 第一优先级：MVP 先扫描、评估并形成方案

1. Build & Type Safety：先处理，但只形成轻量 Baseline Observation。
2. Code Health 扫描和改进建议。
3. Test 扫描、测试分层与策略建议。
4. Architecture 扫描和架构约束建议。

以上四类共用静态证据标准、用户校准方式、建议解释结构和 Validation 改进方案格式。

优先级表示产品迭代和扫描流程中的先后顺序，不表示四类必须采用相同实施深度。Build 一期很薄；Code Health、Test 和 Architecture 可以根据实际缺口形成更深入的 Recommendation。

### 第二优先级：后续迭代

1. Security & Supply Chain。
2. Data & Migration。
3. Performance & Reliability。
4. Platform 通道。
5. 共享 Hook、CI 和 Blocking Gate 的建议方法。

### 暂不进入 MVP

1. Workflow 深度编排。
2. 成熟度评分。
3. 自动大规模生成 Validation Content。
4. Runtime Validation Effectiveness 评估。
5. 企业完整质量管理咨询。
6. 自动安装工具、修改配置或生成工程文件。
7. 触发 Coding Agent、编排实施或接收实施结果。

### 长期规划方向：从建议逐步走向辅助实施

前面关于工具安装、配置生成、Agent Instruction、`validation.md`、`sensors.yaml`、Hook、Coding Agent 实施和结果验收的讨论继续保留为长期规划，不因 MVP 收缩而被否定。但这些内容目前只是后续方向和设计储备，不构成 MVP 产品承诺。

可以按以下顺序逐步验证：

1. **当前 MVP：评估与方案**  
   完成静态扫描、现状校准、专家建议和 Validation 改进方案交付。
2. **后续阶段：逐类验证辅助实施**  
   从依赖较少、仓库内可控制的 Validation 开始，逐项验证 Coding Agent 能否安全完成安装、配置和验收。Lint、单元测试基础设施等可以优先试验；依赖数据、账号、部署环境或跨团队协同的测试类型后置。
3. **后续阶段：建立项目级 Validation 资产**  
   根据真实宿主和客户需求验证 Agent 顶层指令、`validation.md`、`test-strategy.md`、`sensors.yaml`、Hook 和统一执行入口的合理形态。
4. **更长期：连接 Workflow、CI 和企业平台**  
   在权限、责任人、执行环境和平台接口明确后，再评估稳定触发、持续执行、结果回传和企业级质量平台接入。

每一种 Validation 进入辅助实施前，都需要分别回答：

- 所需环境、数据、账号和权限是否可控。
- 建议变更能否限定在清晰的代码库和责任范围内。
- Coding Agent 如何根据现场情况调整实施路径。
- 如何验证工具与配置真正可用。
- 如何区分基础设施已接入、已有业务 Validation Content 和实际质量效果。
- 哪些变化必须再次由人确认。

即使未来进入辅助实施，客户仍然掌握是否实施的最终决定权；Coding Agent 以改进目标为导向灵活实施，而不是机械执行一条预设命令。

---

## 15. 已确认决策清单

1. Harness Agent MVP 基于静态扫描形成现状判断、专家建议和 Validation 改进方案。
2. 改进方案交付即为 Harness Agent 的完成状态。
3. Harness Agent 不安装工具、不修改工程文件、不执行命令、不触发 Coding Agent，也不等待实施结果。
4. 客户完全掌握是否采纳、何时采纳、由谁实施以及实施到什么程度的决定权。
5. 客户可以把方案交给 Coding Agent，但这是客户另行发起的后续任务，不属于 Harness Agent 工作流。
6. 扫描结论必须允许用户校准和补充。
7. 外部代码库或平台声明在取得静态证据前保持 Unknown。
8. 静态扫描不能证明测试通过、工具可运行、真实质量效果或当前实际覆盖率百分比。
9. Validation 扫描方法由专家系统自主决定，不要求用户选择扫描类别或审批扫描计划。
10. 扫描交互主要用于结果校准、信息补充、解释价值和建立信任。
11. 扫描结果校准默认非阻塞，并提供“继续生成专家建议”的默认选项。
12. 关键证据冲突、范围不明或会实质改变建议的责任边界不明必须阻塞。
13. Harness Validation 采用传统工程 Validation 与 AI Coding 特有 Validation 的相关并集。
14. Validation Capability Catalog 保留七大类，并将 Behaviour 正式命名为 Test。
15. MVP 第一优先级先处理 Build & Type Safety、Code Health、Test 和 Architecture；其余三类后续迭代。
16. 优先级表示先扫描和设计建议，不等于必须做重或采用相同分析深度。
17. Build 一期只形成 Baseline Observation 和现状对齐，不作为 Gate，也不建议无依据地改造构建体系。
18. Recommendation 必须解释现状、证据、风险、目标、工具、时机、拟议文件、步骤、环境与数据前提、协同要求、建议验收条件、Unknown 和明确边界。
19. 默认推荐与项目技术栈匹配的成熟行业工具，并优先保留代码库已有实践。
20. 整个 Validation 交互优先沿用行业通用或项目已有术语，不为了易懂另造名称。
21. 多项相关建议可以组合呈现，但只是一份分阶段改进方案，不是安装包或统一授权单元。
22. 改进方案同时面向人和 Coding Agent；对话中分段展示，最终默认保存为一份独立 Markdown 文档。
23. `AGENT.md`、`validation.md`、`test-strategy.md`、`sensors.yaml`、Hook 和 CI 都只是改进方案可以建议的后续资产，不由 Harness Agent MVP 创建或修改。
24. Validation Recipe 采用开放世界模型，作为生成专业建议的内部知识参考，不作为固定映射表或执行脚本。
25. 所有新增质量实践的改进建议采用“存量不追责、增量不恶化”的原则。
26. 无法可靠区分存量与新增问题时，不建议直接建立 Blocking Gate。
27. Code Health MVP 聚焦高置信度 Lint 和基础静态代码检查，不承担全面技术债治理、质量评分、企业平台建设或全仓历史整改。
28. Code Health 规则建议采用高置信度、低误报、与 Bug 风险直接相关的最小规则范围。
29. Formatter 退出 MVP 主动建设范围；扫描到已有 Formatter 时只记录现状。
30. Harness Agent 的 Lint 诊断只形成静态 Observation，不运行 Lint。
31. Preserve-and-Complete 是建议原则：优先保留已有 Lint 工具、规则和模块差异，再建议补齐缺口；替换、升级和跨模块统一单独说明影响。
32. 任务范围内修正新增 Lint 问题和阻止 Agent 错误宣称完成，可以作为未来 Coding Agent 的建议规则，但 Harness Agent 不实施或强制。
33. Test 采用策略优先评估：先用行业通用名称判断适用测试类型、职责和现有能力线索，框架只是落地手段。
34. Test 保留分层和分类，并直接使用单元测试、组件测试、集成测试、API 测试、契约测试和端到端测试等行业通用名称。
35. 测试分层和分类不要求所有名称构成一条互斥阶梯；重叠时说明实际测试对象和运行范围。
36. Test MVP 只形成测试分层与分类现状和相应职责建议，不构建重点模块到测试内容的深度映射。
37. 只有对当前代码库重要且处于未建立或部分建立状态的测试类型产生建设建议；不适用不建议，外部声明未验证时保持 Unknown。
38. Test 改进方案不建议一次补齐遗留业务测试，而是建议先建立必要基础能力，再让后续代码变更逐步承担相应测试责任。
39. Workflow、Hook、CI、外部平台及所有工具安装和配置自动化都不进入 Harness Agent MVP，只能形成建议。
40. 扫描校准和方案生成过程中的 Pending 问题暂时依赖 Coding Agent 本地会话保存；不跟踪客户后续实施状态。
41. 成熟度评分不属于 MVP。
42. 每一种 Validation 能否自动安装、配置和验收，留到后续按类型、按真实客户环境逐项验证。
43. 自动安装、配置生成、项目级 Validation 资产、Coding Agent 实施与平台接入继续作为长期规划保留，但不构成 MVP 承诺。
44. 每项 Validation 改进建议必须同时给出证据、问题、价值、优先级、目标、边界、实施前提、建议验收条件和 Unknown；候选工具、文件、步骤和命令属于非约束性实施方向。
45. 改进建议分别说明重要性、实施条件和建议顺序；建议较多时使用摘要表格、分组和按需展开降低阅读压力，但不删减完整方案中的必备信息。
46. 交互拆成两个连续的主题闭环：其他质量保障措施完成“现状确认 → 专家建议 → 写入改进方案”后，再进入 Test 的同类闭环；MVP 不要求建议采纳或落地确认，该分组只服务于 UX，不改变正式 Validation 分类。

---

## 16. 当前未决问题

1. MVP 首批具体支持哪些语言、构建系统和工具 Recipe。
2. Validation 改进方案的正式 Markdown 模板、保存位置和交接方式。
3. Validation Inventory 的正式数据结构。
4. 各类 Observation 和 Recommendation 的证据充分性及置信度规则。
5. 对话式校准、建议解释和方案交付的正式文案与组件规格。
6. 如何在不生成工程资产的前提下，把拟议文件、配置方向和验收条件写得足够具体。
7. 选择哪些真实遗留项目验证扫描准确性、建议专业度和方案可交接性。
8. 模块级静态测试证据、重点模块候选和场景级覆盖判断的后续增强方案。

### 16.1 已知但推迟的问题

以下问题不进入 MVP，但需要在真实客户现场验证后重新评估：

1. Coding Agent 会话丢失后的 Recommendation 和 Pending 问题恢复。
2. 不同 Coding Agent 或开发人员之间的状态迁移。
3. 多人评审与长期 Pending Recommendation 的可追踪性。
4. 代码库发生漂移后，旧扫描证据和旧建议如何失效与刷新。
5. 是否提供把改进方案一键交给 Coding Agent 的产品连接。
6. 每一种 Validation 能否自动安装、配置、执行和验收。
7. 如果未来恢复自动实施，授权、执行恢复、结果回传和状态管理应如何设计。

---

## 17. 下一步建议

暂停横向扩展概念，按统一模板逐类细化 Validation。

每一类都回答：

```text
扫描什么静态证据
→ 如何向用户解释现状
→ 哪些信息必须人工补充
→ 典型缺口有哪些
→ 推荐哪些行业工具
→ 建议的改进目标和优先级是什么
→ 可能涉及哪些文件、配置和触发方式
→ 需要哪些环境、数据、权限和跨团队协同
→ 推荐的实施步骤和验收条件是什么
→ 哪些内容保持 Unknown 或只形成 Handoff
```

建议第一条纵向切片从 Python 项目的 Build & Type Safety、Code Health 和单元测试评估开始，验证能否形成一份专业、具体、可交接但不直接实施的改进方案；再用 Java + Maven + JUnit 检验这套方法是否能够跨技术栈复用。

---

## 关联决策

> [!note]
> ADR-0039 是当前 MVP 边界的总括决策。部分早期执行类 ADR 已移出 MVP，但继续作为长期规划候选保留；它们在进入实施前需要结合真实客户环境重新验证。

- [[docs/adr/0039-harness-agent-mvp-stops-at-improvement-plan|ADR-0039：Harness Agent MVP 止于 Validation 改进方案]]
- [[docs/adr/0001-humans-authorize-validation-contracts|ADR-0001：人工批准 Validation Contract（长期规划候选）]]
- [[docs/adr/0002-unverified-validation-claims-remain-unknown|ADR-0002：未验证声明保持 Unknown]]
- [[docs/adr/0003-maturity-scores-static-validation-assets|ADR-0003：后续成熟度评估候选约束]]
- [[docs/adr/0004-harness-agent-plans-coding-agent-executes|ADR-0004：Harness Agent 计划并触发执行（长期规划候选）]]
- [[docs/adr/0005-recommendations-are-explained-adoption-decisions|ADR-0005：Validation 建议必须完整且可解释]]
- [[docs/adr/0006-validation-adoption-is-goal-driven|ADR-0006：目标驱动的 Validation 采纳（长期规划候选）]]
- [[docs/adr/0007-phase-one-provisions-validation-infrastructure|ADR-0007：先准备 Validation Infrastructure（长期规划候选）]]
- [[docs/adr/0008-three-layer-validation-trigger-assets|ADR-0008：三层触发资产（长期规划候选）]]
- [[docs/adr/0009-validation-uses-a-relevance-filtered-union|ADR-0009：Harness-Relevant Validation 采用相关并集]]
- [[docs/adr/0010-expert-system-owns-validation-scan-policy|ADR-0010：Validation 扫描方法由专家系统负责]]
- [[docs/adr/0011-calibration-defaults-and-blocking-unknowns|ADR-0011：扫描校准默认继续，关键问题阻塞]]
- [[docs/adr/0012-recommendations-use-adoption-bundles|ADR-0012：专家推荐 Bundle（长期规划候选）]]
- [[docs/adr/0013-coding-agent-runtime-owns-execution-recovery|ADR-0013：Runtime 执行恢复（长期规划候选）]]
- [[docs/adr/0014-runtime-returns-minimal-execution-outcome|ADR-0014：Runtime 结果回传（长期规划候选）]]
- [[docs/adr/0015-mvp-relies-on-coding-agent-session-state|ADR-0015：MVP 在会话与方案中说明 Pending 问题]]
- [[docs/adr/0016-infrastructure-acceptance-does-not-create-test-content|ADR-0016：基础设施建议不得冒充测试内容]]
- [[docs/adr/0017-validation-recipes-use-an-open-world-model|ADR-0017：Validation Recipe 采用开放世界模型]]
- [[docs/adr/0018-adaptive-planning-materializes-deterministic-contracts|ADR-0018：开放式规划收敛为 Contract（长期规划候选）]]
- [[docs/adr/0019-mvp-prioritizes-four-validation-domains|ADR-0019：MVP 优先 Build、Code Health、Test 与 Architecture]]
- [[docs/adr/0020-build-is-a-lightweight-baseline-observation|ADR-0020：Build 是轻量 Baseline Observation]]
- [[docs/adr/0021-code-health-focuses-on-objective-automated-checks|ADR-0021：Code Health 聚焦客观自动检查]]
- [[docs/adr/0022-new-quality-practices-use-an-incremental-ratchet|ADR-0022：新增质量实践采用增量 Ratchet]]
- [[docs/adr/0023-code-health-starts-with-high-signal-rules|ADR-0023：Code Health 从高信号规则开始]]
- [[docs/adr/0024-formatter-is-deferred-from-mvp|ADR-0024：Formatter 退出 MVP 主动建设范围]]
- [[docs/adr/0025-lint-first-runs-after-adoption|ADR-0025：Lint 初始评估只使用静态证据]]
- [[docs/adr/0026-mvp-uses-progressive-decision-conversations|ADR-0026：MVP 采用渐进式评估对话]]
- [[docs/adr/0027-lint-preserves-existing-tools-and-completes-gaps|ADR-0027：Lint 保留已有工具并补齐缺口]]
- [[docs/adr/0028-coding-agent-repairs-task-scoped-lint-findings|ADR-0028：建议 Coding Agent 修正任务范围内的 Lint 问题]]
- [[docs/adr/0029-agent-instruction-stays-minimal|ADR-0029：建议的 Agent 顶层指令保持最小化]]
- [[docs/adr/0030-new-lint-findings-block-agent-completion|ADR-0030：建议新增 Lint 问题阻止 Coding Agent 宣称完成]]
- [[docs/adr/0031-test-assessment-is-strategy-first|ADR-0031：Test 采用策略优先的评估]]
- [[docs/adr/0032-test-strategy-uses-adaptive-document-shape|ADR-0032：Test Strategy 建议采用自适应文档形态]]
- [[docs/adr/0033-future-code-changes-own-test-responsibility|ADR-0033：建议后续代码变更承担测试责任]]
- [[docs/adr/0035-mvp-defers-deep-test-protection-mapping|ADR-0035：MVP 推迟深度测试保护映射]]
- [[docs/adr/0036-only-important-missing-test-layers-trigger-recommendations|ADR-0036：只有重要且缺失的测试层产生建议]]
- [[docs/adr/0037-user-facing-validation-uses-industry-terms|ADR-0037：用户交互使用行业通用术语]]
- [[docs/adr/0038-test-retains-industry-standard-layering-and-categories|ADR-0038：Test 保留行业通用分层与分类]]
- [[CONTEXT|Harness Builder 领域术语]]
