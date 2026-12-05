---
title: Harness Agent 生成并触发计划，Coding Agent Runtime 负责执行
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
type: "Architecture Decision Record"
description: "架构决策记录，划分计划生成与执行环境的责任边界及授权方式，已被移出MVP保留为长期规划候选，属历史决策材料。"
---

# Harness Agent 生成并触发计划，Coding Agent Runtime 负责执行

> 本决策已由 ADR-0039 移出 MVP，保留为长期规划候选；进入实施前需要结合真实场景重新验证。

Harness Agent 以 Skill 形态运行在企业 Coding Agent 内，负责静态扫描、建议解释、实施计划生成和执行触发，但不拥有独立执行环境；文件修改、依赖安装、命令执行、网络访问和权限控制由 Coding Agent Runtime 承担。两者在用户体验上可以表现为一个连续助手，但责任与审计归属必须区分。Validation Recommendation 在实施前必须形成 Execution Preview，用户授权后默认使用 Delegated Execution，同时保留 Manual Execution 作为受限客户环境下的备用方式。
