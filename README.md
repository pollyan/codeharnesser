# CodeHarnesser

帮助团队为已有的 TypeScript、Node.js 和 Python 项目建立 AI 编码指南。它先读仓库，和维护者核对哪些做法值得保留、哪些操作必须先请示，再预览要写入的文档。项目继续使用自己的测试、Lint 和 CI。

## 第一次试用

把 ZIP 完整解压到目标项目之外的独立目录，保留隐藏目录。打开 [SKILL.md](skills/codeharnesser/SKILL.md) 即可离线阅读向导和它链接的配方、模板。试读无需安装插件、Python 或专用命令行工具。

要体检项目，在 Coding Agent 中打开目标仓库，指定上面这份 `SKILL.md` 的绝对路径，确保宿主能读取相邻资源，然后输入下面这句话。

> 用 CodeHarnesser 只读体检当前仓库。按模块列出开发命令、测试资产、CI 实际调用和存量规则冲突，给出文件依据。先不改文件，不运行项目命令。

例如，仓库声明了测试框架，但 PR 脚本只跑编译。体检会分别列出测试配置、找到的用例和流水线调用，指出还需要确认的地方。未见运行记录时不会报告通过。

准备建制时继续说“基于这次体检逐项讨论团队约定，先给我完整差异预览”。只想更新一处时，可以直接说“只核对新增服务的测试入口，保留其他手写规则”。

## 五阶段向导

| 阶段 | 维护者会看到什么 |
|---|---|
| 1. 核对项目 | 每个模块的技术栈、真实入口、测试与 CI、待确认项。仅体检时到此结束。 |
| 2. 补充团队经验 | 根据实际路径询问禁改区、审批人、历史事故和经常返工的约定。 |
| 3. 分主题决定 | 依次讨论架构、编码、风险、验证。保留已有工具，标明每项建议的依据和代价。 |
| 4. 审阅差异 | 预览根 `AGENTS.md`、需要的专题文档及宿主桥接。明确同意后才写。重跑时只展示新增或变化的部分。 |
| 5. 可选接入 | 单独确认是否改配置、安装依赖或执行命令。可以只交付文档。 |

项目留下的是根索引、按需展开的 Markdown 指南和团队选择的标准配置。卸载 Skill 后仍可使用。文档里的停手规则依靠宿主遵守，强制拦截还需要托管平台和 CI 的相应设置。

## 作为本地插件使用

只选你使用的宿主。从**解压目录**执行相应命令。安装会更改宿主的本地插件配置，可能写入缓存。使用期间保留解压目录。安装插件本身不会把指南写入目标项目。

**Codex** 注册本地市场并安装。在新会话中选择 CodeHarnesser，插件中的 Skill 可能显示为 `codeharnesser:codeharnesser`。

```sh
codex plugin marketplace add "$PWD"
codex plugin add codeharnesser@codeharnesser-local
codex plugin list --marketplace codeharnesser-local
```

**Antigravity** 先校验，再安装。

```sh
agy plugin validate . --strict
agy plugin install "$PWD"
agy plugin list --json
```

**Claude Code** 可在目标项目中用 `claude --plugin-dir "/插件解压目录的绝对路径"` 临时加载。要长期使用，从解压目录执行以下命令。

```sh
claude plugin validate . --strict
claude plugin marketplace add "$PWD"
claude plugin install codeharnesser@codeharnesser-local
claude plugin list --json
```

**Cursor** 包内提供 `.cursor-plugin/plugin.json` 和同一份 `skills/`。请在实际客户端核对能否发现和调用。也可先按上面的方式直接试读。

### 卸载

| 宿主 | 卸载插件 | 移除本地市场（仅限本次新增且无人共用） |
|---|---|---|
| Codex | `codex plugin remove codeharnesser@codeharnesser-local` | `codex plugin marketplace remove codeharnesser-local` |
| Antigravity | `agy plugin uninstall codeharnesser` | 无需操作 |
| Claude Code（持久安装） | `claude plugin uninstall codeharnesser@codeharnesser-local` | `claude plugin marketplace remove codeharnesser-local` |

先卸载插件，再按需移除市场。宿主可能保留缓存。确认没有其他用户或宿主引用后，才可删除本次解压的目录。卸载不影响项目里的 `AGENTS.md`、专题指南、测试和 CI 配置。

## 维护与分发

仅打包和分发测试需要 Python 3.8+ 标准库。在**源码仓库根目录**执行以下命令。测试在临时目录构建，无需现成 ZIP。第二条命令生成 `dist/codeharnesser-0.1.0.zip`，可重复执行以更新同版本试用包。

```sh
python3 -B -m unittest discover -s tests -p test_plugin.py -v
python3 -B scripts/build_plugin.py
```

维护评测需要 Python 3.11+。在源码仓库执行 `python3 -B -m evals run` 可离线校准四仓十题，无需模型或上游快照。完整回归、Skill-up 对照、原生测试和可选的真实宿主评测见源码中的 `evals/README.md`。题库、评测脚本和报告均不随 ZIP 分发。

每个宿主共用 [同一个向导](skills/codeharnesser/SKILL.md)、[四份参考资料](skills/codeharnesser/references/)和[六份模板](skills/codeharnesser/assets/)。本地试用包不包含研究原文、开发仓库自己的指令或测试数据。源码仓库的 `docs/README.md` 汇总了规格、调研、ADR 和验收记录。

清单按 [Codex](https://developers.openai.com/plugins/build/plugins)、[Claude Code](https://code.claude.com/docs/en/plugins/manifest-reference)、[Cursor](https://cursor.com/docs/plugins/building) 和 [Antigravity](https://antigravity.google/docs/build-plugins/) 的本地插件布局组织。版本 0.1.0 供本地试用，未提交到公共插件市场。
