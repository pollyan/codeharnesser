---
title: 未验证的 Validation Claim 保持 Unknown Assessment
created: 2026-07-25
updated: 2026-07-26
status: accepted
version: 2
tags:
  - 词元无限
  - 产品/InfHarness
  - 产品规划
type: "Architecture Decision Record"
description: "架构决策记录，规定未经静态证据验证的用户能力声明保持未知评估状态，不得视为已建立能力，供评估设计时遵循。"
---

# 未验证的 Validation Claim 保持 Unknown Assessment

用户可以补充目标代码库之外的测试、流水线或质量平台能力。Harness Builder 应记录这类 Validation Claim，并追问可访问的代码库、配置或其他可静态检查的证据；在取得并扫描 Validation Evidence 前，该能力保持 Unknown Assessment。

未经验证的声明可以改变缺口描述和后续取证建议，但不能被视为已经建立的能力，也不能支持确定性的质量结论。改进方案应明确区分“代码证据已经确认”和“用户声明、尚待验证”，把后续核实方式交给客户决定。
