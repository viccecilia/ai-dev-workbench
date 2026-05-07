# Project Workspace Contract

This contract defines how Workbench stores multiple independent projects.

The default project is:

```text
workbench_projects/workbench_self/
```

`workbench_self` represents this Workbench repository and is the first project that future project-aware runners, generators, and Control Room views should support.

## Standard Directory Structure

Each project workspace must follow this structure:

```text
workbench_projects/
  {PROJECT_ID}/
    PROJECT_PROFILE.json
    memory/
      blueprint/
      structure/
    workbench_execution_queue/
      queue.json
    runtime/
      results/
      project_state/
      goal_state/
      verification/
      decision/
      iteration_loop/
      execution_engine/
      observer/
```

For the default project:

```text
workbench_projects/
  workbench_self/
    PROJECT_PROFILE.json
    memory/
      blueprint/
      structure/
    workbench_execution_queue/
      queue.json
    runtime/
      results/
      project_state/
      goal_state/
      verification/
      decision/
      iteration_loop/
      execution_engine/
      observer/
```

## PROJECT_PROFILE.json

`PROJECT_PROFILE.json` is the machine-readable identity file for a project workspace.

Minimum fields:

```json
{
  "project_id": "workbench_self",
  "project_name": "Workbench Self Development",
  "project_type": "workbench_system",
  "status": "active",
  "created_by": "workbench",
  "runtime_root": "runtime",
  "queue_root": "workbench_execution_queue"
}
```

## Folder Responsibilities

`memory/blueprint/`

- Long-lived project blueprint material.
- Strategic intent, product direction, architecture notes, and high-level roadmap state.

`memory/structure/`

- Structural knowledge about modules, directories, boundaries, and contracts.
- Used by future project-aware generators to avoid unsafe or unrelated changes.

`workbench_execution_queue/queue.json`

- Project-local queue.
- Contains only rounds for this project.
- Future project-aware runner commands should resolve queue paths from the active `PROJECT_ID`.

`runtime/results/`

- Project-local round result archive.
- Must follow the existing `runtime/results/{ROUND_ID}/` archive contract, scoped inside the project workspace.

`runtime/project_state/`

- Project-local state such as phase, strategy, blueprint status, progress, performance, and optimization.

`runtime/goal_state/`

- Project-local goal input and generated goal state.

`runtime/verification/`

- Project-local verification outputs.

`runtime/decision/`

- Project-local decision engine outputs.

`runtime/iteration_loop/`

- Project-local runner state, current round, next allowed action, and control files.

`runtime/execution_engine/`

- Project-local execution artifacts.

`runtime/observer/`

- Project-local file change and timeline observer outputs.

## Isolation Rule

A project workspace must not write round state, runtime artifacts, or queue status into another project workspace.

Project-aware tools should accept a project root or project id and resolve all state paths from that workspace.

## Backward Compatibility Rule

The current root-level folders remain valid legacy/default paths:

```text
runtime/
workbench_execution_queue/
```

Until migration is implemented, these root-level folders are treated as the active `workbench_self` runtime.

Future migration may copy or mirror them into:

```text
workbench_projects/workbench_self/runtime/
workbench_projects/workbench_self/workbench_execution_queue/
```

## Acceptance Rule

This contract is complete when:

- `workbench_projects/{PROJECT_ID}/` is the standard project workspace root.
- `workbench_self` is documented as the default project.
- Every project has independent `runtime/`, `results/`, `project_state/`, `goal_state/`, and `queue.json`.
- Root-level runtime paths are explicitly marked as backward-compatible default paths, not the final multi-project layout.
