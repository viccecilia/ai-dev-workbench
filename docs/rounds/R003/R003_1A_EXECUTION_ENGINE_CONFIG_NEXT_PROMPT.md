# R003-1A Execution Engine Config + Next Prompt Generator

## 目标

让 Workbench 根据上一轮结果生成下一轮执行提示词。

本轮不直接调用 API，不自动改代码。

## 新增

```text
config/execution_engine_config.json
scripts/next_prompt_generator.py
```

## 使用

```powershell
python -m scripts.next_prompt_generator --prev-task TASK-DVR-005A --next-task TASK-DVR-005B --goal "Fix driver bottom navigation visibility and validate calendar page access."
```

输出：

```text
runtime/next_prompt/TASK-DVR-005B/
├── NEXT_PROMPT.md
└── NEXT_TASK.json
```
