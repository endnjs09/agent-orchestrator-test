# Codex Native Subagents

## Scope

Logos delegates work through Codex's native subagent facility. It does not run
a separate Runner, create a fixed workflow, or persist task results.

## Profiles

The installer creates four project-local profiles in `.codex/agents/`:

- `logos_explorer`: read-only structure and impact analysis.
- `logos_reviewer`: read-only security, concurrency, and contract review.
- `logos_verifier`: read-only test and verification planning.
- `logos_worker`: implementation in an explicitly approved file scope.

The first three may run concurrently when their questions are independent. The
parent agent combines their findings. `logos_worker` is intentionally single
writer: run only one writing worker at a time to avoid conflicting edits.

## Boundaries

The profiles provide role prompts and default sandbox modes. The active Codex
session remains the enforcement authority for sandboxing and approvals. A
worker's parent prompt must name its permitted files; a profile alone cannot
technically restrict a workspace-write sandbox to selected files.

## Deferred capabilities

Task-result storage, durable run records, gates, schemas, and automated
verification are deliberately outside this phase. They may later be added as
independent capabilities, not as a mandatory stage pipeline.
