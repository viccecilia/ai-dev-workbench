# scripts/execution_engine_switch.py
from __future__ import annotations

import argparse
import os
from datetime import datetime
from typing import Any, Dict, Optional
from urllib import request, error
import subprocess, sys, json
from pathlib import Path

def run_action_applier(api_response_path):
    try:
        result = subprocess.run(
            [
                sys.executable,
                "scripts/tool_call_action_applier.py",
                "--source",
                str(api_response_path),
            ],
            capture_output=True,
            text=True,
        )

        stdout = result.stdout or ""
        stderr = result.stderr or ""

        report = None

        # applier 会把最终 JSON 打印到 stdout，优先从 stdout 解析最后一个 JSON 块
        try:
            json_start = stdout.rfind("{")
            if json_start >= 0:
                report = json.loads(stdout[json_start:])
        except Exception:
            report = None

        if not isinstance(report, dict):
            report = {
                "detected_actions": 0,
                "applied_actions": 0,
                "failed_actions": 0,
                "parse_error": "could_not_parse_applier_stdout",
            }

        # 同步写一份到当前 task 目录，方便你直接检查
        task_dir = Path(api_response_path).parent
        action_report_path = task_dir / "ACTION_APPLY_RESULT.json"
        action_report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        return {
            "action_applier_called": True,
            "action_applier_return_code": result.returncode,
            "action_apply_result_path": str(action_report_path),
            "action_apply_detected_actions": report.get("detected_actions", 0),
            "action_apply_applied_actions": report.get("applied_actions", 0),
            "action_apply_failed_actions": report.get("failed_actions", 0),
            "action_applied": report.get("applied_actions", 0) > 0,
            "action_apply_failed": (
                result.returncode != 0
                or report.get("failed_actions", 0) > 0
                or report.get("applied_actions", 0) == 0
            ),
            "action_apply_stdout": stdout,
            "action_apply_stderr": stderr,
        }

    except Exception as e:
        return {
            "action_applier_called": True,
            "action_apply_failed": True,
            "action_apply_error": str(e),
        }


ROOT = Path(__file__).resolve().parents[1]
ENGINE_CONFIG_PATH = ROOT / "config" / "execution_engine_config.json"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def read_json(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def read_text(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return path.read_text(encoding="utf-8")


def write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def load_config() -> Dict[str, Any]:
    cfg = read_json(ENGINE_CONFIG_PATH)
    if not cfg:
        raise FileNotFoundError(f"Missing config: {ENGINE_CONFIG_PATH}")
    return cfg


def choose_engine(cfg: Dict[str, Any], requested: Optional[str] = None) -> str:
    engines = cfg.get("engines", {})
    if requested:
        if requested not in engines:
            raise KeyError(f"Unknown engine: {requested}")
        return requested

    active = cfg.get("active_engine")
    if active in engines and engines[active].get("enabled", False):
        return active

    cost_mode = cfg.get("cost_mode", "cheapest")
    for key in cfg.get("engine_selection_rules", {}).get(cost_mode, []):
        if key in engines and engines[key].get("enabled", False):
            return key

    return "manual_chatgpt_plus"


def prompt_path_for_task(task: str) -> Path:
    return ROOT / "runtime" / "next_prompt" / task / "NEXT_PROMPT.md"


def manual_execution(task: str, engine: str, prompt: str) -> Dict[str, Any]:
    out_dir = ROOT / "runtime" / "execution_engine" / task
    out_dir.mkdir(parents=True, exist_ok=True)

    handoff = f"""# Manual Execution Handoff

## Task

`{task}`

## Engine

`{engine}`

## Instruction

Copy the prompt below into the selected execution engine.

After execution, make sure the target project writes outputs to:

```text
runtime/results/{task}/
```

Then run in Workbench:

```powershell
python -m scripts.target_project_result_importer --task {task}
python -m scripts.codex_result_review_bridge --task {task}
```

---

# Prompt To Copy

{prompt}
"""
    write_text(out_dir / "MANUAL_EXECUTION_HANDOFF.md", handoff)

    # 新增：记录最新 task
    write_text(
        ROOT / "runtime" / "execution_engine" / "latest_task.txt",
        task
    )

    result = {
        "schema_version": "r003_1b",
        "task": task,
        "engine": engine,
        "mode": "manual",
        "status": "manual_handoff_ready",
        "created_at": now(),
        "handoff_path": str(out_dir / "MANUAL_EXECUTION_HANDOFF.md"),
        "next_action": "copy_prompt_to_execution_engine",
    }
    write_json(out_dir / "execution_engine_result.json", result)
    return result


def call_openai_compatible_api(task: str, engine: str, cfg: Dict[str, Any], prompt: str) -> Dict[str, Any]:
    engine_cfg = cfg["engines"][engine]
    api_key_env = engine_cfg.get("api_key_env")
    api_key = os.environ.get(api_key_env or "")

    out_dir = ROOT / "runtime" / "execution_engine" / task
    out_dir.mkdir(parents=True, exist_ok=True)

    if not api_key:
        result = {
            "schema_version": "r003_1b",
            "task": task,
            "engine": engine,
            "mode": "api",
            "status": "blocked",
            "blocker": f"Missing environment variable: {api_key_env}",
            "created_at": now(),
            "next_action": f"Set {api_key_env} and rerun, or switch to manual_chatgpt_plus.",
        }
        write_json(out_dir / "execution_engine_result.json", result)
        write_text(out_dir / "API_RESPONSE.md", "")
        return result

    base_url = (engine_cfg.get("base_url") or "").rstrip("/")
    model = engine_cfg.get("model")
    url = f"{base_url}/chat/completions"

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a controlled coding execution engine. "
                    "Follow the user's prompt strictly. "
                    "Do not invent extra scope. "
                    "If unable to apply files directly, output exact file contents or patch instructions."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }

    req = request.Request(
        url=url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=120) as resp:
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
    except error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        result = {
            "schema_version": "r003_1b",
            "task": task,
            "engine": engine,
            "mode": "api",
            "status": "failed",
            "error": f"HTTPError {exc.code}",
            "body": body,
            "created_at": now(),
        }
        write_json(out_dir / "execution_engine_result.json", result)
        write_text(out_dir / "API_RESPONSE.md", body)
        return result
    except Exception as exc:
        result = {
            "schema_version": "r003_1b",
            "task": task,
            "engine": engine,
            "mode": "api",
            "status": "failed",
            "error": str(exc),
            "created_at": now(),
        }
        write_json(out_dir / "execution_engine_result.json", result)
        write_text(out_dir / "API_RESPONSE.md", "")
        return result

    content = ""
    try:
        content = data["choices"][0]["message"]["content"]
    except Exception:
        content = json.dumps(data, ensure_ascii=False, indent=2)

    api_response_path = out_dir / "API_RESPONSE.md"
    write_text(api_response_path, content)
    write_json(out_dir / "raw_api_response.json", data)
    applier_result = run_action_applier(api_response_path)

    # 新增：记录最新 task
    write_text(
        ROOT / "runtime" / "execution_engine" / "latest_task.txt",
        task
    )

    result = {

        "schema_version": "r003_1b",
        "task": task,
        "engine": engine,
        "mode": "api",
        "status": "action_applied" if applier_result.get("action_applied") else "action_apply_failed",
        "created_at": now(),
        "response_path": str(out_dir / "API_RESPONSE.md"),
        "raw_response_path": str(out_dir / "raw_api_response.json"),
        "next_action": "review_action_apply_result_and_continue"
    }

    result.update(applier_result)
    write_json(out_dir / "execution_engine_result.json", result)
    return result


def run(task: str, engine: Optional[str] = None, prompt_path: Optional[str] = None):
    cfg = load_config()

    selected = choose_engine(cfg, engine)
    engines = cfg.get("engines", {})
    engine_cfg = engines.get(selected, {})

    pp = Path(prompt_path) if prompt_path else prompt_path_for_task(task)
    prompt = read_text(pp)

    engine_type = engine_cfg.get("type")

    # API engine → real API call
    if engine_type in {"api", "openai_compatible_api"}:
        return call_openai_compatible_api(
            task=task,
            engine=selected,
            cfg=cfg,
            prompt=prompt
        )

    # manual engine
    if engine_type in {"manual", "manual_or_cli"}:
        return manual_execution(
            task=task,
            engine=selected,
            prompt=prompt
        )

    # fallback
    return manual_execution(
        task=task,
        engine=selected,
        prompt=prompt
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    parser.add_argument("--engine", default=None)
    parser.add_argument("--prompt-path", default=None)
    args = parser.parse_args()

    result = run(args.task, args.engine, args.prompt_path)

    print("========== EXECUTION ENGINE SWITCH COMPLETE ==========")
    print(f"[TASK] {result['task']}")
    print(f"[ENGINE] {result['engine']}")
    print(f"[MODE] {result['mode']}")
    print(f"[STATUS] {result['status']}")
    if "handoff_path" in result:
        print(f"[HANDOFF] {result['handoff_path']}")
    if "response_path" in result:
        print(f"[RESPONSE] {result['response_path']}")
    if "blocker" in result:
        print(f"[BLOCKER] {result['blocker']}")


if __name__ == "__main__":
    main()
