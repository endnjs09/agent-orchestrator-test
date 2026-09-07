"""Install Logos scaffold into a project."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from logos_installer.models import InstallError, InstallResult, RenderedFile
from logos_installer.render import MANAGED_MARKER, all_rendered_files


CODEX_RUNTIME_DIRS = [
    ".codex",
    ".codex/agents",
    ".logos/generated",
]


def install_codex(
    root: Path,
    *,
    source_root: Path | None = None,
    force: bool = False,
) -> InstallResult:
    return install_target(
        root,
        target="codex-cli",
        profile="codex",
        runtime_dirs=CODEX_RUNTIME_DIRS,
        source_root=source_root,
        force=force,
    )


def install_target(
    root: Path,
    *,
    target: str,
    profile: str,
    runtime_dirs: list[str],
    source_root: Path | None = None,
    force: bool = False,
) -> InstallResult:
    source = (source_root or Path.cwd()).resolve()
    created: list[Path] = []
    updated: list[Path] = []
    skipped: list[Path] = []
    warnings: list[str] = []

    for directory in runtime_dirs:
        (root / directory).mkdir(parents=True, exist_ok=True)

    manifest = read_manifest(root)
    installed_files: list[dict[str, str | bool]] = []
    rendered_files = all_rendered_files(
        root,
        template_base=source,
        target=target,
    )
    validate_rendered_paths(rendered_files)
    rendered_paths = {rendered.path.as_posix() for rendered in rendered_files}

    for obsolete in remove_obsolete_managed_files(root, manifest, rendered_paths):
        warnings.append(f"Removed obsolete managed file: {obsolete.as_posix()}")

    for rendered in rendered_files:
        outcome = write_rendered_file(root, rendered, manifest=manifest, force=force)
        if outcome == "created":
            created.append(rendered.path)
        elif outcome == "updated":
            updated.append(rendered.path)
        else:
            skipped.append(rendered.path)
            warnings.append(f"Skipped unmanaged existing file: {rendered.path.as_posix()}")

        path = root / rendered.path
        if path.exists():
            installed_files.append(
                {
                    "path": rendered.path.as_posix(),
                    "managed": outcome != "skipped",
                    "sha256": sha256_text(path.read_text(encoding="utf-8")),
                }
            )

    write_manifest(root, installed_files, source_root=source, target=target)
    return InstallResult(created=created, updated=updated, skipped=skipped, warnings=warnings)


def remove_obsolete_managed_files(
    root: Path,
    manifest: dict[str, object],
    rendered_paths: set[str],
) -> list[Path]:
    files = manifest.get("files")
    if not isinstance(files, list):
        return []

    removed: list[Path] = []
    for item in files:
        if not isinstance(item, dict) or item.get("managed") is not True:
            continue
        value = item.get("path")
        if not isinstance(value, str) or value in rendered_paths:
            continue
        relative = Path(value)
        if relative.is_absolute() or ".." in relative.parts:
            continue
        path = root / relative
        if not path.exists() or not is_managed(path, relative, manifest):
            continue
        path.unlink()
        removed.append(Path(value))
        remove_empty_parents(root, path.parent)
    return removed


def remove_empty_parents(root: Path, directory: Path) -> None:
    protected = {root, root / ".agents", root / ".agents/skills", root / ".agents/logos"}
    current = directory
    while current not in protected and root in [current, *current.parents]:
        try:
            current.rmdir()
        except OSError:
            break
        current = current.parent


def write_rendered_file(
    root: Path,
    rendered: RenderedFile,
    *,
    manifest: dict[str, object],
    force: bool,
) -> str:
    path = root / rendered.path
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        path.write_text(rendered.content, encoding="utf-8")
        return "created"

    if force or is_managed(path, rendered.path, manifest):
        path.write_text(rendered.content, encoding="utf-8")
        return "updated"

    return "skipped"


def validate_rendered_paths(rendered_files: list[RenderedFile]) -> None:
    messages: list[str] = []
    for rendered in rendered_files:
        if rendered.path.is_absolute() or ".." in rendered.path.parts:
            messages.append(f"Rendered path must stay inside install root: {rendered.path.as_posix()}")
    if messages:
        raise InstallError(messages)


def is_managed(path: Path, relative_path: Path, manifest: dict[str, object]) -> bool:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return False
    if MANAGED_MARKER in text:
        return True

    files = manifest.get("files")
    if not isinstance(files, list):
        return False
    current_hash = sha256_text(text)
    return any(
        isinstance(item, dict)
        and item.get("path") == relative_path.as_posix()
        and item.get("managed") is True
        and item.get("sha256") == current_hash
        for item in files
    )


def manifest_path(root: Path) -> Path:
    return root / ".logos/generated/install-manifest.json"


def read_manifest(root: Path) -> dict[str, object]:
    path = manifest_path(root)
    if not path.exists():
        return {}
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return loaded if isinstance(loaded, dict) else {}


def write_manifest(
    root: Path,
    files: list[dict[str, str | bool]],
    *,
    source_root: Path,
    target: str,
) -> None:
    path = manifest_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "target": target,
        "installed_at": datetime.now(timezone.utc).isoformat(),
        "logos_version": "0.1.0",
        "source_root": str(source_root),
        "files": files,
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
