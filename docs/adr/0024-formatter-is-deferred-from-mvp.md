---
title: Formatter 退出 MVP 主动建设范围
created: 2026-07-26
status: accepted
version: 1
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：MVP 不主动推荐或配置 Formatter，已有使用仅记录现状，未来可作为 Code Health 可选增强。适用于确认 Formatter 边界。"
---

# Formatter 退出 MVP 主动建设范围

Harness Builder MVP 不把 Formatter 作为独立的 Validation 能力，也不主动为客户推荐、安装、配置 Formatter 或设计专门的采纳交互。

Formatter 主要解决代码排版一致性、无效 Diff 和部分协作摩擦，对软件功能正确性的直接保障较弱。在 MVP 中单独支持它还会增加扫描解释、工具选择、变更范围控制和人工确认等产品成本，当前投入产出比低于高置信度 Lint、Test 和 Architecture 等能力。

这一决定不是否定 Formatter 的长期价值。如果静态扫描发现代码库已经使用 Formatter，Harness Builder 仍把它记录为已有质量保障手段，保留现有配置，不主动改造。未来如需重新引入，它应作为 Code Health 下的可选增强能力，而不是新增顶层 Validation 类型。

因此，Code Health MVP 收敛为一个核心能力：面向新增或修改代码的高置信度 Lint／基础静态代码检查，并继续遵循“存量不追责、增量不恶化”的 Incremental Quality Ratchet。
