# 架构决策记录（ADR）

本目录存放 **CodeHarnesser 重启后** 的正式架构决策记录，从 `0001` 重新起号。

## 记录原则

- 只记录同时满足**难逆转、缺少上下文会令人困惑、存在真实权衡取舍**三项条件的关键架构与边界决策，避免为高频试错细节制造文档噪音。
- 保持精简，写清背景、决定、被放弃的备选方案与影响。

## 历史参考

早期原型阶段围绕 Validation 单项沉淀的 39 份历史 ADR 已完整归档至 [../archive/legacy-adr/index.md](../archive/legacy-adr/index.md) 留底，**不自动作为本重启项目的现行约束**。

## 决策列表

- [0001-mvp-skill-first-end-to-end-loop.md](0001-mvp-skill-first-end-to-end-loop.md) — 重启版 MVP 采用专业向导式 Skill 端到端闭环、渐进式披露文档体系、TS/Python 双栈与行业调研前置配方库。
- [0002-reuse-native-verification-and-cicd.md](0002-reuse-native-verification-and-cicd.md) — 绝不自造私有验证体系与私有配置格式，100% 复用开源成熟验证工具与既有 CI/CD 实践。
