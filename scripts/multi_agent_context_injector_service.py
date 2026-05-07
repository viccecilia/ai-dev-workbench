from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional


ROOT = Path.cwd()
RUNTIME_DIR = ROOT / "runtime"
MULTI_AGENT_DIR = RUNTIME_DIR / "multi_agent"
DEFAULT_CONTEXT_PATH = RUNTIME_DIR / "codex" / "CODEX_CONTEXT.md"

START_MARKER = "<!-- MULTI_AGENT_CONTEXT:START -->"
END_MARKER = "<!-- MULTI_AGENT_CONTEXT:END -->"


@dataclass
class InjectionResult:
    task_id: str
    source_path: Path
    target_path: Path
    injected: bool
    mode: str
    message: str


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _find_latest_multi_agent_context() -> Optional[Path]:
    if not MULTI_AGENT_DIR.exists():
        return None

    candidates = list(MULTI_AGENT_DIR.glob("*/CODEX_MULTI_AGENT_CONTEXT.md"))
    if not candidates:
        return None

    return max(candidates, key=lambda p: p.stat().st_mtime)


def _resolve_multi_agent_context(task_id: Optional[str], explicit_source: Optional[str]) -> Path:
    if explicit_source:
        source = Path(explicit_source)
        if not source.is_absolute():
            source = ROOT / source
        if not source.exists():
            raise FileNotFoundError(f"Multi-agent context not found: {source}")
        return source

    if task_id:
        source = MULTI_AGENT_DIR / task_id / "CODEX_MULTI_AGENT_CONTEXT.md"
        if not source.exists():
            raise FileNotFoundError(f"Multi-agent context not found for task {task_id}: {source}")
        return source

    latest = _find_latest_multi_agent_context()
    if latest is None:
        raise FileNotFoundError(
            "No CODEX_MULTI_AGENT_CONTEXT.md found. Run scripts.multi_agent_orchestrator_service first."
        )
    return latest


def _extract_task_id(source_path: Path) -> str:
    try:
        return source_path.parent.name
    except Exception:
        return "UNKNOWN_TASK"


def _build_block(task_id: str, source_path: Path, multi_agent_text: str) -> str:
    now = datetime.now().isoformat(timespec="seconds")
    rel_source = source_path
    try:
        rel_source = source_path.relative_to(ROOT)
    except ValueError:
        pass

    return f"""{START_MARKER}
# Multi-Agent Context Injection

- task_id: `{task_id}`
- source: `{rel_source}`
- injected_at: `{now}`

---

{multi_agent_text.strip()}

{END_MARKER}
"""


def inject_multi_agent_context(
    source_path: Path,
    target_path: Path,
    mode: str = "replace",
) -> InjectionResult:
    if mode not in {"replace", "append"}:
        raise ValueError("mode must be one of: replace, append")

    task_id = _extract_task_id(source_path)
    multi_agent_text = _read_text(source_path)
    block = _build_block(task_id, source_path, multi_agent_text)

    if target_path.exists():
        original = _read_text(target_path)
    else:
        original = "# CODEX_CONTEXT\n\n"

    if START_MARKER in original and END_MARKER in original:
        before = original.split(START_MARKER, 1)[0].rstrip()
        after = original.split(END_MARKER, 1)[1].lstrip()
        if mode == "replace":
            merged = f"{before}\n\n{block}\n\n{after}".rstrip() + "\n"
            message = "existing multi-agent block replaced"
        else:
            old_block = original.split(START_MARKER, 1)[1].split(END_MARKER, 1)[0]
            merged = f"{before}\n\n{START_MARKER}{old_block}{END_MARKER}\n\n{block}\n\n{after}".rstrip() + "\n"
            message = "new multi-agent block appended after existing block"
    else:
        merged = f"{original.rstrip()}\n\n{block}\n"
        message = "multi-agent block inserted"

    _write_text(target_path, merged)

    return InjectionResult(
        task_id=task_id,
        source_path=source_path,
        target_path=target_path,
        injected=True,
        mode=mode,
        message=message,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Inject multi-agent context into CODEX_CONTEXT.md")
    parser.add_argument("--task", default=None, help="Task id under runtime/multi_agent/<task>/")
    parser.add_argument("--source", default=None, help="Explicit path to CODEX_MULTI_AGENT_CONTEXT.md")
    parser.add_argument(
        "--target",
        default=str(DEFAULT_CONTEXT_PATH),
        help="Target CODEX_CONTEXT.md path. Default: runtime/codex/CODEX_CONTEXT.md",
    )
    parser.add_argument(
        "--mode",
        default="replace",
        choices=["replace", "append"],
        help="replace existing injected block or append another block",
    )
    args = parser.parse_args()

    source_path = _resolve_multi_agent_context(args.task, args.source)
    target_path = Path(args.target)
    if not target_path.is_absolute():
        target_path = ROOT / target_path

    result = inject_multi_agent_context(source_path=source_path, target_path=target_path, mode=args.mode)

    print("========== MULTI AGENT CONTEXT INJECTION COMPLETE ==========")
    print(f"[TASK] {result.task_id}")
    print(f"[MODE] {result.mode}")
    print(f"[MESSAGE] {result.message}")
    print(f"[SOURCE] {result.source_path}")
    print(f"[TARGET] {result.target_path}")


if __name__ == "__main__":
    main()
