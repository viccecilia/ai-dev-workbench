# R003-1C Workbench Control Room

## 目标

把 Workbench 从脚本系统升级成可操作控制台。

## 新增

```text
ui/workbench_control_room.py
```

## 功能

- 执行器开关
- Cost Mode / Autonomy 开关
- 当前 Round / Task 看板
- 一键生成 NEXT_PROMPT
- 一键生成 execution handoff / API response
- 一键导入目标项目结果
- 一键运行代码审查
- Artifact Viewer
- Screenshot Viewer
- Token Monitor
- 发给 ChatGPT 的摘要生成

## 运行

```powershell
python -m streamlit run ui/workbench_control_room.py
```

## 注意

本版本是控制台 MVP。

视觉截图按钮暂时只显示命令，避免错误登录态自动触发。
后续 R003-1D 再串联自动视觉截图。
