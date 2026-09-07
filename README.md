# Logos

Logos is a minimal Codex native-subagent setup for parallel coding work.

This first version deliberately does one thing: it installs four project-local
Codex subagent profiles. It has no Runner, fixed workflow, task-result record,
or validation gate.

## Structure Rule

```text
installer runtime   -> packages/logos-installer
Codex templates     -> targets/codex-cli/templates
project guidance    -> AGENTS.md
architecture notes  -> docs/architecture
```

## Runtime Packages

`packages/logos-installer` installs, uninstalls, and checks the Codex setup.

## Profiles

- `logos_explorer`: read-only code structure and impact analysis.
- `logos_reviewer`: read-only security, concurrency, and contract review.
- `logos_verifier`: read-only test and verification planning.
- `logos_worker`: writes only in the explicitly approved file scope.

The three read-only roles can run in parallel. Run only one `logos_worker` at a
time. See `docs/architecture/codex-native-subagents.md` for the boundary and
deferred design.
