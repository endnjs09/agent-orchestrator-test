# Codex CLI Target

This target installs a minimal Codex native-subagent setup.

`logos install` writes `AGENTS.md`, `.codex/config.toml`, and four profiles in
`.codex/agents/`. The profiles support concurrent read-only exploration, risk
review, and verification planning, followed by a single scoped writer.

Runner shims, Nous mode, lifecycle hooks, stage procedures, and result records
are not installed.
