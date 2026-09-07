<!-- logos-managed: true -->

# Logos Codex Subagents

This project uses Codex native subagent profiles. It has no Runner, fixed stage
pipeline, task-plan artifact, or result-record contract.

For independent read-only work, dispatch these agents in parallel when useful:

- `logos_explorer`: map code structure and change impact.
- `logos_reviewer`: identify security, concurrency, and contract risks.
- `logos_verifier`: assess tests and propose proportionate verification.

After their findings are available, the parent agent synthesizes the result and
decides whether implementation is appropriate. Do not require a fixed ordering
between exploration, planning, review, or verification.

Use `logos_worker` only for approved implementation work. Its parent prompt
must name the files it may modify. Run at most one writing worker at a time;
read-only agents may continue in parallel. The profile is a default boundary:
the active Codex session's sandbox and approvals still apply.
