# Pre-Execution Validation Report

**Generated At:** 2026-04-28T20:56:03.731654
**Prompt Path:** runtime/next_prompt/TASK-R006-005-GOVERNANCE-INJECTION/NEXT_PROMPT.md

---

## Validation Status

**Safe to Execute:** `false`

---

## Blocking Issues

1. **Prompt requests full repo scan without explicit governance override**

---

## Recommended Human Action

🔴 **Human review required before execution.**

Blocking issues must be resolved before proceeding:
- Prompt requests full repo scan without explicit governance override

Resolve the issues listed above and re-run validation.

```bash
python -m scripts.pre_execution_validator --prompt-path runtime/next_prompt/TASK-R006-005-GOVERNANCE-INJECTION/NEXT_PROMPT.md
```

---

*End of Pre-Execution Validation Report*