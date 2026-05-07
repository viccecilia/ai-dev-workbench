# CODEX_CONTEXT

<!-- WORKBENCH_SELECTED_SKILLS_START -->

# Workbench Selected Skills Injection

Injected at: 2026-04-27T01:32:17.539168

# CODEX Context Skills

Generated at: 2026-04-27T01:27:35.522735

## Task

- Task ID: TASK-R001-017-DEMO
- Title: Fix Python service import error
- Description: 修复 Python service 运行报错，涉及 ModuleNotFoundError、import、scripts service、命令行运行方式。
- Tags: python, import, debugging, execution, verification, service

## Selected Skills

### debugging/traceback_repair

- Source: SWE-Agent / debugging
- Parent: debugging
- Priority: 85
- Match Score: 86
- Tags: debugging,traceback,error,repair
- MD Path: memory\skills\debugging\traceback_repair\swe_agent_debugging.md

Usage guidance:
- Apply this skill when task matches `debugging/traceback_repair`.
- Keep changes minimal, testable, and aligned with the task goal.

### execution/minimal_patch

- Source: Aider / patching
- Parent: execution
- Priority: 80
- Match Score: 56
- Tags: patching,diff,minimal-change,git
- MD Path: memory\skills\execution\minimal_patch\aider_patching.md

Usage guidance:
- Apply this skill when task matches `execution/minimal_patch`.
- Keep changes minimal, testable, and aligned with the task goal.

### execution/safe_patch

- Source: Aider / execution
- Parent: execution
- Priority: 75
- Match Score: 55
- Tags: execution,patch,file-edit,codex
- MD Path: memory\skills\execution\safe_patch\aider_execution.md

Usage guidance:
- Apply this skill when task matches `execution/safe_patch`.
- Keep changes minimal, testable, and aligned with the task goal.

### verification/test_feedback_loop

- Source: OpenHands / verification
- Parent: verification
- Priority: 85
- Match Score: 46
- Tags: verification,test,check,quality
- MD Path: memory\skills\verification\test_feedback_loop\openhands_verification.md

Usage guidance:
- Apply this skill when task matches `verification/test_feedback_loop`.
- Keep changes minimal, testable, and aligned with the task goal.

### context/context_pack

- Source: Continue / context
- Parent: context
- Priority: 85
- Match Score: 16
- Tags: context,repo-scan,retrieval,codex-context
- MD Path: memory\skills\context\context_pack\continue_context.md

Usage guidance:
- Apply this skill when task matches `context/context_pack`.
- Keep changes minimal, testable, and aligned with the task goal.

## Runtime Rule

- Do not load all skills.
- Use only the selected skills above.
- Prefer minimal patching.
- Always verify after code changes.

<!-- WORKBENCH_SELECTED_SKILLS_END -->
