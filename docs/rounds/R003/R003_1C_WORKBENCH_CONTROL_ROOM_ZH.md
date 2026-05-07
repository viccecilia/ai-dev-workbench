# R003-1C Workbench Control Room 中文增强版

## 改动

- 全界面汉化
- Dashboard 作为主视图
- Token 流量放到右上角
- Current Round / Current Task 移到总览
- Artifact Viewer 改成左侧目录树 + 右侧内容预览
- 发给 ChatGPT 的摘要改为中文
- 执行器开关支持中文显示

## 关于中文/英文

控制台显示和你填写的目标可以用中文。

但真正发给代码执行器的严格执行 Prompt，建议仍保留英文模板，因为：
- 代码模型对英文边界词更稳定
- DO NOT / Allowed / Required Output 这类约束英文更清晰
- 但业务目标可以中文

## 运行

```powershell
python -m streamlit run ui/workbench_control_room.py
```
