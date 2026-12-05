---
title: 一期变更边界限定为 Validation Infrastructure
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
description: "限定一期实施范围为 Validation Infrastructure，不含大规模补写测试；已被 ADR-0039 移出 MVP 保留为长期规划候选，适用于历史边界决策查阅。"
---

# 一期变更边界限定为 Validation Infrastructure

> 本决策已由 ADR-0039 移出 MVP，保留为长期规划候选；进入实施前需要结合真实场景重新验证。

面对规模大、历史长且由多个团队共同维护的企业代码库，Harness Builder 一期可以扫描并解释 Validation Content 与 Validation Coverage，但默认实施范围只到当前责任人 Governance Scope 内的 Validation Infrastructure，包括工具依赖、基础配置、标准调用入口和 Harness 接入资产，不承担大规模补写单元测试、接口测试或改造业务代码的目标。扫描与建议边界可以宽于自动变更边界，成熟度评分不属于 MVP。基础设施落地后必须表述为“已准备”或“已接入”，不能宣称对应测试覆盖或质量保障已经建立；更深入的 Validation Content 建设留待真实客户现场验证后再决定是否扩展。
