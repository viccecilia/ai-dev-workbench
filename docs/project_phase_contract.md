# Project Phase Contract

This contract defines the project phase awareness layer for Workbench.

Schema path:

```text
runtime/project_state/project_phase_schema.json
```

The goal of this layer is to prevent Workbench from blindly generating and executing rounds without understanding the current project stage.

## Defined Phases

The first phase set is fixed:

- `blueprint`
- `structure`
- `execution`
- `refinement`
- `stabilization`
- `product`

No other project phase is valid unless it is added to the schema and tests.

## Phase Fields

Each phase must define:

- `signals`
- `allowed_round_types`
- `forbidden_actions`

`signals` describe evidence that Workbench can use to infer the current phase.

`allowed_round_types` define what kinds of rounds are appropriate in the phase.

`forbidden_actions` define actions or behaviors that must not be generated or executed in the phase.

## Strategy Meaning

Workbench should use project phase awareness to decide whether the next action should be:

- Expansion
- Refinement
- Fix

Phase awareness does not replace Gate decisions. It controls what kinds of rounds may be generated before execution, while Gate still decides whether a completed round is accepted.

## Safety Rules

All phases must forbid unsafe execution paths such as unbounded loops, unsafely scoped business-code modification, database writes, and network requests unless a future schema explicitly narrows and validates them.

The phase schema is advisory for planning and mandatory for generation policy: a generator must not create a round type that is not listed in the current phase `allowed_round_types`.
