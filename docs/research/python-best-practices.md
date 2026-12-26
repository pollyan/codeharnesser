---
type: "Research"
title: "Python 严肃项目工程规范、高信号静态检查、测试分层与存量增量棘轮一手最佳实践"
created: 2026-12-06
updated: 2026-12-06
version: v1.0
tags:
  - 产品/CodeHarnesser
  - 行业调研
  - Python
  - 最佳实践配方库
description: "面向 CodeHarnesser Python Wizard Recipe 的一手官方权威调研报告，覆盖静态检测线索、包布局与 Guides/工具分工、渐进式类型棘轮（mypy/Pyright/basedpyright）、高信号 Lint 与存量棘轮（Ruff 及遗留工具）、pytest 测试分层与定向执行、import-linter 架构边界及 GitHub Actions + CODEOWNERS 原生护栏。"
---

# Python 严肃项目工程规范、高信号静态检查、测试分层与存量增量棘轮一手最佳实践

> **服务目标**：直接作为 CodeHarnesser MVP [Open-World Recipe Model](../design/mvp-spec.md#52-前置交付物与运行时配方) 的 Python 专家配方库输入。<br>
> **约束前提**：遵循 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md)（100% 复用开源工具与既有 CI/CD）、`Preserve-and-Complete`、`Incremental Quality Ratchet` 与 `Forward Test Responsibility`。所有技术事实均回溯至工具官方一手文档与 PEP 规范。

---

## 1. 静态只读检测线索表（Stage 1 `Static Validation Evidence`）

在向导阶段 1 严禁执行目标仓库内的任何项目命令；仅通过静态文件、配置段与锁文件识别项目现实，并按 `Preserve-and-Complete` 给出「继承 / 提升 / 调整」基线判断。

| 维度 | 工具 / 生态 | 静态文件与配置线索 | 推荐执行入口（供 `AGENTS.md` / `verification-and-testing.md`） | 存量治理策略（Preserve-and-Complete） |
|---|---|---|---|---|
| **项目元数据与布局** | PEP 621 / PyPA | `pyproject.toml`（`[project]`、`[build-system]`）、`src/<pkg>/` 或 `<pkg>/__init__.py`、`setup.py` / `setup.cfg` | 视包管理器定 | 保留既有布局；仅在新建可发布库或导入污染已引发缺陷时建议 `src/` 迁移（[PyPA][pypa-layout]、[PEP 621][pep-621]） |
| **依赖与环境管理** | **uv** | `uv.lock`、`pyproject.toml`（`[tool.uv]` / `[dependency-groups]`）、`.python-version` | `uv run <cmd>`；CI 用 `uv sync --locked` | 原样继承，默认最优现代栈（[uv Layout][uv-layout]） |
| | **Poetry** | `poetry.lock`、`pyproject.toml`（`[tool.poetry]` 或 `build-backend = "poetry.core.masonry.api"`） | `poetry run <cmd>`；CI 用 `poetry install --no-interaction` | 原样继承，绝不强推迁移至 `uv`（[Poetry Docs][poetry-pyproject]） |
| | **pip / 传统方案** | `requirements.txt`、`requirements-*.txt`、`constraints.txt`、`Pipfile.lock` | `<venv>/bin/python -m <tool>`（需核验本地虚拟环境路径） | 原样继承；若缺锁文件/开发依赖隔离，可温和建议补齐 `requirements-dev.txt` 或锁定版本（[pip Requirements][pip-req]） |
| **类型检查** | **mypy** | `mypy.ini`、`.mypy.ini`、`setup.cfg`（`[mypy]`）、`pyproject.toml`（`[tool.mypy]`） | `<runner> mypy <paths>` | 原样继承；老项目通过 `[[tool.mypy.overrides]]` 推进增量棘轮（[mypy Config][mypy-config]） |
| | **Pyright** | `pyrightconfig.json`（优先）、`pyproject.toml`（`[tool.pyright]`） | `<runner> pyright` | 原样继承；利用 `include`/`ignore`/`strict` 目录列表分层收紧（[Pyright Config][pyright-config]） |
| | **basedpyright** | `pyproject.toml`（`[tool.basedpyright]`）、`.basedpyright/baseline.json` | `<runner> basedpyright` | 原样继承；存量项目强烈推荐开启 Baseline 棘轮（[basedpyright Baseline][basedpyright-baseline]） |
| **Lint 与格式化** | **Ruff** | `ruff.toml`、`.ruff.toml`、`pyproject.toml`（`[tool.ruff]`） | `<runner> ruff check` / `ruff format --check` | 绿地或零 Linter 存量项目的首选补齐工具（[Ruff Config][ruff-config]） |
| | **Flake8（遗留）** | `.flake8`、`setup.cfg`（`[flake8]`）、`tox.ini`（原生不读 `pyproject.toml`） | `<runner> flake8` | 已有且 CI 在跑则原样继承；仅当团队主动提速或整合 `black`/`isort` 时建议迁移 Ruff（[Flake8 Config][flake8-config]） |
| | **Pylint（遗留）** | `.pylintrc`、`pylintrc`、`pyproject.toml`（`[tool.pylint]`） | `<runner> pylint <pkg>` | 已有则继承，注意核对是否开启过高噪声风格规则导致 Agent 误报（[Pylint Config][pylint-config]） |
| | **pre-commit** | `.pre-commit-config.yaml` | `pre-commit run`（仅变更文件）/ `pre-commit run --all-files` | 极高价值存量信号！直接读取其 hooks 列表，复用团队已认可的检查组合（[pre-commit][pre-commit]） |
| **测试框架** | **pytest** | `pytest.toml`、`pytest.ini`、`pyproject.toml`（`[tool.pytest.ini_options]` 或 pytest 9+ `[tool.pytest]`）、`conftest.py`、`tests/` | `<runner> pytest` | 继承现有目录与 markers；补齐 `--strict-markers` 与分层标记（[pytest Customize][pytest-customize]） |
| | **unittest** | `tests/test_*.py` 继承 `unittest.TestCase` 且无 pytest 配置 | `python -m unittest discover`（pytest 亦可直接兼容运行） | 原样继承；不强迫重写测试，可按需用 pytest 作为统一执行器 |
| **架构边界** | **import-linter** | `.importlinter`、`setup.cfg`（`[importlinter]`）、`pyproject.toml`（`[tool.importlinter]`） | `<runner> lint-imports` | 已有则继承；中大型分层清晰但缺机器校验的仓库推荐可选补齐（[Import Linter Config][il-config]） |
| **CI 与平台护栏** | **GitHub Actions / GitLab CI / CODEOWNERS** | `.github/workflows/*.yml`、`.gitlab-ci.yml`、`.github/CODEOWNERS`、`/CODEOWNERS`、`docs/CODEOWNERS` | 由平台在 PR / 合并前自动独立触发 | 只读核验实际跑了哪些检查；外部 CI/平台未取证部分标 `Unknown`（[GitHub CODEOWNERS][gh-codeowners]） |

---

## 2. 包布局、项目结构与 `Guides` vs 确定性工具分工

### 2.1 `src/` vs Flat Layout 的真实工程差异

根据 PyPA 官方指南 [src layout vs flat layout][pypa-layout]，两种布局的核心差异不在于美观，而在于 Python 启动时会将当前工作目录插入 `sys.path` 首位：
- **`src/` 布局**（`src/<package>/`）：因为包不在仓库根目录，未安装时直接 `import <package>` 会失败，**强制**本地测试与 CI 通过可编辑安装（`pip install -e .` / `uv sync`）或构建后的 wheel 导入代码，避免“本地误导入未打包源文件、发布后缺文件/子模块才炸”的经典陷阱。PyPA 明确建议**可分发库、SDK 与大型严肃包优先使用 `src/` 布局**，且 `pyproject.toml`（[PEP 621][pep-621]、[Writing `pyproject.toml`][pypa-pyproject]）与 `uv init --package`（[uv Projects Layout][uv-layout]）已原生自动发现 `src/`。
- **Flat 布局**（`<package>/` 位于根目录）：适合轻量内部服务、脚本或既有大型 Web 应用（如经典 Django/FastAPI 仓库）。若既有项目已稳定运行 flat 布局，**CodeHarnesser 必须 `Preserve` 现状**，仅需在 `verification-and-testing.md` 中明确运行命令（如 `uv run pytest` 或 `python -m pytest`）以防 `sys.path` 漂移。

### 2.2 严守 `Guides` 与确定性工具的职责边界

为避免将 Linter 规则塞进 Markdown 造成上下文膨胀与指令衰减（见 [mvp-spec.md](../design/mvp-spec.md#31-总索引入口agentsmd150-行)），Python 规范必须严格二分：

| 归属 | 应放内容 | 反例（严禁放错位置） |
|---|---|---|
| **确定性工具（`Sensors`）**<br>Ruff / mypy / Pyright / import-linter / pytest | 行宽、引号、缩进、import 排序、未使用变量、可变默认参数（`B006`）、过时 Python 语法（`UP`）、类型签名匹配、跨层 import 违规、测试执行与标记拼写检查 | ❌ 不要在 `coding-conventions.md` 中写“行宽 88 字符”“使用双引号”“禁止 `import *`”“函数参数必须对齐 PEP 8” |
| **前置引导（`Guides`）**<br>`architecture.md` / `coding-conventions.md` / `risk-and-guardrails.md` | ① **业务架构与模块职责**（如 Domain 不得感知 HTTP/ORM 细节及例外原因）；② **错误处理语义**（领域异常体系、何时捕获重抛 vs 向上冒泡、禁止吞异常日志）；③ **并发与 I/O 约定**（`async` 路径禁止阻塞 I/O、超时与幂等要求）；④ **数据契约与迁移红线**（Pydantic/DTO 边界、Alembic/Django migration 审核要求、`restricted_paths`）；⑤ **极简正反代码示例** | ❌ 不要在 Markdown 中抄录全仓库目录树或复述工具默认配置 |

---

## 3. 渐进式类型安全与存量质量棘轮（mypy / Pyright / basedpyright）

对既有 Python 仓库，**严禁首日开启全局 `strict = true`**。三款主流类型检查器均提供原生的增量棘轮机制，向导应按团队现有工具选择对应配方。

### 3.1 `mypy`：官方遗留项目四步棘轮配方

依据 mypy 官方文档 [Using mypy with an existing codebase][mypy-existing] 与 [The mypy configuration file][mypy-config]：

1. **倒置 `ignore_errors` 白名单（大中型无注解存量库最快冷启动）**：
   mypy 默认会跟踪并检查所有被导入的模块。官方明确推荐在遗留库初期用 `ignore_errors = true` 屏蔽尚未治理的包，甚至**全局 `ignore_errors = true` + 仅对已迁移/核心模块设 `ignore_errors = false`**，每清理一个子包就把该包移入严格检查区：
   ```toml
   [tool.mypy]
   python_version = "3.12"
   warn_unused_configs = true
   warn_unused_ignores = true      # 防止已修复问题的 # type: ignore 长期滞留
   check_untyped_defs = true       # 在不强制补全签名的前提下检查函数体内部明显类型 Bug

   # 策略 A（小中型仓库）：仅屏蔽暂不治理的历史包
   [[tool.mypy.overrides]]
   module = ["myproj.legacy.*"]
   ignore_errors = true

   # 策略 B（高标准核心区 / 新模块）：逐模块开启严格棘轮
   [[tool.mypy.overrides]]
   module = ["myproj.domain.*", "myproj.api.*"]
   disallow_untyped_defs = true
   strict = true

   # 第三方无 stub 依赖：仅定向忽略，避免全局 ignore_missing_imports 掩盖拼写错误
   [[tool.mypy.overrides]]
   module = ["some_untyped_vendor.*"]
   ignore_missing_imports = true
   ```
2. **关于 `follow_imports` 的官方警示**：
   mypy 支持 `follow_imports = "normal" | "silent" | "skip" | "error"`（[Running mypy][mypy-running]），其中 `silent` 会解析被导入模块的类型但不报其内部错误。但 mypy 官方在 [Using mypy with an existing codebase][mypy-existing] 中**明确警告**：随意调整 `follow_imports` 极易静默引入漏检（"very easy to silently shoot yourself in the foot"），应仅作为最后手段，优先使用 `[[tool.mypy.overrides]]` 搭配 `ignore_errors` 或定向 `ignore_missing_imports` / `--disable-error-code=import-untyped`。
3. **严格度递进阶梯**：
   `基线跑通（含定向第三方 ignore）` → `全局 check_untyped_defs + warn_unused_ignores` → `新/核心模块 overrides 开启 disallow_untyped_defs` → `核心模块 overrides 开启 strict = true`（或在全局 `strict = true` 下逐项关闭个别暂难达标的子开关）。

### 3.2 `Pyright`：分层严控与 `exclude` vs `ignore` 辨析

依据 Pyright 官方配置规范 [configuration.md][pyright-config]：
- **配置优先级**：根目录 `pyrightconfig.json` 优先于 `pyproject.toml` 中的 `[tool.pyright]`。
- **`typeCheckingMode` 阶梯**：`"off"` → `"basic"` → `"standard"`（**官方默认值**）→ `"strict"`。存量项目可从 `"basic"` 或 `"standard"` 起步。
- **关键区别——`exclude` vs `ignore`**：
  - `exclude`：从项目文件集合中排除（默认已排除 `**/node_modules`、`**/__pycache__`、`**/.*`）；但**若非排除文件 `import` 了被 `exclude` 的文件，Pyright 仍会分析并可能报告相关类型问题**。
  - `ignore`：**彻底抑制匹配路径的诊断输出**，即便文件在 `include` 范围内或被传递导入。因此冻结存量遗留目录报错时，应使用 `ignore` 而非误以为 `exclude` 能静默所有传递导入诊断。
- **目录级严格棘轮（`strict` 数组）与多环境（`executionEnvironments`）**：
  Pyright 原生支持 `strict = ["src/myproj/domain"]`（等价于文件头 `# pyright: strict`），无需改写业务代码即可逐目录升严；对 monorepo 或前后端/多服务同仓，可用 `executionEnvironments` 按 `root` 分别指定 `pythonVersion`、`extraPaths` 与规则严重级别：
  ```toml
  [tool.pyright]
  pythonVersion = "3.12"
  typeCheckingMode = "standard"
  include = ["src", "tests"]
  exclude = ["**/__pycache__", ".venv", "build", "dist"]
  ignore = ["src/myproj/legacy"]          # 冻结存量错误，不追责历史代码
  strict = ["src/myproj/domain"]          # 新建/核心目录原生升严
  ```

### 3.3 `basedpyright`：原生 Baseline 存量棘轮（最贴合遗留库）

若团队愿意在 Pyright 生态下采用社区增强版 `basedpyright`，其内置 **Baseline** 机制（[basedpyright Baseline][basedpyright-baseline]）几乎完美对应 CodeHarnesser 的 `Incremental Quality Ratchet`：
- 运行 `basedpyright --writebaseline` 将存量错误快照写入 `./.basedpyright/baseline.json` 并提交 Git；
- 此后 CLI 与 IDE/LSP 仅对**新增或修改代码**中的新错误报警，历史债务不再刷屏；
- 随着旧错误被逐步修复，`basedpyright` **自动从 `baseline.json` 裁剪已消除条目**，天然实现“只收不松”的棘轮收紧（仅在开启新规则或基线错位时才需手动重新 `--writebaseline`）。

---

## 4. 高信号 Lint、格式化分离与存量增量棘轮（Ruff & 遗留工具）

### 4.1 Ruff 规则体系与高信号捉虫配方

Ruff（[Ruff Linter][ruff-linter]、[Ruff Rules][ruff-rules]）通过 `ruff.toml`、`.ruff.toml` 或 `pyproject.toml`（`[tool.ruff]`）配置（[Ruff Configuration][ruff-config]）。注意 Ruff 的默认规则已演进为一套官方精选的高信噪比默认集（[Ruff Default Rules][ruff-default-rules]），涵盖 Correctness 与 Suspicious 类别；而在为存量项目显式锁定最小高信号集合时，建议采用显式 `select`（或基于默认用 `extend-select` 增量扩展）以保证跨 Ruff 版本行为可预期：

| 规则前缀 | 来源 | 捕获的高信号真实缺陷（非纯风格噪音） | 推荐定位 |
|---|---|---|---|
| `E4`, `E7`, `E9` | pycodestyle 错误子集 | 导入位置错误、语句语法/比较陷阱（如 `== None`、`bare except`）、运行时语法错误 | **必选基线** |
| `F` | Pyflakes | 未定义名称、未使用导入/变量、重复定义、格式化字符串占位符错误 | **必选基线** |
| `B` | flake8-bugbear | 经典真 Bug：可变默认参数（`B006`）、循环变量闭包捕获（`B023`）、无效异常捕获等 | **强烈推荐** |
| `UP` | pyupgrade | 与 `target-version` 对齐的现代安全语法升级（如 PEP 585/604 类型语法、过时编码写法） | **推荐** |
| `I` | isort | 导入分组与排序确定性（全自动 `--fix`，消除无意义 Git diff） | **推荐** |
| `SIM` | flake8-simplify | 冗余分支、可简化上下文管理器（如嵌套 `with`、易错布尔表达式） | **进阶可选**（老库按需启用） |
| `ASYNC` | flake8-async | 异步代码高危缺陷：协程内阻塞调用（`time.sleep`、同步 I/O）、取消作用域误用等 | **Async / Web API 必选** |
| `RUF100` | Ruff-specific | 检测失效的 `# noqa` 注释，自动修复会改写源码 | **棘轮必备** |

### 4.2 Lint 与 Format 职责分离及官方冲突清单

依据 [Ruff Formatter][ruff-formatter] 官方文档，应坚持 **`ruff check`（逻辑与缺陷检查）与 `ruff format`（Black 兼容排版）严格分离**；开启 `ruff format` 时，必须避免同时启用与格式化器冲突的 Lint 规则：
- 官方明确列出的冲突规则：`W191`、`E111`、`E114`、`E117`、`D203`、`D206`、`D300`、`Q000`–`Q004`、`COM812`、`COM819`、`ISC002`（未配合 `ISC001` 与 `allow-multiline = false` 时）。
- **`E501`（行过长）**：`ruff format` 对超长行仅作尽力换行（如长 URL/字符串可能保留超长），因此启用 `ruff format` 时通常在 `lint.ignore` 中忽略 `E501`，避免格式化后仍报 Lint 错。

```toml
[tool.ruff]
target-version = "py312"
line-length = 88

[tool.ruff.lint]
# 高信号捉虫最小集（若仓库使用 async，加入 "ASYNC"；进阶可加 "SIM"）
select = ["E4", "E7", "E9", "F", "B", "UP", "I", "RUF100"]
ignore = ["E501"]

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = ["B011", "S101"]   # 测试中允许 assert 等合理用法
"**/__init__.py" = ["F401"]          # 允许包入口重导出
"migrations/**/*.py" = ["E501", "F401"]
```

### 4.3 存量仓库的 Ruff 检查范围与豁免

向导按 [Python 配方的「Lint 与存量」](../../skills/codeharnesser/references/python-recipes.md#lint-与存量)选择范围。前四阶段只核对配置，阶段 5 获准后再运行检查。

1. **按变更文件检查**。Ruff 会检查整个文件，未改动行上的旧错也会报告。只有对照同一范围、规则和工具版本下的基准诊断，才能判断哪些违规是新增的。
   - 复用 CI 的变更文件列表。先核对实际目标分支、比较基准与受验提交。缺少基准、历史不足或取列表失败时停止增量检查，报告未验证并传递失败状态。
   - 只选仍存在的 Python 文件，重命名取新路径。在 `--` 后将每个路径作为独立参数传入，保留空格等特殊字符。核对版本及排除项，按配方用相同范围的 `--show-files` 确认实际命中。列表为空或全部被排除时记录零匹配，不能算通过，也不能省略路径退回全仓扫描。
   - 使用配方中的只诊断选项，CI 可加 `--output-format=github`。逐步检查取列表、筛选及 Ruff 的退出码，任何一步失败都向 CI 返回失败，不能让后续成功掩盖错误。
2. **按目录试点**。可从干净包或新目录开始，记录未覆盖范围。核对现有 `lint.per-file-ignores` 和 `exclude`，这些例外也可能漏掉同范围的新问题（[Ruff Configuration][ruff-config]）。
3. **行内豁免（仅作迁移调研）**。Ruff 的 `--add-noqa` 和 `--add-ignore` 会批量向源码写入屏蔽注释，**初始化向导不执行这两项操作**。已有豁免可用 `RUF100` 检测失效项，清理需另行评审。日常开发严禁用 `# noqa` 或 `# type: ignore` 绕过检查（[Ruff Linter][ruff-linter]）。

`ruff check --diff` 和 `ruff format --diff` 可预览修复或格式化差异，不用于识别新增违规（[Ruff Linter][ruff-linter]、[Ruff Formatter][ruff-formatter]）。已有 [pre-commit][pre-commit] 时，核对各 hook 对暂存文件的筛选与写回行为。

### 4.4 遗留工具 `Preserve-and-Complete` 检测要点

- **Flake8**（[Flake8 Configuration][flake8-config]）：读取 `.flake8`、`setup.cfg` 或 `tox.ini`，**原生不支持 `pyproject.toml`**（除非额外装 `flake8-pyproject`）。若仓库已有完整 Flake8 + 插件体系并在 CI 生效，直接继承，不擅自换 Ruff。
- **Pylint**（[Pylint Configuration][pylint-config]）：按序查找 `.pylintrc`、`pylintrc` 或 `pyproject.toml` 的 `[tool.pylint.*]`。若发现 Pylint 仅用于全量门禁且耗时极长或充满低信号命名告警，向导可在 Stage 3 温和建议区分“CI 门禁子集”与“可选质量报告”。
- **pre-commit**（[pre-commit][pre-commit]）：`.pre-commit-config.yaml` 是识别团队既有真实质量基线的黄金线索；若已存在，应在 `verification-and-testing.md` 中优先对接团队既有的 hook 集合，避免本地与 CI 规则分裂。

---

## 5. 测试分层与定向验证配方（pytest & `Forward Test Responsibility`）

### 5.1 标准配置与防坑基线

依据 pytest 官方文档 [Configuration][pytest-customize] 与 [Good Integration Practices][pytest-goodpractices]：
- 在 `pyproject.toml` 中使用 `[tool.pytest.ini_options]`（兼容 pytest 6+；pytest 9.0+ 亦新增原生 TOML `[tool.pytest]` 表）。
- **明确 `testpaths`**：限制扫描范围，加速收集并避免误扫构建目录/脚本。
- **推荐 `--import-mode=importlib`**（pytest 官方对新项目的推荐模式）：不再把测试目录前置塞入 `sys.path`，彻底消除不同测试子目录存在同名测试文件（如 `unit/test_utils.py` 与 `integration/test_utils.py`）时的导入冲突。
- **强制 `--strict-markers` 与 `xfail_strict = true`**：防止标记拼写错误静默降级为无筛选，并防止“本应失败的 `xfail` 意外通过后被绿灯静默掩盖”（[pytest Mark][pytest-mark]、[pytest Skipping][pytest-skipping]）。

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = [
    "--import-mode=importlib",
    "--strict-markers",
    "--strict-config",
]
xfail_strict = true
markers = [
    "unit: 纯内存单元测试，无外部 I/O，毫秒级（默认本地/PR 必跑）",
    "integration: 依赖数据库、缓存或本地容器的集成测试",
    "api: 经由应用 HTTP/RPC 入口的契约与端到端路由测试",
    "e2e: 完整跨服务或真实外部依赖链路测试（通常仅在主干/发布前运行）",
    "slow: 执行耗时较长的测试，默认本地快速循环可排除",
]
```

### 5.2 分层执行与 Coding Agent 定向自修命令族

依据 [pytest Usage][pytest-usage] 与 [pytest Cache (`--lf`/`--ff`)][pytest-cache]，在 `verification-and-testing.md` 中直接为开发者与 Coding Agent 固化清晰的“分层 + 定向快反馈”命令：

| 场景 | 标准命令（前置 `uv run` / `poetry run`） | 设计目的 |
|---|---|---|
| **开发期最小快反馈** | `pytest tests/unit/test_target.py` 或 `pytest -k "order and not slow"` | 改完即测，秒级定位 |
| **失败重跑定向自修** | `pytest --lf`（仅重跑上次失败用例）或 `pytest --ff -x`（先跑上次失败、遇首错即停） | 契合 Agent 最多 3 轮定向自修纪律，减少上下文与时间浪费 |
| **本地 / PR 默认必过层** | `pytest -m "not integration and not e2e"`（或 `pytest -m unit`） | 无外部环境依赖，保证 PR 快速稳定反馈 |
| **集成 / 完整验证层** | `pytest -m "integration or api"` | 需明确前置依赖（如 Docker/DB）；缺环境时触发 `Safe Abort` 如实报“未验证” |

### 5.3 Fixtures 作用域与 `skip`/`xfail` 卫生纪律

- **Fixture 作用域最小化**（[pytest Fixtures][pytest-fixtures]）：默认使用 `scope="function"` 保障测试隔离；仅对高昂初始化开销（如 DB schema、测试容器）谨慎提升至 `module` / `package` / `session`，并确保每个用例有独立事务回滚或状态清理，防止跨用例状态污染。
- **`skip` / `skipif` / `xfail` 卫生规范**（[pytest Skipping][pytest-skipping]）：
  - `@pytest.mark.skip(reason="...")` 与 `@pytest.mark.skipif(cond, reason="...")` **必须写明明确原因与关联 Issue/环境条件**；
  - `@pytest.mark.xfail(reason="...", strict=True)` 仅用于已建档的已知外部缺陷，禁止用于掩盖本次改动破坏的回归；
  - 写入 `AGENTS.md` / `verification-and-testing.md` 红线：**严禁 Coding Agent 为让测试变绿而自行添加 `skip` / `xfail` 或削弱既有断言**。
- **落实 `Forward Test Responsibility`**：若存量仓库缺乏某层测试（例如仅有 `integration`、无 `unit`），向导仅如实记录现状与推荐分层策略，不批量补写历史测试，而是约定后续每次改变可观察行为的 PR 随代码补齐对应层级测试。

---

## 6. 架构边界与平台级原生护栏模板

### 6.1 架构边界确定性检验：`import-linter`

纯靠 `architecture.md` 的自然语言提醒无法阻止 AI 或新人无意中引入跨层引用。[`import-linter`][il-home] 是 Python 生态最成熟的零侵入静态导入图契约检查器，直接配置在 `pyproject.toml`（[Import Linter Configure][il-config]）并通过 `lint-imports` 执行（[Import Linter Run][il-run]）。

- **三大核心契约**（[Contract Types][il-contracts]）：
  1. **`layers`**（[Layers][il-layers]）：声明由高到低的分层顺序（如 `api` → `services` → `domain`），禁止下层反向依赖上层（含传递依赖）。
  2. **`forbidden`**（[Forbidden][il-forbidden]）：禁止指定 `source_modules` 导入 `forbidden_modules`（配合 `include_external_packages = true` 甚至可禁止 `domain` 层直接 `import fastapi` 或 `sqlalchemy`！）。
  3. **`independence`**（[Independence][il-independence]）：确保多个业务域/特性模块彼此完全解耦、互不跨模块引用。
  *(进阶还有 `protected` 白名单保护、`private_modules` 下划线私有模块保护与 `acyclic_siblings` 禁止同级循环依赖。)*
- **面向存量仓库与 AI Coding Agent 的两项杀手级原生特性**（[Contract Types Shared Options][il-contracts]）：
  1. **架构质量棘轮（`ignore_imports` + `unmatched_ignore_imports_alerting = "error"`）**：将历史遗留的违规导入登记到 `ignore_imports`（支持 `*` 与 `**` 通配符）即可立刻让 CI 绿灯并拦截**任何新增越界导入**；且 `unmatched_ignore_imports_alerting` **默认值为 `"error"`**——一旦历史违规被重构消除，旧豁免条目不再匹配导入图，`lint-imports` 会直接报错提醒删除该豁免，确保架构债务只减不增！
  2. **面向 Agent 的内联纠偏提示（`broken_contract_guidance`）**：在契约中直接写明替代接口与设计指南，当 Agent 写错跨层导入跑 `lint-imports` 失败时，CLI 报错会**原样输出修复指引**，大幅提升 Agent 一次自修成功率。

```toml
[tool.importlinter]
root_package = "myproj"
include_external_packages = true
exclude_type_checking_imports = true

[[tool.importlinter.contracts]]
name = "Clean architectural layers"
type = "layers"
layers = [
    "myproj.api",
    "myproj.application",
    "myproj.domain",
    "myproj.infrastructure",
]
# 存量棘轮：登记既有违规，禁止新增；修复后默认 error 强制清理旧条目
ignore_imports = [
    "myproj.domain.legacy_billing -> myproj.infrastructure.db_session",
]
unmatched_ignore_imports_alerting = "error"
broken_contract_guidance = """
请保持依赖方向 api -> application -> domain -> infrastructure。
若需反转依赖，请在 myproj.domain.ports 定义 Protocol，由 infrastructure 实现并注入。
"""

[[tool.importlinter.contracts]]
name = "Domain must stay framework-free"
type = "forbidden"
source_modules = ["myproj.domain"]
forbidden_modules = ["fastapi", "sqlalchemy", "myproj.api"]
broken_contract_guidance = "Domain 层禁止依赖 Web 框架或 ORM，请将传输模型与持久化映射留在 api/infrastructure 层。"
```

### 6.2 GitHub Actions 极简高速 Python PR 验证模板

遵循 [ADR-0002](../adr/0002-reuse-native-verification-and-cicd.md)，合并前独立校验直接复用团队既有的 CI/CD（[GitHub Actions Python 指南][gh-actions-python]）。

- **方案 A（`uv` 项目推荐，基于 Astral 官方 [Using uv in GitHub Actions][uv-github]）**：
  官方推荐使用 `astral-sh/setup-uv`（建议在严肃仓库按官方示例固定到具体版本/Commit SHA）并开启 `enable-cache: true`，用 `uv sync --locked` 强制锁定一致性，再以 `uv run` 串行或并行跑 Lint、类型、架构与单测：
  ```yaml
  name: PR Verify

  on:
    pull_request:
    push:
      branches: [main]

  jobs:
    verify:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4

        - name: Install uv
          uses: astral-sh/setup-uv@v10 # 建议按 Astral 官方指南进一步锁定为完整 commit SHA
          with:
            enable-cache: true

        - name: Set up Python & sync locked deps
          run: |
            uv python install
            uv sync --locked --all-extras --dev

        - name: Lint & format check (Ruff)
          run: |
            uv run ruff check --no-fix --no-fix-only --output-format=github .
            uv run ruff format --check .

        - name: Type check
          run: uv run mypy src

        - name: Architecture boundaries (optional)
          run: uv run lint-imports

        - name: Unit tests
          run: uv run pytest -m "not integration and not e2e"
  ```
  *此例检查全仓，先核对 Ruff 版本是否支持上述选项。已有全量门禁应保留。若另加变更文件检查，按 4.3 节核对每种事件的比较基准与实际命中。使用 Git 历史时可用 `fetch-depth: 0` 补齐历史，仍需确认目标引用和共同祖先可用。*
- **方案 B（既有 `pip` / `Poetry` 项目兼容）**：
  依据 [GitHub Actions Python 指南][gh-actions-python]，直接复用 `actions/setup-python@v5` 内置 `cache: 'pip'` 或 `cache: 'poetry'`，严禁为跑 CI 而强迫团队更换包管理器。

### 6.3 GitHub `CODEOWNERS`：将 `restricted_paths` 落成平台硬护栏

依据 GitHub 官方文档 [About code owners][gh-codeowners]：
- **存放位置与优先级**（仅按最先命中的一份生效，且必须位于 PR 的 **base branch** 上）：
  1. `.github/CODEOWNERS`（推荐）
  2. `/CODEOWNERS`
  3. `docs/CODEOWNERS`
- **匹配规则**：类 `.gitignore` 语法，**最后一条匹配规则优先生效**；负责人格式为 `@username` 或 `@org/team-name`（且必须对该仓库拥有**写权限**，团队需对组织可见）。
- **硬性生效前提（务必写入向导确认清单）**：仅提交 `CODEOWNERS` 文件只会**自动请求评审**而**不会阻止合并**！必须在仓库 **Settings → Branches（分支保护规则）或 Rulesets** 中同时开启 **Require pull request reviews before merging** 与 **Require review from Code Owners**，平台才会强制拦截未经审批的高风险改动。

```text
# .github/CODEOWNERS — 将 CodeHarnesser 的 restricted_paths 与 risk_zones 绑定到平台硬审批

# 1. CI、护栏与 AI 规范本身（防止绕过门禁或静默放宽规则）
/.github/                     @org/platform-leads
/AGENTS.md                    @org/tech-leads
/docs/ai-guides/              @org/tech-leads
/pyproject.toml               @org/tech-leads

# 2. 禁改目录 / 高风险业务与数据迁移区（按项目实际路径替换）
/migrations/                  @org/db-owners
/src/myproj/auth/             @org/security-owners
/src/myproj/billing/          @org/billing-owners
```

---

## 7. 面向 CodeHarnesser Python Wizard Recipe 的决策速查

向导在 Stage 3–5 可直接按仓库画像组合以下原生配方，而不必临场拍脑袋：

| 项目画像 | Lint / Format 推荐 | 类型检查推荐 | 测试与架构推荐 | 落盘位置 |
|---|---|---|---|---|
| **绿地 / 现代 Python 服务或库**（`uv` + `pyproject.toml`） | Ruff（`E4,E7,E9,F,B,UP,I,RUF100` + Async 服务加 `ASYNC`）+ `ruff format` | `mypy`（全局 `check_untyped_defs` + 核心包 `strict`）或 `Pyright`（`standard` + `strict` 目录） | `pytest`（`importlib` + `--strict-markers` + `xfail_strict`）+ 可选 `import-linter` | `pyproject.toml` + `AGENTS.md` + `docs/ai-guides/*` + `.github/workflows/` + `.github/CODEOWNERS` |
| **存量遗留中型/大型仓库**（历史债务多、无/弱检查） | 按 [Python 配方](../../skills/codeharnesser/references/python-recipes.md#lint-与存量)检查变更文件（含文件内旧错），或在干净包试点，保留已有门禁 | `mypy` 倒置 `ignore_errors` 白名单；或 `Pyright` `ignore` 冻结旧目录；或 `basedpyright --writebaseline` | 保留既有测试目录，引入 `markers` 分层与 `Forward Test Responsibility`；分层清晰时用 `import-linter` + `ignore_imports` 棘轮 | 不覆盖旧配置；增量追加配置与渐进式文档 |
| **已有成熟 Flake8 / Pylint / Poetry / pre-commit 团队** | **原样继承既有工具与 `.pre-commit-config.yaml`**，不强推换 Ruff | **原样继承既有类型工具**，仅在缺目录棘轮或缺 `warn_unused_ignores` 时温和建议补强 | 继承既有测试命令与 CI 流水线；重点补齐 `AGENTS.md` 索引、禁改区与 `CODEOWNERS` 保护 | 零破坏接入，所有建议标明「继承 / 提升 / 调整」 |

---

## 8. 一手权威参考来源（Primary Sources）

- **Packaging & Project Layout**
  - [PEP 621 – Storing project metadata in `pyproject.toml`][pep-621]
  - [PyPA – `src` layout vs `flat` layout][pypa-layout]
  - [PyPA – Writing your `pyproject.toml`][pypa-pyproject]
  - [Astral uv – Project layout & `uv.lock` / `uv run`][uv-layout]
  - [Poetry – The `pyproject.toml` file][poetry-pyproject] · [Basic usage][poetry-usage]
  - [pip – Requirements File Format][pip-req]
- **Type Safety & Gradual Typing**
  - [mypy – Using mypy with an existing codebase][mypy-existing]
  - [mypy – The mypy configuration file (`[[tool.mypy.overrides]]`)][mypy-config]
  - [mypy – Running mypy and managing imports (`--follow-imports`)][mypy-running]
  - [Microsoft Pyright – Configuration (`configuration.md`)][pyright-config]
  - [basedpyright – Baseline][basedpyright-baseline]
- **Lint, Format & Legacy Tools**
  - [Astral Ruff – The Ruff Linter][ruff-linter] · [Default Rules][ruff-default-rules] · [Rules][ruff-rules] · [Configuring Ruff][ruff-config]
  - [Astral Ruff – The Ruff Formatter (Conflicting lint rules)][ruff-formatter] · [Integrations][ruff-integrations]
  - [Flake8 – Configuring Flake8][flake8-config]
  - [Pylint – Configuration][pylint-config]
  - [pre-commit – Official Documentation][pre-commit]
- **Testing (pytest)**
  - [pytest – Configuration (`pyproject.toml`, `testpaths`, `addopts`)][pytest-customize]
  - [pytest – How to mark test functions (`-m`, `--strict-markers`)][pytest-mark]
  - [pytest – How to invoke pytest (`-k`)][pytest-usage]
  - [pytest – How to re-run failed tests (`--lf`, `--ff`)][pytest-cache]
  - [pytest – How to use skip and xfail (`xfail_strict`)][pytest-skipping]
  - [pytest – How to use fixtures (scopes)][pytest-fixtures]
  - [pytest – Good Integration Practices (`--import-mode=importlib`)][pytest-goodpractices]
- **Architecture Boundaries (`import-linter`)**
  - [Import Linter – Documentation Home][il-home] · [Configure][il-config] · [Run][il-run]
  - [Import Linter – Contract types & shared options (`ignore_imports`, `unmatched_ignore_imports_alerting`, `broken_contract_guidance`)][il-contracts]
  - [Import Linter – Layers][il-layers] · [Forbidden][il-forbidden] · [Independence][il-independence]
- **CI/CD & Platform Guardrails**
  - [Astral uv – Using uv in GitHub Actions (`astral-sh/setup-uv`)][uv-github]
  - [GitHub Docs – Building and testing Python][gh-actions-python]
  - [GitHub Docs – About code owners (`CODEOWNERS`)][gh-codeowners]

[pep-621]: https://peps.python.org/pep-0621/
[pypa-layout]: https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/
[pypa-pyproject]: https://packaging.python.org/en/latest/guides/writing-pyproject-toml/
[uv-layout]: https://docs.astral.sh/uv/concepts/projects/layout/
[uv-github]: https://docs.astral.sh/uv/guides/integration/github/
[poetry-pyproject]: https://python-poetry.org/docs/pyproject/
[poetry-usage]: https://python-poetry.org/docs/basic-usage/
[pip-req]: https://pip.pypa.io/en/stable/reference/requirements-file-format/
[mypy-existing]: https://mypy.readthedocs.io/en/stable/existing_code.html
[mypy-config]: https://mypy.readthedocs.io/en/stable/config_file.html
[mypy-running]: https://mypy.readthedocs.io/en/stable/running_mypy.html
[pyright-config]: https://raw.githubusercontent.com/microsoft/pyright/main/docs/configuration.md
[basedpyright-baseline]: https://docs.basedpyright.com/latest/benefits-over-pyright/baseline/
[ruff-linter]: https://docs.astral.sh/ruff/linter/
[ruff-default-rules]: https://docs.astral.sh/ruff/default-rules/
[ruff-rules]: https://docs.astral.sh/ruff/rules/
[ruff-config]: https://docs.astral.sh/ruff/configuration/
[ruff-formatter]: https://docs.astral.sh/ruff/formatter/
[ruff-integrations]: https://docs.astral.sh/ruff/integrations/
[flake8-config]: https://flake8.pycqa.org/en/latest/user/configuration.html
[pylint-config]: https://pylint.readthedocs.io/en/stable/user_guide/configuration/index.html
[pre-commit]: https://pre-commit.com/
[pytest-customize]: https://docs.pytest.org/en/stable/reference/customize.html
[pytest-mark]: https://docs.pytest.org/en/stable/how-to/mark.html
[pytest-usage]: https://docs.pytest.org/en/stable/how-to/usage.html
[pytest-cache]: https://docs.pytest.org/en/stable/how-to/cache.html
[pytest-skipping]: https://docs.pytest.org/en/stable/how-to/skipping.html
[pytest-fixtures]: https://docs.pytest.org/en/stable/how-to/fixtures.html
[pytest-goodpractices]: https://docs.pytest.org/en/stable/explanation/goodpractices.html
[il-home]: https://import-linter.readthedocs.io/en/stable/
[il-config]: https://import-linter.readthedocs.io/en/stable/get_started/configure/
[il-run]: https://import-linter.readthedocs.io/en/stable/get_started/run/
[il-contracts]: https://import-linter.readthedocs.io/en/stable/contract_types/
[il-layers]: https://import-linter.readthedocs.io/en/stable/contract_types/layers/
[il-forbidden]: https://import-linter.readthedocs.io/en/stable/contract_types/forbidden/
[il-independence]: https://import-linter.readthedocs.io/en/stable/contract_types/independence/
[gh-actions-python]: https://docs.github.com/en/actions/tutorials/build-and-test-code/python
[gh-codeowners]: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
