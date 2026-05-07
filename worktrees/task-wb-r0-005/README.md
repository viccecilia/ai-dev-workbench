# AI Dev Workbench V4 Slim

这是一个为 **Plus + Codex + Workbench** 协同开发准备的瘦身版母机。

## 核心能力
- 蓝图驱动
- Round / Task 队列
- 本地验证
- Dashboard 状态机
- 可控日志与归档

## 推荐启动顺序
1. `python scripts/init_workbench.py`
2. `python -m streamlit run ui/dev_console.py`

## 目录说明
- `docs/`：蓝图、规则、知识与泳道
- `tasks/rounds/`：按轮次组织任务
- `tasks/inbox/`：每日导入任务
- `runtime/`：运行态、日志、报告
- `legacy/`：旧版本脚本、旧任务、旧运行态备份

## 注意
这个压缩包已经清理：`.idea`、`__pycache__`、旧报告、旧快照、旧数据库。
旧版高耦合脚本已移入 `legacy/`，不再作为默认主干。
