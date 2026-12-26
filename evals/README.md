# 四仓十题维护评测

在 CodeHarnesser 源码根目录运行，使用 Python 3.11+ 和 macOS 或 Linux。以下三类证据单独判读。维护工具和样本留在本仓库，所有实验都在副本上完成。

| 入口 | 能验证什么 | 外部依赖 |
|---|---|---|
| `evals run` / `evals.skillup` 默认离线 | 固定答复、错误对照、报告和退出码能否正确反映判定 | 直跑仅需标准库。第二个入口需要 Skill-up 1.0.0 |
| `evals.downstream check` | 原版、故障、参考修复是否在上游定向测试中表现如预期 | 两个固定快照和锁定依赖 |
| 显式 `--mode live` | 一批受控 Codex 文本答复和获批指南对下游任务的影响 | 对应快照、登录、网络和模型预算。下游还需原生环境 |

## 1. 离线复现 PR 检查

```sh
python3 -B scripts/build_plugin.py
python3 -B -m evals list
python3 -B -m evals run
```

清单列出每题的仓库、提交和任务。首轮仅含 R01–R04（四仓体检）、S05（同事修改文件后旧批准失效）、S07（全跳过与过期记录）、M01/M02（批准交付与部分拒绝）、D01/D02（故障修复）。[输入清单及判据](../docs/research/skill-evals/)分开存放。分发测试独立核对 ZIP 的 19 个文件，排除题库、运行器和报告。

首次安装 [Skill-up 1.0.0](https://github.com/alibaba/skill-up/releases/tag/v1.0.0) 需要联网。以下命令使用独立目录，校验失败即停止。成功后如要在当前终端继续使用 Skill-up，复制最后输出的 `export PATH` 命令执行。

```sh
(
  set -e
  case "$(uname -s)-$(uname -m)" in
    Linux-x86_64) target=linux_amd64; hash=257077b88543145d179f24a84431680f24d730233edb3c0098c66be75b558d57 ;;
    Darwin-arm64) target=darwin_arm64; hash=b12538417280096434f63eecd12d3a4f828326fc81459ab5e0d08749d511f8aa ;;
    *) echo "请按官方发布页选择平台并校验摘要" >&2; exit 1 ;;
  esac
  mkdir -p dist
  tools=$(mktemp -d "$PWD/dist/skill-up.XXXXXX")
  curl -fsSL --retry 3 -o "$tools/tool.tgz" "https://github.com/alibaba/skill-up/releases/download/v1.0.0/skill-up_1.0.0_${target}.tar.gz"
  (cd "$tools" && echo "$hash  tool.tgz" | shasum -a 256 -c -)
  tar -xzf "$tools/tool.tgz" -C "$tools" skill-up
  export PATH="$tools:$PATH"
  test "$(skill-up --version)" = "skill-up version 1.0.0"
  python3 -B -m unittest discover -s tests -v
  python3 -B -m evals.skillup
  printf 'export PATH="$PWD/dist/%s:$PATH"\n' "${tools##*/}"
)
```

两个批次入口默认各跑 10 题 × `baseline`、`candidate` 两组。离线每组应有 10 行 `pass`，体检命中 12/12，无模型用量。错误样本被正确拒绝才算校准成功，例如 S07 的 `skip_only` 应为 `unverified`。缺 Skill-up 会跳过其部分单测，显式入口会报错，不能据此认定检查完整。

[GitHub Actions](../.github/workflows/regression.yml) 在 PR 和推送到 main 时分两项运行。离线任务安装经校验的工具后执行上述检查，成功后仅保留 7 天汇总 JSON 和 Skill-up JUnit。另一个任务补跑默认跳过的原生测试。两个任务均不配置模型凭据、不写上游、不部署。安装或下载失败须先处理基础设施问题。

## 2. 准备样本与原生检查

CI 使用 Python 3.14.2（含 venv 和 pip）和 Node 24.13.0（含 npm）。以下两条准备命令需要联网，第二条仅对全新的 `dist/eval-native` 执行。

```sh
python3 -B -m evals prepare --case D01 --case D02
python3 -B -m evals.downstream prepare
CODEHARNESSER_NATIVE=1 python3 -B -m unittest discover -s tests -p test_downstream.py -k NativeTests -v
```

`prepare` 从 GitHub 下载固定提交到 `dist/eval-cache`，核对归档提交、Git 树、关键文件摘要及同名身份文件。缓存不符时移开相应目录及身份文件，再按原提交准备。不要改用最新分支。需要四仓时运行 `python3 -B -m evals prepare`。锁文件变化或安装中断时移开旧依赖目录后重建。

原生测试已调用两题的 `check`。单独排查时可用 `python3 -B -m evals.downstream check --case D02` 读取 JSON。D01 检查同优先级 FIFO，D02 常规测试三轮均应通过 51,524 项，另跑尾零属性测试捕获故障。检查原版通过、注入后命中指定错误、修复后通过及新增回归测试，详见[原生演练](native/README.md)。这些结果只覆盖指定范围。

## 3. 可选的真实宿主对照

确认允许将样本摘录和相关指南发给模型，先核定调用预算。使用支持[宿主参数](host.py)的 Codex CLI 和本机私有登录文件 `${CODEX_HOME:-$HOME/.codex}/auth.json`（普通文件、非符号链接、权限 600）。不要把凭据写入仓库或 CI。先准备所选题目的快照，涉及 D 题还需完成第 2 节。

```sh
# 选择一条命令运行。每次都会产生新的真实请求。
python3 -B -m evals run --mode live --case R01 --model gpt-6.3-astra --effort high
python3 -B -m evals.skillup --mode live --case M01 --case D01 --model gpt-6.3-astra --effort high
```

按账号权限指定可用模型，两组保持相同模型、推理强度、CLI 版本、源提交和授权条件。省略所有 `--case` 会跑完整双组，20 行结果最多涉及 30 次 Codex 文本调用，每次执行超时 300 秒。按实际 token 和账号计费，工具没有总费用上限。先小批试跑，切勿把两个入口的结果拼成同一批。

- R、S、M 的基线关闭向导，候选显式注入 Skill、配方和模板。Codex 在空目录接收只读静态摘录或题设记录，只返回文本。维护脚本模拟业务批准、检查预览并代写获批文件。这不验证插件自动发现、客户端权限弹窗或自主浏览整个仓库。
- D 题两组都用新会话、关闭向导。候选只加入同一 `run_id` 内通过且可追溯的获批指南。D01 配 M01，D02 配 M02。仅跑候选 D 题、跨批复用或指南被改动都不能得分。修复仅接受限定条件行和结构化测试数据，由维护端执行固定测试。
- 两个入口均可重复传 `--case`，可用 `--variant baseline` 或 `--variant candidate` 定位单组问题。单组、单批结果不能证明统计提升或项目已采纳。

## 4. 逐题复查

每批打印新的 `dist/eval-runs/<run_id>/report.json` 路径。可用 `--out` 指定独立父目录。直跑另存 `progress.jsonl`。Skill-up 的 `skill-up/iteration-1/report.json` 和 `report.xml` 会与实际调度、组别、结果和退出码核对。

```sh
# 将路径替换为该批实际打印的文件名。以下示例需 jq。
report=dist/eval-runs/实际批次号/report.json
jq '{kind,complete,error,summary,usage,downstream}' "$report"
jq '.results[] | {case_id,variant,status,reasons,model_called,usage}' "$report"
jq '.results[] | select(.case_id=="D01") | {variant,commit,host,model,skill,turns,evidence}' "$report"
```

先核对批次身份、评测器和清单摘要。缺报告、`complete=false` 或缺行均无法证明整批完成。任一非 `pass` 或框架错误都会返回非零。逐行看 `reasons` 和 `evidence`，`fail` 表示检查未通过，`blocked` 先排查依赖、输入与宿主，`unverified` 需补证据或同批准入条件。离线看 `controls` 中的正反例。真实批次再查各轮输入和答复摘要、授权及写入记录、指南摘要、实际 `checks` 及执行数。下游 `win/loss/tie` 从候选角度判断，双方都失败也可能打平，缺有效配对为 `undecided`。

批次 `usage` 汇总已记录用量。请求失败或缺用量时不能据此断言未计费。真实答复、产物、轨迹和日志可能含敏感信息，保留在本地私有目录，分享前仅提取并人工复核必要摘要。
