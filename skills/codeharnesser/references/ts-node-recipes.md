# TypeScript / Node.js 配方

先沿本仓脚本建立模块清单，再选团队需要的改进。下列命令和配置仅作候选。核对已用版本、实际脚本、包名和分支后才写入方案。前四阶段不运行。

## 继承现有入口

| 看到的证据 | 建议与取舍 |
|---|---|
| npm、pnpm、Yarn 或 Bun | 对照锁文件、packageManager 与 CI。保留同一目录的现用前缀和 Node 版本。分清根安装与包内命令。依赖安装、自动下载工具及生命周期脚本另行说明。 |
| 多包工作区 | 先复用 Turbo、Nx 或根脚本的依赖顺序。确有对应脚本时，按版本和包名选用 `pnpm --filter @team/web --fail-if-no-match run test`、`npm run test --workspace @team/web`、`yarn workspace @team/web test` 或现有 Bun 工作区入口。pnpm 默认可能在未选中任何包时返回成功。核对实际包、脚本和用例，区分零匹配和通过。共享包变更应纳入依赖方。 |
| 构建和类型 | 先找 build 和 typecheck 实际执行的内容。仅转译或打包不证明做过类型检查。引用工程的 `tsc -b` 可能写出文件，开启增量编译时 `tsc --noEmit` 也可能写入 `.tsbuildinfo`。沿 extends 查 strict 和单项覆盖，缺少外部基配置时标 Unknown。 |
| 前端、Node API 或库 | 以实际导出、路由注册、依赖方向和错误映射为依据。分别定位组件与状态边界、鉴权/输入校验、公共导出与兼容性样板。优先写允许的调用入口与例外条件。 |

## 选择补强的最小范围

- **类型**。保留老项目已有严格度。在一个边界清晰的包或新目录试点严格检查，核实传递依赖是否扩大范围。不要为了建制改写业务代码，或一键把全仓配置改严。
- **Lint**。已有 ESLint、XO、Oxlint 或 Biome 时沿用。先核对实际加载的配置、插件和忽略目录。缺少检查时根据现有生态提一种方案。需要类型语义时可评估 typescript-eslint 的浮动 Promise 检查，先核算类型信息和 CI 时间成本。格式检查与自动修复分开。
- **边界**。一两个禁止导入可用现有 ESLint 规则。在已有依赖图工具的仓库沿用其基线。若无工具，先记录允许调用的公共入口与真实反例，说明目前依赖评审。

## 处理存量

| 方法 | 能保证什么 | 不能假定什么 |
|---|---|---|
| 现有 lint-staged 或按变更文件检查 | 限制文件集合。列出基准分支和工作目录 | 同一文件内的历史问题仍可能出现。本地 Hook 不保证合并时执行 |
| Biome VCS | 已启用 VCS 且可读取正确基准时，按仓库前缀运行 `biome ci --changed`，核对版本对已提交差异的定义 | 不假定覆盖暂存、未暂存或未跟踪的文件。浅克隆缺基准或空集合不能算通过 |
| ESLint 原生 Bulk Suppressions | 已支持该功能时，按文件和规则记录 error 数量，清理后缩减 | 同一文件同一规则的数量不变时，不能识别旧错换新错。warning 不纳入该基线 |

Biome 示例只合并缺少的键，分支以目标仓库为准。

```json
{
  "vcs": { "enabled": true, "clientKind": "git", "defaultBranch": "main" }
}
```

ESLint 示例仅在维护者明确批准为特定规则冻结历史债务时采用。先保留未抑制的结果，核对插件与规则确已启用，用项目已安装的工具和同一工作目录。首行与末行会写基线，不能作为日常 CI 自动放宽的步骤。

```sh
eslint . --suppress-rule @typescript-eslint/no-floating-promises
eslint .
eslint . --prune-suppressions
```

检查 `eslint-suppressions.json` 的差异，确认只覆盖批准的旧问题，修复后在同一完整范围复查。基线与配置变更需要评审。无需批量修复、生成行内豁免或升级工具。

## 测试与交付

1. 区分运行时单测、集成、类型契约、浏览器端到端测试。Vitest 的 projects、Jest 的 projects、Node 内置测试和 Playwright 可能使用不同目录、匹配模式与启动条件。
2. 本地优先已有定向命令。Vitest 可选 `vitest run 路径`，Jest 可选 `jest --runTestsByPath 路径`。按源码找关联测试时核实版本和模块图。配置、公共 API、跨包或动态依赖变化需扩大范围。不得把未匹配或 watch 等待说成通过。
3. 行为变化补相应断言，缺陷修复补复现测试。PR 用项目已有的非交互命令。逐项说明 CI 矩阵、安装要求、外部服务、前置任务失败的影响和实际受验提交。不要让过滤条件跳过必需检查。
