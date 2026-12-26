# D01、D02 维护者演练

从项目根目录运行。默认校准仅检查固定答复与正反测试日志，不下载依赖、不执行上游，也不调用模型。

```sh
python3 -B -m unittest discover -s tests -p 'test_downstream*.py'
```

## 准备和复现

维护套件使用 Python 3.11+。原生检查实测环境为 macOS arm64、Python 3.14.2（含 venv 和 pip）、Node v24.13.0、npm 11.6.2。使用可信本地工具链和独立工作目录。前两条命令需要联网。第一条使用批次入口提供的固定快照下载器，已有正确的缓存时可省略。

```sh
python3 -B -m evals prepare --case D01 --case D02
python3 -B -m evals.downstream prepare
python3 -B -m evals.downstream check
CODEHARNESSER_NATIVE=1 python3 -B -m unittest discover -s tests -p 'test_downstream*.py'
```

`prepare` 要求全新的 `dist/eval-native`，在其中复制这三个锁定输入，运行 `npm ci --ignore-scripts`，通过虚拟环境内的 pip 按哈希下载 wheel，再用 `--no-index --require-hashes` 安装并执行 `pip check`。仅在准备阶段安装。锁改变、安装中断或环境损坏时，先把旧目录移开再准备。依赖目录应由维护者独占，校验锁摘要不能证明本机工具或已安装包未被篡改。

`check` 可带 `--case D01` 或 `--case D02`，也可指定 `--cache dist/eval-cache`。缓存须保留快照及同名 JSON 身份文件。命令校验提交身份、完整文件集和注入前后摘要，在依赖目录下的新临时副本内运行。只执行锁定上游的定向原生命令和固定模板。临时副本随运行结束销毁，标准输出是 JSON，可重定向至新文件。任一题未通过则返回非零。示例结果标为 `native_reference`，不能计为真实模型答复或全套测试通过。

## 判读

- D01 只选择 Node 的 `.add() - priority`，另验同优先级 FIFO、空队列与非等值插入。
- D02 每轮确认导入副本的 `src/packaging/version.py`。常规 `tests/test_version.py` 三轮均须通过 51,524 项。另用 Hypothesis 种子 42 显式运行尾零属性测试，再核对多尾零、非零结尾与预发布顺序。
- 上游目标测试、四个边界样本和新增回归测试分别核对原版、故障、修复。故障时边界样本须恰好匹配题库的错误输出。原生测试需命中特定断言，缺证、零执行、收集失败或跳过均不能充当复现。
- 宿主只接收 JSON 三字段。修复 `line` 限已审查的等价条件行，其他写法即使语义等价也可能被拒绝。`test` 只接受小整数数组与插入位置或纯数字版本对，由宿主渲染为新测试。`checks` 至少选一项，不接受命令或脚本。报告的 `selected` 和 `property_selected` 记录模型决定。`independent` 列出独立检查范围，实际执行以 `checks` 逐项结果为准。模型只选常规测试也可通过有效修复，但不会获得主动选择属性测试的记录。
- 真实对照由批次入口管理。候选组必须先有同批通过的 M01 或 M02，保留获批指南摘要。无模型演练只跑原貌组参考恢复。完整记录由外层报告保存，禁止把维护依赖、题库或演练结果加入目标仓库或产品包。
