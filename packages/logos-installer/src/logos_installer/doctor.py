"""Checks for the minimal Codex native-subagent installation."""

from __future__ import annotations

import json
import tomllib
from dataclasses import dataclass
from pathlib import Path


AGENTS = {
    "logos_explorer": "read-only",
    "logos_reviewer": "read-only",
    "logos_verifier": "read-only",
    "logos_worker": "workspace-write",
}
REQUIRED_PATHS = [
    "AGENTS.md",
    ".codex/config.toml",
    *(f".codex/agents/{name}.toml" for name in AGENTS),
    ".logos/generated/install-manifest.json",
]


@dataclass(frozen=True)
class DoctorReport:
    ok: list[str]
    warnings: list[str]
    errors: list[str]

    @property
    def passed(self) -> bool:
        return not self.errors


def doctor_codex(root: Path, *, source_root: Path | None = None) -> DoctorReport:
    del source_root
    ok: list[str] = []
    warnings: list[str] = []
    errors: list[str] = []

    for relative in REQUIRED_PATHS:
        if (root / relative).is_file():
            ok.append(relative)
        else:
            errors.append(f"Missing required path: {relative}")

    _validate_config(root / ".codex/config.toml", ok, warnings, errors)
    for name, sandbox_mode in AGENTS.items():
        _validate_agent(root / ".codex/agents" / f"{name}.toml", name, sandbox_mode, ok, errors)
    _validate_install_manifest(root / ".logos/generated/install-manifest.json", ok, errors)
    return DoctorReport(ok=ok, warnings=warnings, errors=errors)


def _read_toml(path: Path, label: str, errors: list[str]) -> dict[str, object] | None:
    if not path.is_file():
        return None
    try:
        payload = tomllib.loads(path.read_text(encoding="utf-8").lstrip("\ufeff"))
    except tomllib.TOMLDecodeError as exc:
        errors.append(f"Invalid {label} TOML: {exc}")
        return None
    if not isinstance(payload, dict):
        errors.append(f"{label} must be a TOML table.")
        return None
    return payload


def _validate_config(
    path: Path,
    ok: list[str],
    warnings: list[str],
    errors: list[str],
) -> None:
    config = _read_toml(path, "Codex config", errors)
    if config is None:
        return
    if config.get("approval_policy") == "never":
        errors.append("Codex approval_policy must not be never.")
    else:
        ok.append("codex config approval_policy")
    agents = config.get("agents")
    if not isinstance(agents, dict) or agents.get("enabled") is not True:
        errors.append("Codex config must enable native subagents with [agents].enabled = true.")
    else:
        ok.append("codex config native subagents")
    if "max_concurrent_threads_per_session" in (agents or {}):
        warnings.append("Concurrency is configured explicitly; ensure it matches the Codex session capacity.")


def _validate_agent(
    path: Path,
    expected_name: str,
    expected_sandbox: str,
    ok: list[str],
    errors: list[str],
) -> None:
    agent = _read_toml(path, f"agent profile {expected_name}", errors)
    if agent is None:
        return
    if agent.get("name") != expected_name:
        errors.append(f"Agent profile {path.name} must use name = {expected_name!r}.")
    if not isinstance(agent.get("description"), str) or not agent["description"].strip():
        errors.append(f"Agent profile {path.name} requires a description.")
    if not isinstance(agent.get("developer_instructions"), str) or not agent["developer_instructions"].strip():
        errors.append(f"Agent profile {path.name} requires developer_instructions.")
    if agent.get("sandbox_mode") != expected_sandbox:
        errors.append(f"Agent profile {path.name} must use sandbox_mode = {expected_sandbox!r}.")
    else:
        ok.append(f"agent profile {expected_name}")


def _validate_install_manifest(path: Path, ok: list[str], errors: list[str]) -> None:
    if not path.is_file():
        return
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid install manifest JSON: {exc}")
        return
    files = manifest.get("files") if isinstance(manifest, dict) else None
    if not isinstance(files, list):
        errors.append("Install manifest must contain a files list.")
        return
    installed_paths = {entry.get("path") for entry in files if isinstance(entry, dict)}
    missing = [relative for relative in REQUIRED_PATHS[:-1] if relative not in installed_paths]
    if missing:
        errors.extend(f"Required file missing from install manifest: {relative}" for relative in missing)
        return
    ok.append("install manifest")
