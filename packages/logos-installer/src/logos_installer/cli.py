"""Logos CLI."""

from __future__ import annotations

import argparse
from pathlib import Path

from logos_installer.doctor import doctor_codex
from logos_installer.install import install_codex
from logos_installer.models import InstallError
from logos_installer.uninstall import uninstall_logos


TARGETS = ["codex-cli"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="logos")
    parser.add_argument("--root", default=".", help="Project root. Defaults to current directory.")
    parser.add_argument(
        "--source-root",
        default=None,
        help="Logos source root containing core/ and targets/. Defaults to current directory.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    install_parser = subparsers.add_parser("install")
    install_parser.add_argument("--target", default="codex-cli", choices=TARGETS)
    install_parser.add_argument("--force", action="store_true")

    uninstall_parser = subparsers.add_parser("uninstall")
    uninstall_parser.add_argument("--target", default="codex-cli", choices=TARGETS)

    doctor_parser = subparsers.add_parser("doctor")
    doctor_parser.add_argument("--target", default="codex-cli", choices=TARGETS)


    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    source_root = Path(args.source_root).resolve() if args.source_root else Path.cwd().resolve()

    if args.command == "install":
        try:
            result = install_for_target(
                args.target,
                root,
                source_root=source_root,
                force=args.force,
            )
        except InstallError as exc:
            print("Install failed")
            for message in exc.messages:
                print(f"ERR  {message}")
            return 1
        print_result("Install", result.created, result.updated, result.skipped, result.warnings)
        return 0

    if args.command == "uninstall":
        result = uninstall_logos(root)
        print_uninstall_result(result.updated, result.skipped, result.warnings)
        return 0

    if args.command == "doctor":
        report = doctor_for_target(args.target, root, source_root=source_root)
        print(f"Logos doctor: {args.target}")
        for item in report.ok:
            print(f"OK   {item}")
        for item in report.warnings:
            print(f"WARN {item}")
        for item in report.errors:
            print(f"ERR  {item}")
        print("Result:", "installed with warnings" if report.passed else "failed")
        return 0 if report.passed else 1

    parser.error("unknown command")
    return 2


def install_for_target(target: str, root: Path, *, source_root: Path, force: bool):
    return install_codex(root, source_root=source_root, force=force)


def doctor_for_target(target: str, root: Path, *, source_root: Path):
    return doctor_codex(root, source_root=source_root)


def print_result(
    label: str,
    created: list[Path],
    updated: list[Path],
    skipped: list[Path],
    warnings: list[str],
) -> None:
    print(f"{label} complete")
    for path in created:
        print(f"CREATED {path.as_posix()}")
    for path in updated:
        print(f"UPDATED {path.as_posix()}")
    for path in skipped:
        print(f"SKIPPED {path.as_posix()}")
    for warning in warnings:
        print(f"WARN {warning}")


def print_uninstall_result(removed: list[Path], skipped: list[Path], warnings: list[str]) -> None:
    print("Uninstall complete")
    for path in removed:
        print(f"REMOVED {path.as_posix()}")
    for path in skipped:
        print(f"SKIPPED {path.as_posix()}")
    for warning in warnings:
        print(f"WARN {warning}")




if __name__ == "__main__":
    raise SystemExit(main())
