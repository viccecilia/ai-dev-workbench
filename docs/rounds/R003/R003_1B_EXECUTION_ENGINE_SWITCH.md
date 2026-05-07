# R003-1B Execution Engine Switch

## 目标

让 Workbench 根据 `execution_engine_config.json` 选择执行器。

当前支持：

```text
manual_chatgpt_plus
codex
openai_api
deepseek_api
local_executor
```

## 安全策略

当前默认：

```text
autonomy = prompt_only
```

也就是说：

- 不自动改文件
- 不自动应用 patch
- API 只生成 response
- 人类仍然最终确认

## 使用方式

先生成 prompt：

```powershell
python -m scripts.next_prompt_generator --prev-task TASK-DVR-005A --next-task TASK-DVR-005B --goal "Fix driver bottom navigation visibility and validate calendar page access."
```

再调用执行器：

```powershell
python -m scripts.execution_engine_switch --task TASK-DVR-005B
```

如果默认是 manual：

```text
runtime/execution_engine/TASK-DVR-005B/MANUAL_EXECUTION_HANDOFF.md
```

如果指定 DeepSeek：

```powershell
python -m scripts.execution_engine_switch --task TASK-DVR-005B --engine deepseek_api
```

如果指定 OpenAI：

```powershell
python -m scripts.execution_engine_switch --task TASK-DVR-005B --engine openai_api
```

## API Key

PowerShell 设置示例：

```powershell
$env:DEEPSEEK_API_KEY="你的key"
$env:OPENAI_API_KEY="你的key"
```

## 输出

```text
runtime/execution_engine/{task}/
├── execution_engine_result.json
├── MANUAL_EXECUTION_HANDOFF.md
或
├── API_RESPONSE.md
└── raw_api_response.json
```

## 后续

R003-1C 可以做控制台开关。  
R003-1D 可以串联 import → review → visual observer。
