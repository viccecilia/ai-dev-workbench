from __future__ import annotations

import json
from typing import Any

from scripts.openai_client import get_openai_client

REVIEWER_SYSTEM_PROMPT = """
你是 AI Dev Workbench 的验收评审器。
你的职责：
1. 根据任务定义、扫描结果、测试结果，判断完成度。
2. 明确指出差距与下一步动作。
3. 输出必须为 JSON。
""".strip()


def review_task_completion(
    task: dict[str, Any],
    scan_summary: dict[str, Any],
    test_summary: dict[str, Any],
    model: str = "gpt-5",
) -> dict[str, Any]:
    client = get_openai_client()
    user_prompt = f"""
请判断当前任务是否达到完成定义，返回 JSON。

任务：
{json.dumps(task, ensure_ascii=False, indent=2)}

扫描摘要：
{json.dumps(scan_summary, ensure_ascii=False, indent=2)}

测试摘要：
{json.dumps(test_summary, ensure_ascii=False, indent=2)}

JSON 结构：
{{
  "completion_score": 0,
  "is_done": false,
  "passed_checks": [""],
  "gaps": [""],
  "recommended_fixes": [""],
  "next_action": ""
}}
""".strip()

    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": REVIEWER_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        text={"format": {"type": "json_object"}},
    )
    return json.loads(response.output_text)
