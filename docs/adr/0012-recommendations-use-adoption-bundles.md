---
title: 低风险建议采用专家推荐 Bundle
created: 2026-07-25
updated: 2026-07-26
status: deferred
scope: long-term-roadmap
deferred_by: ADR-0039
version: 3
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "ADR（架构决策记录）"
description: "规定同目标低风险建议组成 Adoption Bundle 供整体授权，高影响变更须独立展示；已被 ADR-0039 移出 MVP，作为历史规划候选保留查阅。"
---

# 低风险建议采用专家推荐 Bundle

> 本决策已由 ADR-0039 移出 MVP，保留为长期规划候选；进入实施前需要结合真实场景重新验证。

Harness Builder 将共同实现一个 Validation Infrastructure 目标的多项低风险 Recommendation 组织为专家推荐的 Adoption Bundle。用户可以整体接受推荐组合，也可以展开后移除或暂缓可选项；调整后的组合重新生成 Execution Preview，并由用户进行一次明确授权。

同一 Bundle 内的 Recommendation 必须属于同一代码范围和 Governance Scope，具有相近风险级别，能够在同一 Execution Envelope 内实施，并共享一个可解释的 Adoption Goal。

共享 CI、Blocking Hook、强制 Gate、外部质量或安全平台、团队级阈值、Secret、管理员权限和跨团队变更属于 High-Impact Recommendation，不得混入普通 Bundle，必须独立展示和授权。

Bundle 的默认选项可以是采用专家推荐组合，但默认选中不等于静默执行。只有用户明确进入 Delegated Execution 后，Coding Agent Runtime 才能实施代码库变更。
