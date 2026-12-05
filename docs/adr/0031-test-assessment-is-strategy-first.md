---
title: Test 采用策略优先的评估
created: 2026-07-26
updated: 2026-07-26
status: accepted
version: 4
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Decision Record"
description: "架构决策：规定 Harness Builder 的 Test 评估以分层与分类策略为先，不以工具安装判断，MVP 不建测试设施。适用于查阅测试评估范围与 MVP 边界约定。"
---

# Test 采用策略优先的评估

Harness Builder 不以“是否安装 pytest、JUnit 或 Jest”作为 Test 评估的核心。MVP 保留测试分层和分类，先使用项目已有叫法或单元测试、组件测试、集成测试、API 测试、契约测试和端到端测试等行业通用名称，说明各层、各类测试的定位、职责和不应承担的范围，再检查是否存在 Test Infrastructure、Test Content 和触发入口线索。

这一结果形成测试分层与分类现状，用于回答当前项目已经出现哪些测试层级或类型、明显缺少哪一类，以及建议的建设优先级。

重点模块到测试代码的深度映射、场景级缺口、断言有效性和模块级静态测试证据分析不进入 MVP，相关范围由 ADR-0035 进一步收缩。测试分层与分类现状不能证明测试通过、重点模块已经得到保护或产生运行时覆盖率。

Test 采用“评估范围宽、改进建议结合实际条件”的原则。所有适用测试层次都可以扫描、解释并形成 Recommendation；改进方案应区分 Test Infrastructure、Test Strategy、真实 Test Content、测试数据与环境依赖，并说明哪些建议可以在当前仓库内实施、哪些需要跨团队或平台配合。

Harness Agent MVP 不安装测试框架，不生成配置、策略文件或业务测试，不建设测试环境，也不修改共享 CI。客户是否采纳以及如何实施测试建议，完全由客户决定。
