# API Setup

## 1. 安装依赖

```bash
pip install openai
```

## 2. 设置环境变量

### Windows PowerShell（当前会话）

```powershell
$env:OPENAI_API_KEY="你的OpenAI_API_Key"
```

### Windows PowerShell（长期）

```powershell
setx OPENAI_API_KEY "你的OpenAI_API_Key"
```

设置后重开终端。

## 3. 运行方法库初始化

```bash
python scripts/bootstrap_solution_library.py
```

## 4. 推荐接入顺序

1. 先接 `ai_planner_service.py`
2. 再接 `ai_reviewer_service.py`
3. 最后接 `ai_coder_service.py`

## 5. 推荐工作流

- 选择任务
- AI 生成实施计划
- 人工确认后再生成 patch
- 运行扫描与测试
- AI 验收判断
- 成功后沉淀 solution_case
