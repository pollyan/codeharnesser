---
title: "跨宿主 AI Coding 规范标准、Skill 机制与渐进式披露一手最佳实践"
type: "Research Note"
date: 2026-12-06
topic: "跨宿主 AI Coding 规范标准、Skill 机制与渐进式披露一手最佳实践"
purpose: "为 CodeHarnesser MVP（跨宿主 Agent Skill、5 阶段向导、AGENTS.md 总索引 + 5 类渐进式披露专题文档、存量规范非破坏桥接）提供严格基于一手官方文档的设计输入与配方约束。"
---

# 跨宿主 AI Coding 规范标准、Skill 机制与渐进式披露一手最佳实践

> **关联文档**：[MVP 详细规格](../design/mvp-spec.md) · [ADR-0001：Skill-First 端到端闭环](../adr/0001-mvp-skill-first-end-to-end-loop.md) · [ADR-0002：复用开源工具与既有 CI/CD](../adr/0002-reuse-native-verification-and-cicd.md)

---

## 1. 核心结论速览

1. **双标准收敛已成型，但宿主细节存在“隐形断点”**：行业已收敛到 **`AGENTS.md`**（常驻仓库指令，由 Linux Foundation 下 Agentic AI Foundation 托管）([agents.md](https://agents.md/)) 与 **`Agent Skills` / `SKILL.md`**（按需加载的跨工具工作流包）([Agent Skills Spec](https://agentskills.io/specification)) 两大开放标准；但各主流宿主在发现条件、路径作用域、字节上限与 `@file` 展开语义上仍有实质差异，不能靠想当然假设“写一份文件就处处自动生效”。
2. **最关键的跨宿主陷阱——`AGENTS.md` 在 Claude Code 与 GitHub Copilot 并非无条件加载**：Claude Code v2.1.277+ 虽原生支持读取 `AGENTS.md`，但默认模式（`claude-md-or-agents-md`）下**只要工作目录或任意上级目录存在 `CLAUDE.md`、`.claude/CLAUDE.md` 或 `CLAUDE.local.md`，就会跳过 `AGENTS.md`** ([Claude Code Memory](https://code.claude.com/docs/en/memory))；GitHub Copilot 中 `AGENTS.md` 目前支持 Cloud Agent、Code Review、VS Code Chat 与 Copilot CLI，但在 GitHub.com Chat、Visual Studio / JetBrains / Eclipse / Xcode Chat 中仍依赖 `.github/copilot-instructions.md` ([GitHub Copilot Instruction Support](https://docs.github.com/en/copilot/reference/custom-instructions-support))。
3. **`@path` 引用的语义在 Claude Code 与 Cursor 恰好相反**：在 Claude Code 的 `CLAUDE.md` / `AGENTS.md` 中，`@path/to/file` 会**在启动时饥饿展开并计入初始上下文预算**（不省 token）([Claude Code Memory](https://code.claude.com/docs/en/memory))；而在 Cursor 的 `.cursor/rules/*.mdc` 中，`@file` **不会内联**，仅作为路径线索由 Agent 按需读文件 ([Cursor Rules](https://cursor.com/docs/context/rules))。因此跨宿主 `AGENTS.md` 索引必须使用**普通 Markdown 路径指针 + 触发场景条件**，严禁对专题文档使用 `@docs/...` 语法。
4. **“地图而非百科全书”与“软硬护栏分离”是一手官方共识**：OpenAI（~100 行地图 + `docs/` 系统记录）([OpenAI Harness Engineering](https://openai.com/index/harness-engineering/))、Anthropic（<200 行、只写代码里看不到的信息、零例外规则交给 Hooks/Deny/CI）([Claude Code Best Practices](https://code.claude.com/docs/en/best-practices))、Cursor（<500 行、不抄 Style Guide）([Cursor Rules](https://cursor.com/docs/context/rules)) 与 Codex（32 KiB 总链路字节上限、格式与 Lint 留给 CI）([OpenAI Codex AGENTS.md](https://developers.openai.com/codex/guides/agents-md)) 高度一致地指向精简索引 + 按需披露 + 确定性工具兜底。
5. **Skill 跨宿主打包须恪守 6 字段最小交集**：`agentskills.io` 规范仅定义 6 个标准 frontmatter 字段；Anthropic 官方明确指出，Claude Code 扩展字段（如 `argument-hint`、`context: fork`、`user-invocable`）在 `claude.ai` 上传、Skills API 或 `package_skill.py` 打包时会直接触发**硬报错**而非忽略 ([Claude Code Skills](https://code.claude.com/docs/en/skills))。

---

## 2. Agent Skills 开放规范与跨宿主边界

### 2.1 目录结构与 `SKILL.md` 标准 Frontmatter

依据 [Agent Skills Specification](https://agentskills.io/specification)，一个 Skill 是包含必需文件 `SKILL.md` 及若干可选子目录的文件夹：

```text
skill-name/
├── SKILL.md          # 必需：YAML frontmatter + Markdown 指令正文
├── scripts/          # 可选：可执行脚本（Python / Bash / JS 等，自包含并输出清晰错误）
├── references/       # 可选：按需读取的专题参考文档、Schema、策略表
└── assets/           # 可选：静态模板、数据文件、图像
```

标准规范仅定义以下 **6 个 Frontmatter 字段** ([Agent Skills Specification](https://agentskills.io/specification))：

| 字段 | 必需 | 规范约束与说明 |
|---|---|---|
| `name` | **是** | 1–64 字符；仅允许小写字母数字与连字符（`a-z`, `0-9`, `-`）；禁止首尾 `-` 或连续 `--`；**必须与父目录名一致**。 |
| `description` | **是** | 1–1024 字符、非空；同时写清“做什么”与“何时触发”，包含关键触发词。 |
| `license` | 否 | 简短许可证名或随包许可证文件引用（如 `Apache-2.0`）。 |
| `compatibility` | 否 | 1–500 字符；仅在存在特定产品、系统包或网络前置要求时填写。 |
| `metadata` | 否 | 任意字符串键值映射（`string -> string`），用于 `author`、`version` 等扩展元数据。 |
| `allowed-tools` | 否 | 空格分隔的预批准工具清单（实验性，各宿主实现支持度不一）。 |

> **可移植性红线**：Claude Code 扩展了 `when_to_use`、`argument-hint`、`arguments`、`disable-model-invocation`、`user-invocable`、`disallowed-tools`、`model`、`effort`、`context`、`agent`、`background`、`hooks`、`paths`、`shell` 等字段 ([Claude Code Skills](https://code.claude.com/docs/en/skills))；Cursor（现已重定向至 Grok Build 文档）扩展了 `paths`、`disable-model-invocation`、`icon`、`color` ([Cursor Skills](https://cursor.com/docs/context/skills))；Codex 则将非标元信息与调用策略外置到 `agents/openai.yaml`（如 `policy.allow_implicit_invocation: false`）([OpenAI Codex Skills](https://developers.openai.com/codex/skills))。若目标 Skill 需跨 Claude Code / Skills API / Codex / Cursor / Copilot 分发，**`SKILL.md` frontmatter 应严格限定在规范 6 字段内**，并可用官方 `skills-ref validate ./my-skill` 校验 ([Agent Skills Specification](https://agentskills.io/specification))。

### 2.2 三级渐进式披露与触发机制

Agent Skills 规范与各宿主实现共同采用**三级渐进式披露** ([Agent Skills Specification](https://agentskills.io/specification), [Agent Skills Best Practices](https://agentskills.io/skill-creation/best-practices))：

1. **发现层（启动时，~100 tokens/skill）**：宿主仅向模型暴露所有 Skill 的 `name` 与 `description`（Codex 还会附带文件路径，初始列表默认不超过上下文窗口的 2% 或 8,000 字符，超限时先截断描述再省略技能，可通过 `skills.max_context_tokens` 调整）([OpenAI Codex Skills](https://developers.openai.com/codex/skills))；Claude Code 将 `description` + `when_to_use` 列表显示截断在 1,536 字符内 ([Claude Code Skills](https://code.claude.com/docs/en/skills))。
2. **激活层（按需，建议 <500 行 / <5,000 tokens）**：用户显式调用（Claude Code / Cursor 为 `/skill-name`；Codex 为 `$skill-name` 或 `/skills`）或模型判断任务匹配 `description` 时，宿主才加载完整 `SKILL.md` 正文 ([Claude Code Skills](https://code.claude.com/docs/en/skills), [OpenAI Codex Skills](https://developers.openai.com/codex/skills), [Cursor Skills](https://cursor.com/docs/context/skills))。
3. **执行资源层（按需，单层引用）**：`references/`、`assets/` 与 `scripts/` 不随激活自动注入。`SKILL.md` 中应使用相对路径并**写明加载触发条件**（例如“遇非 200 状态码时再读 `references/api-errors.md`”而非笼统的“详见 `references/`”），且引用深度保持**从 `SKILL.md` 出发仅一层**，避免深层链式跳转 ([Agent Skills Specification](https://agentskills.io/specification), [Agent Skills Best Practices](https://agentskills.io/skill-creation/best-practices))。

**调用控制与描述写作要点**：
- 有副作用或需人控时机的流程：Claude Code / Cursor 使用 `disable-model-invocation: true`（此时描述不再进入上下文，仅支持人工 `/` 触发），Codex 使用 `agents/openai.yaml` 的 `policy.allow_implicit_invocation: false` ([Claude Code Skills](https://code.claude.com/docs/en/skills), [Cursor Skills](https://cursor.com/docs/context/skills), [OpenAI Codex Skills](https://developers.openai.com/codex/skills))。
- 编写 `description` 时使用祈使句聚焦用户意图（`Use when...`）、把核心场景与触发词前置（防止宿主截断列表描述时丢失关键词），并覆盖用户未直呼术语的隐式场景 ([Optimizing Skill Descriptions](https://agentskills.io/skill-creation/optimizing-descriptions), [OpenAI Codex Skills](https://developers.openai.com/codex/skills))。
- 指令优先于脚本；仅当模型反复重复造轮子或需要确定性校验/外部工具调用时，再将自包含脚本沉淀到 `scripts/` ([OpenAI Codex Skills](https://developers.openai.com/codex/skills), [Agent Skills Best Practices](https://agentskills.io/skill-creation/best-practices))。

---

## 3. `AGENTS.md` 开放标准与发现层级

### 3.1 开放标准定位

- **`AGENTS.md`** 是面向 Coding Agent 的开放格式（“给 Agent 看的 README”），由 OpenAI Codex、Amp、Google Jules、Cursor、Factory 等共同推动，现已交由 **Linux Foundation 下的 Agentic AI Foundation** 托管 ([agents.md](https://agents.md/))。
- **格式极简**：纯标准 Markdown，**无必需字段、无 YAML frontmatter、无复杂 Schema** ([agents.md](https://agents.md/), [agentsmd/agents.md README](https://github.com/agentsmd/agents.md))。
- **核心原则——就近优先（Proximity Wins）**：支持在 Monorepo 或大型项目的任意子目录放置嵌套 `AGENTS.md`；当指令冲突时，离当前修改文件最近的 `AGENTS.md` 优先，而用户当次对话 Prompt 优先级最高 ([agents.md](https://agents.md/))。

### 3.2 各主流宿主对 `AGENTS.md` 的真实加载行为

| 宿主 | 原生读取 `AGENTS.md` | 发现与合并层级 | 关键边界与坑点 |
|---|---|---|---|
| **OpenAI Codex CLI** | **是**（一等入口）([Codex AGENTS.md](https://developers.openai.com/codex/guides/agents-md)) | 全局 `~/.codex/`（`AGENTS.override.md` 优先于 `AGENTS.md`）→ 项目 Git 根目录逐层向下至 CWD，每层仅取 1 个文件（`AGENTS.override.md` > `AGENTS.md` > `project_doc_fallback_filenames`），自顶向下拼接（越近越靠后覆盖） | 项目链总上限 **`project_doc_max_bytes` 默认 32 KiB**；根文件过大将直接截断深层子目录规则！空文件会被跳过 ([Codex AGENTS.md](https://developers.openai.com/codex/guides/agents-md))。 |
| **Claude Code** | **有条件原生支持**（v2.1.277+）([Claude Code Memory](https://code.claude.com/docs/en/memory)) | 默认模式 `claude-md-or-agents-md`：**仅当 CWD 及所有上级目录均无 `CLAUDE.md` / `.claude/CLAUDE.md` / `CLAUDE.local.md` 时**，启动读取 CWD 及上级所有 `AGENTS.md` 与 `.claude/AGENTS.md`；子目录 `AGENTS.md` 在读取该目录文件时按需加载 | 1. 仓库已有任意 `CLAUDE.md` 或 `CLAUDE.local.md` 会**静默屏蔽** `AGENTS.md`（除非改 `/config` 为 `claude-md-and-agents-md` 或用 `@AGENTS.md` 桥接）。<br>2. **不读取** `AGENTS.override.md`、`AGENTS.local.md` 或 `.agents/` 下的指令文件。<br>3. 直接读取的 `AGENTS.md` 不触发 `InstructionsLoaded` Hook，且不随 `--add-dir` 加载 ([Claude Code Memory](https://code.claude.com/docs/en/memory))。 |
| **Cursor** *(文档现重定向至 Grok Build)* | **是**（支持根与嵌套子目录）([Cursor Rules](https://cursor.com/docs/context/rules)) | 自动读取项目根与子目录 `AGENTS.md`；子目录规则与父目录合并，更具体的子目录规则优先 | `AGENTS.md` 无 frontmatter/条件激活；Cursor **Agents Window 与 Terminal UI 均读取 `AGENTS.md`**，是双端唯一无需重复维护的规则载体。同时 Cursor 也会始终自动读取项目根 `CLAUDE.md` ([Cursor Rules](https://cursor.com/docs/context/rules), [Cursor Rules Help](https://docs.grok.com/build/agents-window/help/customization/rules))。 |
| **GitHub Copilot** | **按 Surface 分层支持** ([Copilot Instruction Support](https://docs.github.com/en/copilot/reference/custom-instructions-support)) | 仓库任意位置支持一个或多个 `AGENTS.md`，目录树中**最近者优先**；也支持根目录单文件 `CLAUDE.md` / `GEMINI.md` ([Copilot Repo Instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)) | **仅 Copilot Cloud Agent、Copilot Code Review（GitHub.com）、VS Code Copilot Chat、Copilot CLI 支持 `AGENTS.md`**；GitHub.com Chat 及 Visual Studio / JetBrains / Eclipse / Xcode 的 Chat 仍需 `.github/copilot-instructions.md` ([Copilot Instruction Support](https://docs.github.com/en/copilot/reference/custom-instructions-support))。 |
| **Antigravity** | **是**（与 `GEMINI.md` 并列）([Customization discovery](https://antigravity.google/docs/customization-discovery/)) | 从工作区目录向上查到仓库根，累加各层的 `AGENTS.md`、`GEMINI.md` 与 `.agents/rules/*.md`。打开仓库根时不会因编辑子目录文件而自动加载该目录的规则 | 模块化规则须声明 `trigger`。可用 `always_on` 常驻、`model_decision` 按描述选读或 `glob` 按路径触发 ([Rules](https://antigravity.google/docs/rules/))。 |

---

## 4. 跨宿主规则与路径作用域（Path-Scoping）机制对照

### 4.1 跨宿主兼容性总矩阵

| 维度 | Claude Code | Cursor *(Grok Build)* | OpenAI Codex CLI | GitHub Copilot | Antigravity |
|---|---|---|---|---|---|
| **通用标准入口** | `AGENTS.md`（无 `CLAUDE.md` 时自动读，或通过 `CLAUDE.md` 中 `@AGENTS.md` 桥接）([docs](https://code.claude.com/docs/en/memory)) | `AGENTS.md`（根与嵌套子目录全支持，且兼容 `CLAUDE.md`）([docs](https://cursor.com/docs/context/rules)) | `AGENTS.md`（一等标准）([docs](https://developers.openai.com/codex/guides/agents-md)) | `AGENTS.md`（Cloud Agent / Code Review / VS Code Chat / CLI）([docs](https://docs.github.com/en/copilot/reference/custom-instructions-support)) | `AGENTS.md` / `GEMINI.md`（从工作区向上遍历） ([docs](https://antigravity.google/docs/customization-discovery/)) |
| **宿主原生仓库入口** | `./CLAUDE.md` 或 `./.claude/CLAUDE.md`；本地私有 `./CLAUDE.local.md`（gitignored）([docs](https://code.claude.com/docs/en/memory)) | `.cursor/rules/*.mdc`（Agents Window）；`.grok/rules/*.md`（TUI）；`.cursorrules` 已废弃 ([docs](https://cursor.com/docs/context/rules)) | `AGENTS.override.md`（同级覆盖 `AGENTS.md`）；自定义 `project_doc_fallback_filenames` ([docs](https://developers.openai.com/codex/guides/agents-md)) | `.github/copilot-instructions.md`（全 Surface 支持）([docs](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)) | `.agents/rules/*.md`（兼容 `.agent/rules/`） ([docs](https://antigravity.google/docs/rules/)) |
| **路径作用域（Path-Scoping）语法** | `.claude/rules/**/*.md`，YAML frontmatter 仅识别 `paths:`（列表或逗号分隔 glob，支持 `{a,b}` 大括号展开，上限 1,000 模式 / 4 MiB）；无 `paths` 则启动即加载 ([docs](https://code.claude.com/docs/en/memory)) | `.cursor/rules/*.mdc`，YAML frontmatter：`alwaysApply` + `globs`（逗号分隔）+ `description` 四种激活模式 ([docs](https://cursor.com/docs/context/rules)) | **无 glob frontmatter**；通过**子目录嵌套 `AGENTS.md` / `AGENTS.override.md`** 实现目录级作用域 ([docs](https://developers.openai.com/codex/guides/agents-md)) | `.github/instructions/**/*.instructions.md`，YAML frontmatter：`applyTo:`（逗号分隔 glob）+ 可选 `excludeAgent: "code-review" \| "cloud-agent"` ([docs](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)) | `.agents/rules/*.md` 中写 `trigger: glob` 和 `globs`，多个模式用逗号分隔 ([docs](https://antigravity.google/docs/rules/)) |
| **文件引用机制** | `@path/to/file`（相对当前文件，最多 4 跳递归；**启动时饥饿展开，不省 token**；外部路径弹审批框）([docs](https://code.claude.com/docs/en/memory)) | 规则正文中 `@file` **不内联**，仅提示 Agent 按需用工具读取 ([docs](https://cursor.com/docs/context/rules)) | Markdown 相对路径指针，Agent 按需读取 ([OpenAI Harness](https://openai.com/index/harness-engineering/)) | Markdown 路径指针（不建议引用跨仓外部资源）([Copilot Concept](https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions)) | Markdown 路径指针，按需读取 |
| **项目级 Skill 目录** | `.claude/skills/<name>/SKILL.md`（支持子目录按需发现与 symlink）([docs](https://code.claude.com/docs/en/skills)) | `.agents/skills/`、`.cursor/skills/`（兼容 `.claude/skills/`、`.codex/skills/`，支持嵌套）([docs](https://cursor.com/docs/context/skills)) | `.agents/skills/<name>/SKILL.md`（CWD 向上扫至仓根，支持 symlink）([docs](https://developers.openai.com/codex/skills)) | `.github/skills/`、`.claude/skills/`、`.agents/skills/` ([Copilot Cheat Sheet](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)) | `.agents/skills/<name>/SKILL.md`（可用 `.agents/skills.json` 指定其他来源） ([docs](https://antigravity.google/docs/customization-discovery/)) |
| **个人全局 Skill 目录** | `~/.claude/skills/` ([docs](https://code.claude.com/docs/en/skills)) | `~/.agents/skills/`、`~/.cursor/skills/`（兼容 `~/.claude/skills/`、`~/.codex/skills/`）([docs](https://cursor.com/docs/context/skills)) | `~/.agents/skills/` ([docs](https://developers.openai.com/codex/skills)) | `~/.copilot/skills/`、`~/.agents/skills/` ([Copilot Skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills)) | `~/.gemini/config/skills/`（App 与 CLI 共用） ([docs](https://antigravity.google/docs/skills/)) |
| **官方推荐长度 / 硬上限** | 建议 **<200 行**；单文件 >4 MiB 跳过；按需加载规则/子目录文件单文件上限 40K 字符（200K 窗口）或 150K–200K 字符（1M 窗口）([docs](https://code.claude.com/docs/en/memory)) | 建议单规则 **<500 行** ([docs](https://cursor.com/docs/context/rules)) | 整条项目链硬上限 **`project_doc_max_bytes` = 32 KiB**（默认）；OpenAI 自身实践建议根 `AGENTS.md` **~100 行** ([Codex](https://developers.openai.com/codex/guides/agents-md), [Harness](https://openai.com/index/harness-engineering/)) | 自动生成提示约束 **≤2 页**，简短独立陈述 ([Copilot Repo Instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)) | 渐进式披露，按路径去重 |
| **硬性确定性护栏** | `hooks`（`PreToolUse`/`PostToolUse`/`Stop`，退出码 2 阻断）、`permissions.deny`、沙箱与 Managed Settings ([docs](https://code.claude.com/docs/en/best-practices)) | `hooks.json`、强制 Team Rules（但官方明言不可作唯一安全控制）([docs](https://cursor.com/docs/context/rules)) | 沙箱审批策略 + CI / 结构化 Linter ([OpenAI Harness](https://openai.com/index/harness-engineering/)) | `.github/hooks/*.json` + GitHub Actions / 分支保护 / CODEOWNERS ([Copilot Cheat Sheet](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)) | `hooks.json` + 仓内 CI/CD |

### 4.2 四大宿主关键机制与实操陷阱

1. **Claude Code（[Memory](https://code.claude.com/docs/en/memory)）**
   - **拼接而非覆盖**：从文件系统根到 CWD 顺序拼接，`CLAUDE.local.md` 追加在同级 `CLAUDE.md` 之后；用户级 `~/.claude/rules/` 与项目级 `.claude/rules/` 若冲突，Claude 可能随机择一。
   - **压缩存活机制**：`/compact` 后项目根 `CLAUDE.md` 会从磁盘重读并重新注入，但子目录 `CLAUDE.md` 和带 `paths:` 的规则会退回“按需再触发”状态；纯聊天中说的约束会在压缩后丢失。
   - **HTML 注释剔除**：块级 `<!-- maintainer notes -->` 在注入上下文前自动剥离（不占 token），适合留给人看的维护注释。
   - **桥接 `AGENTS.md` 的官方推荐**：若仓库同时维护 `CLAUDE.md` 与 `AGENTS.md`，在 `CLAUDE.md` 顶部放一行 `@AGENTS.md` 是最稳妥做法——无论用户 `/config` 设为哪种模式，**Claude Code 均保证去重、绝不会把 `AGENTS.md` 读两遍**；官方同时明确反对在跨平台团队使用 `ln -s AGENTS.md CLAUDE.md`（Windows 需管理员权限或 `core.symlinks`，否则检出成单行纯文本，且 Edit/Write 工具拒绝穿透 symlink 写入）。

2. **Cursor / Grok Build（[Rules](https://cursor.com/docs/context/rules) · [Rules Help](https://docs.grok.com/build/agents-window/help/customization/rules)）**
   - **扩展名与双端割裂陷阱**：Agents Window **只识别 `.cursor/rules/*.mdc`**，直接忽略 `.cursor/rules/*.md`；而 Terminal UI 反过来读 `.cursor/rules/*.md`（及 `.claude/rules/*.md`、`.grok/rules/*.md`）却不读 `.mdc`。因此 **`AGENTS.md` 反而成为唯一双端一致生效的文件**。
   - **`.mdc` 四模式精确矩阵**：`alwaysApply: true`（忽略 `globs`/`description`，全局注入）；`alwaysApply: false` + `globs`（命中文件自动附带）；`alwaysApply: false` + `description`（模型按描述智能拉取，可通过 `/migrate-to-skills` 迁移为 Skill）；`alwaysApply: false` 且无 `globs`/`description`（仅 `@rule` 手动触发）。
   - **`.cursorrules` 正式进入废弃**：官方迁移步骤为新建 `Always Apply` 的 `.cursor/rules/*.mdc` 复制内容并删除根 `.cursorrules`。
   - **优先级**：Team Rules > Project Rules > User Rules；同名规则在不同子文件夹下以完整路径区分，均会生效而非覆盖。

3. **OpenAI Codex CLI（[AGENTS.md Guide](https://developers.openai.com/codex/guides/agents-md)）**
   - **`AGENTS.override.md` 机制**：同目录下若存在 `AGENTS.override.md`，则**完全取代**同目录的 `AGENTS.md`（用于临时覆盖或高风险子服务专项规则，不改原文件）。
   - **`project_doc_fallback_filenames`**：支持在 `~/.codex/config.toml` 配置备选文件名列表（如 `["TEAM_GUIDE.md", ".agents.md"]`），兼容尚未迁移的旧仓库。
   - **Code Review 规则融合**：在最贴近代码的 `AGENTS.md` 中添加 `## Code Review Rules` 节，可直接驱动 GitHub 上的 Codex Code Review，官方特别强调“写明触发行为与安全例外路径，**把格式和 Lint 留给 CI**”。

4. **GitHub Copilot（[Repo Instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) · [Concept](https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions)）**
   - **三层仓库指令互补**：`.github/copilot-instructions.md`（全仓）+ `.github/instructions/**/*.instructions.md`（路径匹配 `applyTo:`，支持逗号分隔多 glob；支持 `excludeAgent: "code-review"` 或 `"cloud-agent"` 精准屏蔽某类代理）+ `AGENTS.md`（Agent 专用）。命中路径规则时，与全仓指令**同时生效**。
   - **PR 评审分支语义**：Copilot Code Review 读取的是 **PR head 分支**而非 base 分支的指令与 Skill，团队可在同一个 PR 内直接自测新规范。
   - **GitHub.com Chat 优先级**：Personal > Repository（Path-specific > Repo-wide > `AGENTS.md`）> Organization；多数 IDE 客户端（VS Code / Visual Studio / CLI）则直接合并全部适用文件而不强制排序，因此**避免多文件冲突**至关重要。

---

## 5. 高信号、极简 Agent 指令写作一手官方指南

### 5.1 渐进式披露：给“地图”，别写“1000 页手册”

- **OpenAI Harness Engineering 实战结论**：在百万行级真实仓库中，“单一超大 `AGENTS.md`”系统性失败于四点——挤占任务上下文、所有规则等权导致注意力稀释（模型退回局部模式匹配）、规则迅速腐烂变成过时坟场、难以机械校验覆盖度与新鲜度。解法是将 **`AGENTS.md` 控制在 ~100 行作为目录地图（Table of Contents）**，把真实系统知识沉淀到结构化 `docs/` 目录，按需逐层展开 ([OpenAI Harness Engineering](https://openai.com/index/harness-engineering/))。
- **Anthropic “双问删减测试”**：写入任何一行常驻指令前先问两题——*“模型读代码自己能找到吗？”* 与 *“它真的会去看吗？”* 只要两题皆“是”，就**删掉**。只写仓库代码里看不到的信息：精确的构建/单测/类型检查命令、**误导性存量代码警告**（如“旧模块仍在运行但新代码禁止效仿”）、会议拍板的团队架构约定、环境变量前提、以及已经纠错两次以上的坑 ([Claude Code Best Practices](https://code.claude.com/docs/en/best-practices), [Claude Code Memory](https://code.claude.com/docs/en/memory))。
- **Claude Code `/doctor` 与“过时建议清单”**：Anthropic 明确建议**停止在 `CLAUDE.md` 中手抄项目目录树、依赖列表与宽泛架构总览**（模型读代码比人写得准且不会陈旧），并停止堆砌 `IMPORTANT` / `ALL CAPS` 强调词——现代模型能理解平实表述，反复加粗反而诱发过度套用；若某条指令总被忽略，原因只有两个：**文件太长被淹没**，或**它本应是确定性 Hook/CI 检查而非自然语言建议** ([Claude Code Best Practices](https://code.claude.com/docs/en/best-practices), [Claude Code Memory](https://code.claude.com/docs/en/memory))。
- **Cursor 官方“四不写”**：① 不复制整份 Style Guide（交给 Linter）；② 不罗列 `npm`/`git`/`pytest` 等常识命令；③ 不堆罕见边缘特例；④ 不把代码原文复制进规则（改用路径指针指向仓库内的标准样板文件，防止代码演进后规则漂移）([Cursor Rules](https://cursor.com/docs/context/rules))。

### 5.2 确定性护栏 vs 非确定性指导（禁止把 Lint/安全红线塞进 Markdown）

Anthropic 将 Agent 指令严格划分为两层 ([Claude Code Best Practices](https://code.claude.com/docs/en/best-practices))：
- **非确定性层（Prompt / `AGENTS.md` / `CLAUDE.md` / Skills）**：由模型读取并结合现场代码自主权衡，允许合理例外（如设计偏好、架构边界说明、常见坑点）。
- **确定性层（Linter / Formatter / Typecheck / 测试 / Hooks / 权限 Deny / CI / 分支保护）**：由工程工具或宿主强制执行，**零例外**（如代码格式、禁止修改生成目录/密钥文件、合并前测试通过）。

OpenAI 与 Cursor 均给出完全一致的边界：格式与机械 Lint 交给 Linter 与 CI，自定义静态规则（如依赖方向检查）也尽量用结构化测试/Linter 机械执行，而“AI 指导文件绝不能充当唯一安全控制” ([OpenAI Codex AGENTS.md](https://developers.openai.com/codex/guides/agents-md), [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/), [Cursor Rules](https://cursor.com/docs/context/rules))。

### 5.3 正向表达、默认方案与“坑点（Gotchas）”范式

- **正向指路优于负向禁令**：Anthropic 官方提示词工程指南首条格式原则即 **“告诉模型该做什么，而非只说不许做什么”**（*Tell Claude what to do instead of what not to do*）([Claude Prompting Best Practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices))；Codex Code Review 规则规范同样要求**成对写出“要拦截的反模式 + Safe path（安全替代路径与例外）”** ([OpenAI Codex AGENTS.md](https://developers.openai.com/codex/guides/agents-md))。
- **给默认方案，不给选项菜单**：多种可行方案并列会令 Agent 犹豫摇摆，应写明“默认用 X，仅在 Y 场景改用 Z” ([Agent Skills Best Practices](https://agentskills.io/skill-creation/best-practices))。
- **高价值“Gotchas”条目**：将反直觉的项目现实（如软删除必须带过滤条件、跨服务同义不同名字段、健康检查端点语义差异、存量遗留目录不可效仿）作为最高优先级信号前置，并给可验证的具体指令（`"Use 2-space indentation"` / `"Run pnpm vitest run path/to/file.test.ts"` 而非 `"Test your changes"`）([Agent Skills Best Practices](https://agentskills.io/skill-creation/best-practices), [Claude Code Memory](https://code.claude.com/docs/en/memory))。
- **按任务脆弱度校准约束粒度**：容许变化的领域只给原则与原因（解释 *Why* 帮助模型泛化判断）；脆弱操作（数据库迁移、高风险发布）才给严格命令序列 ([Agent Skills Best Practices](https://agentskills.io/skill-creation/best-practices))。

### 5.4 存量规则非破坏与冲突仲裁

- **非破坏演进**：Claude Code `/init` 在检测到已有 `CLAUDE.md` 时**只提改进建议、绝不覆盖原文件**；新交互式向导（`CLAUDE_CODE_NEW_INIT=1`）先探索仓库、追问补缺、展示可审阅提案，确认后才落盘 ([Claude Code Memory](https://code.claude.com/docs/en/memory))。
- **冲突导致随机漂移**：Claude Code、GitHub Copilot 与 OpenAI 均警示——多份指令文件相互矛盾或与实际代码脱节时，模型不会稳定遵循哪一方，而是**任意择一或产生幻觉修复**；应定期做指令一致性审计（如 Claude Code `/doctor prompt-audit` 排查过期文件/命令引用与跨文件冲突，OpenAI 的“doc-gardening”巡检）([Claude Code Memory](https://code.claude.com/docs/en/memory), [Copilot Concept](https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions), [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/))。

---

## 6. 面向 CodeHarnesser MVP 5 阶段向导的直接设计输入

结合 [MVP 详细规格](../design/mvp-spec.md) 与上述一手标准，以下是可直接落地到 CodeHarnesser Skill 设计（尤其是 **Stage 3 分主题决策** 与 **Stage 4 预览落盘**）的工程约束：

### 6.1 CodeHarnesser 自身 Skill 的跨宿主交付规范

1. **标准 6 字段 Frontmatter**：`SKILL.md` 仅使用 `name`、`description`、`license`、`compatibility`、`metadata`（不混入 `argument-hint`、`context: fork`、`user-invocable` 等单宿主私有键），确保同时通过 `skills-ref validate`、Claude Code、Codex、Cursor、GitHub Copilot 与 Antigravity。
2. **推荐仓库分发路径**：优先以 **`.agents/skills/codeharnesser/SKILL.md`** 为规范主目录（Codex、Cursor、GitHub Copilot、Antigravity 原生全兼容），并为 Claude Code 提供 `.claude/skills/codeharnesser` 安装/符号链接指引（Claude Code 与 Codex 均原生支持 symlink skill 目录）([Claude Code Skills](https://code.claude.com/docs/en/skills), [OpenAI Codex Skills](https://developers.openai.com/codex/skills), [Cursor Skills](https://cursor.com/docs/context/skills), [Copilot Cheat Sheet](https://docs.github.com/en/copilot/reference/customization-cheat-sheet))。
3. **Skill 内部三级渐进式披露**：`SKILL.md` 主干严格 **<400 行**（留足安全余量，远低于规范 500 行 / 5,000 tokens 上限），仅承载 5 阶段状态机、硬红线与阶段切换门禁；将 TS/Node.js 配方、Python 配方、存量增量棘轮配方与落盘模板拆入 `references/` 与 `assets/`，并在对应阶段用显式条件触发读取（例如“仅当 Stage 1 检测到 Python 栈时再读取 `references/python-recipes.md`”），引用深度严格单层。

### 6.2 `AGENTS.md` 总索引（≤150 行）精确结构蓝图（Stage 4 核心产出）

目标：同时满足 **OpenAI ~100 行地图范式**、**Claude Code <200 行警告阈值**、**Codex 32 KiB 总链预算（为子目录 `AGENTS.md` 留足空间）** 以及 **GitHub Copilot ≤2 页** 要求。

```markdown
# AGENTS.md

<!-- Maintained via CodeHarnesser wizard. Keep ≤150 lines; put details in docs/ai-guides/. -->

## 1. Project Snapshot (3–5 lines)
- 一句话业务定位 + 核心技术栈与包管理器（不抄目录树、不抄 package.json 全量依赖）
- 关键误导点 / 遗留区提示（如有：例如 `src/legacy/` 仍在运行但新代码禁止仿写）

## 2. Standard Commands (Exact, Verified Only)
- Install / Build / Typecheck / Lint / Unit Test（含“单文件定向运行测试命令”）
- 未取证或依赖外部环境的命令明确标注 `Unknown` / 前置环境变量（如 `DATABASE_URL`）

## 3. On-Demand Guides (Progressive Disclosure Index)
> 重要：使用纯相对路径 Markdown 链接 + 显式触发条件；**严禁使用 `@docs/...` 语法**（防止 Claude Code 启动时全量饥饿展开）。
- 调整模块职责、跨层依赖或数据流前，先读 [docs/ai-guides/architecture.md](docs/ai-guides/architecture.md)
- 新增业务代码、错误处理、日志或 API 前，先读 [docs/ai-guides/coding-conventions.md](docs/ai-guides/coding-conventions.md)
- 触碰高风险目录、安全/数据/迁移逻辑前，必须先读 [docs/ai-guides/risk-and-guardrails.md](docs/ai-guides/risk-and-guardrails.md)
- 编写/更新测试、处理存量报错或准备提交 PR 前，先读 [docs/ai-guides/verification-and-testing.md](docs/ai-guides/verification-and-testing.md)
- （可选）涉及核心业务状态机或易混术语时，先读 [docs/ai-guides/domain-glossary.md](docs/ai-guides/domain-glossary.md)

## 4. Truth & Conflict Arbitration
- **代码优先于文档**：当任何指南文档与仓库现存运行代码冲突时，优先遵循现存代码并在回复中逐项报告差异（存在显式迁移声明者除外）。
- **改动范围纪律**：严禁顺手重构无关存量文件。

## 5. Local Guardrails & Verification Discipline
- **定向自修上限**：普通编译/类型/Lint/测试失败，仅在本次任务改动范围内定向修复并重跑标准命令（最多 3 轮）；仍失败立即停止并附命令输出交由人工。禁止静默添加 `eslint-disable` / `noqa` / 跳过测试绕过检查。
- **禁改区停手**：触碰 `risk-and-guardrails.md` 列明的禁改目录或高风险区时，停止修改并显式请示人工确认。
- **诚实中止（Safe Abort）**：因缺少环境变量/依赖导致检查无法执行时，如实汇报“未验证及原因”，严禁宣称已通过。
```

### 6.3 5 类渐进式披露专题文档（`docs/ai-guides/*.md`）写作与路径作用域策略

1. **统一标准存放位置**：默认落盘于 `docs/ai-guides/`（若仓库已有团队习惯目录则遵循现有目录），仅按项目实际需要生成（不凑空文件），每份控制在 **80–250 行** 内，确保远低于 Claude Code 按需加载单文件截断线与各宿主注意力衰减点。
2. **写作纪律内嵌至 Stage 3–4 生成检查门**：
   - 机械格式与已由 ESLint/Biome/Ruff/Prettier 覆盖的规则**一律踢出 Markdown**，只留在对应 Linter 配置与 CI 中。
   - 规则写法强制“**正向默认做法 + 反例/安全替代路径（Safe Path）**”，尽量指向仓库内真实样板文件路径而非大段复制代码。
   - **禁止跨专题链式跳转**（每份指南相对独立，避免 Agent 跳两三层才找齐约束）。
3. **可选的宿主原生路径作用域（Path-Scoping）轻薄指针（Stage 3/4 可选项，默认不主动堆砌）**：
   - 若 Tech Lead 在 Stage 3 明确指出某些目录极高风险（如 `src/billing/**`、`migrations/**`）且团队重度使用特定宿主，向导可**仅在用户同意后**生成极薄（5–10 行）的宿主原生路径指针文件，避免内容重复维护：
     - Claude Code：`.claude/rules/<area>.md`（带 `paths:` frontmatter，正文仅写 2–3 条底线 + 指向 `docs/ai-guides/risk-and-guardrails.md`）
     - Cursor：`.cursor/rules/<area>.mdc`（`alwaysApply: false` + `globs:`，正文同上）
     - GitHub Copilot：`.github/instructions/<area>.instructions.md`（`applyTo:`，正文同上）
     - Codex / Monorepo：子目录 `AGENTS.md`（仅写该包差异命令与边界，防止突破 32 KiB 预算）
   - 坚持 **Single Source of Truth**：所有详尽规范只存一份在 `docs/ai-guides/`，宿主原生规则文件只做轻量触发指针。

### 6.4 存量规则文件非破坏桥接决策表（Stage 1 扫描 + Stage 4 预览落盘）

严格兑现 MVP 的 `Preserve-and-Complete` 与“已有规则文件零破坏 + 温和体检”原则：

| 仓库扫描发现的存量状态 | 静默体检重点（向用户透明汇报） | Stage 4 非破坏落盘与桥接方案（经用户拍板后执行） |
|---|---|---|
| **无任何既有规则文件** | 无存量冲突 | 新建根 `AGENTS.md`（≤150 行）+ 按需生成 `docs/ai-guides/*.md`。若团队使用 GitHub Copilot 非 VS Code/CLI 端（如 JetBrains/Visual Studio），可选补一个 ≤15 行的 `.github/copilot-instructions.md` 指向 `AGENTS.md` 与核心命令。 |
| **已有 `AGENTS.md`** | 检查行数是否 >150 行、字节是否逼近 Codex 32 KiB 预算、是否混入机械 Lint 规则、是否存在失效路径/命令、是否与 `CLAUDE.md` 冲突 | **绝不直接覆盖**。在 Stage 3 逐块标注「继承 / 提升 / 调整」，经用户批准后，保留原有手工规则，仅做增量区块合并或将超长章节温和抽离至 `docs/ai-guides/` 并以指针替换。 |
| **已有 `CLAUDE.md` 或 `.claude/CLAUDE.md` 或 `CLAUDE.local.md`** | 重点提醒：**Claude Code 默认会因存在 `CLAUDE.md` / `CLAUDE.local.md` 而完全跳过新建的 `AGENTS.md`！**同时检查原 `CLAUDE.md` 是否 >200 行或混入目录树/Lint 规则 | **保留原 `CLAUDE.md` 不删不覆写**；向用户推荐在 `CLAUDE.md` 顶部插入单行 `@AGENTS.md`（Anthropic 官方确认全模式去重、跨 Windows 安全，严禁用 symlink），并将与 `AGENTS.md` 重复的条目给出可选瘦身 diff；若仅有 gitignored `CLAUDE.local.md`，提示用户需在 `/config` 开启 `claude-md-and-agents-md` 或建桥接 `CLAUDE.md`。 |
| **已有 `.cursor/rules/*.mdc` 或 `*.md`** | 检查是否混入 `.cursor/rules/*.md`（Cursor Agents Window 会静默忽略，仅 TUI 读取）；检查是否有 `alwaysApply: true` 的超大文件消耗上下文 | **原样保留 `.cursor/rules/`**；不覆盖现有 `.mdc`。若发现 `alwaysApply: true` 文件过长或与新 `AGENTS.md` 重复，给出温和瘦身建议；提醒团队 Cursor 原生读取根与嵌套 `AGENTS.md`，无需把 `AGENTS.md` 整份复制到 `.mdc`。 |
| **已有遗留 `.cursorrules`** | 提示 Cursor 官方已标记 `.cursorrules` 为 legacy/deprecated | **绝不擅自删除**；在 Stage 3 提取其有效团队约定纳入对齐，Stage 4 仅给出“可选按官方指引迁入 `AGENTS.md` 或 `.cursor/rules/*.mdc` 后再移除”的建议由人拍板。 |
| **已有 `.github/copilot-instructions.md` 或 `.github/instructions/*.instructions.md`** | 检查是否与新 `AGENTS.md` 在构建命令、风格约定上存在矛盾（Copilot IDE 端会直接拼接，冲突会降低输出质量） | **保留原文件**；仅在发现命令/红线冲突时提供最小增量对齐 diff，或在原文件顶部追加一行指向 `AGENTS.md` / `docs/ai-guides/` 的轻量说明。 |
| **已有 `AGENTS.override.md`** | 提示 Codex 中 `AGENTS.override.md` 会**完全屏蔽**同级 `AGENTS.md`（而 Claude Code 不读它） | **原样保留并高优告警**，在 Stage 1/3 明确询问该 override 是临时实验还是长期子服务覆盖，避免产出被 Codex 静默忽略。 |

### 6.5 Stage 3 四主题决策的软硬护栏映射纪律

在 Stage 3 引导 Tech Lead 逐块拍板时，向导应按一手确定性分层原则，自动将每条约束归位到正确载体，避免“一切皆写进 Markdown”：
- **① 架构与模块边界** → 写进 `docs/ai-guides/architecture.md`（说明真实分层、依赖方向与反例）；若仓库已有或愿补依赖检查 Linter（如 ESLint boundary 规则 / import-linter），归入确定性 CI 检查。
- **② 编码与工程约定** → **先过滤掉机械格式/风格项**（归位到既有 ESLint / Biome / Ruff / Prettier 配置），仅将语义级工程约定（错误处理、日志结构、API 契约、命名与反直觉 Gotchas）写入 `docs/ai-guides/coding-conventions.md`。
- **③ 风险护栏** → 软提醒写入 `docs/ai-guides/risk-and-guardrails.md` + `AGENTS.md` 停手条款；**硬拦截交由代码托管平台 `CODEOWNERS` / 分支保护（ADR-0002）**，若团队使用 Claude Code 还可告知其原生 `permissions.deny` / `PreToolUse` Hook 能力作为可选本地加固（不强推单宿主私有脚本）。
- **④ 构建/Lint/测试与 CI 验证** → 精确命令写入 `AGENTS.md` + `docs/ai-guides/verification-and-testing.md`；合并前硬把关直接复用既有或 Stage 5 补齐的原生 CI（GitHub Actions / GitLab CI），坚决不自造私有验证脚本。

---

## 7. 一手官方参考源汇总（Primary Sources）

### 开放标准规范
- **Agent Skills Specification**：<https://agentskills.io/specification>（Markdown 原文：<https://agentskills.io/specification.md>）
- **Agent Skills — Best practices for skill creators**：<https://agentskills.io/skill-creation/best-practices>（<https://agentskills.io/skill-creation/best-practices.md>）
- **Agent Skills — Optimizing skill descriptions**：<https://agentskills.io/skill-creation/optimizing-descriptions>（<https://agentskills.io/skill-creation/optimizing-descriptions.md>）
- **AGENTS.md 官方网站**：<https://agents.md/>
- **AGENTS.md 官方仓库**：<https://github.com/agentsmd/agents.md>

### Anthropic / Claude Code 官方文档
- **How Claude remembers your project（`CLAUDE.md`、`@path`、`.claude/rules/`、`AGENTS.md`）**：<https://code.claude.com/docs/en/memory>（<https://code.claude.com/docs/en/memory.md>）
- **Extend Claude with skills（`SKILL.md`、调用控制、跨工具 Frontmatter 限制）**：<https://code.claude.com/docs/en/skills>（<https://code.claude.com/docs/en/skills.md>）
- **Best practices for Claude Code（确定性 vs 非确定性、精简 `CLAUDE.md`、过时建议清单）**：<https://code.claude.com/docs/en/best-practices>（<https://code.claude.com/docs/en/best-practices.md>）
- **Extend Claude Code（Features Overview）**：<https://code.claude.com/docs/en/features-overview>（<https://code.claude.com/docs/en/features-overview.md>）
- **Claude Prompting Best Practices（正向指令原则）**：<https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices>（<https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md>）

### OpenAI / Codex 官方文档与工程实践
- **Custom instructions with `AGENTS.md`（Codex CLI 发现顺序、`AGENTS.override.md`、`project_doc_max_bytes`）**：<https://developers.openai.com/codex/guides/agents-md>
- **Build skills（Codex Skills、`.agents/skills`、`agents/openai.yaml`）**：<https://developers.openai.com/codex/skills>
- **Harness engineering: leveraging Codex in an agent-first world（~100 行地图、`docs/` 渐进式披露、机械校验）**：<https://openai.com/index/harness-engineering/>

### Cursor *(Grok Build)* 官方文档
- **Rules（`.cursor/rules/*.mdc`、`AGENTS.md`、Agents Window vs TUI 差异、写作最佳实践）**：<https://cursor.com/docs/context/rules>（现 HTTP 308 重定向至 <https://docs.grok.com/build/agents-window/rules>）
- **Rules Help（`.cursorrules` 废弃迁移与 `CLAUDE.md` 兼容行为）**：<https://docs.grok.com/build/agents-window/help/customization/rules>
- **Agent skills（`.agents/skills/`、`.cursor/skills/`、嵌套发现、`/migrate-to-skills`）**：<https://cursor.com/docs/context/skills>（现 HTTP 308 重定向至 <https://docs.grok.com/build/agents-window/skills>）

### GitHub Copilot 官方文档
- **Adding repository custom instructions for GitHub Copilot（`.github/copilot-instructions.md`、`applyTo`、`excludeAgent`、`AGENTS.md`）**：<https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions>
- **Custom instructions for GitHub Copilot（优先级与写作原则）**：<https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions>
- **Support for different types of custom instructions（各 IDE/Surface 支持矩阵）**：<https://docs.github.com/en/copilot/reference/custom-instructions-support>
- **About agent skills**：<https://docs.github.com/en/copilot/concepts/agents/about-agent-skills>
- **Copilot customization cheat sheet**：<https://docs.github.com/en/copilot/reference/customization-cheat-sheet>

### Antigravity 官方文档
- [Customization discovery](https://antigravity.google/docs/customization-discovery/)（工作区发现与优先级）、[Rules](https://antigravity.google/docs/rules/)（规则文件与触发条件）、[Agent skills](https://antigravity.google/docs/skills/)（技能目录与渐进披露）
