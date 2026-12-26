---
type: "Research Report"
title: "TypeScript / Node.js 严肃项目工程规范、高信号 Lint、测试分层与存量增量棘轮一手最佳实践"
created: 2026-12-06
updated: 2026-12-06
version: v1.0
tags:
  - 产品/CodeHarnesser
  - 行业调研
  - TypeScript
  - Node.js
  - 配方库
description: "基于官方一手文档与规范的 TypeScript / Node.js 工程治理最佳实践调研，直接支撑 CodeHarnesser 向导式 Skill 的 Open-World 配方库（静态检测线索、Guides 与工具边界、高信号 Lint 与增量棘轮、测试分层、架构边界、CI 与 CODEOWNERS 护栏）。"
---

# TypeScript / Node.js 严肃项目工程规范、高信号 Lint、测试分层与存量增量棘轮一手最佳实践

> **定位与用途**：本文档为 CodeHarnesser MVP [行业最佳实践配方库（Open-World Recipe Model）](../design/mvp-spec.md) 的 TypeScript / Node.js 专项一手调研底座。所有结论、CLI 参数与配置机制均核验自官方一手文档，严格遵循 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md)（100% 复用开源工具与既有 CI/CD）、`Preserve-and-Complete`、`Incremental Quality Ratchet` 与 `Forward Test Responsibility` 原则。

---

## 1. 静态检测线索表（Static Validation Evidence）

阶段 1 只读扫描仓库时，**严禁执行仓库内任何命令**。向导仅凭以下静态文件与配置即可高置信度判定工程现状；凡外部 CI/平台状态或运行时覆盖率无法静态核验的，一律标记 `Unknown`。

| 治理维度 | 静态检测线索（文件 / 字段） | 判定结论与向导动作（Preserve-and-Complete） |
|---|---|---|
| **包管理器** | `pnpm-lock.yaml`、`pnpm-workspace.yaml` | pnpm；核查 `package.json#packageManager` 与 `engines` |
| | `package-lock.json`、`npm-shrinkwrap.json` | npm；核查 `package.json#workspaces` |
| | `yarn.lock`、`.yarnrc.yml`、`.yarn/` | Yarn（存在 `.yarnrc.yml` 通常为 Yarn Berry v2+；缺失多为 Classic v1） |
| | `bun.lock`（v1.2+ 文本锁）或 `bun.lockb`（旧二进制锁）、`bunfig.toml` | Bun；若仅见 `bun.lockb` 可温和提示迁移至可 diff 的 `bun.lock` |
| | `package.json#packageManager`、`package.json#engines`、`.nvmrc`、`.node-version` | 运行时与包管理器版本约束（Corepack 契约线索） |
| **Monorepo 拓扑** | `pnpm-workspace.yaml`（`packages:`）、`package.json#workspaces` | 多包 Monorepo；解析子包目录及各子包 `package.json#scripts` |
| | `turbo.json`、`nx.json`、`lerna.json` | 任务编排层（Turborepo / Nx / Lerna）；优先复用其既有编排命令，不绕过重造 |
| **TypeScript 与构建** | `tsconfig.json`、`tsconfig.base.json`、`tsconfig.*.json` | 检查 `strict`、`noUncheckedIndexedAccess`、`allowJs`、`checkJs`、`isolatedModules`、`verbatimModuleSyntax`、`composite`、`references` |
| | `package.json#scripts`（`typecheck` / `build` / `check`） | 已有标准命令直接继承；识别单包 `tsc --noEmit` 还是 Project References `tsc -b` |
| **Lint & Format** | `eslint.config.{js,mjs,cjs,ts,mts,cts}` | ESLint v9+ Flat Config；检查是否引入 `@eslint/js`、`typescript-eslint`、`projectService` |
| | `.eslintrc.{js,cjs,json,yml,yaml}`、`package.json#eslintConfig` | ESLint 遗留配置（v8 或兼容模式）；**默认继承，不强推迁移**，仅提示升级路径 |
| | `eslint-suppressions.json` | 已启用 ESLint 原生 Bulk Suppressions 增量棘轮 |
| | `biome.json`、`biome.jsonc` | Biome；检查 `linter.enabled`、`formatter.enabled`、`vcs.enabled`、`vcs.defaultBranch` |
| | `.oxlintrc.json`、`package.json` 含 `oxlint` / `tsrs` / `oxlint-tsgolint` | Oxlint 极速静态检查（含是否启用 `options.typeAware`） |
| | `.prettierrc*`、`prettier.config.*`、`package.json#prettier` | Prettier 独立格式化器；确认 ESLint 未混入冲突格式化规则 |
| | `.husky/`、`lint-staged`（`package.json#lint-staged` 或 `.lintstagedrc*`）、`lefthook.yml` | 本地 Git Hook 提交前增量检查入口 |
| **测试分层** | `vitest.config.*`、`vite.config.*`（含 `test:`）、`vitest.workspace.*`（已废弃但老仓常见） | Vitest；检查 `test.projects` 是否已区分 `unit` / `integration` |
| | `jest.config.*`、`package.json#jest` | Jest；检查 `projects`、`testMatch` / `testRegex` 分层 |
| | `playwright.config.{ts,js}`、`cypress.config.*` | E2E 独立测试层；检查 `testDir`、`webServer`、CI 专属参数 |
| **架构边界** | `.dependency-cruiser.{js,cjs,mjs,json}`、`.dependency-cruiser-known-violations.json` | dependency-cruiser 依赖图门禁及已知违规基线 |
| | `eslint-plugin-boundaries` 或 `no-restricted-imports` / `@typescript-eslint/no-restricted-imports` | ESLint 级分层/导入边界约束 |
| **CI 与平台护栏** | `.github/workflows/*.{yml,yaml}`、`.gitlab-ci.yml` | 提取实际合并前执行的 build/typecheck/lint/test 命令与触发条件（排查 `paths` 过滤陷阱） |
| | `.github/CODEOWNERS`、`CODEOWNERS`、`docs/CODEOWNERS` | 平台代码所有者规则；注意**分支保护/Rulesets 是否开启无法仅从本地文件判定，必标 `Unknown`** |
| **已有 AI 规范** | `AGENTS.md`、`CLAUDE.md`、`.cursor/rules/`、`.github/copilot-instructions.md` | 零破坏保留；体检是否超过 150 行、是否误把机械 Lint 规则写进自然语言 |

---

## 2. 包管理、Monorepo 与脚本约定

### 2.1 四大包管理器的 Monorepo 与增量过滤原生命令

向导应直接复用仓库当前包管理器的原生过滤能力，绝不编写自定义遍历脚本：

1. **pnpm**：
   - Workspace 定义独占于根目录 `pnpm-workspace.yaml` 的 `packages` 字段，不读取 `package.json#workspaces`（[pnpm Workspaces](https://pnpm.io/workspaces)、[pnpm-workspace.yaml](https://pnpm.io/pnpm-workspace_yaml)）。默认启用根共享锁文件 `pnpm-lock.yaml`（`sharedWorkspaceLockfile: true`）。
   - 变更定向执行：`pnpm --filter <pkg> <cmd>`，或基于 Git 变更影响面执行 `pnpm --filter ...[origin/main] test`（仅跑相对 `origin/main` 变更包及其依赖链）（[pnpm Filtering](https://pnpm.io/filtering)）。
   - CI 锁文件安装：`pnpm install --frozen-lockfile`。
2. **npm**：
   - 在根 `package.json` 声明 `"private": true` 与 `"workspaces": ["packages/*"]`，全仓共享根 `package-lock.json`（[npm Workspaces](https://docs.npmjs.com/cli/v11/using-npm/workspaces)）。
   - 单包执行：`npm test --workspace=<name-or-path>`（简写 `-w`）；全仓容错执行：`npm run lint --workspaces --if-present`（简写 `-ws`）。
   - CI 锁文件安装：`npm ci`。
3. **Yarn（Berry v2+）**：
   - 在根 `package.json` 声明 `workspaces`，通过 `.yarnrc.yml` 配置策略，锁文件为 `yarn.lock`（[Yarn Workspaces](https://yarnpkg.com/features/workspaces)）。
   - 变更定向执行：`yarn workspaces foreach --since main -pt run build`（`-p/--parallel` 并行，`-t/--topological` 按依赖拓扑序）；可在 `.yarnrc.yml` 用 `changesetIgnorePatterns` 排除不影响构建的文件（[yarn workspaces foreach](https://yarnpkg.com/cli/workspaces/foreach)）。
   - CI 锁文件安装：`yarn install --immutable`（Berry）或 `yarn install --frozen-lockfile`（Classic v1）。
4. **Bun**：
   - 在根 `package.json` 声明 `workspaces`，支持 `workspace:*` 协议（[Bun Workspaces](https://bun.sh/docs/install/workspaces)）。
   - 自 Bun v1.2 起默认采用文本格式 `bun.lock`（便于 PR diff 与安全审计），替代旧版二进制 `bun.lockb`；老仓库可用 `bun install --save-text-lockfile --frozen-lockfile --lockfile-only` 无痛切换。
   - 过滤执行：`bun --filter <pattern> <script>`，支持按依赖图拓扑序执行（如 `bun run --filter "api..." build`）（[Bun --filter](https://bun.sh/docs/cli/filter)）。

### 2.2 版本对齐与脚本入口约定

- **`packageManager` 与 Corepack**：Node.js 官方在 `package.json` 中以 `"packageManager": "<name>@<version>[+<hash>]"`（如 `"pnpm@10.2.0"`）声明精确包管理器版本供 Corepack 调度（[Node.js Packages](https://nodejs.org/api/packages.html)、[Node.js Corepack](https://nodejs.org/api/corepack.html)）；配合 `"engines": { "node": ">=20.0.0" }`（及 `.nvmrc` / `.node-version`）可让 CI 与 Coding Agent 明确运行环境门槛，缺失环境时触发 `Safe Abort`。
- **任务编排层**：若仓库已有 `turbo.json`（[Turborepo Configuration](https://turborepo.com/docs/reference/configuration)）或 `nx.json`（[Nx nx.json](https://nx.dev/reference/nx-json)），`AGENTS.md` 中的验证命令入口应直接指向既有的 `turbo run` / `nx affected` / 根 `package.json#scripts`，不另起炉灶。

---

## 3. 架构与编码规范最佳实践：`Guides` 与确定性工具的职责边界

遵循 CodeHarnesser 的核心纪律：**凡能由确定性工具（`tsc` / ESLint / Biome / Prettier / dependency-cruiser）自动判定并阻断的规则，严禁抄入 Markdown 规范文档**；`Guides` 只承载工具判不了的语义决策、架构意图与团队红线。

### 3.1 职责划分矩阵

| 类别 | 归属确定性工具（Sensors & Gates） | 归属渐进式披露文档（`Guides`） |
|---|---|---|
| **代码风格与格式** | 缩进、分号、引号、尾逗号、行宽、import 排序 → Biome / Prettier | **不写**（仅在 `AGENTS.md` 写明运行命令） |
| **类型与静态正确性** | 未用变量、浮空 Promise、隐式 `any`、空值解引用、索引越界 → `tsc` + `typescript-eslint` / Biome / Oxlint | 仅写**“禁止用 `as any` / `@ts-ignore` / `eslint-disable` 静默消错”**等防绕过红线 |
| **模块与分层边界** | 禁止循环依赖、禁止跨层 import、禁止前端引 Node 内置库 → `dependency-cruiser` / `eslint-plugin-boundaries` / `no-restricted-imports` | 在 `architecture.md` 写清**各层业务职责、核心数据流、为何存在该边界及正反例** |
| **编码与工程语义** | 无法靠纯语法判定的约束 | 在 `coding-conventions.md` 写清：<br>1. **错误处理模型**：何时抛异常 vs 返回 Result/显式错误对象，错误边界如何包装上下文与脱敏；<br>2. **外部边界校验**：HTTP 入参、环境变量（`process.env`）、第三方响应必须在边界用 schema（如 Zod/Valibot）解析为受信任类型，而非 `as MyType` 强转；<br>3. **领域与异步纪律**：事务边界、幂等键、超时与 `AbortSignal` 传递、日志结构化字段与禁止打印敏感信息；<br>4. **API/导出契约**：公共入口（barrel）设计原则、避免循环引用、ESM/CJS 互操作约定 |
| **风险与禁改区** | 合并前强制审批 → `CODEOWNERS` + Branch Protection / Rulesets | 在 `risk-and-guardrails.md` 写清 `restricted_paths`（如数据库迁移历史、鉴权核心、计费逻辑、生产部署脚本）与**触发人工确认的条件** |

### 3.2 TypeScript 构建与类型安全最佳实践

#### 关键 `tsconfig.json` 编译选项
- **`strict: true`**（[TSConfig strict](https://www.typescriptlang.org/tsconfig/strict.html)）：开启全套核心严格检查（`noImplicitAny`、`strictNullChecks`、`strictFunctionTypes`、`strictBindCallApply`、`strictPropertyInitialization` 等），是严肃 TS 项目的底线。
- **`noUncheckedIndexedAccess: true`**（[TSConfig noUncheckedIndexedAccess](https://www.typescriptlang.org/tsconfig/noUncheckedIndexedAccess.html)）：**不在 `strict` 默认集合内，需显式开启**。将数组/索引签名访问 `arr[i]`、`record[key]` 的类型推断为 `T | undefined`，直接消灭高频线上 `Cannot read properties of undefined` 故障。
- **`isolatedModules: true`**（[TSConfig isolatedModules](https://www.typescriptlang.org/tsconfig/isolatedModules.html)）与 **`verbatimModuleSyntax: true`**（[TSConfig verbatimModuleSyntax](https://www.typescriptlang.org/tsconfig/verbatimModuleSyntax.html)）：凡使用 Vite / esbuild / SWC / Babel / tsx 等单文件转译器的现代项目，强烈建议开启；强制使用 `import type` / `export type`，保证类型擦除与运行时导入行为完全一致。

#### 单包 vs Monorepo 类型检查命令（重要避坑）
1. **单项目仓库**（无 `references`）：使用 `tsc --noEmit` 做纯类型校验（[TSConfig noEmit](https://www.typescriptlang.org/tsconfig/noEmit.html)）。
2. **多包 / Solution-Style Project References 仓库**（根 `tsconfig.json` 配置 `"files": []` 与 `"references": [...]`）：
   - 使用 **`tsc -b`**（`tsc --build`）按拓扑依赖顺序做增量校验与 `.tsbuildinfo` 缓存（[TS Project References](https://www.typescriptlang.org/docs/handbook/project-references.html)）。
   - **关键陷阱（`TS6310`）**：凡**被其他项目引用**的子包必须配置 `"composite": true`（[TSConfig composite](https://www.typescriptlang.org/tsconfig/composite.html)），且**不得设置 `"noEmit": true`**（否则报 `TS6310: Referenced project may not disable emit`）。若由 Vite/esbuild 负责输出 JS，被引用子包应配置 **`"composite": true` + `"emitDeclarationOnly": true`**（[TSConfig emitDeclarationOnly](https://www.typescriptlang.org/tsconfig/emitDeclarationOnly.html)），仅产出 `.d.ts` 与 `.tsbuildinfo`。
   - 自 TypeScript 5.6 起，`tsc -b` 默认在某上游项目报错后仍尝试检查下游项目（可通过 `--stopOnBuildErrors` 恢复严格遇错即停）（[TypeScript 5.6 Release Notes](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-6.html)）。

#### 存量 JS / 宽松 TS 仓库的渐进式严格化阶梯（Incremental Ratchet）
不要在老仓库直接一步开启 `strict: true` 导致数千报错。官方支持四步渐进收敛：
1. **接纳存量 JS**：设置 `"allowJs": true`、`"checkJs": false`、`"noEmit": true`，先打通类型检查流水线（[TSConfig allowJs](https://www.typescriptlang.org/tsconfig/allowJs.html)）。
2. **按文件 Opt-in 校验**：对新改动的 JS 文件在文件首行加 `// @ts-check` 并用 JSDoc 补类型，或逐步改为 `.ts`；待稳定后再按目录或全局开启 `"checkJs": true`（[TSConfig checkJs](https://www.typescriptlang.org/tsconfig/checkJs.html)）。
3. **分项收紧 Strict 子集**：先开 `noImplicitAny`，再通过独立 `tsconfig.strict.json`（仅 `include` 新模块或已完成改造的目录）在 CI 中并行运行 `tsc -p tsconfig.strict.json --noEmit`，锁定新目录 `strict: true` + `noUncheckedIndexedAccess: true`。
4. **全仓合龙**：待存量迁移清零后合并回主 `tsconfig.json`。

---

## 4. 高信号最小 Lint 与存量增量质量棘轮配方

**核心原则**：
- **高信号优先（High-Signal Only）**：向导为老仓库推荐或补齐 Lint 时，默认仅启用**高信噪比 Catch-Bugs 规则集**（抓逻辑错误、未处理 Promise、隐式漏洞），不默认开启易引发存量噪声风暴的纯风格规则（`stylistic`）。
- **存量治理**。按变更文件检查仍会报告同文件中的旧错。采用基线时先核对工具如何匹配违规，再决定能否用于拦截新增问题。

### 配方 A：ESLint v9+ Flat Config + 原生 Bulk Suppressions 棘轮（最通用）

#### 1) 现代 Flat Config 最小高信号配置
ESLint v9+ 原生配置文件为根目录 `eslint.config.{js,mjs,cjs,ts,mts,cts}`，官方提供 `eslint/config` 中的 `defineConfig` 与 `globalIgnores` 辅助函数（[ESLint Configuration Files](https://eslint.org/docs/latest/use/configure/configuration-files)）。搭配 `typescript-eslint` 时，按项目体量二选一（[typescript-eslint Shared Configs](https://typescript-eslint.io/users/configs/)、[Typed Linting](https://typescript-eslint.io/getting-started/typed-linting/)）：
- **轻量快速（无类型解析开销）**：`js.configs.recommended` + `tseslint.configs.recommended`
- **高信号严肃项目（推荐）**：`js.configs.recommended` + `tseslint.configs.recommendedTypeChecked`（或 `strictTypeChecked`），配合 `parserOptions.projectService: true`（现代官方推荐，替代旧 `parserOptions.project`，自动高效管理 tsconfig 并启用 `no-floating-promises`、`no-misused-promises` 等关键防错规则）。

```js
// eslint.config.mjs
import js from '@eslint/js';
import { defineConfig, globalIgnores } from 'eslint/config';
import tseslint from 'typescript-eslint';

export default defineConfig([
  globalIgnores(['dist/**', 'build/**', 'coverage/**']),
  {
    files: ['**/*.{ts,tsx,mts,cts}'],
    extends: [
      js.configs.recommended,
      tseslint.configs.recommendedTypeChecked,
      // 成熟团队可升级为 tseslint.configs.strictTypeChecked；不建议老仓直接开 stylistic
    ],
    languageOptions: {
      parserOptions: {
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
  },
]);
```

#### 2) 存量增量棘轮：ESLint v9.24.0+ 原生 Bulk Suppressions
自 **ESLint v9.24.0** 起，[Bulk Suppressions](https://eslint.org/docs/latest/use/suppressions) 按文件和规则记录 `error` 数量，`warn` 不纳入基线。同一文件同一规则下，修掉一个旧错又新增一个错误时，计数不变，基线无法识别这次替换。

1. **初始化向导**。按 [TypeScript / Node.js 配方的「处理存量」](../../skills/codeharnesser/references/ts-node-recipes.md#处理存量)复用已有检查。阶段 5 获准后先保留未抑制的诊断，核对规则已启用、版本支持且历史问题范围明确。若维护者仅批准为浮动 Promise 规则建基线，可用项目已安装的 ESLint 运行 `eslint . --suppress-rule @typescript-eslint/no-floating-promises`。评审 `eslint-suppressions.json` 的差异后再纳入版本控制。
   > **仅作迁移调研**。`--fix` 可能批量改写业务代码，`--suppress-all` 会把检查范围内所有可抑制的错误纳入基线。初始化向导不使用这两个选项，也不将它们与单规则建基线组合使用。
2. **日常与 CI 验证**。在相同工作目录和完整范围运行 `eslint .`。若使用 `--suppressions-location <path>`，各次调用应保持一致。超过基线计数时会报告违规，存在过期抑制项时默认返回非零退出码。维护者可在相同范围用 `eslint . --prune-suppressions` 清理过期项并评审差异。CI 不自动重建基线，也不建议用 `--pass-on-unpruned-suppressions` 跳过过期检查。
3. **性能优化与提交前兜底**：
   - 本地/CI 增量缓存：`npx eslint . --cache --cache-location .cache/.eslintcache`（[ESLint CLI](https://eslint.org/docs/latest/use/command-line-interface)）。
   - 若项目仍停留在 ESLint v8（尚无 Bulk Suppressions），改用 `husky` + `lint-staged`（[lint-staged](https://github.com/lint-staged/lint-staged)）在 `pre-commit` 对暂存文件跑 `eslint`，并在 CI 对 PR 变更文件列表执行定向 `eslint` 检查，不强制升级大版本。

---

### 配方 B：Biome 一体化方案 + 原生 VCS 增量棘轮

当仓库已采用 Biome，或新项目/中小团队希望用单一 Rust 工具替代 ESLint + Prettier 时，Biome 原生支持**Linter 与 Formatter 解耦**以及 **Git 增量检查**（[Biome Linter](https://biomejs.dev/linter/)、[Biome Formatter](https://biomejs.dev/formatter/)、[Biome VCS Integration](https://biomejs.dev/guides/integrate-in-vcs/)、[Biome CLI](https://biomejs.dev/reference/cli/)）：

```jsonc
// biome.jsonc
{
  "$schema": "https://biomejs.dev/schemas/2.0.0/schema.json",
  "vcs": {
    "enabled": true,
    "clientKind": "git",
    "useIgnoreFile": true,
    "defaultBranch": "main"
  },
  "linter": {
    "enabled": true,
    "rules": {
      "recommended": true
    }
  },
  // 存量老仓库引入时可先设 false，避免全仓格式化 diff 污染 git blame；
  // 或仅结合 --changed / --staged 对改动文件渐进格式化
  "formatter": {
    "enabled": true
  }
}
```

**Biome 存量增量棘轮命令**：
- **本地开发检查（相对默认分支变更文件）**：`npx @biomejs/biome check --changed`（自动应用安全修复加 `--write`；临时比对其他分支加 `--since origin/develop`）。
- **本地提交前（仅 Git 暂存区）**：`npx @biomejs/biome check --staged`（或结合 `lint-staged`）。
- **CI 只读门禁（严禁改文件，发现问题非零退出）**：
  ```bash
  npx @biomejs/biome ci --changed --since origin/main
  ```
  > **重要边界**：官方明确规定 `biome ci` 是只读模式（不接受 `--write`），且**不支持 `--staged`**（CI 克隆环境中无暂存区概念），增量门禁必须使用 `--changed`（配合 `actions/checkout` 拉取足够历史或目标分支引用，如 `fetch-depth: 0`）。

---

### 配方 C：Oxlint 极速静态校验与 Type-Aware 补充

Oxlint（Oxc 工具链）以极速零配置高信号默认规则著称（[Oxlint Guide](https://oxc.rs/docs/guide/usage/linter)），并已支持基于 Rust 后端的 **Type-Aware Linting**（[Oxlint Type-Aware](https://oxc.rs/docs/guide/usage/linter/type-aware)）：
- 配置文件为根目录 `.oxlintrc.json`（可通过 `npx oxlint --init` 生成），默认聚焦 `correctness` 高信号类别。
- 启用类型感知规则需搭配 `tsrs`（官方推荐）或 `oxlint-tsgolint`，在根 `.oxlintrc.json` 中声明 `"options": { "typeAware": true }`，随后运行 `npx oxlint`（或 CLI 传 `--type-aware`，叠加 `--type-check` 可同时报告 TS 编译器错误）。
- **在 CodeHarnesser 中的定位**：若仓库已用 Oxlint，直接继承；对超大型 ESLint 慢速老仓库，可推荐作为极速前置层（pre-commit / Agent 编辑后即时反馈），而把自定义插件/架构边界规则留给 ESLint 或 dependency-cruiser。

---

## 5. 测试分层与变更定向验证配方

遵循 `Strategy-First` 与 `Forward Test Responsibility`：
- 向导**不要求**初始化时补齐全仓遗留测试，也**不把缺失某层测试判为工程缺陷**；
- 关键是在 `verification-and-testing.md` 中**如实写清现有测试分层、每层定位与定向执行命令**，让 Coding Agent 在日常改代码时跑对、跑快、不漏测。

### 5.1 三层测试分层模型

| 测试层级 | 典型工具 | 定位与执行纪律 | 触发时机 |
|---|---|---|---|
| **Unit（单元测试）** | Vitest / Jest | 毫秒级、纯领域逻辑/工具函数、无真实网络与 DB 依赖 | Coding Agent 每次修改后**必跑**（定向 `related` / `--changed`），PR CI 必跑全量 |
| **Integration / API / Component** | Vitest (`test.projects`) / Jest (`projects`) + Testing Library / Supertest / Testcontainers | 验证模块协作、HTTP 路由契约、DOM 组件交互或真实数据库 SQL | 改动涉及接口/数据层/核心组件时定向运行；PR CI 必跑（或按变更目录条件触发） |
| **E2E（端到端）** | Playwright | 真实浏览器验证核心业务主链路，与单测彻底物理隔离 | **不要求 Agent 每次小改都跑全量**；按需跑单 spec 或在 PR / 合并前 / Nightly CI 独立运行 |

### 5.2 Vitest：Projects 分层与变更定向执行

自 **Vitest 3.2** 起，官方使用 `vitest.config.ts` 中的 `test.projects` 替代已废弃的 `vitest.workspace.ts`（[Vitest Projects](https://vitest.dev/guide/projects.html)），可在同一进程内清晰隔离 `unit`（Node 环境）与 `integration`（jsdom/受控 setupFiles）：

```ts
// vitest.config.ts
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    projects: [
      {
        extends: true,
        test: {
          name: 'unit',
          include: ['src/**/*.unit.test.ts', 'src/**/*.test.ts'],
          exclude: ['src/**/*.integration.test.ts'],
          environment: 'node',
        },
      },
      {
        extends: true,
        test: {
          name: 'integration',
          include: ['src/**/*.integration.test.ts'],
          environment: 'node', // 或 'jsdom'
          setupFiles: ['./tests/setup-integration.ts'],
        },
      },
    ],
  },
});
```

**定向执行命令（[Vitest CLI](https://vitest.dev/guide/cli.html)）**：
- 按分层跑：`npx vitest run --project unit`
- 按 Git 变更跑受影响测试：`npx vitest run --changed`（或指定基线 `npx vitest run --changed origin/main`；注：改动配置文件、`package.json` 或 `setupFiles` 时 Vitest 会自动升级为全量执行）
- 按显式文件列表跑受影响测试（适合 Coding Agent 改完指定文件后或 `lint-staged` 调用）：
  ```bash
  npx vitest related src/pricing/calc.ts src/pricing/tax.ts --run
  ```
  > **注意**：官方限制 `vitest related` **不可与 `--changed` 同时使用**；自动按 Git 变更检测请用 `vitest run --changed`。

### 5.3 Jest：Projects 分层与变更定向执行

对存量 Jest 仓库（`Preserve-and-Complete`，不强推迁 Vitest），直接使用官方原生 CLI 能力（[Jest CLI Options](https://jestjs.io/docs/cli)）：
- 按分层/子项目跑：`npx jest --projects <pathA> <pathB>`（对应 `jest.config.*` 中的 `projects` 配置）
- 按本地未提交 Git 变更跑：`npx jest --onlyChanged`（简写 `-o`，依赖静态依赖图）
- 按分支/Commit 差异跑（适合 PR 分支自检）：`npx jest --changedSince main`
- 按显式改动文件列表跑（适合 Agent 定向自检与 `lint-staged`）：
  ```bash
  npx jest --findRelatedTests src/pricing/calc.ts src/pricing/tax.ts
  ```

### 5.4 Playwright：E2E 独立隔离与 CI 守卫

Playwright 必须通过独立 `playwright.config.ts` 与单测目录隔离（[Playwright Configuration](https://playwright.dev/docs/test-configuration)、[Playwright WebServer](https://playwright.dev/docs/test-webserver)、[Playwright CI](https://playwright.dev/docs/ci)）：
- `testDir: './e2e'`：与 Vitest/Jest 的 `src/**/*.test.ts` 物理隔离（同时在 Vitest/Jest 配置中 `exclude: ['e2e/**']` 防止互相误扫）。
- CI 专属保护三件套：
  - `forbidOnly: !!process.env.CI`：防止开发或 AI 遗留 `test.only()` 导致 CI 假绿；
  - `retries: process.env.CI ? 2 : 0` + `use: { trace: 'on-first-retry' }`：仅在 CI 首次重试时留存 Trace 诊断；
  - `webServer.reuseExistingServer: !process.env.CI`：本地复用已有开发服务提速，CI 强制拉起干净实例。
- 定向运行单条关键链路：`npx playwright test e2e/checkout.spec.ts --project=chromium`。

---

## 6. 架构边界约束与可收缩基线（Shrinking Baseline）

按项目复杂度提供**三级渐进方案**，由 Tech Lead 在向导阶段 3 拍板选择：

### Level 1（零新依赖）：ESLint `no-restricted-imports`
适用于简单明确的红线（例如禁止前端导入 Node 内置模块、禁止深层穿透内部实现路径、禁止废弃包）。
- JS 项目使用 ESLint 内置 `no-restricted-imports`（[ESLint no-restricted-imports](https://eslint.org/docs/latest/rules/no-restricted-imports)）；
- **TypeScript 项目注意**：须关闭基础规则 `"no-restricted-imports": "off"`，改用 `"@typescript-eslint/no-restricted-imports"` 以精确区分 `import type` 与值导入（[typescript-eslint no-restricted-imports](https://typescript-eslint.io/rules/no-restricted-imports/)）。

### Level 2（ESLint 内建分层）：`eslint-plugin-boundaries`
适用于中小型清晰分层项目（如 `shared` / `domain` / `features` / `app`），直接在 ESLint Flat Config 中用 `settings["boundaries/elements"]` 标记目录角色，用 `rules["boundaries/element-types"]` 声明白名单（`default: "disallow"`）（[eslint-plugin-boundaries](https://github.com/javierbrea/eslint-plugin-boundaries)）：

```js
import boundaries from 'eslint-plugin-boundaries';

export default [
  {
    files: ['src/**/*.{ts,tsx}'],
    plugins: { boundaries },
    settings: {
      'boundaries/elements': [
        { type: 'shared', pattern: 'src/shared/**' },
        { type: 'features', pattern: 'src/features/**' },
        { type: 'app', pattern: 'src/app/**' },
      ],
    },
    rules: {
      'boundaries/element-types': [
        'error',
        {
          default: 'disallow',
          rules: [
            { from: 'shared', allow: ['shared'] },
            { from: 'features', allow: ['shared'] },
            { from: 'app', allow: ['app', 'features', 'shared'] },
          ],
        },
      ],
    },
  },
];
```
**优势**：在 ESLint v9.24+ 环境下，该插件的违规可**直接复用 `eslint-suppressions.json` Bulk Suppressions 棘轮**，无需维护两套基线文件。

### Level 3（严肃依赖图 + 原生收缩基线棘轮）：`dependency-cruiser`
适用于中大型代码库或需要检测**循环依赖（`no-circular`）、孤儿模块（`no-orphans`）、跨包越权依赖与复杂架构规则**的场景（[dependency-cruiser CLI](https://github.com/sverweij/dependency-cruiser/blob/main/doc/cli.md)）。

自 **dependency-cruiser v18.3.0** 起，官方内置原生收缩基线棘轮（推荐替代旧的 `depcruise-baseline` / `--output-type baseline`）：

1. **首次建基线（冻结存量架构债务）**：
   ```bash
   npx dependency-cruiser src --baseline
   ```
   默认生成 `.dependency-cruiser-known-violations.json`（提交进 Git）。
2. **CI 门禁（零容忍新增架构违规）**：
   ```bash
   npx dependency-cruiser src --ignore-known --cache
   ```
   存量已知违规自动降级为 ignored warning，**任何新引入的跨层/循环依赖立即返回非零退出码阻断合并**。
3. **只缩不增棘轮（Shrinking Baseline）**：
   ```bash
   npx dependency-cruiser src --baseline --baseline-mode shrink-only
   ```
   `--baseline-mode` 支持 `full` / `shrink-only` / `format` 三种模式；使用 **`shrink-only`** 时仅移除已被修复的过期债务条目，**绝不把新违规吸纳进基线**，完美契合 CodeHarnesser 的 `Incremental Quality Ratchet`。
4. **变更影响面分析**：支持 `--affected <git-rev>` 仅聚焦相对某次提交的受影响模块及其传递依赖者。

---

## 7. CI/CD 与代码平台原生护栏模板

遵循 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md)，本地 `AGENTS.md` 是软约束，**合并前独立把关必须落在原生 CI/CD 与平台 `CODEOWNERS` 上**。

### 7.1 GitHub Actions 最小快速 PR 校验模板

结合 GitHub Actions 官方 Node.js 指南（[Building and testing Node.js](https://docs.github.com/en/actions/use-cases-and-examples/building-and-testing/building-and-testing-nodejs)）、`actions/setup-node`（[setup-node](https://github.com/actions/setup-node)）与 `pnpm/action-setup`（[pnpm/action-setup](https://github.com/pnpm/action-setup)）：

```yaml
name: CI

on:
  pull_request:
    branches: ["main"]
  push:
    branches: ["main"]

# 工作流名称需唯一。按 PR 编号隔离不同 fork 的同名分支，非 PR 事件按完整 ref 分组。
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          # 若 CI 中运行 biome ci --changed / vitest --changed，需拉取目标分支历史（fetch-depth: 0）
          fetch-depth: 0

      # pnpm 示例（npm/yarn 无需此步，直接将 setup-node 的 cache 改为 'npm' 或 'yarn'）
      - uses: pnpm/action-setup@v4

      - uses: actions/setup-node@v4
        with:
          node-version-file: '.nvmrc' # 或显式指定 '22'
          cache: 'pnpm'

      - run: pnpm install --frozen-lockfile
      - run: pnpm run typecheck
      - run: pnpm run lint
      - run: pnpm run test
```

> **重要避坑：Workflow 级 `paths` 过滤与 Required Status Checks 死锁**
> 根据 GitHub 官方文档（[Workflow Trigger Events](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows)、[Troubleshooting Required Status Checks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks)）：
> - 若在 `on.pull_request.paths` 过滤了路径且该 Workflow 内的 Job 被设为 Branch Protection 的 **Required Status Check**，当一个 PR 仅修改文档等不匹配路径时，整个 Workflow 不会被触发、永远不会上报状态，**导致 PR 永久卡在 "Expected — Waiting for status" 无法合并**。
> - **正确模式**：对设为 Required Check 的主 Workflow，**不设顶层 `on.pull_request.paths`**；若需按路径跳过耗时 Job，改在 Workflow 内部增加轻量探测 Job（如 `dorny/paths-filter`）并在重型 Job 上使用 `if:` 条件——GitHub 会将因 `if:` 跳过的 Job 自动视为 `Success`，既省 CI 算力又不死锁分支保护。

### 7.2 GitHub `CODEOWNERS` 精确规范与 `restricted_paths` 保护模板

用于将 CodeHarnesser 识别出的禁改目录（`restricted_paths`）与高风险模块（`risk_zones`）落地为平台级硬护栏（[About Code Owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)、[About Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)）：

1. **合法路径与优先级**：GitHub 仅识别三个位置，按以下顺序取**第一个找到的文件**，且**必须存在于 PR 的目标 base branch 上**才生效：
   1. `.github/CODEOWNERS`（**推荐**，与 CI/模板集中管理且便于单独保护 `.github/` 目录）
   2. `/CODEOWNERS`
   3. `docs/CODEOWNERS`
2. **语法铁律（高频踩坑点）**：
   - **后匹配优先（Last Match Wins）**：类似 `.gitignore`，多条规则命中同一文件时**最后一条生效**；因此兜底默认规则 `*` 必须放最顶部，具体高风险目录与禁改文件放最底部。
   - **多负责人必须写在同一行**：对同一路径拆成多行写不同负责人，GitHub 只认最后一行。
   - **不支持的 gitignore 语法**：不支持 `\#` 转义井号、不支持 `!` 取反规则、不支持 `[ ]` 字符范围。
   - **权限前提**：所有列出的 `@username` 或 `@org/team-name` 必须对该仓库具备**显式 Write 权限**（团队须可见），否则对应行静默失效。
3. **强制生效前提（向导必提醒）**：
   - 仅提交 `CODEOWNERS` 文件**只会触发自动请求 Review，不会阻止合并**。
   - 必须在 GitHub 仓库设置的 **Branch Protection Rules** 或 **Repository Rulesets** 中开启 **"Require review from Code Owners"**，才能在合并前硬性阻断未经审批的高风险改动。由于该开关位于远程平台，向导无法仅凭本地文件核验，须在交付清单中显式标明待人工核验项。

**模板（`.github/CODEOWNERS`）**：
```gitignore
# 默认兜底（放在最顶部，确保下方特定规则按 Last Match Wins 覆盖）
* @org/engineering

# 治理资产与 CI 门禁防自我篡改（防止 AI 或未经审批者静默放宽护栏）
/.github/ @org/tech-leads
/AGENTS.md @org/tech-leads
/docs/ai-guides/ @org/tech-leads
/eslint-suppressions.json @org/tech-leads
/.dependency-cruiser-known-violations.json @org/tech-leads

# restricted_paths 与高风险业务模块（按项目实际替换，放在底部最高优先级）
/prisma/migrations/ @org/dba-reviewers @org/tech-leads
/src/core/auth/ @org/security-owners
/src/core/billing/ @org/billing-owners
```

> **防绕过亮点**：将 `eslint-suppressions.json`、`.dependency-cruiser-known-violations.json`、`.github/` 与 `AGENTS.md` 纳入 `CODEOWNERS` 保护，可从根源防止 Coding Agent 或开发者通过膨胀基线文件或删改 CI 规则绕过质量棘轮。

---

## 8. CodeHarnesser 向导决策速查表（直接对接阶段 3 & 5）

| 仓库现状 | 推荐策略（Preserve-and-Complete） | 首选开源工具与棘轮机制 |
|---|---|---|
| **已有 ESLint v9 + TS** | 原样继承 + 检查是否缺 `projectService` 类型感知规则 | 评估 `recommendedTypeChecked`，按[现行配方](../../skills/codeharnesser/references/ts-node-recipes.md#处理存量)复用基线，版本支持且获批后才为指定规则建基线 |
| **已有 ESLint v8 / `.eslintrc*`** | 继承现有配置，**不强推升 v9** | 补齐 `lint-staged` 增量拦截；仅在用户主动提出升级时提供 Flat Config 迁移选项 |
| **已有 Biome** | 继承现有 `biome.json(c)`，检查是否已配 `vcs` 块 | 开启 `vcs.enabled: true` + `defaultBranch`；CI 跑 `biome ci --changed` |
| **完全空白（无 Lint）** | 用户确认后二选一：<br>① 追求极简一体化 → **Biome**<br>② 需要生态插件/强类型规则 → **ESLint v9 + `typescript-eslint`** | 先在小范围试点。Biome `--changed` 仍会报告文件内旧错，ESLint 先保留未抑制的诊断 |
| **老 JS 或宽松 TS 仓库** | 不直接开 `strict: true` | `allowJs: true` → 新改动文件 `// @ts-check` 或独立 `tsconfig.strict.json` 锁新目录 |
| **已有 Vitest / Jest** | 继承现有框架，补齐 `verification-and-testing.md` 分层与定向命令 | Vitest 用 `test.projects` + `--changed` / `related`；Jest 用 `--changedSince` / `--findRelatedTests` |
| **需要架构边界守护** | 按体量选型，不默认塞重工具 | 简单禁导入 → `@typescript-eslint/no-restricted-imports`；清晰分层 → `eslint-plugin-boundaries`；大仓/循环依赖/收缩基线 → `dependency-cruiser --baseline` + `--baseline-mode shrink-only` |
| **缺失合并前把关** | 用户确认后补齐原生 GitHub Actions + `.github/CODEOWNERS` | 规避 workflow 级 `paths` 死锁；保护治理文件与 `restricted_paths`；显式提醒在平台开启 Require review from Code Owners |

---

## 9. 一手权威参考来源

### 包管理、Monorepo 与运行时
- pnpm Workspaces: https://pnpm.io/workspaces
- pnpm `pnpm-workspace.yaml`: https://pnpm.io/pnpm-workspace_yaml
- pnpm Filtering: https://pnpm.io/filtering
- npm Workspaces: https://docs.npmjs.com/cli/v11/using-npm/workspaces
- Yarn Workspaces: https://yarnpkg.com/features/workspaces
- Yarn `workspaces foreach`: https://yarnpkg.com/cli/workspaces/foreach
- Bun Workspaces: https://bun.sh/docs/install/workspaces
- Bun `--filter`: https://bun.sh/docs/cli/filter
- Node.js Packages (`packageManager` / `engines`): https://nodejs.org/api/packages.html
- Node.js Corepack: https://nodejs.org/api/corepack.html
- Turborepo Configuration: https://turborepo.com/docs/reference/configuration
- Nx `nx.json` Reference: https://nx.dev/reference/nx-json

### TypeScript 构建与类型安全
- TSConfig `strict`: https://www.typescriptlang.org/tsconfig/strict.html
- TSConfig `noUncheckedIndexedAccess`: https://www.typescriptlang.org/tsconfig/noUncheckedIndexedAccess.html
- TSConfig `isolatedModules`: https://www.typescriptlang.org/tsconfig/isolatedModules.html
- TSConfig `verbatimModuleSyntax`: https://www.typescriptlang.org/tsconfig/verbatimModuleSyntax.html
- TSConfig `allowJs`: https://www.typescriptlang.org/tsconfig/allowJs.html
- TSConfig `checkJs`: https://www.typescriptlang.org/tsconfig/checkJs.html
- TSConfig `composite`: https://www.typescriptlang.org/tsconfig/composite.html
- TSConfig `noEmit`: https://www.typescriptlang.org/tsconfig/noEmit.html
- TSConfig `emitDeclarationOnly`: https://www.typescriptlang.org/tsconfig/emitDeclarationOnly.html
- TypeScript Project References Handbook: https://www.typescriptlang.org/docs/handbook/project-references.html
- TypeScript 5.6 Release Notes (`tsc -b` & `--noCheck`): https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-6.html

### Lint、Format 与增量棘轮
- ESLint Flat Configuration Files: https://eslint.org/docs/latest/use/configure/configuration-files
- ESLint Bulk Suppressions: https://eslint.org/docs/latest/use/suppressions
- ESLint CLI (`--cache`, `--cache-location`): https://eslint.org/docs/latest/use/command-line-interface
- ESLint `no-restricted-imports`: https://eslint.org/docs/latest/rules/no-restricted-imports
- typescript-eslint Shared Configs: https://typescript-eslint.io/users/configs/
- typescript-eslint Linting with Type Information (`projectService`): https://typescript-eslint.io/getting-started/typed-linting/
- typescript-eslint `no-restricted-imports`: https://typescript-eslint.io/rules/no-restricted-imports/
- Biome Linter: https://biomejs.dev/linter/
- Biome Formatter: https://biomejs.dev/formatter/
- Biome VCS Integration (`--changed`, `--staged`): https://biomejs.dev/guides/integrate-in-vcs/
- Biome CLI Reference (`biome ci`, `--since`): https://biomejs.dev/reference/cli/
- Oxlint Usage Guide: https://oxc.rs/docs/guide/usage/linter
- Oxlint Type-Aware Linting: https://oxc.rs/docs/guide/usage/linter/type-aware
- lint-staged Repository & Docs: https://github.com/lint-staged/lint-staged

### 测试分层与架构边界
- Vitest CLI (`--changed`, `related`): https://vitest.dev/guide/cli.html
- Vitest Test Projects: https://vitest.dev/guide/projects.html
- Jest CLI Options (`--findRelatedTests`, `--onlyChanged`, `--changedSince`, `--projects`): https://jestjs.io/docs/cli
- Playwright Test Configuration: https://playwright.dev/docs/test-configuration
- Playwright Web Server: https://playwright.dev/docs/test-webserver
- Playwright CI Guide: https://playwright.dev/docs/ci
- dependency-cruiser CLI (`--baseline`, `--baseline-mode`, `--ignore-known`, `--affected`): https://github.com/sverweij/dependency-cruiser/blob/main/doc/cli.md
- eslint-plugin-boundaries: https://github.com/javierbrea/eslint-plugin-boundaries

### CI/CD 与平台护栏
- GitHub Actions Building and Testing Node.js: https://docs.github.com/en/actions/use-cases-and-examples/building-and-testing/building-and-testing-nodejs
- GitHub Actions Workflow Trigger Events (`paths`): https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows
- GitHub Troubleshooting Required Status Checks: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks
- `actions/setup-node`: https://github.com/actions/setup-node
- `pnpm/action-setup`: https://github.com/pnpm/action-setup
- GitHub About Code Owners: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- GitHub About Rulesets: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
