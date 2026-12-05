---
title: 新增质量实践采用增量 Ratchet
created: 2026-07-25
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：新质量实践统一采用存量不追责、增量不恶化的 Ratchet 原则，横跨各质量领域。适用于制定质量建议时的范围策略。"
---

# 新增质量实践采用增量 Ratchet

Harness Builder 为所有新质量实践提出建议时统一采用“存量不追责、增量不恶化”的 Incremental Quality Ratchet。

代码库已经存在相应工具和规则时，建议优先保持团队现有约定。新增工具、规则或质量实践时，推荐先约束新增或本次修改的代码；历史问题可以记录为现状，但不把批量整改无关代码作为默认建议。

后续实施可以优先考虑工具原生 new-code 或 baseline，其次考虑修改行，再其次考虑修改文件；无法安全隔离存量与新增问题时，建议只进行全量 advisory。修改文件可能包含历史问题，不能冒充修改行检查。

新实践初期建议采用 advisory。扩大范围、收紧规则或升级为 Blocking Gate 属于客户后续治理决定，不由 Harness Agent 自动推进。

该原则横跨 Code Health、Test、Architecture、Security，以及后续 Data、Performance 与 Reliability，不属于任何单一质量领域。
