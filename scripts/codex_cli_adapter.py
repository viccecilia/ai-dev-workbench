from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import time
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CODEX_TASK_ROOT = ROOT / "runtime" / "codex_tasks"
WINDOWS_CODEX_GLOB = "OpenAI.Codex_*_x64__2p2nqsd0c76g0/app/resources/codex.exe"
LOCALCACHE_CODEX_GLOB = "Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/OpenAI/Codex/bin/codex.exe"
CORE_CODEX_OUTPUT_ARTIFACTS = [
    "RESULT.json",
    "PATCH_SUMMARY.md",
    "TEST_OUTPUT.md",
    "CONCLUSION.md",
]
FULL_CODEX_OUTPUT_ARTIFACTS = [*CORE_CODEX_OUTPUT_ARTIFACTS, "ROUND_SUMMARY.md"]


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def windowsapps_codex_path() -> str:
    root = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "WindowsApps"
    try:
        matches = sorted(root.glob(WINDOWS_CODEX_GLOB), key=lambda item: item.stat().st_mtime, reverse=True)
    except Exception:
        matches = []
    for match in matches:
        if match.exists():
            return str(match)
    return ""


def localcache_codex_path() -> str:
    root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    try:
        candidates = sorted(root.glob(LOCALCACHE_CODEX_GLOB), key=lambda item: item.stat().st_mtime, reverse=True)
    except Exception:
        candidates = []
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return ""


def codex_cli_path(executable: str = "codex") -> str:
    env_path = os.environ.get("CODEX_CLI_PATH", "").strip()
    if env_path and Path(env_path).exists():
        return env_path
    if executable == "codex":
        cached = localcache_codex_path()
        if cached:
            return cached
    found = shutil.which(executable)
    if found:
        return found
    if executable == "codex":
        return windowsapps_codex_path()
    return ""


def task_package_dir(round_id: str, codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT) -> Path:
    return resolve_workspace_path(codex_task_root) / round_id


def task_brief_path(round_id: str, codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT) -> Path:
    return task_package_dir(round_id, codex_task_root=codex_task_root) / "CODEX_TASK_BRIEF.md"


def build_codex_command(
    round_id: str,
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
    executable: str = "codex",
) -> list[str]:
    brief = task_brief_path(round_id, codex_task_root=codex_task_root)
    prompt = (
        "Read and execute the Workbench Codex task package. "
        f"Use this task brief as the source of truth: {brief}"
    )
    return [
        executable,
        "exec",
        "--skip-git-repo-check",
        "--cd",
        str(ROOT),
        prompt,
    ]


def build_execution_request(
    round_id: str,
    dry_run: bool = True,
    execute: bool = False,
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
    executable: str = "codex",
) -> dict[str, Any]:
    package_dir = task_package_dir(round_id, codex_task_root=codex_task_root)
    brief = task_brief_path(round_id, codex_task_root=codex_task_root)
    available_path = codex_cli_path(executable)
    command_executable = available_path or executable
    command = build_codex_command(round_id, codex_task_root=codex_task_root, executable=command_executable)
    status = "ready"
    reason = ""
    if not brief.exists():
        status = "blocked"
        reason = "CODEX_TASK_BRIEF.md not found"
    elif not available_path:
        status = "blocked"
        reason = f"{executable} CLI not found"
    elif dry_run:
        status = "dry_run"
        reason = "dry-run requested; Codex CLI was not executed"
    elif not execute:
        status = "prepared"
        reason = "execution request generated; pass --execute to run Codex CLI"

    return {
        "round_id": round_id,
        "status": status,
        "reason": reason,
        "dry_run": dry_run,
        "execute": execute,
        "codex_cli_available": bool(available_path),
        "codex_cli_path": available_path,
        "task_package_dir": str(package_dir),
        "task_brief_path": str(brief),
        "command": command,
        "output_contract": str(package_dir / "CODEX_OUTPUT_CONTRACT.md"),
        "request_path": str(package_dir / "CODEX_EXECUTION_REQUEST.json"),
        "generated_at": now(),
    }


def codex_output_state(package_dir: str | Path) -> dict[str, Any]:
    output_dir = resolve_workspace_path(package_dir) / "codex_output"
    present = [name for name in FULL_CODEX_OUTPUT_ARTIFACTS if (output_dir / name).exists()]
    task_results_dir = output_dir / "TASK_RESULTS"
    task_results = sorted(task_results_dir.glob("*_RESULT.md")) if task_results_dir.exists() else []
    core_complete = all((output_dir / name).exists() for name in CORE_CODEX_OUTPUT_ARTIFACTS)
    intake_ready = all((output_dir / name).exists() for name in FULL_CODEX_OUTPUT_ARTIFACTS) and bool(task_results)
    return {
        "output_dir": str(output_dir),
        "exists": output_dir.exists(),
        "core_complete": core_complete,
        "intake_ready": intake_ready,
        "present": present,
        "missing": [name for name in FULL_CODEX_OUTPUT_ARTIFACTS if name not in present],
        "task_results_count": len(task_results),
    }


def _read_temp_text(handle: Any) -> str:
    handle.seek(0)
    data = handle.read()
    if isinstance(data, bytes):
        return data.decode("utf-8", errors="replace")
    return str(data)


def run_codex_cli(request: dict[str, Any], timeout: int = 600, output_grace_seconds: int = 5) -> dict[str, Any]:
    if request.get("status") == "blocked":
        return {
            "status": "blocked",
            "reason": request.get("reason", "execution request is blocked"),
            "returncode": None,
            "stdout": "",
            "stderr": "",
            "executed_at": now(),
        }
    if request.get("dry_run") or not request.get("execute"):
        return {
            "status": request.get("status", "dry_run"),
            "reason": request.get("reason", "Codex CLI was not executed"),
            "returncode": None,
            "stdout": "",
            "stderr": "",
            "executed_at": now(),
        }
    package_dir = request.get("task_package_dir") or ""
    started = time.monotonic()
    stdout_text = ""
    stderr_text = ""
    output_state = codex_output_state(package_dir) if package_dir else {}
    if output_state.get("core_complete"):
        return {
            "status": "completed",
            "reason": "Codex output package already exists; runner can continue to intake.",
            "returncode": 0,
            "stdout": "",
            "stderr": "",
            "codex_output": output_state,
            "terminated_after_output": False,
            "executed_at": now(),
        }
    try:
        with tempfile.TemporaryFile(mode="w+b") as stdout_file, tempfile.TemporaryFile(mode="w+b") as stderr_file:
            process = subprocess.Popen(
                request["command"],
                cwd=str(ROOT),
                stdout=stdout_file,
                stderr=stderr_file,
                text=False,
            )
            output_seen_at: float | None = None
            terminated_after_output = False
            while True:
                returncode = process.poll()
                output_state = codex_output_state(package_dir) if package_dir else {}
                if returncode is not None:
                    break
                if output_state.get("core_complete"):
                    if output_seen_at is None:
                        output_seen_at = time.monotonic()
                    elif time.monotonic() - output_seen_at >= output_grace_seconds:
                        process.terminate()
                        try:
                            process.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            process.wait(timeout=5)
                        terminated_after_output = True
                        returncode = process.returncode
                        break
                if time.monotonic() - started >= timeout:
                    process.kill()
                    process.wait(timeout=5)
                    stdout_text = _read_temp_text(stdout_file)
                    stderr_text = _read_temp_text(stderr_file)
                    return {
                        "status": "failed",
                        "reason": f"Codex CLI timed out after {timeout} seconds",
                        "returncode": process.returncode,
                        "stdout": stdout_text,
                        "stderr": stderr_text,
                        "codex_output": output_state,
                        "executed_at": now(),
                    }
                time.sleep(0.5)
            stdout_text = _read_temp_text(stdout_file)
            stderr_text = _read_temp_text(stderr_file)
    except Exception as exc:
        return {
            "status": "blocked",
            "reason": f"Codex CLI execution failed: {exc}",
            "returncode": None,
            "stdout": "",
            "stderr": str(exc),
            "codex_output": output_state,
            "executed_at": now(),
        }
    completed_by_output = bool(output_state.get("core_complete")) and terminated_after_output
    return {
        "status": "completed" if returncode == 0 or completed_by_output else "failed",
        "reason": "Codex output package appeared before CLI exit; runner stopped waiting." if completed_by_output else "",
        "returncode": 0 if completed_by_output else returncode,
        "stdout": stdout_text,
        "stderr": stderr_text,
        "codex_output": output_state,
        "terminated_after_output": terminated_after_output,
        "executed_at": now(),
    }


def prepare_or_execute_codex(
    round_id: str,
    dry_run: bool = True,
    execute: bool = False,
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
    executable: str = "codex",
    timeout: int = 600,
) -> dict[str, Any]:
    package_dir = task_package_dir(round_id, codex_task_root=codex_task_root)
    request = build_execution_request(
        round_id=round_id,
        dry_run=dry_run,
        execute=execute,
        codex_task_root=codex_task_root,
        executable=executable,
    )
    write_json(package_dir / "CODEX_EXECUTION_REQUEST.json", request)
    result = run_codex_cli(request, timeout=timeout)
    write_json(package_dir / "CODEX_EXECUTION_RESULT.json", result)
    return {**request, "execution_result": result}


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare or execute a Codex CLI request for a Workbench task package.")
    parser.add_argument("--round-id", required=True)
    parser.add_argument("--codex-task-root", default=str(DEFAULT_CODEX_TASK_ROOT))
    parser.add_argument("--executable", default="codex")
    parser.add_argument("--timeout", type=int, default=600)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Generate request without executing Codex CLI. Default.")
    mode.add_argument("--execute", action="store_true", help="Execute Codex CLI once after writing the request.")
    args = parser.parse_args()

    dry_run = True if not args.execute else False
    if args.dry_run:
        dry_run = True
    result = prepare_or_execute_codex(
        round_id=args.round_id,
        dry_run=dry_run,
        execute=args.execute,
        codex_task_root=args.codex_task_root,
        executable=args.executable,
        timeout=args.timeout,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
