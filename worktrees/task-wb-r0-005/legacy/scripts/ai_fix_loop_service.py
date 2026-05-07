from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from openai import OpenAI

from scripts.ai_patch_engine import build_patch_prompt, parse_patch_json
from scripts.ai_patch_preview import read_file_text
from scripts.ai_patch_executor import apply_replace_file_patch, rollback_file
from scripts.validation_service import validate_python_file
from scripts.test_runner_service import syntax_check_python_file, run_custom_command

DEFAULT_MODEL = "gpt-5"

def build_repair_prompt(task_title: str, target_file: str, current_code: str, previous_error: str) -> str:
    patch_prompt = build_patch_prompt(
        task_title=task_title,
        target_file=target_file,
        current_code=current_code,
    )
    return f'''{patch_prompt}

## 上一轮验证失败信息
{previous_error}

请结合上面的错误信息，重新生成更稳妥的 patch JSON。
要求：
1. 优先做最小改动。
2. 不要改动无关文件。
3. 保证返回的仍然是同样结构的 JSON。
'''


def call_model_for_patch(prompt: str, model: str = DEFAULT_MODEL) -> dict[str, Any]:
    client = OpenAI()
    resp = client.responses.create(
        model=model,
        input=prompt,
    )

    text_parts = []
    for item in resp.output:
        content = getattr(item, "content", None) or []
        for c in content:
            if getattr(c, "type", "") in ("output_text", "text"):
                text_parts.append(getattr(c, "text", ""))
    text = "\n".join(text_parts).strip()
    patch = parse_patch_json(text)
    return {
        "raw_text": text,
        "patch": patch,
        "model": model,
    }


def apply_patch_and_validate(project_root: str, patch: dict[str, Any], custom_command: str = "") -> dict[str, Any]:
    apply_result = apply_replace_file_patch(project_root, patch)

    syntax_result = syntax_check_python_file(project_root, patch["target_file"])
    py_validate_result = validate_python_file(project_root, patch["target_file"])

    custom_result = None
    if custom_command.strip():
        custom_result = run_custom_command(project_root, custom_command.strip())

    ok = syntax_result["ok"] and py_validate_result["ok"] and (custom_result is None or custom_result["ok"])

    return {
        "ok": ok,
        "apply_result": apply_result,
        "syntax_result": syntax_result,
        "validate_result": py_validate_result,
        "custom_result": custom_result,
    }


def rollback_from_apply_result(project_root, apply_result: dict) -> dict:
    if not isinstance(apply_result, dict):
        return {
            "ok": False,
            "reason": "invalid_apply_result",
            "apply_result": apply_result,
        }

    return rollback_file(project_root, apply_result)


def auto_fix_loop(project_root: str, target_file: str, task_title: str, custom_command: str = "", max_rounds: int = 2, model: str = DEFAULT_MODEL) -> dict[str, Any]:
    history = []
    current_code = read_file_text(Path(project_root) / target_file)
    previous_error = "首次修复，无上一轮错误。"

    for round_no in range(1, max_rounds + 1):
        prompt = build_repair_prompt(
            task_title=task_title,
            target_file=target_file,
            current_code=current_code,
            previous_error=previous_error,
        )

        model_result = call_model_for_patch(prompt, model=model)
        patch = model_result["patch"]

        apply_and_validate = apply_patch_and_validate(
            project_root=project_root,
            patch=patch,
            custom_command=custom_command,
        )

        round_result = {
            "round": round_no,
            "model_result": model_result,
            "apply_and_validate": apply_and_validate,
        }
        history.append(round_result)

        if apply_and_validate["ok"]:
            return {
                "ok": True,
                "rounds": history,
                "final_patch": patch,
            }

        rollback_result = rollback_from_apply_result(project_root, apply_and_validate["apply_result"])
        round_result["rollback_result"] = rollback_result

        current_code = read_file_text(Path(project_root) / target_file)
        error_parts = [
            "语法检查结果：",
            json.dumps(apply_and_validate["syntax_result"], ensure_ascii=False, indent=2),
            "验证结果：",
            json.dumps(apply_and_validate["validate_result"], ensure_ascii=False, indent=2),
        ]
        if apply_and_validate["custom_result"] is not None:
            error_parts += [
                "自定义命令结果：",
                json.dumps(apply_and_validate["custom_result"], ensure_ascii=False, indent=2),
            ]
        previous_error = "\n".join(error_parts)

    return {
        "ok": False,
        "rounds": history,
        "reason": "max_rounds_exceeded",
    }
