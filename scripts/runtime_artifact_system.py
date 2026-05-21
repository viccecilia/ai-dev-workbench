from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RUNTIME_ROOT = ROOT / "runtime"
DEFAULT_RESULTS_ROOT = DEFAULT_RUNTIME_ROOT / "results"
DEFAULT_ARTIFACT_ROOT = DEFAULT_RUNTIME_ROOT / "artifacts"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def workspace_relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def archive_relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        resolved = path.resolve()
        parts = [part for part in resolved.parts if part not in {resolved.anchor, resolved.drive, "\\"}]
        return "/".join(parts).replace(":", "")


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        return {"_read_error": f"Invalid JSON: {exc}"}
    return data if isinstance(data, dict) else {"value": data}


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def iter_files(path: Path) -> list[Path]:
    if not path.exists():
        return []
    if path.is_file():
        return [path]
    return sorted(item for item in path.rglob("*") if item.is_file())


def unique_existing_files(paths: list[Path]) -> list[Path]:
    seen: set[str] = set()
    files: list[Path] = []
    for path in paths:
        for item in iter_files(path):
            key = str(item.resolve()).lower()
            if key not in seen:
                seen.add(key)
                files.append(item)
    return sorted(files, key=lambda value: workspace_relative(value).lower())


def round_evidence_candidates(round_id: str, runtime_root: Path, results_root: Path) -> list[Path]:
    result_dir = results_root / round_id
    codex_dir = runtime_root / "codex_tasks" / round_id
    result_trust_dir = runtime_root / "result_trust" / round_id
    verification_dir = runtime_root / "verification" / round_id
    repair_dir = runtime_root / "repair" / round_id
    recovery_action_dir = runtime_root / "recovery_actions" / round_id
    retry_engine_dir = runtime_root / "retry_engine" / round_id
    multi_agent_dir = runtime_root / "multi_agent" / round_id
    agent_discussion_dir = runtime_root / "agent_discussions" / round_id
    root_cause_dir = runtime_root / "root_cause" / round_id
    capability_graph_dir = runtime_root / "capability_graph" / round_id
    autonomous_planning_dir = runtime_root / "autonomous_planning" / round_id
    real_world_feedback_dir = runtime_root / "real_world_feedback" / round_id
    ai_cto_dir = runtime_root / "ai_cto" / round_id
    reflection_dir = runtime_root / "reflections" / round_id
    episodic_dir = runtime_root / "episodic" / round_id
    diff_intelligence_dir = runtime_root / "diff_intelligence" / round_id
    patch_strategy_dir = runtime_root / "patch_strategy" / round_id
    runtime_world_model_dir = runtime_root / "runtime_world_model" / round_id
    retrieval_intelligence_dir = runtime_root / "retrieval_intelligence" / round_id
    semantic_repo_navigation_dir = runtime_root / "semantic_repo_navigation" / round_id
    dynamic_tool_routing_dir = runtime_root / "dynamic_tool_routing" / round_id
    agent_debate_dir = runtime_root / "agent_debates" / round_id
    state_transition_dir = runtime_root / "state_transition_model" / round_id
    live_runtime_state_dir = runtime_root / "live_runtime_state" / round_id
    live_cognitive_routing_dir = runtime_root / "live_cognitive_routing" / round_id
    cognitive_queue_runner_dir = runtime_root / "cognitive_queue_runner" / round_id
    intelligent_recovery_dir = runtime_root / "intelligent_recovery_orchestration" / round_id
    runtime_reasoning_dir = runtime_root / "runtime_reasoning_engine" / round_id
    self_evolution_dir = runtime_root / "self_evolution_engine" / round_id
    human_intent_alignment_dir = runtime_root / "human_intent_alignment" / round_id
    cognitive_runtime_governance_dir = runtime_root / "cognitive_runtime_governance" / round_id
    live_multi_agent_orchestration_dir = runtime_root / "live_multi_agent_orchestration" / round_id
    cognitive_gate_dir = runtime_root / "cognitive_gate" / round_id
    audit_backfill_dir = runtime_root / "audit_backfill" / round_id
    project_intent_dir = runtime_root / "project_intent" / round_id
    refactor_advisor_dir = runtime_root / "autonomous_refactor_advisor" / round_id
    organizational_memory_dir = runtime_root / "organizational_memory" / round_id
    architecture_review_dir = runtime_root / "autonomous_architecture_review" / round_id
    multi_agent_organization_dir = runtime_root / "multi_agent_organization" / round_id
    ai_software_organization_dir = runtime_root / "ai_software_organization_v1" / round_id
    cognitive_control_room_dir = runtime_root / "cognitive_control_room_v2" / round_id
    ai_software_organization_v2_dir = runtime_root / "ai_software_organization_v2" / round_id
    controlled_action_dir = runtime_root / "actions" / round_id
    action_permission_dir = runtime_root / "action_permissions" / round_id
    execution_sandbox_dir = runtime_root / "execution_sandbox" / round_id
    safe_patch_execution_dir = runtime_root / "safe_patch_execution" / round_id
    human_approval_dir = runtime_root / "human_approval" / round_id
    autonomous_execution_policy_dir = runtime_root / "autonomous_execution_policy" / round_id
    execution_confidence_dir = runtime_root / "execution_confidence" / round_id
    autonomous_rollback_dir = runtime_root / "autonomous_rollback" / round_id
    live_runtime_constraints_dir = runtime_root / "live_runtime_constraints" / round_id
    failure_containment_dir = runtime_root / "failure_containment" / round_id
    project_world_model_dir = runtime_root / "project_world_model" / round_id
    queue_state_dir = runtime_root / "queue_state_manager"
    iteration_dir = runtime_root / "iteration_loop"
    observer_dir = runtime_root / "observer"
    return [
        ROOT / "memory" / "lessons" / "LESSONS_REGISTRY.json",
        ROOT / "memory" / "lessons" / "LESSONS_REGISTRY.md",
        ROOT / "memory" / "lessons" / "LESSONS_TAG_INDEX.json",
        ROOT / "memory" / "lessons" / "archive",
        ROOT / "memory" / "lessons" / "anti_patterns",
        ROOT / "memory" / "capability" / "CAPABILITY_REGISTRY.json",
        ROOT / "memory" / "capability" / "CAPABILITY_REGISTRY.md",
        ROOT / "memory" / "capability" / "CAPABILITY_INDEX.json",
        ROOT / "memory" / "capability" / "SYSTEM_CAPABILITY_MAP.md",
        ROOT / "memory" / "capability" / "NEXT_CAPABILITY_RECOMMENDATION.md",
        ROOT / "memory" / "capability" / "CAPABILITY_GRAPH_R026.json",
        ROOT / "memory" / "capability" / "CAPABILITY_GRAPH_R026.md",
        ROOT / "memory" / "capability" / "CAPABILITY_GRAPH_QUERY_R026.json",
        ROOT / "memory" / "capability" / "archive",
        ROOT / "memory" / "skills" / "index" / "skill_registry.json",
        ROOT / "memory" / "skills" / "index" / "skill_tree.md",
        ROOT / "memory" / "skills" / "index" / "SKILL_TAG_INDEX.json",
        ROOT / "memory" / "skills" / "index" / "SKILL_EVOLUTION.jsonl",
        ROOT / "memory" / "agents" / "MULTI_AGENT_REGISTRY_R023.json",
        ROOT / "memory" / "agents" / "MULTI_AGENT_REGISTRY_R023.md",
        ROOT / "memory" / "agents" / "AGENT_DISCUSSION_PROTOCOL_R024.md",
        ROOT / "memory" / "root_cause" / "ROOT_CAUSE_INDEX_R025.json",
        ROOT / "memory" / "root_cause" / "ANTI_PATTERN_R025.json",
        ROOT / "memory" / "root_cause" / "ANTI_PATTERN_R025.md",
        ROOT / "memory" / "project_world_model",
        ROOT / "memory" / "autonomous_planning",
        ROOT / "memory" / "real_world_feedback",
        ROOT / "memory" / "ai_cto",
        ROOT / "memory" / "reflections",
        ROOT / "memory" / "episodic",
        ROOT / "memory" / "diff_intelligence",
        ROOT / "memory" / "patch_strategy",
        ROOT / "memory" / "runtime_world_model",
        ROOT / "memory" / "retrieval_intelligence",
        ROOT / "memory" / "semantic_repo_navigation",
        ROOT / "memory" / "dynamic_tool_routing",
        ROOT / "memory" / "agent_debates",
        ROOT / "memory" / "state_transition_model",
        ROOT / "memory" / "live_runtime_state",
        ROOT / "memory" / "live_cognitive_routing",
        ROOT / "memory" / "intelligent_recovery_orchestration",
        ROOT / "memory" / "runtime_reasoning_engine",
        ROOT / "memory" / "self_evolution",
        ROOT / "memory" / "human_intent_alignment",
        ROOT / "memory" / "cognitive_runtime_governance",
        ROOT / "memory" / "live_multi_agent_orchestration",
        ROOT / "memory" / "cognitive_queue_runner",
        ROOT / "memory" / "cognitive_gate",
        ROOT / "memory" / "audit_backfill",
        ROOT / "memory" / "project_intent",
        ROOT / "memory" / "refactor_advisor",
        ROOT / "memory" / "organizational_memory",
        ROOT / "memory" / "architecture_review",
        ROOT / "memory" / "multi_agent_organization",
        ROOT / "memory" / "ai_software_organization_v1",
        ROOT / "memory" / "cognitive_control_room_v2",
        ROOT / "memory" / "ai_software_organization_v2",
        ROOT / "memory" / "action_system",
        ROOT / "memory" / "safe_patch_execution",
        ROOT / "scripts" / "world_model_memory.py",
        ROOT / "scripts" / "autonomous_planning_engine.py",
        ROOT / "scripts" / "real_world_feedback_loop.py",
        ROOT / "scripts" / "ai_cto_foundation.py",
        ROOT / "scripts" / "reflection_engine.py",
        ROOT / "scripts" / "episodic_memory.py",
        ROOT / "scripts" / "diff_intelligence.py",
        ROOT / "scripts" / "patch_strategy_engine.py",
        ROOT / "scripts" / "runtime_world_model.py",
        ROOT / "scripts" / "retrieval_intelligence.py",
        ROOT / "scripts" / "semantic_repo_navigation.py",
        ROOT / "scripts" / "dynamic_tool_routing.py",
        ROOT / "scripts" / "agent_debate_system.py",
        ROOT / "scripts" / "state_transition_model.py",
        ROOT / "scripts" / "live_runtime_state_instrumentation.py",
        ROOT / "scripts" / "live_cognitive_routing.py",
        ROOT / "scripts" / "intelligent_recovery_orchestration.py",
        ROOT / "scripts" / "runtime_reasoning_engine.py",
        ROOT / "scripts" / "self_evolution_engine.py",
        ROOT / "scripts" / "human_intent_alignment.py",
        ROOT / "scripts" / "cognitive_runtime_governance.py",
        ROOT / "scripts" / "live_multi_agent_orchestration.py",
        ROOT / "scripts" / "cognitive_queue_runner.py",
        ROOT / "scripts" / "cognitive_gate.py",
        ROOT / "scripts" / "audit_backfill.py",
        ROOT / "scripts" / "project_intent_model.py",
        ROOT / "scripts" / "autonomous_refactor_advisor.py",
        ROOT / "scripts" / "organizational_memory_system.py",
        ROOT / "scripts" / "autonomous_architecture_review.py",
        ROOT / "scripts" / "multi_agent_organization.py",
        ROOT / "scripts" / "ai_software_organization_v1.py",
        ROOT / "scripts" / "ai_software_organization_v2.py",
        ROOT / "scripts" / "controlled_action_binding.py",
        ROOT / "scripts" / "action_permission_system.py",
        ROOT / "scripts" / "execution_sandbox_layer.py",
        ROOT / "scripts" / "safe_patch_execution.py",
        ROOT / "scripts" / "human_approval_workflow.py",
        ROOT / "scripts" / "autonomous_execution_policy.py",
        ROOT / "scripts" / "execution_confidence_engine.py",
        ROOT / "scripts" / "autonomous_rollback_system.py",
        ROOT / "scripts" / "live_runtime_constraints.py",
        ROOT / "scripts" / "failure_containment_system.py",
        ROOT / "ui" / "components" / "action_control_panel.py",
        ROOT / "ui" / "components" / "action_control_panel.py",
        ROOT / "config" / "cognitive_gate_policy.json",
        ROOT / "config" / "live_cognitive_routing_policy.json",
        ROOT / "config" / "intelligent_recovery_orchestration_policy.json",
        ROOT / "config" / "cognitive_queue_runner_policy.json",
        ROOT / "config" / "cognitive_runtime_governance_policy.json",
        ROOT / "config" / "live_multi_agent_orchestration_policy.json",
        ROOT / "config" / "dynamic_tool_routing_policy.json",
        ROOT / "config" / "action_registry.json",
        ROOT / "config" / "action_permission_policy.json",
        ROOT / "config" / "execution_sandbox_policy.json",
        ROOT / "config" / "autonomous_execution_policy.json",
        ROOT / "config" / "live_runtime_constraints_policy.json",
        ROOT / "config" / "failure_containment_policy.json",
        ROOT / "memory" / "failure_containment",
        ROOT / "memory" / "execution_strategy",
        ROOT / "memory" / "stable_loop",
        ROOT / "config" / "ai_cto_foundation_config.json",
        ROOT / "config" / "stable_ai_engineering_loop_config.json",
        ROOT / "config" / "runtime_stability_config.json",
        ROOT / "config" / "recovery_action_executor_config.json",
        ROOT / "config" / "autonomous_retry_engine_config.json",
        result_dir / "RESULT.json",
        result_dir / "VERIFICATION_RESULT.json",
        result_dir / "SCOPE_CHECK.json",
        result_dir / "RESULT_TRUST.json",
        result_dir / "RESULT_TRUST.md",
        result_dir / "GATE_DECISION.json",
        result_dir / "ACCEPTANCE_RESULT.json",
        result_dir / "ARTIFACT_PACKAGE.json",
        result_dir / "ARTIFACT_PACKAGE.md",
        result_dir / "ROUND_REVIEW_RESULT.json",
        result_dir / "VERIFICATION_SUMMARY.md",
        result_dir / "RISK_SUMMARY.md",
        result_dir / "ROUND_SUMMARY.md",
        result_dir / "TEST_OUTPUT.md",
        result_dir / "PATCH_SUMMARY.md",
        result_dir / "CONCLUSION.md",
        result_dir / "TASK_RESULTS",
        codex_dir / "codex_output",
        codex_dir / "observer",
        result_trust_dir,
        runtime_root / "reviews" / round_id,
        runtime_root / "capability_review" / round_id,
        runtime_root / "skill_tree" / round_id,
        runtime_root / "stability",
        runtime_root / "memory_retrieval" / round_id,
        project_world_model_dir,
        runtime_root / "execution_strategy" / round_id,
        runtime_root / "stable_loop" / round_id,
        recovery_action_dir,
        runtime_root / "recovery_actions" / "RECOVERY_ACTION_AUDIT.jsonl",
        retry_engine_dir,
        multi_agent_dir,
        agent_discussion_dir,
        root_cause_dir,
        capability_graph_dir,
        autonomous_planning_dir,
        real_world_feedback_dir,
        ai_cto_dir,
        reflection_dir,
        episodic_dir,
        diff_intelligence_dir,
        patch_strategy_dir,
        runtime_world_model_dir,
        retrieval_intelligence_dir,
        semantic_repo_navigation_dir,
        dynamic_tool_routing_dir,
        agent_debate_dir,
        state_transition_dir,
        live_runtime_state_dir,
        live_cognitive_routing_dir,
        intelligent_recovery_dir,
        runtime_reasoning_dir,
        self_evolution_dir,
        human_intent_alignment_dir,
        cognitive_runtime_governance_dir,
        live_multi_agent_orchestration_dir,
        cognitive_queue_runner_dir,
        cognitive_gate_dir,
        audit_backfill_dir,
        project_intent_dir,
        refactor_advisor_dir,
        organizational_memory_dir,
        architecture_review_dir,
        multi_agent_organization_dir,
        ai_software_organization_dir,
        cognitive_control_room_dir,
        ai_software_organization_v2_dir,
        controlled_action_dir,
        action_permission_dir,
        execution_sandbox_dir,
        safe_patch_execution_dir,
        human_approval_dir,
        autonomous_execution_policy_dir,
        execution_confidence_dir,
        autonomous_rollback_dir,
        live_runtime_constraints_dir,
        failure_containment_dir,
        repair_dir,
        runtime_root / "repair" / "REPAIR_AUDIT_LOG.jsonl",
        verification_dir,
        queue_state_dir / "QUEUE_STATE.json",
        queue_state_dir / "QUEUE_STATE_HISTORY.jsonl",
        queue_state_dir / "QUEUE_STATE_MANAGER_RESULT.json",
        queue_state_dir / "INTERRUPTED_RECOVERY_RESULT.json",
        queue_state_dir / "RETRY_RESULT.json",
        queue_state_dir / "FAIL_STATE_TRACKING.json",
        iteration_dir / "RUNTIME_ROUND_STATE.json",
        iteration_dir / "QUEUE_PERSISTENCE_SNAPSHOT.json",
        observer_dir / "LATEST_FILE_CHANGES.json",
    ]


def required_evidence_status(round_id: str, results_root: Path) -> dict[str, Any]:
    result_dir = results_root / round_id
    required = {
        "result": result_dir / "RESULT.json",
        "verification": result_dir / "VERIFICATION_RESULT.json",
        "scope": result_dir / "SCOPE_CHECK.json",
        "gate": result_dir / "GATE_DECISION.json",
    }
    checks = {name: path.exists() for name, path in required.items()}
    return {
        "checks": checks,
        "missing": [name for name, exists in checks.items() if not exists],
        "passed": all(checks.values()),
    }


def build_manifest(round_id: str, archive_dir: Path, copied_files: list[dict[str, Any]], results_root: Path) -> dict[str, Any]:
    required = required_evidence_status(round_id, results_root)
    return {
        "schema_version": "r010",
        "round_id": round_id,
        "created_at": now(),
        "archive_dir": workspace_relative(archive_dir),
        "required_evidence": required,
        "file_count": len(copied_files),
        "total_bytes": sum(int(item["size_bytes"]) for item in copied_files),
        "files": copied_files,
    }


def manifest_markdown(manifest: dict[str, Any]) -> str:
    required = manifest.get("required_evidence") if isinstance(manifest.get("required_evidence"), dict) else {}
    checks = required.get("checks") if isinstance(required.get("checks"), dict) else {}
    missing = required.get("missing") if isinstance(required.get("missing"), list) else []
    check_lines = "\n".join(f"- {name}: `{value}`" for name, value in checks.items()) or "- No required checks."
    missing_lines = "\n".join(f"- {name}" for name in missing) or "- None."
    file_lines = "\n".join(
        f"- `{item['archived_path']}` <- `{item['source_path']}` ({item['size_bytes']} bytes)"
        for item in manifest.get("files", [])
    ) or "- No files archived."
    return f"""# Runtime Artifact Manifest

Round: `{manifest.get("round_id")}`

Schema: `{manifest.get("schema_version")}`

Created At: `{manifest.get("created_at")}`

Archive Dir: `{manifest.get("archive_dir")}`

File Count: `{manifest.get("file_count")}`

Total Bytes: `{manifest.get("total_bytes")}`

## Required Evidence

{check_lines}

## Missing Required Evidence

{missing_lines}

## Archived Files

{file_lines}
"""


def copy_evidence_files(files: list[Path], archive_dir: Path) -> list[dict[str, Any]]:
    evidence_dir = archive_dir / "evidence"
    copied: list[dict[str, Any]] = []
    for source in files:
        relative_source = workspace_relative(source)
        target = evidence_dir / archive_relative(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        copied.append(
            {
                "source_path": relative_source,
                "archived_path": workspace_relative(target),
                "size_bytes": target.stat().st_size,
                "sha256": sha256_file(target),
            }
        )
    return copied


def create_zip_package(archive_dir: Path, zip_path: Path) -> dict[str, Any]:
    if zip_path.exists():
        zip_path.unlink()
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as package:
        for file_path in sorted(archive_dir.rglob("*")):
            if file_path.is_file() and file_path.resolve() != zip_path.resolve():
                package.write(file_path, file_path.relative_to(archive_dir).as_posix())
    return {
        "path": workspace_relative(zip_path),
        "size_bytes": zip_path.stat().st_size,
        "sha256": sha256_file(zip_path),
    }


def verify_package(manifest_path: Path, zip_path: Path) -> dict[str, Any]:
    manifest = read_json(manifest_path)
    files = manifest.get("files") if isinstance(manifest.get("files"), list) else []
    reasons: list[str] = []
    checks = {
        "manifest_exists": manifest_path.exists(),
        "zip_exists": zip_path.exists(),
        "manifest_json_valid": not manifest.get("_read_error"),
        "zip_readable": False,
        "archived_files_present": False,
        "hashes_match": False,
    }
    if not manifest_path.exists():
        reasons.append("ARTIFACT_MANIFEST.json is missing.")
    if not zip_path.exists():
        reasons.append("ARTIFACT_PACKAGE.zip is missing.")
    if manifest.get("_read_error"):
        reasons.append(str(manifest["_read_error"]))
    if zip_path.exists():
        try:
            with zipfile.ZipFile(zip_path, "r") as package:
                names = set(package.namelist())
                checks["zip_readable"] = True
                missing_files: list[str] = []
                hash_mismatches: list[str] = []
                for item in files:
                    archived_path = str(item.get("archived_path") or "")
                    archive_member = archived_path.split("/evidence/", 1)[-1]
                    archive_member = f"evidence/{archive_member}" if not archive_member.startswith("evidence/") else archive_member
                    if archive_member not in names:
                        missing_files.append(archive_member)
                        continue
                    if sha256_bytes(package.read(archive_member)) != str(item.get("sha256") or ""):
                        hash_mismatches.append(archive_member)
                checks["archived_files_present"] = not missing_files
                checks["hashes_match"] = not hash_mismatches
                if missing_files:
                    reasons.append("Missing files in zip: " + ", ".join(missing_files))
                if hash_mismatches:
                    reasons.append("Hash mismatch in zip: " + ", ".join(hash_mismatches))
        except zipfile.BadZipFile:
            reasons.append("ARTIFACT_PACKAGE.zip is not a valid zip file.")
    passed = all(checks.values())
    return {
        "schema_version": "r010",
        "verified_at": now(),
        "passed": passed,
        "status": "passed" if passed else "failed",
        "checks": checks,
        "reasons": reasons,
        "manifest_path": workspace_relative(manifest_path),
        "zip_path": workspace_relative(zip_path),
    }


def update_registry(artifact_root: Path, entry: dict[str, Any]) -> dict[str, Any]:
    registry_path = artifact_root / "ARCHIVE_REGISTRY.json"
    registry = read_json(registry_path)
    entries = registry.get("entries") if isinstance(registry.get("entries"), list) else []
    entries = [item for item in entries if str(item.get("round_id") or "") != str(entry.get("round_id") or "")]
    entries.append(entry)
    entries = sorted(entries, key=lambda item: str(item.get("created_at") or ""))
    payload = {
        "schema_version": "r010",
        "updated_at": now(),
        "entry_count": len(entries),
        "entries": entries,
    }
    write_json(registry_path, payload)
    lines = [
        "# Runtime Artifact Archive Registry",
        "",
        f"Updated At: `{payload['updated_at']}`",
        "",
        f"Entry Count: `{payload['entry_count']}`",
        "",
        "## Entries",
        "",
    ]
    for item in entries:
        lines.append(
            f"- `{item.get('round_id')}`: `{item.get('status')}`; "
            f"package=`{item.get('package_path')}`; manifest=`{item.get('manifest_path')}`"
        )
    write_text(artifact_root / "ARCHIVE_REGISTRY.md", "\n".join(lines) + "\n")
    return payload


def package_round(
    round_id: str,
    runtime_root: str | Path = DEFAULT_RUNTIME_ROOT,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    artifact_root: str | Path = DEFAULT_ARTIFACT_ROOT,
) -> dict[str, Any]:
    runtime_root = resolve_workspace_path(runtime_root)
    results_root = resolve_workspace_path(results_root)
    artifact_root = resolve_workspace_path(artifact_root)
    archive_dir = artifact_root / round_id
    evidence_dir = archive_dir / "evidence"
    if evidence_dir.exists():
        shutil.rmtree(evidence_dir)
    archive_dir.mkdir(parents=True, exist_ok=True)

    candidates = round_evidence_candidates(round_id, runtime_root, results_root)
    files = unique_existing_files(candidates)
    copied = copy_evidence_files(files, archive_dir)
    manifest = build_manifest(round_id, archive_dir, copied, results_root)
    manifest_path = archive_dir / "ARTIFACT_MANIFEST.json"
    manifest_md_path = archive_dir / "ARTIFACT_MANIFEST.md"
    write_json(manifest_path, manifest)
    write_text(manifest_md_path, manifest_markdown(manifest))
    zip_path = archive_dir / "ARTIFACT_PACKAGE.zip"
    zip_info = create_zip_package(archive_dir, zip_path)
    integrity = verify_package(manifest_path, zip_path)
    status = "packaged" if integrity["passed"] and manifest["file_count"] > 0 else "incomplete"
    entry = {
        "round_id": round_id,
        "created_at": manifest["created_at"],
        "status": status,
        "manifest_path": workspace_relative(manifest_path),
        "manifest_md_path": workspace_relative(manifest_md_path),
        "package_path": zip_info["path"],
        "package_sha256": zip_info["sha256"],
        "package_size_bytes": zip_info["size_bytes"],
        "file_count": manifest["file_count"],
        "required_evidence_passed": manifest["required_evidence"]["passed"],
        "integrity_passed": integrity["passed"],
    }
    registry = update_registry(artifact_root, entry)
    package_result = {
        "schema_version": "r010",
        "round_id": round_id,
        "status": status,
        "created_at": now(),
        "manifest_path": workspace_relative(manifest_path),
        "package_path": zip_info["path"],
        "registry_path": workspace_relative(artifact_root / "ARCHIVE_REGISTRY.json"),
        "file_count": manifest["file_count"],
        "package": zip_info,
        "integrity": integrity,
        "required_evidence": manifest["required_evidence"],
        "registry_entry_count": registry["entry_count"],
    }
    write_json(results_root / round_id / "ARTIFACT_PACKAGE.json", package_result)
    write_text(results_root / round_id / "ARTIFACT_PACKAGE.md", package_result_markdown(package_result))
    return package_result


def package_result_markdown(result: dict[str, Any]) -> str:
    integrity = result.get("integrity") if isinstance(result.get("integrity"), dict) else {}
    required = result.get("required_evidence") if isinstance(result.get("required_evidence"), dict) else {}
    return f"""# Runtime Artifact Package

Round: `{result.get("round_id")}`

Status: `{result.get("status")}`

Created At: `{result.get("created_at")}`

Manifest: `{result.get("manifest_path")}`

Package: `{result.get("package_path")}`

Registry: `{result.get("registry_path")}`

File Count: `{result.get("file_count")}`

Required Evidence Passed: `{required.get("passed")}`

Integrity Passed: `{integrity.get("passed")}`
"""


def run_self_test() -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="runtime_artifact_system_") as tmp:
        base = Path(tmp)
        runtime_root = base / "runtime"
        results_root = runtime_root / "results"
        artifact_root = runtime_root / "artifacts"
        round_id = "ROUND-R010-SELF-TEST"
        result_dir = results_root / round_id
        write_json(result_dir / "RESULT.json", {"round_id": round_id, "declared_completion": True, "files_changed": ["scripts/runtime_artifact_system.py"]})
        write_json(result_dir / "VERIFICATION_RESULT.json", {"round_id": round_id, "verification_status": "passed", "checks": {"self_test": True}})
        write_json(result_dir / "SCOPE_CHECK.json", {"round_id": round_id, "status": "passed", "passed": True, "checks": {"all_changes_within_allowed_scope": True}})
        write_json(result_dir / "GATE_DECISION.json", {"round_id": round_id, "gate_status": "pass", "accepted": True})
        write_text(result_dir / "ROUND_SUMMARY.md", "# Round Summary\n\nSelf-test archive source.\n")
        package = package_round(round_id, runtime_root=runtime_root, results_root=results_root, artifact_root=artifact_root)
        registry = read_json(artifact_root / "ARCHIVE_REGISTRY.json")
        passed = (
            package["status"] == "packaged"
            and package["integrity"]["passed"]
            and package["required_evidence"]["passed"]
            and registry.get("entry_count") == 1
        )
        return {
            "schema_version": "r010",
            "round_id": round_id,
            "status": "passed" if passed else "failed",
            "passed": passed,
            "package": package,
            "registry_entry_count": registry.get("entry_count"),
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build auditable runtime artifact packages for Workbench rounds.")
    parser.add_argument("--round-id", help="Round ID to package.")
    parser.add_argument("--runtime-root", default=str(DEFAULT_RUNTIME_ROOT))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--artifact-root", default=str(DEFAULT_ARTIFACT_ROOT))
    parser.add_argument("--verify", action="store_true", help="Verify an existing round artifact package.")
    parser.add_argument("--self-test", action="store_true", help="Run an isolated archive/package/registry smoke test.")
    args = parser.parse_args(argv)

    if args.self_test:
        result = run_self_test()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["passed"] else 1

    if not args.round_id:
        parser.error("--round-id is required unless --self-test is used.")

    artifact_root = resolve_workspace_path(args.artifact_root)
    archive_dir = artifact_root / args.round_id
    if args.verify:
        result = verify_package(archive_dir / "ARTIFACT_MANIFEST.json", archive_dir / "ARTIFACT_PACKAGE.zip")
    else:
        result = package_round(args.round_id, runtime_root=args.runtime_root, results_root=args.results_root, artifact_root=args.artifact_root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("status") in {"packaged", "passed"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
