from __future__ import annotations

from pathlib import Path

from logos_installer.doctor import doctor_codex
from logos_installer.install import install_codex
from logos_installer.uninstall import uninstall_logos


SOURCE_ROOT = Path(__file__).parents[3]


def test_install_creates_native_subagent_surfaces(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    project_root.mkdir()

    result = install_codex(project_root, source_root=SOURCE_ROOT)

    assert {path.as_posix() for path in result.created} == {
        "AGENTS.md",
        ".codex/config.toml",
        ".codex/agents/logos_explorer.toml",
        ".codex/agents/logos_reviewer.toml",
        ".codex/agents/logos_verifier.toml",
        ".codex/agents/logos_worker.toml",
    }
    assert not (project_root / ".logos/bin/logos-runner.cmd").exists()
    assert not (project_root / ".agents/skills/nous/SKILL.md").exists()

    agents_text = (project_root / "AGENTS.md").read_text(encoding="utf-8")
    assert "fixed stage pipeline" in agents_text
    assert "logos_worker" in agents_text
    assert "at most one writing worker" in agents_text
    assert "[agents]" in (project_root / ".codex/config.toml").read_text(encoding="utf-8")

    report = doctor_codex(project_root)
    assert report.passed, report.errors


def test_install_preserves_an_unmanaged_agent_profile(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    worker_path = project_root / ".codex/agents/logos_worker.toml"
    worker_path.parent.mkdir(parents=True)
    worker_path.write_text("name = 'custom-worker'", encoding="utf-8")

    result = install_codex(project_root, source_root=SOURCE_ROOT)

    assert worker_path.read_text(encoding="utf-8") == "name = 'custom-worker'"
    assert worker_path.relative_to(project_root) in result.skipped


def test_uninstall_preserves_a_modified_managed_profile(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    project_root.mkdir()
    install_codex(project_root, source_root=SOURCE_ROOT)
    worker_path = project_root / ".codex/agents/logos_worker.toml"
    worker_path.write_text("custom", encoding="utf-8")

    result = uninstall_logos(project_root)

    assert worker_path.exists()
    assert worker_path.relative_to(project_root) in result.skipped
