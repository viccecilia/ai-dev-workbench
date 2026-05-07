# ROUND-TEST-005

Validate that Workbench can perform one real local-safe execution without calling Codex or any external API.

The execution flow must create:

```text
runtime/test_creation/round_test_005_marker.txt
```

The marker file must be created by the runner's local-safe execution path, not by manual editing.
