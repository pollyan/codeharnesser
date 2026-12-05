---
title: 用户交互使用行业通用术语
created: 2026-07-26
updated: 2026-07-26
status: accepted
version: 2
supersedes: ADR-0034
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Decision Record"
description: "架构决策：用户交互直接使用单元测试、Lint、Build 等行业通用名称并解释其作用与边界，废止自造分类词。适用于查阅 Harness Builder 术语使用规范。"
---

# 用户交互使用行业通用术语

Harness Builder 不为了显得易懂而重新命名行业内已经普遍使用的工程概念。用户交互直接使用单元测试、组件测试、集成测试、API 测试、契约测试、端到端测试、Lint、Build 和 Architecture 等通用名称，同时解释它们的作用、适用场景、价值和边界。

原先尝试使用的“局部逻辑保护、组件协作保护、接口兼容保护、关键旅程保护”等用户可见分类增加了新的学习成本，本决策正式废止这些名称并取代 ADR-0034。

本决策不取消测试分层和分类。Harness Builder 仍然需要使用分层和分类组织测试现状、职责和建设建议，只是直接采用行业通用名称，不为已有概念创造 Harness Builder 专有替代词。

不同技术社区对 Component Test、Integration Test 和 API Test 等术语的边界可能略有差异。Harness Builder 优先沿用当前项目已经使用的叫法和目录约定；项目没有明确定义时，采用行业常见解释，并把实际测试范围说明清楚，不另造替代名称。

只有在行业没有可直接复用的概念、且该术语对长期产品协作确有必要时，才引入 Harness Builder 专有术语。内部实现模型不应自动暴露为用户必须学习的产品概念。
