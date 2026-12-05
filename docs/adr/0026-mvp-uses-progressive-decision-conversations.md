---
title: MVP 采用渐进式评估对话
created: 2026-07-26
updated: 2026-08-01
status: accepted
version: 5
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：MVP 在对话中分两个主题闭环完成现状确认与建议交付，不建重型专家工作台。适用于了解评估对话的交互流程与信息组织。"
---

# MVP 采用渐进式评估对话

Harness Builder MVP 不建设独立、重型的 Validation 专家工作台，而是在对话中依次完成现状展示、事实校准、专家解释和改进方案交付。

交互分为两个连续的主题闭环：

1. 先处理 Build & Type Safety、Code Health 和 Architecture 等“其他质量保障措施”：完成现状确认后，紧接着展示该组专家建议，并写入 Validation 改进方案。
2. 完成第一个主题后，再处理 Test：完成分层分类现状确认后，紧接着展示测试建议，并写入同一份 Validation 改进方案。

这个分组只用于控制单次交互的信息量和上下文切换成本，不创建新的 Validation Capability，也不改变 Build & Type Safety、Code Health、Architecture 和 Test 的独立评估。现状确认仍然只表示校准静态扫描事实。MVP 不要求用户对改进建议做出采纳、暂缓或拒绝的实施决定。

这一顺序的核心原则是“一次把一件事说清楚”：不先完成所有领域的事实确认再统一回到建议，而是在一个主题的现状、判断和建议完整说清楚后，再进入下一个主题。

每一阶段先用一句话说明当前内容，再展示结论、价值、风险、推荐方向和明确边界。证据路径、Unknown、具体规则编号、配置示例、预计文件和命令默认折叠，用户需要时可以展开查看或纠正事实。

Lint Recommendation 默认按未定义引用、明显控制流问题、异步或框架 API 误用和增量约束等风险类别解释。Harness Builder 负责提出与代码库技术栈兼容的高置信度默认规则组合，不要求用户逐条勾选 ESLint、Ruff、SpotBugs 等工具的规则编号。

每一阶段默认继续完成评估和方案生成，并保留纠正或补充、查看详情、保存当前结果和暂时结束等选项。客户是否采纳以及采用何种实施方式，不需要在 Harness 对话中决定。对话中分段形成的内容最终默认保存为一份 Markdown 改进方案。

完整专家工作台可以在未来多仓库、多责任人和长期治理场景中重新评估，不进入 MVP。
