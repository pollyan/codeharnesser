---
title: MVP 在会话与改进方案中说明 Pending 问题
created: 2026-07-25
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 产品/CodeHarnesser
  - 产品规划
type: "ADR（架构决策记录）"
description: "决定 MVP 不为待确认问题建持久化状态机，仅在会话与改进方案中记录 Pending 与未知状态，用于了解第一版复杂度取舍及已知风险。"
---

# MVP 在会话与改进方案中说明 Pending 问题

Harness Agent 可以运行在 Coding Agent 会话中，但 MVP 不为建议、待确认问题和暂缓事项建立独立的持久化状态机，也不把对话状态写入客户工程资产。

问题暂时无法解决时，Harness Agent 在当前会话和最终改进方案中说明已有结论、Pending 问题、未知状态和后续核实所需信息。用户可以结束本轮评估，是否恢复会话或另行处理由客户决定。

该决定用于控制第一版复杂度。会话丢失、宿主迁移、多人协作、长期内部评审和代码库漂移可能导致上下文缺失或结论过期，这些风险作为已知问题记录；MVP 不承诺跨会话自动恢复或长期同步状态。
