# 按需桥接宿主规则

这里处理目标仓库的指令文件。以团队已有的权威文档为准。详细规则只有一份，入口只承担导航、适用范围和必要的停手提醒。先核实团队使用的宿主及加载方式，避免给未使用的宿主生成文件。

## 选入口

| 现状 | 提议 |
|---|---|
| 根 AGENTS.md 已被使用 | 保留手写段落，在原有标题下补缺口。若原文过长，提取专题和保留链接列为单独决定。不要新增私有目录、建立软链接或忽略共享指南。 |
| 同级有 AGENTS.override.md，或子模块有自己的入口 | 核对真实优先级、局部工具链和有意覆盖。只记录局部差异。避免让团队以为根规则必然生效。 |
| 使用 Claude Code | 若已能直接加载 AGENTS.md 或已有有效导入，保持原样。根 CLAUDE.md 需要桥接时按下节做。仅有个人设置时不读写个人正文。 |
| 使用 Cursor 或 Copilot | 保留已有的规则文件。先确认是否能读取根索引。必要时为 Copilot 在现有共享指令里放普通相对链接，如从 .github/copilot-instructions.md 链接到 ../AGENTS.md。 |
| 存在外部同步生成的规则 | 核实维护源、生成边界和同步方向，避开第三方受管区域。若整个文件由外部工具生成，保持原文件并说明应在哪个来源修改。 |

## 根 CLAUDE.md 的最小差异

1. 检查真实路径、父目录和链接数。保留 BOM、换行风格、Frontmatter、手写正文及末尾换行状态。按起始符号与长度配对 Markdown 围栏。忽略围栏、行内代码、注释和示例里的导入，不将示例里的桥接标记当作可写块。Frontmatter、围栏、注释未闭合或第三方维护范围不清时停下。
2. 在正文中定位**独占一行**的成对标记。检查是否已有等价直接或间接导入（如 `@./AGENTS.md`），确认 AGENTS.md 存在或已获批一并创建，且不会形成循环。嵌套目录中的 CLAUDE.md 需重新计算相对路径，不照抄根示例。
3. 无有效导入、无旧块且确认需要桥接时，在完整 Frontmatter 之后、首段手写正文之前的独立空白处插入以下三行。无 Frontmatter 则置于开头。预览时展示上下文。

```markdown
<!-- codeharnesser:bridge:start -->
@AGENTS.md
<!-- codeharnesser:bridge:end -->
```

4. 已有唯一且内容相同的块则零改动。确需更新时只替换这一对标记之间已知的旧导入。已有块外的等价导入时不再插入。遇到标记残缺、重叠、多对、重复导入、导入成环或块内出现手写内容，停止该文件的自动合并并指出位置。间接导入指向仓库外、符号链接或无法读取时保留 Unknown，不猜测缺少桥接。
5. 获批后对照原内容做局部修改，回读核实仅有一次有效导入，块外原文未变。若宿主加载行为未知，用新会话验证。文件存在本身无法证明已经加载。

## 只在用户需要路径触发时加薄指针

替换示例路径为真实仓库路径。下列指针只辅助发现规则，无法强制授权。先核对宿主版本和作用范围。示例引用从规则文件所在目录解析。

Cursor 的 `.cursor/rules/billing.mdc` 保持单行描述，示例 globs 用不加引号、逗号分隔的单行文本，避免多行 YAML 标量。

```markdown
---
description: 修改计费或迁移前核对审批边界
globs: src/billing/**,migrations/**
alwaysApply: false
---
动手前先读 [风险护栏](../../docs/ai-guides/risk-and-guardrails.md)，确认已获所需批准。
```

其他宿主使用相同的阅读提示和适合其目录的相对链接。按需选择一种作用域声明。

| 宿主与文件 | Frontmatter 示例 |
|---|---|
| Claude Code · `.claude/rules/billing.md` | `paths: ["src/billing/**", "migrations/**"]` |
| Copilot · `.github/instructions/billing.instructions.md` | `applyTo: "src/billing/**,migrations/**"` |
| Antigravity · `.agents/rules/billing.md` | 两行分别写 `trigger: glob` 和 `globs: src/billing/**,migrations/**` |

没有路径级规则需要时，到根索引和专题指南为止。针对同一高风险动作，分别核对命中路径与相邻普通路径，避免扩大作用范围。
