from __future__ import annotations

import json
from typing import Any

from scripts.openai_client import get_openai_client

CODER_SYSTEM_PROMPT = """
你是 AI Dev Workbench 的代码补丁生成器。
你的职责：
1. 根据任务计划生成最小改动方案。
2. 优先输出 patch 级建议，而不是整项目重写。
3. 不虚构文件路径。
4. 输出必须是 JSON。
""".strip()


def generate_patch_suggestion(
    task: dict[str, Any],
    plan: dict[str, Any],
    code_context: str,
    model: str = "gpt-5",
) -> dict[str, Any]:
    client = get_openai_client()
    user_prompt = f"""
请根据任务与计划生成补丁建议。返回 JSON。

任务：
{json.dumps(task, ensure_ascii=False, indent=2)}

计划：
{json.dumps(plan, ensure_ascii=False, indent=2)}

代码上下文：
{code_context}

JSON 结构：
{{
  "summary": "",
  "patches": [
    {{
      "file": "",
      "action": "create_or_update",
      "reason": "",
      "code": ""
    }}
  ],
  "sql_changes": [""],
  "tests_to_add_or_run": [""],
  "notes": [""]
}}
""".strip()

    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": CODER_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        text={"format": {"type": "json_object"}},
    )
    return json.loads(response.output_text)
