# Git Checkpoint Guide

## 目的

Git checkpoint 用于在执行重要 Round 前创建本地可回退节点。

本轮只提供说明和命令，不自动执行 `git add`、`git commit` 或 `git push`。

## 建议命令

```bash
git add .
git commit -m "checkpoint: before ROUND-XXX"
git status
git log --oneline -5
```

把 `ROUND-XXX` 替换为当前控制台显示的 Round ID。

## 使用原则

- 在执行高风险 Round 前创建 checkpoint。
- 在 Codex、API、Gate 链路修改前创建 checkpoint。
- 先做本地 checkpoint，再考虑 GitHub 远程 push。
- 不要把数据库、临时缓存、敏感配置提交到版本库。

## 后续规划

后续可以接入：

- 一键本地 checkpoint
- GitHub remote push
- PR / review 流程
- checkpoint 与 Round Summary 自动关联

