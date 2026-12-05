# CodeHarnesser 文档

这个目录放项目的规划、想法和参考资料。

## 规划

规划写于 2026 年 5 月至 8 月，当时项目名叫 Harness Builder（文档里也写作 Harness Agent）。文档里的 Harness Builder 就是现在的 CodeHarnesser。正文保持原样，没有改名。

| 文件 | 内容 | 版本与时间 |
|---|---|---|
| [product-plan-v1.0.md](product-plan-v1.0.md) | 产品整体规划：定位、六大能力模块、端到端工作流、路线图 | v1.0，2026-05 定稿 |
| [validation-consensus-v0.1.md](validation-consensus-v0.1.md) | Validation 的设计共识与 MVP 范围：MVP 边界、扫描校准交互、改进方案交付 | v0.1，2026-07-25 创建，2026-08-01 更新 |
| [CONTEXT.md](CONTEXT.md) | 领域术语 | 2026-08-01 更新 |
| [adr/](adr/index.md) | 39 份架构决策记录（ADR），逐条写明 MVP 边界上的长期决定 | 最新更新 2026-08-01 |

整体规划讲全貌。涉及具体范围和设计时，以 Validation 设计共识和 ADR 为准，它们比整体规划晚两个多月。

## 说明

- `[[...]]` 形式的链接是 Obsidian 双链，在这个仓库里不能点击。指向 `docs/adr/…` 的对应 [adr/](adr/) 下的同名文件，指向 `CONTEXT` 的对应 [CONTEXT.md](CONTEXT.md)。
- 各文档开头 frontmatter 里的 `tags` 保留原样。
- 规划的旧版本草稿、会议纪要、培训材料没有收录。
