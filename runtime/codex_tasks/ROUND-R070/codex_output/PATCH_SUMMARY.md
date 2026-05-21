# Patch Summary

R070 adds a Failure Containment System that reads failure signals, chooses a containment level, isolates contamination evidence under the round runtime folder, prevents chain failures through review/block recommendations, and replays containment steps for auditability.

Modified files:

- `scripts/failure_containment_system.py`
- `scripts/runtime_artifact_system.py`
- `config/failure_containment_policy.json`
- `memory/failure_containment/FAILURE_CONTAINMENT_SYSTEM.*`
- `runtime/failure_containment/ROUND-R070/*`
