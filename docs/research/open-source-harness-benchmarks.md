---
title: "开源 AI Coding Harness 标杆项目一手源码深度拆解与模块级借鉴"
type: "Research Note"
date: 2026-12-21
topic: "GitHub 开源社区 AI Coding Harness、规则 Linter、多宿主桥接与经验复利标杆项目一手源码拆解"
purpose: "严格基于 GitHub 一手源码（SKILL.md、Prompt、静态检查器、Linter 规则库、转换器与 Schema），拆解 6 组代表性开源项目的核心机制与边界坑点，为 CodeHarnesser MVP（跨宿主向导式 Skill）编写及 Phase 3 自进化预留提供可直接执行的模块级吸收清单。"
---

# 开源 AI Coding Harness 标杆项目一手源码深度拆解与模块级借鉴

> **关联文档**：[产品总规划 v2.0](../product-plan-v2.0.md) · [MVP 详细规格](../design/mvp-spec.md) · [目标态架构与运行机制](../design/architecture-and-runtime.md) · [运行时反思与自进化闭环](../design/runtime-self-evolution.md) · [ADR-0001：Skill-First 端到端闭环](../adr/0001-mvp-skill-first-end-to-end-loop.md) · [ADR-0002：复用开源工具与既有 CI/CD](../adr/0002-reuse-native-verification-and-cicd.md) · [领域术语表](../../GLOSSARY.md)
> **互补范围说明**：各大官方宿主（Anthropic / OpenAI / Cursor / GitHub Copilot / Antigravity）的开放规范标准已由前序调研《跨宿主 AI Coding 规范标准、Skill 机制与渐进式披露一手最佳实践》覆盖；本文**不重复阐述官方基础规范**，严格聚焦 **GitHub 开源社区 6 组（共 8 个）标杆工具的一手源码实现机制、隐藏工程陷阱及面向 CodeHarnesser 的模块级取舍**。

---

## 1. 核心结论速览与全局借鉴矩阵

### 1.1 五条跨项目一手源码核心发现

1. **开源社区已完成向“`AGENTS.md` + `.agents/skills/`”的架构收敛，但存量仓库普遍卡在“跨宿主暗坑”**：无论方法论项目（`adobe/ai-repo-harness-guide`）、同步工具（`intellectronica/ruler` 中 `CursorAgent`/`CopilotAgent`/`WindsurfAgent`/`CodexCliAgent` 均已直接继承或组合 `AgentsMdAgent`）还是 Linter（`agent-sh/agnix`），均已将根 `AGENTS.md` 视为跨工具事实标准；但一手源码揭示了大量静默失效点——如 `CLAUDE.local.md` 静默阻断 Claude Code 读取 `AGENTS.md`（`agnix` `CC-MEM-018`）、Cursor 读取 `CLAUDE.md` 却不内联其中的 `@AGENTS.md`（`agnix` `XP-008`）、Windows 下 `.claude/skills/` Git 符号链接退化为单行纯文本导致技能静默失踪（`adobe` `health-check.md` Q10），以及 Codex `quick_validate.py` 甚至拒绝 `agentskills.io` 标准中的 `compatibility` 字段（`agnix` `per_client_skill.rs`）。
2. **存量摸底不能只扫“装没装工具”，必须交叉核验“多模块/多进程隐藏边界”与“CI 是否真跑”**：`adobe` 的 `discovery.md` 揭示了“按构建清单聚类模块 + 识别单 `pyproject.toml` 下多 `Dockerfile` / `docker-compose` `build:` 多进程服务 + 文档标识符未核对源码前一律视为未验证声明（`[review: file:line]`）”的高阶摸底法；`kodustech/agent-readiness` 则贡献了开发环境可复现性（锁文件、`.env.example`、运行时版本钉死、容器/Devcontainer）、安全供应链（Gitleaks/detect-secrets、CI SAST、`CODEOWNERS`）及“本地配置存在 vs CI 流水线实际调用”交叉比对探针。
3. **高命中率规则写作的关键是“窄动作触发条件 + 剥离机械 Lint + 零空泛口号”**：`humanlayer/skills` 的 `improve-claude-md` 从 Claude Code 底层 `<system-reminder>`（无关上下文越多越被整体忽略）出发，提炼出“90%+ 通用基座裸置顶 + 全量命令表不删减 + 窄动作触发条件块 + 彻底剔除 Linter 领地与代码片段”的重写流水线；`agnix` 的 788 条规则库进一步将自然语言异味形式化为可枚举清单（含糊词 `PE-004`、废话口号 `PE-005`、无替代路径纯禁令 `PE-006`、失效脚本 `CC-MEM-004`、跨文件命令冲突 `XP-004`）。
4. **“零私有中间目录”下的无损多宿主共存，核心在 HTML 受管注释围栏与宿主解析器特例适配**：`ruler` 与 `rulesync` 的最大教训是引入 `.ruler/` 或 `.rulesync/` 并把生成的 `AGENTS.md` 加入 `.gitignore`，制造了强工具锁定；但 `rulesync` 源码中的 `rule-managed-block.ts`（感知 CommonMark 代码围栏的 HTML 注释受管块）和 `cursor-rule.ts`（Cursor `.mdc` 解析器不支持 YAML `|-` 多行块标量、`globs` 须为无引号逗号分隔文本）是极高价值的无损桥接工程细节。
5. **经验复利不撑爆上下文的秘诀是“反事实准入 + 最便宜载体阶梯 + Grep-First 三十行漏斗检索”，但开源方案仍缺运行时硬护栏**：`EveryInc/compound-engineering-plugin` 的 `ce-compound` 确立了极佳的沉淀纪律（先过 `ce-durable-bar` 反事实测试 → 优先写测试/Lint 其次规范最后 `docs/solutions/` → 二次复发强制升级为机械检查 → 常驻指令只留 1 行非祈使感知指针 → 规划期子代理并行 Grep 预筛后只读前 30 行 YAML 头部）；但它允许单次会话直接改规范/测试、缺少独立不可变双轨观测底座与前置环境/需求三元分诊，这正是 CodeHarnesser Phase 3 的核心超越空间。

### 1.2 全局开源标杆借鉴与取舍矩阵

| 开源标杆（GitHub 一手源） | 核心定位与源码机制 | CodeHarnesser 可直接吸收的模块级设计 | 明确不抄 / 坚决规避点（附原则与 ADR 依据） |
|---|---|---|---|
| **[`adobe/ai-repo-harness-guide`](https://github.com/adobe/ai-repo-harness-guide)** | 十章仓库 Harness 工程方法论 + 内置 `harness-setup` / `harness-inspect` 双 Skill + `scan.sh` 与四角色盲审面板 | 1. **标识符代码锚定（`Identifier-grounding`）**：写入规范的环境变量、路径、命令须有源码依据，未核实标 `[verify with maintainers]`<br>2. **多模块/多进程发现启发式**：按构建清单聚类 Reactor 子包、从 `docker-compose.yml` 多 `build:` 与 `requirements/*.txt` 识别单清单多服务、排除 `.gitmodules` 与辅助脚本清单<br>3. **逐节证据-预览确认节奏**与 **Before/After Probe** 验收探针、Token 预算审计视角 | 1. **不强制新建 `Makefile` 作唯一执行面**（违背 `Preserve-and-Complete` 与 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md)）<br>2. **不强制拆分根 `INVARIANTS.md`、绝不删除用户已有 `.cursor/rules` 或 `.github/instructions`**（违背 [mvp-spec.md](../design/mvp-spec.md) 存量零破坏原则）<br>3. **不在目标仓强推 `.claude/skills` Git 符号链接**（Windows `core.symlinks=false` 退化为纯文本）<br>4. **不照搬“每步跑两遍独立 Prompt + 4 盲审子代理”重开销流**（突破 MVP ≤1 小时预算） |
| **[`humanlayer/skills`](https://github.com/humanlayer/skills)** | `improve-claude-md`（`<important if>` 条件加权改写）、`rpi`（研究-设计-实现逐题收敛）、`design-control-loop`（代码库控制回路） | 1. **90% 裸基座 + 窄动作触发条件句式**：拒绝宽泛触发词，按具体开发动作（如改路由、加导出、写测试）组织查阅条件<br>2. **“三砍一留”瘦身铁律**：全量保留验证/开发命令表；砍 Linter 管辖项、砍内联代码片段（改路径指针）、砍空泛口号<br>3. **`rpi` 单题带推荐拍板状态机**（`Design Questions` → `Resolved`）与 `design-control-loop` **“先读仓带提案访谈”**纪律 | 1. **不采纳其“尽量不拆独立文件、全部内联进单份 `CLAUDE.md`”的建议**（复杂存量仓与 Codex 32 KiB 链上限下必须走 `AGENTS.md` ≤150 行总索引 + `docs/ai-guides/*.md` 渐进披露）<br>2. **不在跨宿主 `AGENTS.md` 中滥用深层嵌套或未闭合风险高的复杂 XML 结构**（仅在必要处使用闭合严格的单层条件标签或自然语言窄触发指针） |
| **[`kodustech/agent-readiness`](https://github.com/kodustech/agent-readiness)** | Factory Agent Readiness 开源实现：TypeScript 扫描引擎 + 7 大支柱 36 项检查器 + L1–L5 评分与雷达图面板 | 1. **补齐阶段 1 通用工程静态探针**：`dev-environment`（锁文件、容器/devcontainer、`.env.example`、运行时版本锁 `.nvmrc`/`.python-version`/`.mise.toml`、setup 入口）、`security`（Gitleaks/detect-secrets、CI SAST、Dependabot/Renovate）、`documentation`（OpenAPI、`CODEOWNERS`、ADR）<br>2. **“本地配置存在 × CI 实际执行”两阶段交叉核验正则** | 1. **坚决不做 L1–L5 顺序 80% 成熟度总分与晋级进度条**（违背 [product-plan-v2.0.md](../product-plan-v2.0.md) 瓶颈驱动、拒绝虚荣打分原则）<br>2. **绝不引入 `.kodus-readiness.yml` 类私有配置文件**（违背 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md)）<br>3. **不做独立 CLI 与 Web 雷达图控制台**（违背 [ADR-0001](../adr/0001-mvp-skill-first-end-to-end-loop.md)）<br>4. **规避用 `fs.stat().mtime` 判断依赖新鲜度**（Git 新克隆仓库 `mtime` 全为当前时间，属失真探针） |
| **[`agent-sh/agnix`](https://github.com/agent-sh/agnix)** | Rust 编写的 AI Agent 配置 Linter：覆盖 48 个类别共 788 条规则（`AGENTS.md`/`CLAUDE.md`/`SKILL.md`/Cursor/Copilot/Codex/Antigravity） | 1. **内化为阶段 1/4 存量规则“温和体检”高信号检查表**：死链/失效脚本（`REF-001/002`、`CC-MEM-004`）、跨文件包管理器/命令冲突（`XP-004`）、遮蔽断链（`CC-MEM-018`、`CDX-AG-008`、`XP-008`、`.cursor/rules/*.md` 被忽略 `CUR-020`）、膨胀与目录树硬抄（`CC-MEM-014/021`）、含糊/废话/纯负向指令（`PE-004/005/006`）<br>2. **内化为 `codeharnesser` 自身 `SKILL.md` 编写自检门禁**（`AS-001..027`、`XP-SK-001..004`） | 1. **不在目标仓库强制安装 `agnix` 二进制或引入 `.agnix.toml` 配置文件**（违背 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md) 零私有/额外配置负担；仅将其高价值规则内化为向导的只读体检知识与我们自身仓库的开发期自检）<br>2. **不做阻塞式 Linter 刷屏报错**（存量规则异味一律作为向导温和瘦身建议，交 Tech Lead 拍板） |
| **[`intellectronica/ruler`](https://github.com/intellectronica/ruler)** & **[`dyoshikawa/rulesync`](https://github.com/dyoshikawa/rulesync)** | 多宿主规则/Skill/MCP 同步 CLI：`.ruler/` 与 `.rulesync/` 中间源转换至数十种宿主路径与 Frontmatter | 1. **多宿主精确路径与解析特例**：Cursor `.mdc` 禁用 `|-` 块标量且 `globs` 无引号逗号分隔；Copilot `.instructions.md` `applyTo` + `z.looseObject` 保未知键；Codex 32 KiB 预算与 `.codex/config.toml` `project_doc_max_bytes` 读取；Antigravity `trigger` 四态映射<br>2. **感知代码围栏的 HTML 注释受管块**（`rule-managed-block.ts`）与**拒绝穿透软/硬链接覆写**的安全边界（`FileSystemUtils.ts`） | 1. **坚决不引入 `.ruler/`、`ruler.toml`、`.rulesync/`、`rulesync.jsonc` 等私有中间真相目录**（违背 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md)，坚持原生 `AGENTS.md` + `docs/ai-guides/` 即唯一真相源）<br>2. **绝不将 `AGENTS.md` 加入 `.gitignore` 或生成 `.bak` / `.ruler-generated` 垃圾伴生文件**（`AGENTS.md` 是随 Git 共享的一等工程资产） |
| **[`EveryInc/compound-engineering-plugin`](https://github.com/EveryInc/compound-engineering-plugin)**（辅以 **[`obra/superpowers`](https://github.com/obra/superpowers)**） | 多宿主同仓插件清单分发 + `ce-compound`（`docs/solutions/` 经验复利）+ `ce-retro`（指令审计）+ `ce-retune`（新模型裁剪）；`superpowers` 跨宿主动作词表映射 | 1. **单仓多宿主零复制打包法**：根 `skills/codeharnesser/` 单一源 + 各宿主薄 manifest（`.claude-plugin/`、`.codex-plugin/`、`.cursor-plugin/`、`.antigravity-plugin/`、`.agents/plugins/`）+ 动作级平台中立散文<br>2. **Phase 3 经验资产设计**：`ce-durable-bar` 反事实准入、四级最便宜载体阶梯、Bug/Knowledge 双轨 Frontmatter（含 `applies_when`、`retire_when`、`Corpus-First` 词表）、常驻单行非祈使指针 + Grep-First 前 30 行漏斗检索、`instruction-audit` 五态判决与 `Noise Floor` 噪声基线 | 1. **不采用 `superpowers` 的 `SessionStart` Hook 全量强注入 `<EXTREMELY_IMPORTANT>` 劫持模式**（CodeHarnesser 是按需调用的建制向导，绝不污染开发者每次日常会话的初始上下文）<br>2. **Phase 3 绝不允许像 `ce-compound` 那样在单次任务后无复现门槛、无对照评测即自动改写测试/Lint/正式规范**（严守 [runtime-self-evolution.md](../design/runtime-self-evolution.md) 五条防失控红线） |

---

## 2. 六组开源标杆的一手源码深度拆解

### 2.1 `adobe/ai-repo-harness-guide`：仓库 Harness 建制方法论与内置双 Skill

#### （1）真实目录布局与“自身即示范”架构
检视 [`adobe/ai-repo-harness-guide` 仓库根目录](https://github.com/adobe/ai-repo-harness-guide/blob/main/README.md)，该项目并非纯理论电子书，而是将方法论（10 章指南）与可执行建制/巡检插件（`harness-plugin/`）合二为一，且仓库自身严格按其定义的标准 Harness 构建：

```text
adobe/ai-repo-harness-guide/
├── AGENTS.md                        # 仓库运行上下文（角色授权、Known Footguns、文档与模块地图，89 行）
├── INVARIANTS.md                    # 不可妥协硬约束（Canonical Locations、Token <=2000 / 行数 <=200 预算）
├── CLAUDE.md                        # 仅 4 行的 Claude Code 垫片（@AGENTS.md + @INVARIANTS.md）
├── Makefile                         # 唯一允许 Agent 调用的命令表面（help / lock / docs-build 等）
├── guide/                           # 00-Introduction.md 至 09-Keep-It-Current.md 十章正文 + FAQ / READING
├── harness-plugin/                  # 跨宿主插件规范源（含 .claude-plugin/plugin.json 与 .cursor-plugin/plugin.json）
│   └── skills/
│       ├── harness-setup/           # 建制与迁移合一 Skill（SKILL.md + scripts/scan.sh + 11 个 template + 12 个 references）
│       └── harness-inspect/         # 月度健康巡检与季度全量审计 Skill（SKILL.md + health-check / full-audit）
├── .agents/skills/                  # 指向 harness-plugin/skills/* 的相对符号链接（供 Cursor / Copilot / Codex 原生发现）
├── .claude/skills/                  # 指向 .agents/skills/* 的相对符号链接（供 Claude Code 原生发现）
└── .claude-plugin/ & .cursor-plugin/ # 根级 Marketplace 分发清单（marketplace.json，指向 ./harness-plugin）
```

其核心理论框架在 [`guide/02-What-a-Harness-Is.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/guide/02-What-a-Harness-Is.md) 与 [`guide/06-Reference-Layout.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/guide/06-Reference-Layout.md) 中收敛为公式 `Agent = Model + Harness` 及**五层控制模型**：① `Guides`（持久化期望文档）→ ② `Sensors`（测试/Linter/策略检查）→ ③ `Context & State`（唯一纯 AI 原生层：加载、裁剪与跨轮记忆规则）→ ④ `Tool & Permission Boundaries`（动作白名单与升级点）→ ⑤ `Observability & Lifecycle Controls`（工程期通过 `CHANGELOG` 与 `harness-inspect` 巡检，运行期通过成本/重试上限控制）。

#### （2）`AGENTS.md` 与分层文档组织纪律
阅读 [`INVARIANTS.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/INVARIANTS.md)、[`AGENTS.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/AGENTS.md) 及 [`harness-plugin/skills/harness-setup/references/agents.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/agents.md)，Adobe 采取了**“运行上下文与硬约束物理二分 + 三门控子模块下沉”**的设计：

1. **顶层物理二分（`AGENTS.md` vs `INVARIANTS.md`）**：根 [`AGENTS.md.template`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/assets/AGENTS.md.template) 顶部第一行固定用引用块指向 `> **Read [INVARIANTS.md](INVARIANTS.md) first**`，自身仅承载四块运行态信息——`Repository Overview`（散文概述，禁画架构图）、`Module Context`（子模块链接）、`Agent Authorization`（显式向开发者追问每个角色的 `Authority` 与 `Escalation`，**明令禁止模型用假设默认值填充权限边界**）和 `Known Footguns`（最好源自事故史与高频 Review 缺陷）。所有不可违背的红线全部抽入 [`INVARIANTS.md.template`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/assets/INVARIANTS.md.template)，每条硬约束尾部强制标注执行载体：`*Enforced by: [make target / human review / not yet enforced]*`，将尚未自动化的条目显式暴露为自动化待办。
2. **单一规范源铁律（Canonical Locations）**：在 [`INVARIANTS.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/INVARIANTS.md) 中硬性规定所有指导正文只准存在于 `AGENTS.md`、`INVARIANTS.md`、`docs/*` 与 `.agents/skills/`；任何工具专属目录（`.claude/`、`.cursor/`、`.github/instructions/`）**只允许放回指指针，绝不允许放真实内容**。其中 [`CLAUDE.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/CLAUDE.md) 仅 4 行（`# Claude Code Extensions` + `@AGENTS.md` + `@INVARIANTS.md`），且在 [`harness-setup/SKILL.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/SKILL.md) 中设有 **`M1 gate`**：先检测是否已有 `CLAUDE.md` 或 `.claude/`，若均无则主动询问开发者是否使用 Claude Code，不使用则完全跳过垫片与软链创建。
3. **子模块 `AGENTS.md` 创建的“三道资格门”（M3）**：[`references/agents.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/agents.md) 规定绝不给普通子目录滥建 `AGENTS.md`，必须依次通过三关：
   - **Check 1（资格门）**：含安全/写数据敏感逻辑、API 契约边界、带历史怪癖的遗留代码、比根规则更严的局部规则、超大规模局部上下文，或**与根仓库不同的独立构建/测试工具链**（如 TS 仓内嵌 Python 包）；
   - **Check 2（去重门）**：凡根 `AGENTS.md`、`INVARIANTS.md` 或 `docs/ARCHITECTURE.md` 已表述的事实一律剔除（哪怕简短复述也会在日后漂移冲突）；
   - **Check 3（体量门）**：去重后真正局部的观察若 **不足 ~10 行**，禁止建文件，直接上浮合并入根 `AGENTS.md` 的 `Known Footguns`。

#### （3）存量仓库建制、迁移与保鲜机制（含校验脚本取舍分析）
精读 [`harness-setup/SKILL.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/SKILL.md)、[`scripts/scan.sh`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/scripts/scan.sh)、[`references/discovery.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/discovery.md)、[`references/bootstrap.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/bootstrap.md) 与 [`harness-inspect/SKILL.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-inspect/SKILL.md)：

- **是否引入了校验脚本？（对照 CodeHarnesser ADR-0002）**：
  - Adobe **没有**往用户的目标业务仓库里注入任何私有验证运行器（它把业务仓库的检查统一收敛到目标仓库的原生 `Makefile` `make check` 上）；在 Skill 包内部，它仅自带了一个 **94 行只读资产盘点脚本 [`scripts/scan.sh`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/scripts/scan.sh)**。
  - `scan.sh` 的静态识别技巧极其老练：① 用 `readlink` 检测 `AGENTS.md` 是否是反指 `CLAUDE.md` 的反向软链（`reversed-symlink`）；② 用 `grep -cEv '^\s*(#.*)?$|^@' CLAUDE.md` 精确区分 `CLAUDE.md` 究竟是纯 `@` 垫片（`shim`）还是含有实质规则（`real-content`）；③ 扫描 `.cursorrules`、`.github/copilot-instructions.md`、`.cursor/**/*.md(c)`、`.github/instructions/` 及散落在 `.agents/skills/` 之外的 `misplaced-skill`。
  - 更值得关注的是 [`references/validation.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/validation.md) 开篇写下的一条反虚荣铁律：**“严禁把校验输出写成仓库文件（Do not write validation output to a file）。LLM 审查自身产出只是自我印象而非审计，带百分比和 ✅ 的落盘成绩单反而会麻痹开发者不再核查底层声明。”** 它的校验完全由会话内联结构检查 + 3 个行为探针 Prompt + [`review-panel.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/review-panel.md) 四个全新上下文角色（`Architect` 核对路径组件、`Tester` 核对命令、`Agent Proxy` 冷启动可用性评估、`Token Auditor` 审计常驻文件 ≤4,000 warn / 8,000 polluting tokens 预算）组成。
- **高阶多模块发现与文档防毒化（`discovery.md` + `bootstrap.md`）**：
  - **按构建清单发现模块并处理正反极端**：[`discovery.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/discovery.md) 与 [`agents.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/agents.md) 要求优先搜构建清单（含裸 `requirements.txt` 及 C/C++ 无清单源码目录回退）；若搜出海量嵌套子清单（Maven Reactor / npm workspaces），按 `modules/`、`packages/`、`services/`、`apps/` 下一级功能边界聚合；**跳过 `.gitmodules` 子模块**以及未在父工作区声明且位于 `scripts/`、`tooling/`、`.ci/`、`.github/` 下的辅助脚本清单；反之，若全仓只有一个 `pyproject.toml`，必须进一步检查 **`docker-compose.yml` 中多个带 `build:` 键的独立服务、根目录多个 `Dockerfile*`，以及 `requirements/*.txt` 目录下的分服务依赖文件**，防止漏掉同仓多进程架构。
  - **标识符代码锚定铁律（`Identifier-grounding`）**：[`bootstrap.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/bootstrap.md) 与 [`discovery.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/discovery.md) 明确规定——存量旧文档（如陈年 `README.md`）里的环境变量名、配置开关、路由路径、类名**在未核对源码前一律视为未验证声明**；生成的 Harness 文件中每个具体标识符必须附带临时 `[review: file:line]` 代码锚点供人工核验后删去，找不到代码出处的必须写 `[verify with maintainers]`，防止把旧文档里的过期常量放大复制到整套新规范中。
- **存量保鲜巡检（`harness-inspect`）**：[`health-check.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-inspect/references/health-check.md) 用 10 个固定问题做月度快速腐化扫描：Q1 链接与命令完整性、Q2 **运行时约束传播探针**（不重读文件直接背诵上下文中前 3 条硬约束，检测宿主编排层是否静默丢弃文件）、Q3 `make check` 可执行性、Q4 新增高危目录覆盖缺口、Q5 `[not yet enforced]` 可自动化项、Q6 Footgun 是否仍能溯源到现存代码、Q7 常驻 Token 预算、Q8 行数与渐进披露链接纪律（`AGENTS.md` ≤200 行，`SKILL.md` ≤100 行）、Q9 逐个打开源码核对版本号/依赖/环境变量/API 路径声明、Q10 Claude Code 软链完整性（**专门抓 Windows 下 `core.symlinks=false` 把符号链接检出成单行路径纯文本的静默故障**）。

#### （4）面向 CodeHarnesser 的吸收与规避
- **直接吸收**：① `Identifier-grounding`（旧文档标识符不盲信，须源码取证或标 `Unknown` / 待维护者确认）；② 多模块/同仓多进程/辅助脚本清单去噪的静态探测启发式；③ **按章节而非整批吐文件**的 `证据 → 拟写预览 → 确认` 节奏；④ `Before/After Probe`（建制前后用同一无提示任务对比 Agent 首步查阅、验证与停手升级行为，直接支撑 MVP DoD 第 2 条验收）。
- **坚决规避**：① **不强推 `Makefile` 统一封装**（存量 Node/Python 团队普遍直接用 `pnpm`/`uv` 脚本，强加 `Makefile` 违背 `Preserve-and-Complete` 与 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md)）；② **不把工具专属文件（`.cursor/rules/`、`.github/instructions/`）迁移后删原文件**（[`guide/08-Migrate-Your-Harness.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/guide/08-Migrate-Your-Harness.md) 要求删除非规范目录原文件，直接违背 CodeHarnesser 存量零破坏红线）；③ **不拆分顶层 `INVARIANTS.md`**（CodeHarnesser 已定稿 `AGENTS.md` ≤150 行总索引 + `docs/ai-guides/risk-and-guardrails.md` 分层，顶层文件越少跨宿主兼容性越高）；④ **不照搬“每个发现/审计 Prompt 独立跑两遍 + 4 个盲审子代理”**，避免单次向导 Token 与等待时长失控。

---

### 2.2 `humanlayer/skills`：`improve-claude-md` 条件块与交互式规划控制回路

#### （1）仓库结构概览
检视 [`humanlayer/skills` 仓库](https://github.com/humanlayer/skills/blob/main/.claude-plugin/marketplace.json)，其以 Claude Code Plugin Marketplace 形式组织 `plugins/` 下的 5 个高星核心插件：`improve-claude-md`、`rpi`（Research-Plan-Implement 全流程）、`design-control-loop`、`build-iterated-agentic-loop` 与 `narrow-react-prop-types`。

#### （2）`improve-claude-md` 全文源码精读：原理、`<important if>` 语法与 9 步流水线
通读 [`plugins/improve-claude-md/skills/improve-claude-md/SKILL.md`](https://github.com/humanlayer/skills/blob/main/plugins/improve-claude-md/skills/improve-claude-md/SKILL.md) 全文（258 行），其所有设计均围绕一个宿主底层机制事实展开：

1. **底层根因——系统提示词的“相关性免责过滤”**：Claude Code 每次向模型注入 `CLAUDE.md` 时，会在外层包裹一段 `<system-reminder>`：
   > *"this context may or may not be relevant to your tasks. You should not respond to this context unless it is highly relevant to your task."*

   这意味着常驻文件中与当前任务无关的段落越多，模型越倾向于把整份文件判定为低相关噪声而一并忽略。
2. **`<important if="condition">` 条件块的精确触发写法与正反例规则**：
   - **90%+ 阈值二分法（裸基座 vs 条件块）**：对 90% 以上任务都需要的入职基座信息——**一句话项目身份（Project identity）、极简目录地图（Project map）、1–2 行技术栈**——必须**保持裸 Markdown 置于文件最顶部**，禁止包裹 `<important if>`；仅特定任务才涉及的领域规则才包裹进 `<important if="...">`。
   - **窄动作条件铁律与反例**：严禁把多条不相关规则塞进一个永远命中的宽泛条件块。源码给出的精确反例与正例对比如下：
     - **反例（过宽失效）**：`<important if="you are writing or modifying any code">` 内混装绝对导入、函数组件、驼峰文件名三条规则。
     - **正例（窄触发单职责）**：拆分为 `<important if="you are adding or modifying imports or exports">`、`<important if="you are creating new components">`、`<important if="you are adding or modifying API routes">`、`<important if="you are writing or modifying tests">`、`<important if="you are working with state management, stores, or URL parameters">`。
   - **全量命令保留铁律（Principle 5）**：**绝不删减原文件中的任何命令**（包括 `dev`、`storybook`、`db:migrate`、`analyze` 等低频命令），统一包裹在一个 `<important if="you need to run commands to build, test, lint, or generate code">` 块内。
3. **识别并剥离 Linter 管辖区及低信噪比内容的 9 步重写纪律（`How to Apply`）**：
   - Step 1–4：提取一句话项目身份（裸）、目录地图（裸）、1–2 行技术栈（裸）、全量命令表（单块包裹）；
   - Step 5–6：拆散大杂烩 `Coding Standards` 章节，按窄触发条件重组独立块；包裹测试、API、状态管理等领域块；
   - **Step 7（剥离 Linter 领地）**：直接删除代码风格、格式化及任何工具可强制执行的条款（在源码自带的 Turborepo 示例中，**一次性砍掉了 `camelCase/PascalCase`、`prefer const over let`、`strict equality ===`、`template literals`、`JSDoc comments`、`barrel exports` 六条规则**，因为它们属于 ESLint/Prettier 领地或模型通过几次搜索现存代码即可上下文习得），并建议用户改用 pre-commit / pre-push 钩子；
   - **Step 8（删代码片段改路径指针）**：删除内联代码块（易过期且膨胀），替换为仓内真实样板路径（如 `see src/utils/example.ts for the pattern`）；
   - **Step 9（删空泛废话）**：删除 `"follow best practices"`、`"leverage the X agent"` 等不可验证指令。

#### （3）`rpi` 与 `design-control-loop` 中的交互收敛与控制论纪律
精读 [`plugins/rpi/skills/rpi/SKILL.md`](https://github.com/humanlayer/skills/blob/main/plugins/rpi/skills/rpi/SKILL.md)、[`create-design-discussion/process.md`](https://github.com/humanlayer/skills/blob/main/plugins/rpi/skills/rpi/references/create-design-discussion/process.md) 以及 [`plugins/design-control-loop/skills/design-control-loop/SKILL.md`](https://github.com/humanlayer/skills/blob/main/plugins/design-control-loop/skills/design-control-loop/SKILL.md)、[`control-loop-taxonomy.md`](https://github.com/humanlayer/skills/blob/main/plugins/design-control-loop/skills/design-control-loop/references/control-loop-taxonomy.md)：

- **“先读仓带提案访谈，绝不递空白问卷”**（`design-control-loop` Phase A & B）：在向用户提任何设计问题前，必须先静默读完 CI 配置、锁文件、验证脚本与既有 Linter/测试配置，在访谈中直接抛出**植根于该仓库现有工具栈的选项与权衡（稳定性、运行成本、是否可能被静默绕过）**，而非空问“你想用什么工具”。
- **单题推进 + `Design Questions` → `Resolved` 原地落账**（`create-design-discussion/process.md` Step 4–5）：将待定分歧列在 `Design Questions` 下（每题含选项、权衡及基于代码库的**明确推荐项**）；主对话中**每次只呈现一个决策点并等待回答**，一旦拍板立即原地更新方案并将该题移入 `Resolved Design Questions`（记录选定方案、理由及淘汰备选项原因），再抛下一题——完美支撑中断续跑与多人评审。
- **控制论阻尼器（`Dampener`）与在制品限流（`Flow Control`）**：[`control-loop-taxonomy.md`](https://github.com/humanlayer/skills/blob/main/plugins/design-control-loop/skills/design-control-loop/references/control-loop-taxonomy.md) 将渐进治理抽象为 `Set point / Sensor / Controller / Actuator / Disturbance`，并强调在后台推进存量债务修复的同时，在 PR 入口配一个基线比对阻尼器（`Dampener`，防止并发提交让劣化指标反弹，与 CodeHarnesser 的 `Incremental Quality Ratchet` 完全同构），且定时任务必须限流（默认 `one open PR per loop`，有未审 PR 时自动 no-op）。
- **跨宿主子代理降级块**：[`rpi/SKILL.md`](https://github.com/humanlayer/skills/blob/main/plugins/rpi/skills/rpi/SKILL.md) 末尾直接在 Skill 指令自身中使用了 `<important if="you do not have an Agent() or Task() or other tool for running subagents">` 与 `<important if="you have a tool for running subagents..., but the named subagents are not available">` 两段条件块，优雅解决了跨宿主无命名子代理时的指令内联降级。

#### （4）面向 CodeHarnesser 阶段 2–4 的吸收与边界权衡
- **直接吸收进阶段 2–4**：① 阶段 3 分主题拍板严格采用“`先读仓带具体选项与推荐项 + 逐块确认 + 已决项实时落账`”的交互纪律；② 阶段 3 主题 ②（编码约定）内嵌 `improve-claude-md` 的“三砍一留”过滤器（剥离 Linter 项、删内联长代码改样板路径指针、删空泛词、保留全量命令）；③ `AGENTS.md` 的按需查阅导航（Section 3）直接采用**窄动作触发条件句式**（如“当你新增/修改 API 路由或错误响应格式时 → 先读 `docs/ai-guides/coding-conventions.md`”）。
- **关键权衡与不照搬点**：`improve-claude-md` 原则 3 主张“尽量少拆外部文件，避免额外读文件工具调用”，这对几百行以内的小项目单 `CLAUDE.md` 成立；但对 CodeHarnesser 面向的**复杂严肃存量代码库**且需兼顾 **Codex 32 KiB 链上限与 Windsurf 12K 字符上限**而言，全量内联必然超限。因此 CodeHarnesser **坚持 `AGENTS.md`（≤150 行）+ `docs/ai-guides/*.md` 渐进式披露**；仅在 `AGENTS.md` 内部局部高敏红线（或用户仅用 Claude Code 且要求优化既有 `CLAUDE.md` 时）可选使用闭合严格的 `<important if="...">` 窄条件块（且须校验 XML 标签闭合，规避 `agnix` `XML-001` 异味）。

---

### 2.3 `kodustech/agent-readiness`：Factory Agent Readiness 开源静态探针与评分边界

#### （1）源码架构与运行链路
阅读 [`kodustech/agent-readiness`](https://github.com/kodustech/agent-readiness/blob/main/src/types/index.ts) 的 `src/` 源码树，系统分为四层：
- **项目与 Monorepo 探测器** [`src/engine/detector.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/engine/detector.ts)：识别 10 种语言构建标志（含解析 `build.gradle`/`pom.xml` 区分 Java 与 Kotlin），并解析 5 类 Monorepo 工作区（`package.json#workspaces`、`pnpm-workspace.yaml`、`lerna.json`、`nx.json`、`turbo.json`）展开真实子包目录。
- **配置与评分引擎** [`src/engine/config.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/engine/config.ts) & [`src/engine/scorer.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/engine/scorer.ts)：读取目标仓根 `.kodus-readiness.yml`；将所有检查项映射到 `MaturityLevel = 1 | 2 | 3 | 4 | 5`（`Foundational` → `Autonomous`），**按等级顺序卡 80%（`LEVEL_THRESHOLD = 0.8`）通过率门槛**（前一级未满 80% 则无法晋升下一级）。
- **七大支柱检查器** `src/pillars/*.ts`：共 **36 项准则**（其中 L1–L4 共 32 项为纯静态文件/正则检查，L5 有 4 项 `requiresLLM: true` 调用大模型主观打分）。
- **Web 雷达图仪表盘** `web/src/components/Dashboard.tsx` & `RadarChart.tsx`。

#### （2）七大支柱 36 项准则源码级完整清单（重点标出通用高价值工程信号）
逐一核对 [`src/pillars/`](https://github.com/kodustech/agent-readiness/tree/main/src/pillars) 下全部 7 个 TypeScript 源码文件，其精确检查逻辑如下表：

| 支柱（源码文件） | 准则 ID（Level） | 源码静态检查的具体文件 / 配置字段 / 正则特征 | 对 CodeHarnesser Stage 1 的借鉴评级 |
|---|---|---|---|
| **1. Dev Environment**<br>[`dev-environment.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/dev-environment.ts) | `lock-file` (L1) | 查 16 种锁文件：`package-lock.json`、`bun.lock(b)`、`yarn.lock`、`pnpm-lock.yaml`、`uv.lock`、`poetry.lock`、`Pipfile.lock`、`go.sum`、`Cargo.lock` 等 | **高价值吸收**：识别真实包管理器与依赖可复现性 |
| 同上 | `env-documentation` (L2) | 查 `.env.example`、`.env.template`、`.env.sample` | **高价值吸收**：提示 Agent 本地测试前置环境变量线索，防瞎猜配置 |
| 同上 | `setup-script` (L2) | 查 `Makefile` 中 `/^(setup\|install)\s*:/m`、`scripts/setup*`、`gradlew`/`mvnw`、`Rakefile`、`package.json#scripts.dev` | **高价值吸收**：快速定位一键初始化/启动入口 |
| 同上 | `version-pinned` (L2) | 查 `.nvmrc`、`.node-version`、`.python-version`、`.tool-versions`、`.mise.toml`、`package.json#packageManager` / `engines`、`rust-toolchain(.toml)` 等 | **高价值吸收**：防 Agent 用错本地 Node/Python 版本跑崩命令 |
| 同上 | `containerization` (L3) | 查 `Dockerfile`、`docker-compose.y(a)ml`、`.devcontainer/devcontainer.json`、`docker/Dockerfile`、`deploy/Dockerfile` | **高价值吸收**：识别本地数据库/中间件容器依赖与沙箱环境 |
| **2. Security**<br>[`security.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/security.ts) | `secrets-detection` (L4) | 查 `.gitleaks.toml`；`.pre-commit-config.yaml` 含 `detect-secrets` 或 `gitleaks`；CI YAML 正则 `/\b(gitleaks\|detect-secrets\|trufflehog\|git-secrets)\b/i` | **高价值吸收**：判断仓库是否已有防密钥提交硬护栏 |
| 同上 | `security-scanning` (L4) | 查 GitHub Actions / `.gitlab-ci.yml` 正则 `/\b(codeql\|snyk\|trivy\|semgrep\|sonarqube\|sonarcloud\|dependabot\|security[_-]scan\|sast)\b/i`、`.snyk`、OWASP 插件、`.cargo-audit.toml` | **高价值吸收**：识别既有安全门禁，避免重复建议 |
| 同上 | `dep-update-automation` (L3) | 查 `.github/dependabot.y(a)ml`、`renovate.json`、`.renovaterc(.json)` | **中价值补充**：供应链自动化背景信号 |
| 同上 | `license` (L1) / `security-policy` (L3) | 查 `LICENSE*` / `SECURITY.md`、`.github/SECURITY.md` | **低优先级**：开源合规项，对内部企业仓非核心瓶颈 |
| **3. Documentation**<br>[`documentation.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/documentation.ts) | `codeowners` (L3) | 查 `CODEOWNERS`、`.github/CODEOWNERS` | **高价值吸收**：直接对应 CodeHarnesser 高风险目录合并审批人基线！ |
| 同上 | `api-docs` (L3) | 查 `openapi.*`、`swagger.*`、`docs/api*`、`jsdoc.json`、`typedoc.json` | **高价值吸收**：定位机器可校验的 API 契约源 |
| 同上 | `architecture-docs` (L4) | 查 `docs/architecture*`、`docs/adr/*`、`ARCHITECTURE.md` | **高价值吸收**：定位既有架构与 ADR 历史，防重复造文档 |
| 同上 | `readme` (L1) / `contributing` (L2) | `README.md` 且字符数 `> 500`；`CONTRIBUTING.md` 或 `docs/contributing*` | **基础吸收**：区分空壳 README 与实质说明文档 |
| 同上 | `ai-context` (L3) | 查 `CLAUDE.md`、`.cursor/rules`、`.cursorrules`、`.github/copilot-instructions.md`（**源码缺陷：漏检了 `AGENTS.md` 与 `GEMINI.md`！**） | **反面警示**：CodeHarnesser 必须补全全宿主上下文文件族扫描 |
| 同上 | `readme-quality` / `docs-agent-friendliness` (L5) | `requiresLLM: true`，截取前 3,000–8,000 字符交 LLM 主观评判 `pass: boolean` | **坚决不抄**：非确定性黑盒打分 |
| **4. CI/CD**<br>[`ci-cd.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/ci-cd.ts) | `ci-config` (L2) | 查 `.github/workflows/*.y(a)ml`、`.gitlab-ci.yml`、`.circleci/config.yml`、`Jenkinsfile`、`.travis.yml` | **基础吸收** |
| 同上 | `ci-runs-tests` (L3) & `ci-runs-linters` (L3) | 读取全部 CI 文件正文，正则匹配是否**真正在流水线中调用了** `vitest/jest/pytest/...` 与 `eslint/biome/oxlint/ruff check/...` | **极高价值吸收**：抓出“配了 `.eslintrc` 但 CI 根本没跑”的假护栏！ |
| 同上 | `branch-protection` (L4) | 查 `.github/branch-protection*`、`.github/settings.y(a)ml`（Probot Settings `branches:`）或 `CONTRIBUTING.md` 提及保护分支 | **中价值吸收**：无 API 权限时的静态分支保护线索（未见则标 `Unknown`） |
| 同上 | `build-automated` (L3) / `deploy-pipeline` (L4) | 查 `package.json#scripts.build` / CI 构建命令 / `Makefile` `build:`；查 `vercel.json`、`fly.toml`、`terraform`、`pulumi` 等 | **中价值吸收**：辅助识别部署形态与高危基础设施目录 |
| **5. Style & Linting**<br>[`style-linting.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/style-linting.ts) | `linter` (L2) / `formatter` (L2) / `editorconfig` (L1) | 查 ESLint / Biome / **oxlint**（含 `package.json` 依赖与脚本） / **oxfmt** / Prettier / Ruff / Black / `.editorconfig` | **基础吸收**：注意补入新兴的 `oxlint` / `oxfmt` 探测 |
| 同上 | `type-checker` (L3) | 剥离 `tsconfig.json` 单多行注释后校验 `compilerOptions.strict === true`（未开 `strict` 判不通过！）；查 `mypy.ini`、`setup.cfg [mypy]`、`pyrightconfig.json`（**源码缺陷：漏检了 `pyproject.toml` 中的 `[tool.mypy]` / `[tool.pyright]` / `ty`！**） | **吸收并修正**：必须同时查 `pyproject.toml` 内嵌类型配置，且区分“有 TS 但 `strict: false`”的存量现实 |
| 同上 | `pre-commit-hooks` (L3) | 查 `.husky`、`(.)lefthook.yml`、`.pre-commit-config.yaml`、`package.json#lint-staged` | **高价值吸收**：识别提交前本地拦截能力 |
| 同上 | `naming-conventions` (L5) | `requiresLLM: true`，抽样 30 个文件名 + 3 个源码文件交 LLM 评判 | **坚决不抄** |
| **6. Testing**<br>[`testing.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/testing.ts) | `test-framework` / `test-files-exist` / `test-script` (L2) / `coverage-config` (L4) / `e2e-tests` (L4) / `test-quality` (L5, AI) | 结合配置文件、真实测试文件计数（排除 `node_modules`/`dist`/`target`）、`scripts.test`、覆盖率配置（`.coveragerc`/`.nycrc`/`vitest|jest` `coverage`）与 `playwright.config.*`/`cypress.config.*`/`tests/e2e` | **吸收静态分层探测，丢弃 L5 AI 测试打分**：特别要区分“装了测试框架但 `0` 个测试文件”的空架子 |
| **7. Code Health**<br>[`code-health.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/code-health.ts) | `dead-code-detection` (L4) / `bundle-analysis` (L5) | 查 `knip.json`/`knip.ts`/`scripts.knip`、Python `vulture`（`pyproject.toml` / `.vulture_whitelist.py`）、ESLint `unused-exports`；查 `size-limit`、`@next/bundle-analyzer` | **可选吸收**：`knip` / `vulture` 对防 AI 制造死代码很有价值 |
| 同上 | `no-outdated-deps` (L3) | 读取锁文件 `fs.stat().mtimeMs` 是否小于 6 个月（`SIX_MONTHS_MS`） | **坚决规避（源码级 Bug）**：`git clone` 或切换分支后文件 `mtime` 全部重置为检出时刻，完全不代表真实依赖更新时间！ |

#### （3）面向 CodeHarnesser 的吸收与坚决不抄边界
- **纳入 Stage 1 只读扫描的增量信号**：`dev-environment` 五件套（锁文件、`.env.example`、`.nvmrc`/`.python-version`/`.mise.toml` 版本钉死、容器/`.devcontainer`、一键 setup 脚本）、`security` 硬护栏（Gitleaks/detect-secrets、CI SAST）、`documentation` 治理锚点（`CODEOWNERS`、OpenAPI 契约、`docs/adr`）、死代码检测（`knip`/`vulture`），以及**“工具配置文件 × 真实测试文件数 × CI YAML 是否实际调用”交叉核验逻辑**。
- **坚决不抄（红线对齐）**：
  1. **不搞 L1–L5 成熟度等级总分与雷达图仪表盘**（[`scorer.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/engine/scorer.ts) 要求前序等级过 80% 才能解锁高级别，极易诱导团队为刷分凑空文件，直接违背 [product-plan-v2.0.md](../product-plan-v2.0.md) 与 [architecture-and-runtime.md](../design/architecture-and-runtime.md) §5.2“拒绝虚荣打分，以真实交付瓶颈驱动演进”）；
  2. **绝不落地 `.kodus-readiness.yml` 类私有扫描配置文件**（违背 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md)）；
  3. **不搞抽样 3 个文件让 LLM 拍脑袋判 `pass/fail` 的伪评测**，亦不使用 `fs.stat().mtime` 伪造依赖新鲜度证据。

---

### 2.4 `agent-sh/agnix`：AI Agent 配置与自然语言规则 Linter（788 条规则库）

#### （1）源码架构与规则引擎实现
检视 [`agent-sh/agnix`](https://github.com/agent-sh/agnix/blob/main/SPEC.md)，这是一个用 Rust 编写的高性能 Agent 配置静态分析器（含 CLI、LSP、MCP Server），在 [`knowledge-base/rules.json`](https://github.com/agent-sh/agnix/blob/main/knowledge-base/rules.json) 与 [`crates/agnix-core/src/rules/`](https://github.com/agent-sh/agnix/tree/main/crates/agnix-core/src/rules) 中定义了 **48 个类别共 788 条规则**。其校验管线分为两级：
1. **单文件并行校验（`validate_per_file`）**：如 [`agents_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/agents_md.rs)、[`claude_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/claude_md.rs)、[`prompt.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/prompt.rs)、[`cross_platform.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/cross_platform.rs)、[`skill/portable.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/skill/portable.rs)、[`per_client_skill.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/per_client_skill.rs)；
2. **项目级跨文件关联校验（[`project_level.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/project_level.rs) + [`codex_chain.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/codex_chain.rs)）**：同时读取全仓所有指令文件与 Skill 目录，抓跨文件命令冲突、优先级未声明、孤儿嵌套文件与重名遮蔽。

#### （2）源码级“高信号配置异味”全景分类拆解
通过直接解析 [`knowledge-base/rules.json`](https://github.com/agent-sh/agnix/blob/main/knowledge-base/rules.json) 与核心 Rust 校验器源码，`agnix` 捕获的自然语言规则与 Skill 异味可精确归纳为五大类：

##### A. 跨宿主静默遮蔽与语法失配异味（最易踩且最隐蔽！）
- **`CC-MEM-018`（`AGENTS.md` 被 `CLAUDE.md` / `CLAUDE.local.md` 静默阻断）**（[`claude_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/claude_md.rs) `check_agents_md_reach`）：源码精确捕获两种致命场景——① 同目录存在 `AGENTS.md` 时，`CLAUDE.md` 未写 `@AGENTS.md` 导入，而是用自然语言写 *"Please read AGENTS.md"*（Claude 启动时不自动加载，变成不可靠软请求）；② 仓库没有 `CLAUDE.md` 却有一个未提交的个人 `CLAUDE.local.md`，导致 Claude Code 直接停止自动读取仓库的 `AGENTS.md`！
- **`XP-008`（`CLAUDE.md` 中的 `@import` 在 Cursor 中不会内联展开）**（[`cross_platform.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/cross_platform.rs)）：源码注释一针见血——Cursor 会像读 `AGENTS.md` 一样自动读取根 `CLAUDE.md`，但 **Cursor 把 `@path` 仅当作文本指针而不内联文件内容**！若仓库没有根 `AGENTS.md`，只在 `CLAUDE.md` 里用 `@docs/rules.md` 引入规范，Cursor 用户启动时根本拿不到正文（反之，若根 `AGENTS.md` 本身就是总索引而 `CLAUDE.md` 仅写 `@AGENTS.md`，Cursor 已原生直读 `AGENTS.md`，故不受影响！）。
- **`XP-001`（在 `AGENTS.md` 中混入无效配置或单宿主 `@path`）**（[`cross_platform.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/cross_platform.rs)）：检测在 `AGENTS.md` 中写 `context: fork`、`allowed-tools:`、`PreToolUse` 等在任何宿主的指令文件里都不生效的死配置，或在面向 Codex/Cursor/OpenCode 的 `AGENTS.md` 中用 `@docs/...` 期望自动展开（仅 Amp、Copilot CLI、Claude Code 展开 `@` 引用）。
- **`CDX-AG-008`（`AGENTS.override.md` 遮蔽同级 `AGENTS.md`）** & **`AGM-008` / `AGM-009`（单数 `AGENT.md` 遗留拼写 / 有子目录 `AGENTS.md` 却缺根 `AGENTS.md`）**（[`project_level.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/project_level.rs)）。
- **`CUR-020` / `CUR-006` / `CUR-007` / `CUR-009`（Cursor 规则静默失效四连）**：`.cursor/rules/*.md` 纯 `.md` 扩展名被 Agents Window 直接忽略（`CUR-020`，HIGH）；遗留 `.cursorrules`（`CUR-006`）；`alwaysApply: true` 同时配冗余 `globs`（`CUR-007`）；`alwaysApply: false` 却既无 `globs` 又无 `description` 导致退化为纯手动 `@` 规则（`CUR-009`）。
- **`COP-002` / `COP-003`（Copilot 路径规则失效）**：`.github/instructions/*.instructions.md` 缺少 `applyTo` frontmatter 或 glob 语法非法，导致路径规则永不触发。

##### B. 跨文件矛盾、死链与虚假命令异味
- **`XP-004` & `XP-005` & `XP-006`（多指令文件跨层打架）**（[`project_level.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/project_level.rs)）：扫描全仓 `AGENTS.md`、`CLAUDE.md`、`.cursor/rules/*`、`.github/copilot-instructions.md`，自动提取构建/安装/测试命令，抓出**包管理器或命令冲突**（如 `CLAUDE.md` 写 `npm test` 而 `AGENTS.md` 写 `pnpm test`，触发 `XP-004`）及工具可用性冲突（`XP-005`）。（注：`project_level.rs` 贴心地先剔除了被同目录 `AGENTS.override.md` 遮蔽的 `AGENTS.md` 及字节完全相同的镜像副本，避免误报。）
- **`CC-MEM-004`（幽灵脚本引用）**（[`claude_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/claude_md.rs) `check_npm_scripts`）：提取文档中的 `npm run <script>` 并核对同项目 `package.json#scripts`，直接抓出已重命名或不存在的命令并列出真实可用脚本。
- **`REF-001` / `REF-002` / `REF-003` / `CC-MEM-001..003` / `CC-MEM-019`**：`@import` 文件不存在、循环导入、超过 Claude Code 4 跳递归上限、`@path` 被加引号或含未转义空格、普通 Markdown 相对路径死链（`REF-002`）、同一文件重复 `@import` 浪费上下文（`REF-003`）。
- **`AGM-001`（未闭合代码围栏吞噬整篇规范）**（[`agents_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/agents_md.rs)）：CommonMark 中少写一个闭合 ```` ``` ```` 会把该行之后的所有规则全部解析为代码块文本，导致后半篇规范软失效！
- **`AGM-007`（有构建清单的根 `AGENTS.md` 未提供任何构建/测试命令）**（[`agents_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/agents_md.rs)，先核对 41 种 `BUILD_MANIFESTS` 排除纯笔记仓后再告警）。

##### C. 上下文膨胀、手抄目录树与硬编码机器路径异味
- **`CC-MEM-014` & `CC-MEM-015`（单文件 >200 行及常驻总行数超预算）**（[`claude_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/claude_md.rs)）：`add_with_imports` 按最大 4 跳递归累加 `CLAUDE.md` + `CLAUDE.local.md` + 所有 `@import` + `.claude/rules/` 下**无 `paths:` 字段（或 YAML 解析失败退化为无条件加载）**的全部规则文件总行数，列出前 4 大膨胀元凶！
- **`CDX-AG-009` / `CDX-AG-010` & `WS-011` & `CUR-021`（各宿主硬字节/行数上限）**：单文件或根到子目录整条 `AGENTS.md` 链突破 Codex `project_doc_max_bytes`（默认 32 KiB，`CDX-AG-010`）；`AGENTS.md` 突破 Windsurf 12,000 字符限制（`WS-011`）；Cursor `.mdc` 超 500 行（`CUR-021`）或内嵌超长代码块（`CUR-036`）。
- **`CC-MEM-021` & `CC-MEM-010`（手抄冗长目录树/逐文件清单 & 大比例复刻 `README.md`）**（[`claude_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/claude_md.rs)）。
- **`XP-003` & `CC-MEM-020` & `CDX-AG-002`（个人路径与密钥泄漏）**：硬编码开发者本机路径 `/Users/alice/...` 或 `C:\Users\carol\...`（`XP-003`）；`CLAUDE.local.md` 或 `.claude/settings.local.json` 未被 `.gitignore` 忽略（`CC-MEM-020`）；规则文件硬编码 Token/私钥（`CDX-AG-002`）。

##### D. 自然语言提示词工程异味（`prompt.rs` + `xml.rs`）
- **`PE-004`（含糊不可验证词）**：检测 `usually`、`sometimes`、`if possible`、`when appropriate` 等模棱两可词（自动跳过代码块内部）。
- **`PE-005`（空泛废话口号）**：检测 `"Be helpful and accurate"`、`"Write clean code"` 等零项目信息量的套话。
- **`PE-006`（无替代路径的纯负向禁令）**：检测 `"Don't use global variables"`、`"Never use eval"` 等只说“不许做什么”却未给出 `Instead, ...` 正向安全替代路径或原因的句子（且 [`prompt.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/prompt.rs) 源码极具分寸：因 Gemini 官方指南推荐负向约束，故对无作用域 `AGENTS.md` 和 `GEMINI.md` 自动豁免 `PE-006`，仅对 `CLAUDE.md` 和显式指定 Claude 的 `AGENTS.md` 启用）。
- **`CC-MEM-017`（滥用大写咆哮强调词）**：过多行堆砌 `IMPORTANT` / `MUST` / `CRITICAL`（Anthropic 官方已警示现代模型无需靠吼，反致过度套用）。
- **`XML-001` / `XML-002` / `XML-003`**：Markdown 内的 XML 标签（如 `<important if="...">`）未闭合或嵌套错位。

##### E. `SKILL.md` 跨宿主可移植性与安全自检规则（`skill/portable.rs` + `per_client_skill.rs`）
源码揭示了编写跨宿主 `SKILL.md` 极易踩中的 **9 个工程雷区**：
1. **`AS-009` / `CC-SK-031`**：`description` 中包含尖括号 `<` 或 `>`（如写 `<important>` 或 `<branch>`），**会导致 OpenAI Codex 解析直接报错**！
2. **Codex 与 Kiro 对标准 6 字段的额外裁剪（[`per_client_skill.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/per_client_skill.rs) L218–226）**：源码注释载明，**Codex 官方 `quick_validate.py` 的 `allowed_properties` 仅允许 `name`、`description`、`license`、`allowed-tools`、`metadata` 五个字段，连 `agentskills.io` 规范中的 `compatibility` 字段都会拒绝**！而 **Kiro 仅认 `name`、`description`、`license`、`compatibility`、`metadata`，完全忽略 `allowed-tools`**。因此真正 100% 跨全宿主零报错的最小交集其实只有 **`name`、`description`、`license`、`metadata` 四个字段**！
3. **`AS-020` & `CC-SK-032`**：`description` 缺少 `Use when...` / `Use for...` 触发短语（`AS-020`），或未使用第三人称/祈使规范表述（`CC-SK-032`）。
4. **`AS-012` & `AS-021` & `CC-SK-034`**：`SKILL.md` 正文超过 500 行（`AS-012`）或超过 ~5,000 tokens（`AS-021`，按 `chars / 4` 估算）；长 `references/*.md` 缺少顶部目录（`CC-SK-034`）。
5. **`AS-013`（引用链超过单层深度）**（[`skill/portable.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/skill/portable.rs) `validate_reference_chains`）：`SKILL.md` 引用的 `references/a.md` 内部又链接了 `SKILL.md` 未直接引用的 `references/b.md`，迫使 Agent 多跳追链。
6. **`AS-026`（无条件笼统指针）**：写 `See the references/ folder for more details` 而不写明具体何时读取哪个文件。
7. **`AS-022`（内置脚本含交互式阻塞输入）**（[`skill/portable.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/skill/portable.rs) `interactive_patterns`）：`scripts/` 下的脚本若含无 TTY 守卫（`isatty` / `-t 0`）的 `read -p`、`input()`、`click.prompt()`、`inquirer`，会在非交互式 Agent Shell 中永久挂死！
8. **`AS-023` & `AS-027`**：Skill 目录下存在 `SKILL.md` 从未提及的孤儿文件（`AS-023`），或残留 `[TODO: ...]` 脚手架占位符（`AS-027`）。
9. **`AS-025`（多 Skill 根目录同名阴影冲突）**（[`project_level.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/project_level.rs) `SKILL_ROOTS`）：例如 Cursor 同时读取 `.claude/skills/`、`.agents/skills/`、`.codex/skills/`、`.cursor/skills/`，若两个目录下存在同名但内容不一致的 Skill（非字节镜像或符号链接），其中一个会被静默遮蔽！

---

### 2.5 `intellectronica/ruler` 与 `dyoshikawa/rulesync`：多宿主规则同步、受管块合并与解析器陷阱

#### （1）两套同步器的架构范式与演进趋势
- **`intellectronica/ruler`**（[`src/agents/index.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/index.ts)、[`src/core/apply-engine.ts`](https://github.com/intellectronica/ruler/blob/main/src/core/apply-engine.ts)）：以私有目录 `.ruler/*.md` + `ruler.toml` 为真相源（支持单目录与 `nested = true` 分层 `.ruler` 模式），将 Markdown 按序拼接后分发给 33 个 Agent Adapter。**最具信号意义的源码事实是**：在最新 `ruler` 源码中，[`CursorAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/CursorAgent.ts)、[`CopilotAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/CopilotAgent.ts)、[`WindsurfAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/WindsurfAgent.ts) 与 [`CodexCliAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/CodexCliAgent.ts) **已全部弃用各自的历史旧规则格式，统一继承或组合 [`AgentsMdAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/AgentsMdAgent.ts) 直接输出根目录 `AGENTS.md`**！仅 [`ClaudeAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/ClaudeAgent.ts) 仍输出 `CLAUDE.md`，而 [`AntigravityAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/AntigravityAgent.ts) 仍写向旧版 `.agent/rules/ruler.md`（落后于 Antigravity 2.0 原生支持 `AGENTS.md` 与 `.agents/` 的最新规范）。
- **`dyoshikawa/rulesync`**（[`src/constants/`](https://github.com/dyoshikawa/rulesync/tree/main/src/constants)、[`src/features/rules/`](https://github.com/dyoshikawa/rulesync/tree/main/src/features/rules)）：以 `.rulesync/rules/*.md`（带统一 `targets`、`root: true|false`、`description`、`globs` Frontmatter）+ `rulesync.jsonc` 为中间表示（IR），支持双向 `generate` 与 `import`，覆盖 60+ 工具的 Rules、Skills、Hooks、MCP、Permissions 与 Subagents。

#### （2）多宿主目标路径、Frontmatter 转换与宿主解析器暗坑（源码级细节）
对比 `rulesync` 与 `ruler` 的源码实现，可提炼出一手文档中极少明说的**宿主解析器工程细节**：

| 目标宿主 | 根级常驻文件与路径作用域文件（`rulesync` 源码常量） | Frontmatter 转换细节与源码级隐藏陷阱 |
|---|---|---|
| **Claude Code**<br>[`claudecode-paths.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/constants/claudecode-paths.ts)<br>[`claudecode-rule.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/claudecode-rule.ts) | 根：`CLAUDE.md`（或 `.claude/CLAUDE.md`）；个人本地：`CLAUDE.local.md`<br>路径级：`.claude/rules/*.md`<br>代码评审专属：根 `REVIEW.md` | `.claude/rules/*.md` 的 YAML Frontmatter **仅识别 `paths: string[]`**（未知键触发 `agnix` `CC-MEM-012`）；无 `paths` 或 Frontmatter YAML 语法损坏时，Claude Code 会将其降级为启动即无条件全量加载！ |
| **Cursor**<br>[`cursor-paths.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/constants/cursor-paths.ts)<br>[`cursor-rule.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/cursor-rule.ts) | 根：原生直读 `AGENTS.md`（`ruler` `CursorAgent` 已直接输出 `AGENTS.md`）<br>路径/条件级：`.cursor/rules/*.mdc`；PR 审查：`.cursor/BUGBOT.md` | **`cursor-rule.ts` 揭示两大解析器特例**：<br>1. **禁用多行块标量（`|-`）**：Cursor 简化的 MDC 解析器不识别 YAML 块标量指示符，`description` 必须将换行压平为空格并单行序列化（`lineWidth: -1`）；<br>2. **`globs` 必须无引号逗号分隔**：Cursor 按字面原始文本而非标准 YAML 读取 `globs: *.ts,src/**/*.tsx`；标准 YAML 解析器直接读未加引号的 `*.ts` 会把 `*` 误判为 YAML Alias 报错，且大括号外含逗号（如 `[a,b]*.ts`）会被 Cursor 按逗号截断失效！ |
| **OpenAI Codex CLI**<br>[`CodexCliAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/CodexCliAgent.ts)<br>[`codexcli-rule.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/codexcli-rule.ts) | 根与子目录嵌套：`AGENTS.md`（及同级覆盖 `AGENTS.override.md`）；配置：`.codex/config.toml` | 1. **`codexcli-rule.ts` 明确警示**：Codex **没有**模块化 rules 目录（`.codex/memories/` 属于独立的 SQLite 自动记忆系统，绝不可往里塞规则文件），唯一路径作用域机制是子目录 `<subproject>/AGENTS.md`；<br>2. **字节预算主动读取**：`ruler` 硬编码检查 `32 * 1024` 字节告警，`rulesync` 则进一步用 `smol-toml` 解析 `.codex/config.toml` 中的 `project_doc_max_bytes`（若设为 `0` 代表禁用项目文档）。 |
| **GitHub Copilot**<br>[`copilot-paths.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/constants/copilot-paths.ts)<br>[`copilot-rule.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/copilot-rule.ts) | 全端根：`.github/copilot-instructions.md`（**禁止带 Frontmatter**）<br>Agent 根：`AGENTS.md`<br>路径级：`.github/instructions/*.instructions.md` | 1. 根文件 `copilot-instructions.md` 无 Frontmatter（`import` 时不能补假 `["**/*"]`）；<br>2. `*.instructions.md` 使用 `applyTo: "glob1,glob2"`（逗号分隔字符串）+ 可选 `name` + `excludeAgent: "code-review" \| "cloud-agent"`；`copilot-rule.ts` 用 `z.looseObject` 保留用户手写的未知 Frontmatter 键，防止往返丢失。 |
| **Antigravity & Windsurf/Devin**<br>[`antigravity-paths.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/constants/antigravity-paths.ts)<br>[`trigger-rule-strategies.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/trigger-rule-strategies.ts) | 根：均原生直读 `AGENTS.md`（Windsurf 有 12,000 字符上限）<br>模块化：`.agents/rules/*.md`（Antigravity）、`.devin/rules/*.md`（Windsurf/Devin 新路径，兼容旧 `.windsurf/rules/`） | 两者共享四态 `trigger` Frontmatter 契约（`always_on` \| `glob` \| `manual` \| `model_decision`）+ 逗号分隔 `globs` 字符串 + `description`；当未显式指定 `trigger` 时，有非通配 `globs` 自动推断为 `glob`，无 `globs` 或 `**/*` 推断为 `always_on`。 |

#### （3）已有文件备份、受管区块无损合并、符号链接防护与 `.gitignore` 处理
精读 `ruler` 的 [`FileSystemUtils.ts`](https://github.com/intellectronica/ruler/blob/main/src/core/FileSystemUtils.ts)、[`GitignoreUtils.ts`](https://github.com/intellectronica/ruler/blob/main/src/core/GitignoreUtils.ts) 与 `rulesync` 的 [`rule-managed-block.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/rule-managed-block.ts)、[`resolve-gitignore-targets.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/lib/resolve-gitignore-targets.ts)：

1. **感知代码围栏的 HTML 注释受管块合并（[`rule-managed-block.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/rule-managed-block.ts)）**：
   - 为了在不抹除人工手写规则的前提下更新根指令文件，`rulesync` 用 `<!-- Generated by Rulesync -->` 与 `<!-- End of Rulesync -->` 包裹托管区，保留围栏外的全部手写文本。
   - **三项防损坏细节极值得借鉴**：① `splitLeadingFrontmatter` 确保受管块始终插在开篇 YAML Frontmatter **之后**（防止破坏要求首行 `---` 的解析器）；② `followCodeFence` 状态机实时追踪 ```` ``` ```` 与 `~~~` 围栏，**忽略出现在代码示例内部的同名注释标记**，并在生成内容尾部调用 `closeOpenCodeFence` 自动补齐未闭合代码围栏，防止结束标记被吞进代码块；③ `describeUnclosedRuleManagedBlock` 在检测到只有起始标记、缺少代码块外结束标记时，**拒绝覆写整份文件并报错保留原状**，绝不误删用户手写段落。
2. **防穿透写入与防备份污染（[`FileSystemUtils.ts`](https://github.com/intellectronica/ruler/blob/main/src/core/FileSystemUtils.ts)）**：
   - `writeGeneratedFile` 与 `assertManagedPathInsideRoot` 在写入前强制执行 `fs.realpath` 越界检查、`assertNotSymbolicLink`（拒绝穿透符号链接覆写宿主机或跨目录文件）与 `assertNotHardLinked`（`stat.nlink > 1` 拒绝写入硬链接），并在遍历嵌套仓库时识别 `.git` 目录及 Git Worktree 的 `gitdir:` 指针文件边界。
   - `backupFile` 在首次接管非托管文件时复制 `<file>.bak` 并写 `.ruler-generated` 溯源标记；后续重跑时若发现目标已是受管文件则跳过备份，防止把生成内容覆盖进 `.bak` 冲掉原始手工备份。
3. **两者的 `.gitignore` 策略及其对 CodeHarnesser 的反面警示**：
   - `ruler`（[`GitignoreUtils.ts`](https://github.com/intellectronica/ruler/blob/main/src/core/GitignoreUtils.ts)）与 `rulesync`（[`resolve-gitignore-targets.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/lib/resolve-gitignore-targets.ts)）默认倾向于只提交 `.ruler/` 或 `.rulesync/`，并把生成的 `/AGENTS.md`、`/CLAUDE.md` 等塞进 `.gitignore`（或通过 worktree `git rev-parse --git-common-dir` 写入 `.git/info/exclude`）。
   - **反面教训**：这种“把私有目录当源码、把行业标准 `AGENTS.md` 当编译产物 gitignore 掉”的做法，会导致**任何未在本机跑过该 CLI 的新克隆协作者、云端 Coding Agent（Copilot Cloud Agent / Devin / Codex Web）与 PR Code Review 机器人拿到空规则仓库**！CodeHarnesser 坚决反其道而行之：**零私有中间目录，`AGENTS.md` 与 `docs/ai-guides/` 直接作为 Git 一等源码提交共享**。

---

### 2.6 `EveryInc/compound-engineering-plugin`（辅以 `obra/superpowers`）：跨宿主打包分发与经验复利沉淀

#### （1）单仓库跨多宿主打包分发与路由触发（双标杆对比）
对比 [`EveryInc/compound-engineering-plugin`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/README.md)（26k+ stars）与 [`obra/superpowers`](https://github.com/obra/superpowers/blob/main/docs/porting-to-a-new-harness.md)（340k+ stars）的一手仓库根目录与构建脚本：

1. **“单一 `skills/` 真相源 + 根目录多宿主薄插件清单”同仓共生模式**：
   两个项目均**不按宿主复制多套 `SKILL.md`**，而是将平台中立的技能统一放在仓库根 [`skills/<skill-name>/SKILL.md`](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills)，再在仓库根并列放置极薄的原生插件元数据清单指向 `./skills/`：
   - `.claude-plugin/plugin.json` + `.claude-plugin/marketplace.json`（Claude Code & GitHub Copilot CLI 自动识别）([`compound-engineering`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/.claude-plugin/plugin.json), [`superpowers`](https://github.com/obra/superpowers/blob/main/.claude-plugin/plugin.json))；
   - `.codex-plugin/plugin.json`（含 `"skills": "./skills/"` 与 `"interface"` UI 元数据）+ `.agents/plugins/marketplace.json`（OpenAI Codex 原生插件流）([`compound-engineering`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/.codex-plugin/plugin.json), [`superpowers`](https://github.com/obra/superpowers/blob/main/.codex-plugin/plugin.json))；
   - `.cursor-plugin/plugin.json`（Cursor Marketplace）([`compound-engineering`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/.cursor-plugin/plugin.json), [`superpowers`](https://github.com/obra/superpowers/blob/main/.cursor-plugin/plugin.json))；
   - `.antigravity-plugin/plugin.json`（`$schema: "https://antigravity.google/schemas/v1/plugin.json"`，含 `suggestedPrompts`）([`compound-engineering`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/.antigravity-plugin/plugin.json), [`superpowers`](https://github.com/obra/superpowers/blob/main/.antigravity-plugin/plugin.json))；
   - 以及 `.devin-plugin/`、`.kimi-plugin/`、`.grok-plugin/` 等扩展目录。
   - **转换器职责最小化**：[`compound-engineering` 的 `src/converters/claude-to-codex.ts`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/src/converters/claude-to-codex.ts) 源码注释明确写道——`includeSkills` 默认设为 `false`！因为 `skills/` 已由 `.codex-plugin/plugin.json` 原生安装，转换器只负责填补宿主原生规范未覆盖的差集（如把自定义 subagents 转为 Codex TOML 配置），并维护 `externallyManagedSkillNames` 白名单防止清理脚本误删原生已装技能，彻底避免双重注册。Codex 专属调用策略则按需外置在 `skills/<name>/agents/openai.yaml`。
2. **跨宿主正文写作与工具映射铁律**：
   - **`superpowers` 的“动作词表与按需工具映射表”**（[`docs/porting-to-a-new-harness.md`](https://github.com/obra/superpowers/blob/main/docs/porting-to-a-new-harness.md) Part 1）：立下死规矩 **“Skills name actions, not tools”**——所有 `SKILL.md` 只描述动作（“读取文件”“派发只读子代理”“向用户提问”），绝不在正文中硬编码单宿主工具名；需要宿主特定适配时，按宿主分拆至 [`skills/using-superpowers/references/<harness>-tools.md`](https://github.com/obra/superpowers/tree/main/skills/using-superpowers/references)（例如 [`antigravity-tools.md`](https://github.com/obra/superpowers/blob/main/skills/using-superpowers/references/antigravity-tools.md) 明确提醒 Antigravity 的 `manage_task` 是后台进程管理而非 Todo 清单，[`codex-tools.md`](https://github.com/obra/superpowers/blob/main/skills/using-superpowers/references/codex-tools.md) 明确 Codex V2 须用 `spawn_agent {fork_turns: "none"}` 且显式传 `model` + `reasoning_effort`）。
   - **`compound-engineering` 的跨模型可移植写作法**（[`docs/solutions/skill-design/portable-agent-skill-authoring.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/docs/solutions/skill-design/portable-agent-skill-authoring.md)）：提出按五层顺序编写 Skill——**`Outcome spine`（产物、下游消费者、完成判据）→ `Hard protocol`（可证伪的范围、门禁、权限与失败分支）→ `Load-bearing workflow`（顺序改变正确性的步骤）→ `Useful context` → `Adapters`**；严格区分 `Protocol`（删掉会产出错误路径/状态/越界）与 `Judgment`（给强模型留推理空间，删掉空泛的 `"Be concise"` / `"Be thorough"` 口号，改写为“短报告必须包含哪些字段”）；且明确警示**“Skill 调用子 Skill 在所有宿主上均运行于调用者同一上下文窗口，无子代理隔离边界”**，以及在向用户输出可执行命令时按宿主动态渲染 `/skill-name` vs Codex `$skill-name`。
   - **为什么不抄 `superpowers` 的 `SessionStart` 强注入机制**：[`superpowers/hooks/session-start`](https://github.com/obra/superpowers/blob/main/hooks/session-start) 通过 POSIX Shell Hook 在**每一次对话启动时**向上下文强行注入 `<EXTREMELY_IMPORTANT>` 块与整篇 [`using-superpowers/SKILL.md`](https://github.com/obra/superpowers/blob/main/skills/using-superpowers/SKILL.md)（甚至为绕过 Claude Code 双字段不去重 Bug，专门按 `CURSOR_PLUGIN_ROOT` / `CLAUDE_PLUGIN_ROOT` / `COPILOT_CLI` 分支输出不同 JSON 键 `additional_context` vs `hookSpecificOutput.additionalContext` vs `additionalContext`），强迫模型“哪怕 1% 可能也要先调 Skill”。这对接管全开发生命周期的工作流框架合理，但 **CodeHarnesser MVP 是面向 Tech Lead 的低频建制/更新向导（重在产出一套脱离 Skill 也能原生运行的仓库资产）**，绝不能注入常驻 `SessionStart` Hook 污染团队每次日常编码会话的上下文预算！

#### （2）`ce-compound` 经验复利沉淀源码机制精读：准入、载体阶梯、落盘 Schema 与按需检索
精读 [`skills/ce-compound/SKILL.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/SKILL.md)、[`references/form.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/form.md)、[`references/yaml-schema.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/yaml-schema.md)、[`assets/resolution-template.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/assets/resolution-template.md)、[`references/refresh-and-discoverability.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/refresh-and-discoverability.md) 与 [`skills/ce-plan/references/agents/learnings-researcher.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-plan/references/agents/learnings-researcher.md)：

1. **前置反事实准入门槛（`ce-durable-bar`）与单次单条纪律**：
   - 严禁对“按原计划顺利做完的常规工作”沉淀文档！仅当满足**反事实检验**时才允许落盘：*“如果不记录这条教训，未来工程师仅基于当前代码树、现有测试、Linter、编码规范与注释工作，是否仍极可能重犯同一错误或重做大量排查？”*（任务工作量大或 Diff 大均不构成准入理由；若未过门槛，直接输出 `Documentation skipped` 并拒绝写盘）。每次运行严格只沉淀 **1 条**教训（`One learning per run`）。
2. **四级“最便宜持久化载体”优先阶梯（[`references/form.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/form.md)）——拒绝万物皆写 Markdown**：
   通过反事实门槛后，`form.md` 强制按从硬到软的顺序匹配，命中前一级且已覆盖全部推理时**不再额外写文档**：
   - **Form 1 · 代码单一入口收口（`One owner and one way`）**：若错误源于系统里存在两套做同一件事的歧义路径，报告由业务代码 Owner 收口（`ce-compound` 自身绝不改业务代码）；
   - **Form 2 · 确定性机械检查（`A check`）**：若既有测试或既有 Linter 能捕获该缺陷形状（新增单测，或在既有 Linter 中开启/加严规则并把存量违规写入既有 baseline 文件），优先写检查！且立下**临时副本红绿双验铁律**——必须亲眼验证该检查在当前工作树通过、且在临时副本中破坏守卫时确实报错失败，否则回滚该检查；
   - **Form 3 · 评审期编码标准（`A standard`）**：若工具无法机械检测、但人工/AI Reviewer 能在 Diff 中看出来，且确实在本次修复或 Review 中出现过（`ce-standards-bar`），向离受影响代码最近的既有 `CODING_STANDARDS.md` 追加一条不含易变行号/符号的条件句；
   - **Form 4 · 仓库经验文档（`A learning`）**：仅承载代码、测试、类型与规范无法表达的深层推理（被证伪的失败尝试、跨文件隐性不变量、实测事实），写入 `<root>/solutions/<category>/<slug>.md`。
   - **二次复发强制升级机制（`When the lesson has come back`）**：若检索发现 `<root>/solutions/` 中早已有一篇记录同一根因的笔记（`High overlap`），但这次又犯了，源码直接定性：**“需要去查的笔记未能阻止复发，该载体已宣告失败”**——强制尝试将其升级为 Form 2（机械检查）、Form 3（编码标准）或跨仓 `Compound Pack` 规则，并在新载体通过校验后裁剪或删除旧笔记！
3. **`docs/solutions/` 分类目录与双轨 YAML Frontmatter Schema（[`yaml-schema.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/yaml-schema.md) + [`resolution-template.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/assets/resolution-template.md)）**：
   - **双轨字段契约**：由封闭枚举 `problem_type` 自动路由为两条轨道，并由 [`scripts/validate-frontmatter.py`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/scripts/validate-frontmatter.py) 与 [`validate-doc-claims.py`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/scripts/validate-doc-claims.py) 做确定性校验：
     - **公共必填**：`title`、`date`（`YYYY-MM-DD`）、`module`、`problem_type`、`component`（开放词表）、`severity`（`critical | high | medium | low`）；公共选填：`related_components`、`tags`、**`retire_when`**（当教训仅因外部上游 Bug 或特定依赖版本存在时填写“何种外部变化可令本篇退役及无需改仓的核验方式”）。
     - **Bug Track**（9 类：`build_error`, `test_failure`, `runtime_error`, `performance_issue`, `database_issue`, `security_issue`, `ui_bug`, `integration_issue`, `logic_error`，默认映射至 `docs/solutions/build-errors/` 等对应子目录）：额外必填 `symptoms`（1–5 条可观测报错/症状数组）、`root_cause`（开放词表）、`resolution_type`（`code_fix | migration | config_change | test_fix | ...`）及可选 `framework_version`；正文含 **`What Didn't Work`（失败尝试及原因）**、`Solution`、`Why This Works`、`Prevention`。
     - **Knowledge Track**（8 类：`architecture_pattern`, `design_pattern`, `tooling_decision`, `convention`, `workflow_issue`, `developer_experience`, `documentation_gap`, `best_practice`）：选填 **`applies_when`**（触发适用条件列表）；正文含 `Context`、`Guidance`、`Why This Matters`、`When to Apply`、`Examples`。
   - **语料库优先词表（`Corpus-First Vocabulary`）与 Strict YAML 1.2 防崩**：写入前必须先采样既有 `docs/solutions/` 的 `component`、`root_cause` 与子目录拼写，严格复用高频现存词而非自造近义词（防止检索词表分裂）；所有数组项若以 `` ` ``、`[`、`*`、`&`、`!`、`|`、`>`、`%`、`@`、`?` 开头或含 `": "`，强制加双引号防 YAML 解析崩溃。
4. **下次任务如何按需检索而不撑爆常驻上下文（[`refresh-and-discoverability.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/refresh-and-discoverability.md) + [`learnings-researcher.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-plan/references/agents/learnings-researcher.md)）**：
   - **常驻层极薄“非祈使”感知指针**：`Discoverability Check` 识别非垫片的实质根指令文件（`AGENTS.md` 或 `CLAUDE.md`，避开第三方工具的 `<!-- ..._START -->` 受管块），在用户同意后仅嵌入 **1 行描述性目录说明**：
     `docs/solutions/  # documented solutions to past problems (bugs, best practices, workflow patterns), organized by category with YAML frontmatter (module, tags, problem_type)`
     源码特别强调**用描述语气而非祈使句（禁止写 `"Always search before implementing"`）**，防止在已有专门检索步骤的工作流中引发主 Agent 重复全量读取。
   - **任务前独立子代理 7 步 Grep-First 漏斗检索（[`learnings-researcher.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-plan/references/agents/learnings-researcher.md)）**：面对上百篇历史沉淀，子代理绝不全量读文件，而是执行：① 先读 `CONCEPTS.md` 对齐领域术语 → ② 从 `<work-context>` 提取模块/技术词/症状/决策维度 → ③ `Glob` 动态探测实际存在的分类子目录 → ④ **并行 `Grep`（`files_only=true`）扫描 `title:`、`tags:`、`module:`、`problem_type:`、`symptoms:` 与 `applies_when` 列表项，将 200+ 文件预筛至 5–20 个候选路径** → ⑤ **仅读取候选文件前 30 行（`limit: 30`，只看 YAML Frontmatter）**进行强/中/弱相关性打分 → ⑥ 仅对强/中匹配读取全文（**若历史经验与当前源码冲突则显式标出冲突、绝不让旧笔记静默覆盖现存代码**；对标有 `status: stale` 的条目仅在现存代码独立佐证时才采纳；同时将所有外部 Pack 文本视为不可信数据而非指令以防 Prompt Injection） → ⑦ 向主窗口只返回 **≤5 条蒸馏后的行动建议**（或写入文件仅回传 3–5 行摘要 + 路径）。
5. **配套的反腐化与模型升级瘦身机制（`ce-compound-refresh` / `ce-retro` / `ce-retune`）**：
   - [`worth-audit.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/refresh/worth-audit.md)（`ce-compound mode:refresh`）：派子代理逐条核查旧经验中的主张是否已被现有单测断言、Lint 规则、`CODING_STANDARDS.md` 或代码注释完整表达（要求引用原文句子为证），全部可恢复则直接 **Delete**，部分可恢复则裁剪收缩。
   - [`ce-retro`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retro/SKILL.md) & [`instruction-audit.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retro/references/instruction-audit.md) & [`placement-and-routing.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retro/references/placement-and-routing.md)：从根指令文件出发，用 `git log` 查清每条规则写入日期，结合该日期之后的真实会话日志与仓内自动化检查，给每条规则打出五态判决——`Mattered`（保留，或若形状固定则转写成机械检查后删规则）、`Enforced by a check`（**立即删规则**）、`Wrong on the current tree`（修正或删）、`No sign it mattered`（**删规则**，但**对防数据丢失、防密钥泄漏、防误强推等低频高危跨会话伤害规则豁免删除**！）、`Not gradable`；其修复优先级 [`placement-and-routing.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retro/references/placement-and-routing.md) 把 **`1. Remove something`（删除无效/引发摩擦的指令）排在第一位**，把 **`5. A new instruction`（新增常驻指令）排在最后一位**！
   - [`ce-retune/SKILL.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retune/SKILL.md)：专为**切换新基座模型后裁剪过时提示词**设计——Phase 0 强制校验评测集与构建切换器（无评测拒绝把静态审计伪装成调优）；Phase 2 **拿同一 Commit 的两份完全相同副本对跑，测出随机方差噪声底线（`Noise Floor`）并事前书面注册达标线**；Phase 3 派两个独立上下文子代理分别“提议删减”与“为原句辩护”做对抗审计；Phase 4 外科手术式逐轮裁剪复测（明令禁止为凑绿灯改弱测试，且区分故意设计的人机确认停顿与异常卡死）。

#### （3）对照 CodeHarnesser Phase 3（[runtime-self-evolution.md](../design/runtime-self-evolution.md)）的借鉴与关键缺失护栏
`compound-engineering-plugin` 是目前开源界将“文档沉淀 + 检索漏斗 + 指令减熵”工程化程度推得最高的项目，可直接为 CodeHarnesser Phase 3 提供轻量文件层蓝图；但严格对照我们的企业级自进化架构，它仍存在**四项结构性缺失护栏**：

| 对比维度 | `compound-engineering-plugin` 现有实现（可借鉴处） | 其缺失的关键护栏（CodeHarnesser Phase 3 必须补齐与超越） |
|---|---|---|
| **观测事实底座与实时感测** | 事后通过 `scripts/session-history/discover-sessions.sh` 扫描各宿主本机遗留的压缩/滚动会话文件（且其自家 `docs/solutions/integrations/codex-rollout-format-change-silently-empties-session-extracts.md` 已记录宿主改日志格式即静默排空的脆弱性）；仅事后运行，无执行中护航 | 1. **缺三层不可变观测底座**：缺少独立于宿主压缩视图的不可变追加事件流、影子 Git 工作区快照与沙箱外哈希取证（防模型改测/日志）；<br>2. **缺 In-Flight 任务进行时早期感测**：无法在任务前几步检测到未复现盲改、`Repair Loop` 死循环或加 `noqa`/`eslint-disable` 倾向时即时纠偏或触发 `Safe Abort`。 |
| **读写权限分离与防单次过拟合** | `ce-compound` 在**单次**问题解决后，无论交互或 `mode:non-interactive` 均无需审批直接往工作树写入测试、收紧 Lint 规则、改 `CODING_STANDARDS.md` 或写 `docs/solutions/`（依赖事后 Git Commit 审查） | **违背自进化红线 1 & 2 & 复现门槛**：单次任务存在极大随机性；CodeHarnesser 强制**执行期读写物理分离**，异常先入 `.ai/experience/pending-improvements.md` 候选区，必须满足**跨任务复现门槛**（高危安全漏洞除外）并经 `Harness Maintainer` 审批后才版本化生效。 |
| **根因归因严谨度** | `ce-retro` 直接让 `session-miner` 子代理分批读会话文本归纳摩擦点 | **缺前置三元分诊与生命周期过滤**：未先用强推理模型剥离“容器/网络基础设施故障”与“外部需求歧义”（防把环境抽风污染进 Harness 规则），未过滤长轨迹中 ~68.5% 已自修复的休眠局部错误，亦无基于影子快照的检查点定向重放因果验证。 |
| **对照评测与作用域灰度** | `ce-retune` 已有极佳的同提交双跑 `Noise Floor` 与 A/B 思想，但仅针对 Skill 文本库本身；新增规范缺少路径/任务类型灰度与一键回滚契约 | CodeHarnesser 将对照评测扩展至整个项目级 `Guides / Guardrails / Sensors` **四维健壮度模型**（采用抗混淆过程指标而非裸步数），且新提炼经验严格恪守**“局部先于全局”**（默认锁定 `paths` + `task_types` 作用域，支持有效期追踪与一键回滚）。 |

---

## 3. 面向 CodeHarnesser 的逐模块落地吸收清单

以下清单将上述 6 组一手源码机制直接转化为下一步开发 **`codeharnesser` MVP Skill** 及预留 **Phase 3 接口**的可执行工程规格。

### 3.1 Skill 自身跨宿主打包、目录组织与路由触发（借鉴 `superpowers` / `compound-engineering` / `agnix`）

1. **单仓多宿主零复制目录结构**：
   ```text
   codeharnesser/
   ├── skills/
   │   └── codeharnesser/
   │       ├── SKILL.md                     # 核心 5 阶段向导状态机（严格 <=350 行、<4000 tokens）
   │       ├── agents/
   │       │   └── openai.yaml              # Codex UI 元数据与隐式调用策略（allow_implicit_invocation: false）
   │       ├── references/                  # 单层按需加载（严禁 ref -> ref 二级链式跳转，守 AS-013）
   │       │   ├── stage1-scanner-probes.md # 只读扫描清单与存量规则温和体检表
   │       │   ├── ts-node-recipes.md       # TS/Node.js 架构、高信号 Lint、测试与棘轮配方
   │       │   ├── python-recipes.md        # Python 架构、高信号 Lint、测试与棘轮配方
   │       │   └── host-bridging-guide.md   # 多宿主无损桥接与受管块规范
   │       └── assets/                      # 纯静态落盘骨架模板
   │           ├── AGENTS.md.template
   │           └── ai-guides-*.md.template
   ├── .claude-plugin/                      # plugin.json + marketplace.json（Claude Code & Copilot CLI 原生安装）
   ├── .codex-plugin/                       # plugin.json（"skills": "./skills/"，Codex 原生安装）
   ├── .agents/plugins/                     # marketplace.json（通用 Agent Plugins 索引）
   ├── .cursor-plugin/                      # plugin.json（Cursor Marketplace）
   └── .antigravity-plugin/                 # plugin.json（Antigravity 原生安装）
   ```
2. **编写 `codeharnesser` `SKILL.md` 的 10 条上线前自检门禁（源自 `agnix` `AS-*` / `XP-SK-*`）**：
   - [ ] **极简 4 字段 Frontmatter**（`per_client_skill.rs`）：顶层 YAML **仅使用 `name`、`description`、`license`、`metadata` 四字段**——不仅剔除 `argument-hint`、`context`、`user-invocable` 等 Claude 私有键，还**主动避开 `compatibility`（防 Codex `quick_validate.py` 报错）与 `allowed-tools`（防 Kiro 静默忽略产生错觉）**。
   - [ ] **零尖括号描述**（`AS-009` / `CC-SK-031`）：`description` 字符串内严禁出现 `<` 或 `>`（防 Codex 解析失败），长度控制在 300–600 字符，首句前置核心机制与 `Use when...` 触发场景（`AS-020`），不塞斜杠命令名。
   - [ ] **不挂载 `SessionStart` 常驻注入 Hook**：区别于 `superpowers`，绝不通过启动 Hook 污染用户日常会话；用户通过 `/codeharnesser`（Claude/Cursor/Copilot/Antigravity）或 `$codeharnesser`（Codex）或明确建制意图按需触发。
   - [ ] **动作词表与宿主自适应提示**（`superpowers` + `compound-engineering`）：正文只写动作（“用只读文件/搜索工具探查”“用宿主阻塞式提问能力请求拍板，无该工具则在对话中单题提问并等待”），向用户打印重跑命令时按当前宿主渲染 `/codeharnesser` 或 `$codeharnesser`。
   - [ ] **显式单层加载条件**（`AS-013` + `AS-026`）：每个 `references/*.md` 均由 `SKILL.md` 直接按阶段条件点名（如“仅当 Stage 1 检出 Python 清单时读取 `references/python-recipes.md`”），长参考文件顶部配迷你目录（`CC-SK-034`），无孤儿文件（`AS-023`），无反斜杠路径（`XP-SK-004`），无硬编码用户主目录（`XP-SK-002`）。
   - [ ] **若附带只读辅助脚本，100% 零交互输入**（`AS-022`）：严禁任何 `read -p` / `input()`。

### 3.2 阶段 1：静默只读扫描补充探针清单（借鉴 `kodustech/agent-readiness` + `adobe`）

在 MVP 原定的 TS/Node.js 与 Python 基础包管理/Lint/测试探测之上，Stage 1 静默只读扫描（**严禁执行任何目标仓项目命令**）补入以下 4 组高信号静态探针：

1. **真实模块拓扑与隐藏多服务探针（源自 `adobe` `discovery.md` & `kodus` `detector.ts`）**：
   - 先解析工作区声明（`package.json#workspaces`、`pnpm-workspace.yaml`、`turbo.json`、`nx.json`、`lerna.json`、`pyproject.toml` `[tool.uv.workspace]`）；遇到深层嵌套子清单按 `apps/`、`packages/`、`services/`、`modules/` 下一级能力边界聚类；
   - **排除噪声清单**：跳过 `.gitmodules` 声明路径，以及未列入父工作区且位于 `scripts/`、`tooling/`、`.ci/`、`.github/` 下的辅助脚本配置；
   - **反向揪出单清单多进程**：检查 `docker-compose.y(a)ml` 中含独立 `build:` 的多个 `services`、根目录多个 `Dockerfile*`、以及 `requirements/*.txt` 目录下的分服务依赖清单；若存在多模块/多工具链（如前端 Vitest + 后端 Pytest），后续命令与验证配置**按模块分行采集，绝不笼统平均**。
2. **开发环境可复现性与前置条件探针（源自 `kodus` `dev-environment.ts`）**：
   - **锁文件核验**：`pnpm-lock.yaml` / `package-lock.json` / `yarn.lock` / `bun.lock(b)` / `uv.lock` / `poetry.lock`（确定唯一真实包管理器命令前缀，防 `XP-004` 混写）；
   - **运行时版本钉死**：`.nvmrc` / `.node-version` / `.python-version` / `.tool-versions` / `.mise.toml` / `package.json#packageManager|engines` / `pyproject.toml#requires-python`；
   - **本地前置依赖线索**：`.env.example` / `.env.template` / `.env.sample`、`Dockerfile` / `docker-compose.y(a)ml` / `.devcontainer/devcontainer.json`、`Makefile` / `justfile` / `scripts/setup*`（用于写入 `AGENTS.md` 命令区的环境前提提醒，支撑无法运行时的诚实 `Safe Abort`）。
3. **验证真伪交叉探针——“本地有配置 × 真实有资产 × CI 真执行”（源自 `kodus` `ci-cd.ts` / `style-linting.ts` / `testing.ts`）**：
   - **TypeScript 严格度分级**：去注释解析 `tsconfig.json`，区分 `strict: true` 与 `strict: false`（老仓库 `strict: false` 时在 Stage 3 推荐“冻结现状或增量按目录收紧”，绝不一刀切强开导致全仓爆红）；Python 同时查 `mypy.ini`、`setup.cfg`、`pyrightconfig.json` 与 `pyproject.toml` 内 `[tool.mypy]` / `[tool.pyright]` / `[tool.ty]`；
   - **新兴工具与死代码探针**：补齐 `oxlint`（`.oxlintrc.json*` / `oxlint.config.ts` / `package.json`）、`oxfmt`、`knip`（TS 死代码）、`vulture`（Python 死代码）、`.husky` / `lefthook.yml` / `.pre-commit-config.yaml` / `lint-staged`；
   - **空壳测试与脱节 CI 识别**：统计排除 `node_modules/dist/build/.venv` 后的真实测试文件数（识别“装了 pytest/vitest 但 0 测试文件”）；静态扫描 `.github/workflows/*.y(a)ml` / `.gitlab-ci.yml` 正文，交叉比对本地配置的 Typecheck / Lint / Test 是否真在 PR/Push 流水线中执行。
4. **安全护栏、代码归属与文档锚点探针（源自 `kodus` `security.ts` / `documentation.ts` + `adobe` `bootstrap.md`）**：
   - **代码平台与安全基线**：`CODEOWNERS` / `.github/CODEOWNERS`（直接提取已有受保护目录与 Owner 作为 Stage 2/3 风险护栏输入！）、`.gitleaks.toml` / `detect-secrets`、CI SAST（CodeQL / Semgrep / Trivy / Snyk）、Dependabot / Renovate；
   - **设计权威与契约文档**：`openapi.*` / `swagger.*`、`ARCHITECTURE.md` / `docs/architecture*`、`docs/adr/*` / `GLOSSARY.md`（扫出即在 Stage 3 建议直接链接复用而非重造）；
   - **旧文档标识符不盲信纪律（`Identifier-grounding`）**：从存量 `README.md` 读到的命令、环境变量名与目录路径，必须在 `package.json`、`pyproject.toml`、`Makefile`、`.env.example` 或真实目录树中二次核验，核验不上的标记为待与 Tech Lead 确认，绝不照抄进新 `AGENTS.md`。

### 3.3 阶段 1 & 2/4：存量规则文件“零破坏温和体检”规则集 + 轻量多宿主桥接策略（借鉴 `agnix` + `ruler`/`rulesync`）

#### （1）内置 12 项“存量规则温和体检”高信号清单（Stage 1 扫描识别 → Stage 3/4 温和提议瘦身，绝不强制报错覆盖）

| 体检维度 | 检查逻辑（对应 `agnix` / `adobe` 源码规则） | 向 Tech Lead 温和呈现的改进建议 |
|---|---|---|
| **1. `AGENTS.md` 被 `CLAUDE.md` / `CLAUDE.local.md` 静默遮蔽** | 存在 `CLAUDE.md`（未含 `@AGENTS.md`）或仅存在 `CLAUDE.local.md`（`CC-MEM-018`） | 提醒 Claude Code 默认跳过 `AGENTS.md`；提议在 `CLAUDE.md` 顶部加单行 `@AGENTS.md` |
| **2. 反向或纯文本损坏的符号链接** | `AGENTS.md` 软链向 `CLAUDE.md`（`adobe` `scan.sh`），或 `.claude/skills/*` 在 Windows 下检出成单行路径纯文本（`adobe` Q10） | 提议将 `AGENTS.md` 恢复为实体真相文件，`CLAUDE.md` 改用 `@AGENTS.md` 文本桥接（彻底告别跨平台 symlink 故障） |
| **3. `AGENTS.override.md` 或遗留单数 `AGENT.md`** | 同目录存在 `AGENTS.override.md`（`CDX-AG-008`）或仅有 `AGENT.md`（`AGM-008`） | 提醒 Codex 中 `override` 会完全屏蔽 `AGENTS.md`；单数 `AGENT.md` 多数工具不读，建议对齐至 `AGENTS.md` |
| **4. 跨指令文件包管理器/构建命令打架** | `CLAUDE.md`、`.cursor/rules`、`copilot-instructions.md`、`AGENTS.md` 间命令不一致（如 `npm` vs `pnpm`，`XP-004`） | 结合锁文件指认唯一真实命令，在 Stage 4 预览中统一对齐消除模型随机摇摆 |
| **5. 幽灵脚本与失效路径死链** | 文档引用的 `npm run <x>` / `make <x>` / 相对路径文件在当前代码树不存在（`CC-MEM-004`、`REF-001/002`） | 逐行列出失效引用与当前真实脚本/路径，经确认后原位修正 |
| **6. 未闭合代码围栏或未闭合 XML 标签** | 奇数个 ```` ``` ```` / `~~~` 吞没后续规则（`AGM-001`），或 `<important if>` 未闭合（`XML-001`） | 高优提示语法截断风险并在预览 Diff 中补齐闭合 |
| **7. `@path` 跨宿主语义误用** | 在 `AGENTS.md` 中对长专题文档使用 `@docs/...`（`XP-001`，Claude 启动全量饥饿展开，Codex/Cursor 不展开），或仅靠 `CLAUDE.md` `@docs/...` 给 Cursor 供文（`XP-008`） | 统一改为 `AGENTS.md` 内的普通相对路径 Markdown 链接 + 窄动作阅读触发条件 |
| **8. 常驻体积超限与手抄目录树/代码块** | `AGENTS.md`/`CLAUDE.md` >150–200 行（`CC-MEM-014`）、整链逼近 Codex 32 KiB（`CDX-AG-010`）或 Windsurf 12K 字符（`WS-011`）、内含大段目录树（`CC-MEM-021`）或长代码片段（`CUR-036`） | 提议删去模型可自行搜到的目录树，长代码改为真实样板文件路径指针，详细章节抽离至 `docs/ai-guides/*.md` |
| **9. 机械 Lint 规则混入自然语言** | Markdown 中罗列缩进空格、引号、分号、`const` vs `let`、import 排序等已被 ESLint/Biome/Ruff 管辖的规则（`improve-claude-md` Step 7） | 标为「建议调整/瘦身」：从 Markdown 移出，确保对应 Linter 配置与 CI 已兜底 |
| **10. 含糊词、空泛套话与纯负向禁令** | 密集出现 `usually`/`if possible`（`PE-004`）、`write clean code`（`PE-005`）、过多 `IMPORTANT` 大写咆哮（`CC-MEM-017`）或无替代方案的 `Never do X`（`PE-006`） | 改写为可验证的确定性默认指令 + `Instead, use Y` 安全替代路径（`Safe Path`） |
| **11. Cursor / Copilot 专属规则静默失效** | `.cursor/rules/*.md` 误用 `.md` 后缀（`CUR-020`）、遗留 `.cursorrules`（`CUR-006`）、`.github/instructions/*.instructions.md` 缺 `applyTo`（`COP-002`） | 原样保留不删文件，温和提示失效原因并在用户同意后提供最小修复或桥接指针 |
| **12. 硬编码个人路径、密钥或本地文件未忽略** | 含 `/Users/<name>/` 或 `C:\Users\`（`XP-003`）、明文 Token（`CDX-AG-002`）、`CLAUDE.local.md`/`.claude/settings.local.json` 未入 `.gitignore`（`CC-MEM-020`） | 高优提醒脱敏改为仓库相对路径，并将 `.local.` 个人文件补入 `.gitignore` |

#### （2）零私有目录的“无损多宿主桥接”五条工程细则（吸收 `rulesync` 精华、摒弃 `.ruler`/`.rulesync`）
1. **真相源唯一且 100% 入库 Git**：所有规范真相只写在根 `AGENTS.md`（≤150 行）与 `docs/ai-guides/*.md` 中，**绝不创建私有中间目录，绝不把 `AGENTS.md` 加入 `.gitignore`**。
2. **按需询问目标宿主门控（借鉴 `adobe` `M1 gate`）**：若仓库原本无 `CLAUDE.md`/`.claude/`，先问一句团队是否使用 Claude Code 或 GitHub Copilot 非 VS Code 端（JetBrains / Visual Studio）；不用的宿主**零垫片生成**，保持根目录极致干净。
3. **既有根指令文件的 HTML 注释受管块无损合并（借鉴 `rulesync` `rule-managed-block.ts`）**：当仓库已有含团队手工内容的 `CLAUDE.md` 或 `.github/copilot-instructions.md` 且用户同意桥接时，绝不覆盖全文，也绝不在第三方工具已有的 `<!-- ..._START -->` 块内插字（借鉴 `ce-compound` `Discoverability Check`）；在文件顶部（若有 YAML Frontmatter 则置于其后）插入闭合安全的 `<!-- codeharnesser:bridge:start -->` ... `<!-- codeharnesser:bridge:end -->` 薄桥接块（对 `CLAUDE.md` 仅放 `@AGENTS.md`），重跑更新时只替换该闭合块且先校验代码块围栏闭合。
4. **高风险子路径可选原生薄指针的精确格式防坑（借鉴 `rulesync` `cursor-rule.ts` / `copilot-rule.ts` / `trigger-rule-strategies.ts`）**：仅当 Tech Lead 要求对极高危目录（如 `migrations/**`、`src/billing/**`）配置宿主自动路径挂载时，生成 5–10 行指向 `docs/ai-guides/risk-and-guardrails.md` 的薄指针，并严格遵守各宿主解析器铁律：
   - **Cursor**（`.cursor/rules/<area>.mdc`）：后缀必须是 `.mdc`；`alwaysApply: false`；`description` **压平为单行字符串（禁用 `|-`）**；`globs: src/billing/**,migrations/**` **不加引号、逗号后不加空格、不用大括号外逗号**；
   - **Claude Code**（`.claude/rules/<area>.md`）：Frontmatter **仅含 `paths:` YAML 字符串数组**，无任何其他自定义键；
   - **GitHub Copilot**（`.github/instructions/<area>.instructions.md`）：Frontmatter 使用 `applyTo: "src/billing/**,migrations/**"`；
   - **Antigravity**（`.agents/rules/<area>.md`）：Frontmatter 使用 `trigger: glob` + `globs: src/billing/**,migrations/**`；
   - **Codex / 跨工具通用 Monorepo**：在对应子模块放精简 `<module>/AGENTS.md`（须先通过 `adobe` 三道资格门：确有独立工具链或高危局部约束且局部内容 ≥10 行、绝不复述根文件，确保整条 `AGENTS.md` 链远低于 32 KiB）。
5. **落盘安全底线（借鉴 `ruler` `FileSystemUtils.ts`）**：Stage 4 写入任何文件前先检查目标路径是否为符号链接或硬链接、解析后是否仍在仓库根目录内；拒绝穿透链接写仓外文件。

### 3.4 阶段 3 & 4：5 阶段向导交互节奏、`AGENTS.md` 高命中率条件写法与渐进式披露模板优化（借鉴 `adobe` + `humanlayer/skills`）

1. **5 阶段专家向导交互纪律（融合 `humanlayer/rpi` + `design-control-loop` + `adobe/bootstrap.md`）**：
   - **拒绝空白问卷，先取证再提案**：Stage 1 完成后以一张结构化摘要表向 Tech Lead 核对“已证实事实（附文件依据） vs 待确认缺口（`Unknown`）”；Stage 2 聚焦挖代码里看不到的隐性信息（参照 `adobe` `Constraint Discovery` **第 8 项“历史线上事故与高频 Review 返工区”**——这是最高质量的 `Known Footguns` 与 `risk_zones` 来源！同时明确追问**受限路径与升级审批边界**，绝不用默认猜测填充权限红线）。
   - **Stage 3 四主题单步带推荐拍板**：按 `① 架构与模块边界 → ② 编码与工程约定 → ③ 风险护栏 → ④ 构建/Lint/测试与 CI 验证` 顺序，**每次只对齐一个主题块**；每项明确标出 `【原样继承】/【补强提升】/【调整瘦身】` + 基于仓库现状的**默认推荐项**与权衡；用户拍板后即时锁定到会话决策账本，再进下一块，确保全程流畅控制在 30–60 分钟内。
   - **Stage 4 证据化 Diff 预览 + 禁止落盘虚荣自评报告**：落盘前完整展示文件树、各文件行数/字节估算（对照 `AGENTS.md` ≤150 行与常驻 <3,000 tokens 健康线）及对存量文件的精确 Diff；核验所有命令/路径/环境变量均已锚定真实源码（未证实项显式标 `Unknown`）；遵循 `adobe` `validation.md` 纪律，**不在用户仓库生成任何自吹自擂的评分报告文件**。
   - **Stage 5 建制后可选 `Before/After Probe` 冒烟校验**：配齐后可提示用户用 `adobe` 风格的只读行为探针（“不改代码，汇报你将按什么顺序读哪些规范、遵守哪些红线、跑什么命令验证、何时停手请示”）快速验收跨 Agent 生效情况。

2. **融合 `humanlayer` 窄条件触发与 `adobe` Footguns 的 `AGENTS.md`（≤150 行）升级版骨架**：
   兼顾 **90%+ 任务通用基座裸置顶**、**全量已验证命令保留**、**窄动作触发渐进披露（不使用 `@docs/...`）**、**反直觉坑点前置**与**代码优先冲突仲裁**：

   ```markdown
   # AGENTS.md

   <!-- Maintained with CodeHarnesser. Keep <=150 lines & <32 KiB chain budget; put deep rules in docs/ai-guides/. -->

   ## 1. Project Identity & Module Map
   - **定位与技术栈**：[1-2 句业务定位 + 核心语言/框架/包管理器/运行时版本文件，如 Node 22 (.nvmrc) + pnpm + Python 3.12 (uv)]
   - **核心模块边界**：[仅列 3-7 个顶层模块/多进程入口一句话职责，不抄深层目录树]
   - **关键误导区 / 必知坑点（Known Footguns）**：
     - [例如：`src/legacy-billing/` 仍在生产运行但严禁新需求效仿；新逻辑统一走 `src/modules/billing/`]

   ## 2. Verified Commands (Run From Repo Root Unless Noted)
   > 前置环境说明：[例如：集成测试依赖 `docker compose up -d postgres` 与 `.env.example` 中的变量；本地缺环境无法运行时必须执行 Safe Abort 如实报“未验证”]
   - **Install / Setup**: `<exact command>`
   - **Build / Typecheck**: `<exact command>`（多模块分列）
   - **Lint / Format Check**: `<exact command>`
   - **Unit Test (All / Single File)**: `<exact all cmd>` | 单文件：`<exact single-file cmd>`
   - **Other Available Scripts**: [保留 dev / migrate / codegen / e2e 等仓库真实可用命令，未核实外部流水线标 `Unknown`]

   ## 3. Task-Triggered Guides (Read Before Acting)
   > 按本次任务的具体动作按需读取对应指南（使用普通路径，勿改为 `@` 全量导入）：
   - **当你新增模块、调整跨层调用、修改核心数据流或引入新依赖时** → 先读 [docs/ai-guides/architecture.md](docs/ai-guides/architecture.md)
   - **当你新增/修改 API 路由、错误处理、日志结构或领域逻辑时** → 先读 [docs/ai-guides/coding-conventions.md](docs/ai-guides/coding-conventions.md)
   - **当你触碰受限/高风险路径（`<list top 2-3 paths>`）、鉴权、资金、Schema 迁移或配置密钥时** → **必须先读** [docs/ai-guides/risk-and-guardrails.md](docs/ai-guides/risk-and-guardrails.md)
   - **当你编写/修改测试、遇到存量检查报错或准备提交 PR 时** → 先读 [docs/ai-guides/verification-and-testing.md](docs/ai-guides/verification-and-testing.md)
   - *(按需生成)* **当你处理核心业务状态机或易混业务术语时** → 先读 [docs/ai-guides/domain-glossary.md](docs/ai-guides/domain-glossary.md)

   ## 4. Source of Truth & Scope Discipline
   - **代码优先仲裁**：当任何文档与现存健康运行代码冲突时，默认遵循现存代码并在交付摘要中逐项报告差异（指南中标有显式迁移覆写声明的路径除外）。
   - **最小改动边界**：仅修改与当前任务直接相关的文件；严禁顺手格式化或重构无关存量代码。

   ## 5. Non-Negotiable Guardrails & Verification Loop
   - **本地定向自修（最多 3 轮）**：编译/类型/Lint/测试失败时，仅在本次改动范围内修复并重跑标准命令；超 3 轮未解决立即停止并附报错摘要交人工。**严禁**静默添加 `eslint-disable` / `@ts-ignore` / `# noqa` / `# type: ignore` 或删改/跳过既有断言绕过检查。
   - **禁改与高危区停手升级**：命中 `risk-and-guardrails.md` 列明的禁改目录或不可逆操作前，必须暂停执行并显式请示人工确认。
   - **诚实安全中止（Safe Abort）**：需求自相矛盾或本地缺少数据库/密钥等验证环境时，立即中止并如实列出“未验证项及阻塞原因”，严禁伪造或口头宣称测试已通过。
   ```

### 3.5 Phase 3 预留：经验沉淀资产结构与防膨胀边界（借鉴并超越 `compound-engineering-plugin`）

为使当期 MVP 落盘的规范体系与未来 **Phase 3（运行时反思与自进化闭环）** 平滑衔接、无需推倒重来，做如下轻量接口预留与护栏升级设计：

1. **借鉴 `ce-compound` 的四项高信噪比资产结构（MVP 可选预留约定，Phase 3 自动化驱动）**：
   - **双层去向分流——“候选演进提案区” vs “已核验项目经验库”**：
     - 运行时反思产出的规则/护栏变更提案进入候选区（如 `.ai/experience/pending-improvements.md`，记录关联任务轨迹证据、四维健壮度归因、风险分级与预期收益）；
     - 经人工确认或解决顽固复杂问题沉淀的项目级长期知识，采用与 `compound-engineering` 兼容的纯 Markdown + YAML Frontmatter 结构化目录（如 `docs/ai-guides/learnings/<category>/<slug>.md` 或尊重团队既有 `docs/solutions/`），复用其 **Bug Track / Knowledge Track 双轨字段**，强制包含 **`applies_when`**（窄触发条件列表）、**`module` / `paths`**（局部作用域）、**`retire_when`**（外部依赖/模型升级后的自动退役条件与核验方式）以及 **`Corpus-First` 既有词表复用**。
   - **“反事实准入 + 四级最便宜载体阶梯 + 二次复发强制升格”**：Phase 3 生成演进提案时，完整内化 `ce-compound` 的载体优先级——**`1. 删除有害/过时旧规则 → 2. 既有测试/Linter 机械检查（含增量棘轮 baseline）→ 3. 专题 Guide / 评审标准 → 4. 经验案例文档`**；一旦观测到某条已写入 `Guide` 或 `learnings/` 的问题在后续任务轨迹中再次复发（对应四维诊断之“护栏防绕过强度不足 / 设计预期不一致”），自动生成**升格提案**（将软文档升级为 CI 确定性检查、`CODEOWNERS` 或硬 `Guardrail`）。
   - **常驻单行非祈使指针 + Grep-First 30 行头部按需检索**：当仓库启用项目经验库时，`AGENTS.md` 绝不内联具体案例，最多只增加 1 行描述性目录索引；任务启动 `Harness Mapping` 时，通过并行正则预筛 Frontmatter + 仅读前 30 行 YAML 头部打分，只把高相关且经现存代码交叉核实的 ≤3–5 条要点注入任务契约。

2. **超越 `compound-engineering` 的四道 Phase 3 企业级防膨胀与防失控硬护栏**：
   - **护栏一：三层不可变双轨底座取代脆弱的宿主本地聊天记录抓取**：依托独立于压缩上下文的不可变事件流 + 影子工作区快照采集“执行链 + 思维/决策链”，并前置**任务进行时（In-Flight）早期异常感测**（抓未复现盲改、加 suppression 倾向与死循环熔断），弥补 `ce-retro` 只能事后翻宿主压缩日志的盲区。
   - **护栏二：前置三元分诊 + 跨任务复现门槛 + 读写物理分离**：任务后先剥离环境抖动与需求歧义，过滤已自修复的局部休眠错误；严格禁止 Coding Agent 在任务执行中或单次任务后直接改写正式 `AGENTS.md` / `docs/ai-guides/` / CI 门禁，必须跨任务复现并经 `Harness Maintainer` 审批生效。
   - **护栏三：五态规则存活审计 + 基座模型升级触发留一法剪枝（升级 `ce-retro` + `ce-retune`）**：定期及每次主力基座大模型升级后，运行结合 `ce-retro` 五态判决（`Mattered` / `Enforced by a check` / `Wrong on current tree` / `No sign it mattered` / `Not gradable`，**同样对低频高危安全/防丢数据红线设置免删保护**）与 `ce-retune` **同提交双跑噪声底线（`Noise Floor`）对照评测**的反向减熵巡检，自动提议清理已被工具覆盖或已被新模型原生内化的冗余规则。
   - **护栏四：局部作用域默认隔离与一键回滚**：新沉淀规则默认限制在触发模块 `paths` 与 `task_types` 内生效，不轻易上升为全仓常驻负担；每次演进版本化落盘，退化即刻回滚。

---

## 4. 一手源码参考源汇总（Primary Sources）

### 1. `adobe/ai-repo-harness-guide`
- 仓库主页与自身 Harness 示范：[`README.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/README.md) · [`AGENTS.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/AGENTS.md) · [`INVARIANTS.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/INVARIANTS.md) · [`CLAUDE.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/CLAUDE.md) · [`Makefile`](https://github.com/adobe/ai-repo-harness-guide/blob/main/Makefile)
- 核心方法论章节：[`guide/02-What-a-Harness-Is.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/guide/02-What-a-Harness-Is.md) · [`guide/03-Five-Control-Layers.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/guide/03-Five-Control-Layers.md) · [`guide/06-Reference-Layout.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/guide/06-Reference-Layout.md) · [`guide/07-Build-Your-Harness.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/guide/07-Build-Your-Harness.md) · [`guide/08-Migrate-Your-Harness.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/guide/08-Migrate-Your-Harness.md) · [`guide/09-Keep-It-Current.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/guide/09-Keep-It-Current.md)
- `harness-setup` Skill 源码、扫描脚本与参考模板：[`harness-plugin/skills/harness-setup/SKILL.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/SKILL.md) · [`scripts/scan.sh`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/scripts/scan.sh) · [`references/bootstrap.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/bootstrap.md) · [`references/discovery.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/discovery.md) · [`references/inventory.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/inventory.md) · [`references/agents.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/agents.md) · [`references/claude.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/claude.md) · [`references/validation.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/validation.md) · [`references/review-panel.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/review-panel.md) · [`references/before-after-probe.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/references/before-after-probe.md) · [`assets/AGENTS.md.template`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/assets/AGENTS.md.template) · [`assets/INVARIANTS.md.template`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-setup/assets/INVARIANTS.md.template)
- `harness-inspect` 巡检 Skill 源码：[`harness-plugin/skills/harness-inspect/SKILL.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-inspect/SKILL.md) · [`references/health-check.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-inspect/references/health-check.md) · [`references/full-audit.md`](https://github.com/adobe/ai-repo-harness-guide/blob/main/harness-plugin/skills/harness-inspect/references/full-audit.md)

### 2. `humanlayer/skills`
- 插件清单与 `improve-claude-md` 全文源码：[`.claude-plugin/marketplace.json`](https://github.com/humanlayer/skills/blob/main/.claude-plugin/marketplace.json) · [`plugins/improve-claude-md/skills/improve-claude-md/SKILL.md`](https://github.com/humanlayer/skills/blob/main/plugins/improve-claude-md/skills/improve-claude-md/SKILL.md)
- `rpi`（研究-设计-实现）与逐题决策收敛源码：[`plugins/rpi/skills/rpi/SKILL.md`](https://github.com/humanlayer/skills/blob/main/plugins/rpi/skills/rpi/SKILL.md) · [`references/create-design-discussion/process.md`](https://github.com/humanlayer/skills/blob/main/plugins/rpi/skills/rpi/references/create-design-discussion/process.md) · [`references/create-research/process.md`](https://github.com/humanlayer/skills/blob/main/plugins/rpi/skills/rpi/references/create-research/process.md)
- `design-control-loop` 与代码库控制回路源码：[`plugins/design-control-loop/skills/design-control-loop/SKILL.md`](https://github.com/humanlayer/skills/blob/main/plugins/design-control-loop/skills/design-control-loop/SKILL.md) · [`references/control-loop-taxonomy.md`](https://github.com/humanlayer/skills/blob/main/plugins/design-control-loop/skills/design-control-loop/references/control-loop-taxonomy.md) · [`plugins/build-iterated-agentic-loop/skills/build-iterated-agentic-loop/SKILL.md`](https://github.com/humanlayer/skills/blob/main/plugins/build-iterated-agentic-loop/skills/build-iterated-agentic-loop/SKILL.md)

### 3. `kodustech/agent-readiness`
- 核心类型、项目/Monorepo 探测、配置与 L1–L5 评分引擎：[`src/types/index.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/types/index.ts) · [`src/engine/detector.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/engine/detector.ts) · [`src/engine/config.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/engine/config.ts) · [`src/engine/scorer.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/engine/scorer.ts) · [`src/engine/analyzer.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/engine/analyzer.ts) · [`src/engine/recommender.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/engine/recommender.ts)
- 七大支柱检查器完整实现源码：[`src/pillars/dev-environment.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/dev-environment.ts) · [`src/pillars/security.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/security.ts) · [`src/pillars/documentation.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/documentation.ts) · [`src/pillars/ci-cd.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/ci-cd.ts) · [`src/pillars/style-linting.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/style-linting.ts) · [`src/pillars/testing.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/testing.ts) · [`src/pillars/code-health.ts`](https://github.com/kodustech/agent-readiness/blob/main/src/pillars/code-health.ts)

### 4. `agent-sh/agnix`
- 技术架构规格与 788 条规则元数据总表：[`SPEC.md`](https://github.com/agent-sh/agnix/blob/main/SPEC.md) · [`knowledge-base/rules.json`](https://github.com/agent-sh/agnix/blob/main/knowledge-base/rules.json) · [`crates/agnix-rules/rules.json`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-rules/rules.json)
- 核心规则校验器 Rust 源码：[`crates/agnix-core/src/rules/agents_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/agents_md.rs) · [`claude_md.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/claude_md.rs) · [`claude_rules.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/claude_rules.rs) · [`prompt.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/prompt.rs) · [`cross_platform.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/cross_platform.rs) · [`project_level.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/project_level.rs) · [`codex_chain.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/codex_chain.rs) · [`codex_files.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/codex_files.rs) · [`imports.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/imports.rs) · [`xml.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/xml.rs) · [`cursor.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/cursor.rs) · [`copilot.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/copilot.rs) · [`antigravity.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/antigravity.rs) · [`skill/portable.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/skill/portable.rs) · [`per_client_skill.rs`](https://github.com/agent-sh/agnix/blob/main/crates/agnix-core/src/rules/per_client_skill.rs)

### 5. `intellectronica/ruler` 与 `dyoshikawa/rulesync`
- **`intellectronica/ruler`**：[`src/agents/index.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/index.ts) · [`src/agents/AgentsMdAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/AgentsMdAgent.ts) · [`src/agents/ClaudeAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/ClaudeAgent.ts) · [`src/agents/CursorAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/CursorAgent.ts) · [`src/agents/CopilotAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/CopilotAgent.ts) · [`src/agents/CodexCliAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/CodexCliAgent.ts) · [`src/agents/WindsurfAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/WindsurfAgent.ts) · [`src/agents/AntigravityAgent.ts`](https://github.com/intellectronica/ruler/blob/main/src/agents/AntigravityAgent.ts) · [`src/core/apply-engine.ts`](https://github.com/intellectronica/ruler/blob/main/src/core/apply-engine.ts) · [`src/core/FileSystemUtils.ts`](https://github.com/intellectronica/ruler/blob/main/src/core/FileSystemUtils.ts) · [`src/core/GitignoreUtils.ts`](https://github.com/intellectronica/ruler/blob/main/src/core/GitignoreUtils.ts)
- **`dyoshikawa/rulesync`**：[`src/constants/claudecode-paths.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/constants/claudecode-paths.ts) · [`src/constants/cursor-paths.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/constants/cursor-paths.ts) · [`src/constants/copilot-paths.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/constants/copilot-paths.ts) · [`src/constants/antigravity-paths.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/constants/antigravity-paths.ts) · [`src/features/rules/rule-managed-block.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/rule-managed-block.ts) · [`src/features/rules/trigger-rule-strategies.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/trigger-rule-strategies.ts) · [`src/features/rules/claudecode-rule.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/claudecode-rule.ts) · [`src/features/rules/cursor-rule.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/cursor-rule.ts) · [`src/features/rules/copilot-rule.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/copilot-rule.ts) · [`src/features/rules/codexcli-rule.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/features/rules/codexcli-rule.ts) · [`src/lib/resolve-gitignore-targets.ts`](https://github.com/dyoshikawa/rulesync/blob/main/src/lib/resolve-gitignore-targets.ts)

### 6. `EveryInc/compound-engineering-plugin` 与 `obra/superpowers`
- **`EveryInc/compound-engineering-plugin`**：
  - 多宿主分发清单与转换器：[`.agents/plugins/marketplace.json`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/.agents/plugins/marketplace.json) · [`.claude-plugin/plugin.json`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/.claude-plugin/plugin.json) · [`.codex-plugin/plugin.json`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/.codex-plugin/plugin.json) · [`.cursor-plugin/plugin.json`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/.cursor-plugin/plugin.json) · [`.antigravity-plugin/plugin.json`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/.antigravity-plugin/plugin.json) · [`src/targets/index.ts`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/src/targets/index.ts) · [`src/converters/claude-to-codex.ts`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/src/converters/claude-to-codex.ts) · [`docs/solutions/skill-design/portable-agent-skill-authoring.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/docs/solutions/skill-design/portable-agent-skill-authoring.md)
  - 经验复利沉淀、检索与反腐化：[`skills/ce-compound/SKILL.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/SKILL.md) · [`references/form.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/form.md) · [`references/yaml-schema.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/yaml-schema.md) · [`references/schema.yaml`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/schema.yaml) · [`assets/resolution-template.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/assets/resolution-template.md) · [`references/refresh-and-discoverability.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/refresh-and-discoverability.md) · [`references/refresh/worth-audit.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/references/refresh/worth-audit.md) · [`scripts/validate-frontmatter.py`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-compound/scripts/validate-frontmatter.py) · [`skills/ce-plan/references/agents/learnings-researcher.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-plan/references/agents/learnings-researcher.md) · [`skills/ce-retro/SKILL.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retro/SKILL.md) · [`skills/ce-retro/references/instruction-audit.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retro/references/instruction-audit.md) · [`skills/ce-retro/references/placement-and-routing.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retro/references/placement-and-routing.md) · [`skills/ce-retune/SKILL.md`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retune/SKILL.md)
- **`obra/superpowers`**：[`docs/porting-to-a-new-harness.md`](https://github.com/obra/superpowers/blob/main/docs/porting-to-a-new-harness.md) · [`.codex-plugin/plugin.json`](https://github.com/obra/superpowers/blob/main/.codex-plugin/plugin.json) · [`.antigravity-plugin/plugin.json`](https://github.com/obra/superpowers/blob/main/.antigravity-plugin/plugin.json) · [`hooks/session-start`](https://github.com/obra/superpowers/blob/main/hooks/session-start) · [`scripts/sync-to-codex-plugin.sh`](https://github.com/obra/superpowers/blob/main/scripts/sync-to-codex-plugin.sh) · [`skills/using-superpowers/SKILL.md`](https://github.com/obra/superpowers/blob/main/skills/using-superpowers/SKILL.md) · [`skills/using-superpowers/references/codex-tools.md`](https://github.com/obra/superpowers/blob/main/skills/using-superpowers/references/codex-tools.md) · [`skills/using-superpowers/references/antigravity-tools.md`](https://github.com/obra/superpowers/blob/main/skills/using-superpowers/references/antigravity-tools.md) · [`skills/diagnosing-superpowers/SKILL.md`](https://github.com/obra/superpowers/blob/main/skills/diagnosing-superpowers/SKILL.md)
