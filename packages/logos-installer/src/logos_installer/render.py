"""Render the minimal Codex native-subagent installation."""

from __future__ import annotations

from pathlib import Path

from logos_installer.models import RenderedFile


MANAGED_MARKER = "<!-- logos-managed: true -->"
TEMPLATE_MAPS = {
    "codex-cli": {
        "AGENTS.md.template": "AGENTS.md",
        "codex/config.toml.template": ".codex/config.toml",
        "codex/agents/logos_explorer.toml.template": ".codex/agents/logos_explorer.toml",
        "codex/agents/logos_reviewer.toml.template": ".codex/agents/logos_reviewer.toml",
        "codex/agents/logos_verifier.toml.template": ".codex/agents/logos_verifier.toml",
        "codex/agents/logos_worker.toml.template": ".codex/agents/logos_worker.toml",
    },
}


def all_rendered_files(
    root: Path,
    template_base: Path | None = None,
    target: str = "codex-cli",
    extra_context: dict[str, str] | None = None,
) -> list[RenderedFile]:
    del root, extra_context
    template_root = (template_base or Path.cwd()) / "targets" / target / "templates"
    return [
        RenderedFile(Path(destination), (template_root / template).read_text(encoding="utf-8"))
        for template, destination in TEMPLATE_MAPS[target].items()
    ]
