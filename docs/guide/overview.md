# Overview

Logos is a minimal Codex native-subagent setup for parallel coding work. It does
not replace Codex CLI; it installs project guidance and four local agent
profiles.

## What Logos Is

Logos is:

- an installer for the supported Codex CLI target
- four purpose-specific native subagent profiles

Logos is not:

- a standalone IDE
- a web app
- a new model runtime
- a replacement for Codex CLI

## Main Concepts

`targets`

Installation surfaces for Codex CLI.

`.codex/agents`

Project-local `logos_explorer`, `logos_reviewer`, `logos_verifier`, and
`logos_worker` profiles.

## Expected Flow

```text
install Logos onto a Codex project
-> dispatch independent read-only agents in parallel when useful
-> synthesize their findings
-> run one scoped implementation worker when change is approved
```

## Calibration Strategy

Logos improves behavior by giving Codex clear, reusable role prompts while
keeping the parent agent responsible for task decomposition and synthesis.

## Reading Order

For maintainers:

1. `README.md`
2. `docs/architecture/codex-native-subagents.md`
3. `targets/codex-cli/README.md`
