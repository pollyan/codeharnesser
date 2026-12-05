---
title: Lint 初始评估只使用静态证据
created: 2026-07-26
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "正式决策：初始诊断只静态检查 Lint 配置与声明，不运行命令，不据此宣称检查已生效。适用于理解初始诊断结论的能力边界。"
---

# Lint 初始评估只使用静态证据

Harness Builder 在初始诊断阶段不运行代码库中的 Lint 命令，只静态检查工具声明、配置、规则、适用范围、忽略项、标准入口、代码内 suppression 和已有触发绑定，形成 Lint Static Observation。

这意味着初始诊断可以说明项目“配置了什么、理论上检查什么”，但不能宣称 Lint 当前可以成功运行、代码中没有违规、日常开发实际执行了该检查，或 Lint 已经产生质量效果。

仓库中名为 `lint` 的脚本仍可能包含任意命令、自动修复、环境依赖或长时间任务，因此 Harness Agent 不以脚本名称推断执行结果，也不尝试运行它。

改进方案可以建议客户在后续实施阶段先以只读方式运行并验证 Lint，再决定是否用于日常开发、Hook 或 CI。首次运行、依赖安装、Auto-fix、范围调整和触发配置均由客户自行决定，不属于 Harness 工作流。
