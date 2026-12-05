---
title: Harness Agent MVP 止于 Validation 改进方案
created: 2026-07-26
updated: 2026-08-01
status: accepted
version: 3
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Decision Record"
description: "架构决策：界定 MVP 职责止于静态扫描、现状校准与交付 Markdown 改进方案，不安装工具、不执行实施，多项早期 ADR 移出 MVP。适用于确认产品边界。"
---

# Harness Agent MVP 止于 Validation 改进方案

Harness Agent MVP 的职责是静态扫描代码库、展示并校准 Validation 现状、解释专家建议，以及交付一份可供人和后续 Coding Agent 阅读的 Markdown 格式 Validation 改进方案。对话中分主题展示的内容默认累积到同一份文档，作为 MVP 的正式交付物。

Harness Agent MVP 不安装工具或依赖，不生成或修改工程配置、规则文件和执行入口，不运行项目命令，不触发 Coding Agent 实施，也不等待、接收或判断实施结果。改进方案可以说明推荐方向、适用工具、预计影响、依赖条件、风险、实施步骤和完成标准，但这些内容是建议，不是已批准或待自动执行的计划。

客户完全掌握是否采纳建议、何时实施、由谁实施，以及是否将改进方案交给 Coding Agent。客户后续实施与验证不属于 Harness Agent 工作流，也不属于 Harness Agent 的完成标准。

MVP 不要求客户在 Harness 对话中对每项建议做出采纳、暂缓或拒绝的实施决定，也不设置“确认落地”动作。方案的生成与保存只表示建议已交付。

因此，Harness Agent 的完成状态只表示静态评估和改进方案已经交付，不能表示任何 Validation 能力已经安装、接入、执行或生效。

本决策只限定 MVP 范围，不否定自动安装与配置、Coding Agent 实施、三层资产、Validation Contract、Runtime 编排和结果回传等长期方向。

ADR-0001、ADR-0004、ADR-0006、ADR-0007、ADR-0008、ADR-0012、ADR-0013、ADR-0014 和 ADR-0018 中的相关设计移出 MVP，保留为长期规划候选。进入实施规划前，需要结合真实客户现场、Coding Agent 能力、权限边界和成本重新验证，不能因为已有 ADR 就视为已经承诺建设。
