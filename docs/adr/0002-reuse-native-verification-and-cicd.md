---
title: "ADR-0002：绝不自造私有验证体系，100% 复用开源工具与既有 CI/CD 实践"
created: 2026-12-06
updated: 2026-12-06
status: accepted
version: 1
tags:
  - 产品/CodeHarnesser
  - 架构决策
type: "Architecture Decision Record"
description: "确定 CodeHarnesser 不自造私有验证引擎、私有验证脚本或私有配置格式，所有验证与合并前把关均复用行业成熟开源工具与团队既有 CI/CD 实践。"
---

# ADR-0002：绝不自造私有验证体系，100% 复用开源工具与既有 CI/CD 实践

CodeHarnesser 不在目标仓库中引入自造的私有验证运行器、私有验证配置格式或独立验证体系（如私有 `verify` 运行脚本与自定义验证配置 schema）。所有项目级质量验证均直接对接团队已经熟悉或行业标准的开源工具（如 `pytest`、`vitest`、`jest`、`ruff`、`eslint`、`tsc`、`mypy`），合并前的独立把关与受限目录审批均遵循现有 CI/CD 流水线（如 GitHub Actions / GitLab CI）与代码托管平台机制（如 `CODEOWNERS` / 分支保护）。

当目标仓库缺失某项重要验证能力时，向导默认仅透明说明缺口并推荐成熟开源工具与标准接入方案（不擅自装包）；仅在用户明确同意后，才由宿主 Coding Agent 在用户监督下受控代为搭好行业标准的基础设施配置（不批量补写业务测试）。

## Considered Options

- **自造统一验证脚本与私有契约格式（如 `.codeharnesser/verify.py` + `harness.yaml`）**：虽能把受限路径检查与报告格式收口成统一工具，但会给目标仓库引入额外私有概念、维护成本与团队学习负担，且容易引发“工具锁定”抵触。

## Consequences

- 即使团队未来卸载 CodeHarnesser Skill，留在仓库里的仍是 100% 行业通用、可独立维护的工程资产（`AGENTS.md`、专题约束文档、标准测试/Lint 与 CI 配置）；
- 本地开发期的行为底线由精简 `AGENTS.md` 软约束，交付准入的硬把关交由既有 CI/CD 与代码平台评审机制承担。
