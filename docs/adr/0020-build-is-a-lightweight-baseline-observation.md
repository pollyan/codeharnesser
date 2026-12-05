---
title: Build 是轻量 Baseline Observation
created: 2026-07-25
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：Build 优先级仅指扫描顺序，作为轻量现状观察而非深度建设，不安装工具或改造流水线。适用于理解 Build 阶段的产品边界。"
---

# Build 是轻量 Baseline Observation

本决策细化 ADR-0019 中“第一优先级”的含义。

Build & Type Safety 在 MVP 中优先处理，但优先级只表示扫描和产品迭代顺序，不表示需要深度建设或采用与其他领域相同的实施重量。

Harness Builder 静态识别代码库已有的 build、compile 和 typecheck 入口，展示 Observation 与关键证据，允许用户纠正或补充，然后把确认后的现状纳入 Validation Inventory 并默认继续。

这一过程不是 Gate，不要求用户逐项批准，也不安装构建工具、升级版本、治理依赖或改造流水线。未发现入口时记录 Unknown Assessment 或请求必要补充，但不因此停止其他质量领域的静态扫描。需要改进时，只在方案中说明方向、依据和后续核实条件。

Build 一期的价值是准确反映现状并为后续 AI Coding 提供背景，不是替客户建立或重构基本开发能力。
