---
name: my-superpowers-gstack-workflow
description: Use when 开始任何开发、调试、代码审查、QA、发布或部署任务，在选择其他流程 Skill 或 gstack 命令前使用。
---

# Superpowers + gstack 互补工作流

## 核心原则

1. 流程归 superpowers：plan、brainstorm、debug、TDD、verify、code review。
2. 执行归 gstack：浏览器操作、QA、ship、deploy、canary、安全审计。
3. superpowers 按任务自动触发；gstack 通过斜杠命令手动触发。
4. 遇到歧义先 brainstorm；声明完成前必须收集可验证的证据。
5. 流程 Skill 与 `my-*` 中文细则串联，不二选一。本表决定流程，`my-*` 提供同环节的执行细则。

## 默认路由表

| 任务 | 默认 Skill / 命令 | 补充 |
| --- | --- | --- |
| 理清需求 | `superpowers:brainstorming` | — |
| 写实施计划 | `superpowers:writing-plans` | — |
| 计划多视角审查 | `gstack:/autoplan` | 可单独使用 `/plan-ceo-review`、`/plan-eng-review`、`/plan-design-review`、`/plan-devex-review` |
| 执行计划 | `superpowers:executing-plans` | — |
| 写代码 | `superpowers:test-driven-development` | 同步遵循 `my-comments`；前端任务再加 `my-frontend` |
| 调试 Bug | `superpowers:systematic-debugging` + `my-debugging` | 需要观察真实页面时使用 `gstack:/browse` |
| 浏览器操作 | `gstack:/browse` | 唯一浏览器入口 |
| 端到端 QA | `gstack:/qa` | 仅报告不修复时使用 `gstack:/qa-only` |
| 代码审查 | `superpowers:requesting-code-review` | PR 模式用 `gstack:/review`；处理评审意见用 `superpowers:receiving-code-review` |
| 安全审计 | `gstack:/cso` | 或派发独立 security-reviewer agent |
| 依赖验证 | `my-dependencies` | 与当前主流程串联 |
| 完成前自检 | `superpowers:verification-before-completion` + `my-delivery-checklist` | — |
| 收尾分支 | `superpowers:finishing-a-development-branch` | — |
| 发布 PR | `gstack:/ship` | — |
| 部署上线 | `gstack:/land-and-deploy` | — |
| 上线后监控 | `gstack:/canary` | — |

## 快速决策

```text
需要写代码？
├─ 需求模糊 → brainstorming → writing-plans → TDD
└─ 需求清晰 → writing-plans → TDD

遇到 Bug？
└─ systematic-debugging + my-debugging
   → 需要看真实页面时使用 /browse

准备完成？
└─ verification-before-completion + my-delivery-checklist
   → 需要发布时使用 /ship
```

## 不可降级的约束

- 作者与审查者绝不能在同一上下文：代码完成后必须通过独立 agent 或 `gstack:/review` 审查，禁止自我审批。
- 浏览器操作只能使用 `gstack:/browse`，不得以其他浏览器 MCP、Playwright 或调试工具替代该入口。
- gstack 的可用命令与主动调用策略以其自身路由为准，不在本 Skill 复制完整命令目录。

## 示例

修复登录白屏：先使用 `superpowers:systematic-debugging` 与 `my-debugging` 定位根因；需要观察页面时使用 `gstack:/browse`；修复后通过独立通道审查，再使用 `superpowers:verification-before-completion` 与 `my-delivery-checklist` 交付。
