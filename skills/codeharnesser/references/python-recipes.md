# Python 配方

先确认导入的包、解释器、配置位置和真实执行目录。示例只用于提出备选方案，按现有版本与已批准范围合并。前四阶段不运行。

## 继承环境与边界

| 线索 | 推荐判断 |
|---|---|
| pyproject、uv.lock、poetry.lock、requirements、constraints、tox、nox | 对照 CI 和贡献指南辨别开发、运行与测试环境。沿用 uv、Poetry、pip/venv 或已有会话。识别自动建环境、安装依赖和写锁文件的步骤，不把它们视为只读。 |
| requires-python、版本文件与 CI 矩阵 | 区分库支持的版本范围、本地默认解释器和各任务的版本。测试依赖可能单列在 extra 或 dependency group。 |
| src 布局、平铺包、命名空间包或多服务 | 核对导入名、发行包名、构建后端和工作目录。确认测试实际引用工作区代码还是已安装版本。保留团队的安装方式，不靠临时改 sys.path 掩盖打包问题。 |
| API、数据任务、库 | 分别追踪路由和异常映射、任务幂等与外部数据写入、公开 API 与兼容边界。用已有模块和测试作为样板。涉及迁移、真实数据或发布时先确认风险边界。 |

## 类型与架构

- 已用 mypy 时，核对实际加载的配置和导入名。可在新模块小范围加严。下面的 `module` 匹配 Python 模块名，替换成实际包名。保留已有更严格的全局设置。

```toml
[[tool.mypy.overrides]]
module = ["shop.domain", "shop.domain.*"]
check_untyped_defs = true
disallow_untyped_defs = true
```

- 已用 Pyright 时，按路径合并到现有 `strict` 列表，沿用当前配置文件。被排除的文件仍可能被导入。避免用全局忽略来消除诊断。若已有 basedpyright 基线，先复用且只审阅收缩差异。

```json
{ "strict": ["src/shop/domain"] }
```

- 两者为备选。按模块加严只能保护对应范围。已有 import-linter 时核对包根、层级与例外，在现有契约上收紧。其他项目先记录依赖方向与允许入口。

## Lint 与存量

保留现有 Flake8、Pylint、Ruff 或 pre-commit 组合，查清各工具在本地和 CI 分别执行什么。缺少 Lint 时可讨论 Ruff 的错误检查。以下片段仅用于现有 pyproject，若已有配置，应合并规则而非重复 TOML 表。先试点并核对项目版本、冲突与例外。

```toml
[tool.ruff.lint]
extend-select = ["E9", "F", "B"]
```

日常先检查再决定是否修。复用已有 CI 的变更文件列表，逐个传入仍存在的 Python 文件路径。保留参数边界，避免把文件名解释成选项。列表为空就记录无适用文件，不能省略参数导致全仓执行。

核对 Ruff 版本、排除项和 `fix`、`fix-only` 设置。直接传文件可能绕过排除项，单用 `--no-fix` 仍可能被 `fix-only` 触发写回。若要遵守排除项且只诊断，可在支持这些选项的版本中提议 `ruff check --no-fix --no-fix-only --force-exclude -- ./shop/orders.py`。替换为真实路径，说明缓存写入。用相同范围的 `--show-files` 核对命中，全部被排除时即使退出码为零也没有验证文件。

文件内旧错也会被报告。没有可靠比较基准时可从干净包开始，记录未覆盖范围。禁止自动批量追加 noqa、放宽旧规则或重置基线。

## 测试与验收

| 证据 | 建议 |
|---|---|
| pytest | 查 testpaths、python_files、addopts、markers、conftest、插件与环境变量名。区分默认、显式选择和被过滤的套件。已用 pytest 时可按真实 node ID 定向运行，如 `pytest tests/test_orders.py::test_retry`。收集也会导入代码，只在阶段 5 获准后执行。 |
| unittest、tox、nox | 保留现有发现路径和 session 参数。追踪会话中的依赖安装、测试与报告，不把会话定义等同于 CI 调用。 |
| 测试管理 | 配置文件和依赖无法证明有测试。零项收集、全部跳过、预期失败与断言通过分开汇报。行为变化补相应测试，先使用已有 fixture 和隔离资源。 |
| CI | 对照工作目录、解释器矩阵、前置服务及触发事件。命令需要数据库、容器、凭据或网络而条件不足时，报告阻塞与未验证范围。不得换用生产资源，或删除断言、增加 skip/xfail 来放行。 |
