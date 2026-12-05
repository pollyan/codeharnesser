---
title: Test Strategy 建议采用自适应文档形态
created: 2026-07-26
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Decision Record"
description: "架构决策：不强制每个代码库新增独立测试策略文件，简单项目并入 validation.md，复杂项目可用独立 test-strategy.md。适用于查阅测试策略文档形态的设计建议。"
---

# Test Strategy 建议采用自适应文档形态

Test Strategy 是适用项目改进方案中的重要策略内容，但 Harness Builder 不强制每个代码库都新增一份独立测试策略文件，也不在 MVP 中创建或修改策略文件。

对于客户后续实施，简单、单模块项目可以直接在 `validation.md` 中维护 Test Strategy 章节；大型、多模块或测试层次复杂的项目可以使用独立 `test-strategy.md`，并由 `validation.md` 作为统一入口链接。

如果客户选择建立 Agent 顶层指令，建议只指向 `validation.md`，不直接复制测试层次、重点模块、建议场景和演进路线等详细内容。机器配置适合保存执行入口，不承载大段策略说明。

Harness Builder 可以根据模块复杂度、测试层次数量和策略内容规模，在改进方案中提出默认文档结构。是否采用、最终模板和文件拆分方式由客户在后续实施阶段决定。
