#!/usr/bin/env python3
"""Reset RPM spec files for one or more apps.

Updates ``apps/<app_name>/<app_name>.spec`` by:
1. Setting the ``Version:`` header to ``0``.
2. Removing the ``%changelog`` section (and any trailing lines under it).

Usage:
    reset_spec <app_name> [<app_name> ...]
    python3 reset_spec.py teclas lyricade

Colorized output respects ``NO_COLOR`` and TTY detection, and can be
overridden with ``--color {auto,always,never}``.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

VERSION_RE = re.compile(r"^Version:[ \t]+\S+")
CHANGELOG_RE = re.compile(r"^%changelog\b")


def supports_color(mode: str) -> bool:
    """Return whether ANSI color codes should be emitted."""
    if mode == "always":
        return True
    if mode == "never":
        return False
    if os.environ.get("NO_COLOR"):
        return False
    return sys.stdout.isatty()


class Palette:
    """ANSI SGR color helpers."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _wrap(self, code: str, text: str) -> str:
        if not self.enabled:
            return text
        return f"\033[{code}m{text}\033[0m"

    def ok(self, text: str) -> str:
        return self._wrap("32", text)

    def warn(self, text: str) -> str:
        return self._wrap("33", text)

    def err(self, text: str) -> str:
        return self._wrap("31", text)

    def info(self, text: str) -> str:
        return self._wrap("36", text)

    def bold(self, text: str) -> str:
        return self._wrap("1", text)


def _rewrite_version_line(line: str, stripped: str) -> tuple[str, bool]:
    """Rewrite a Version header line to 0 and report whether it changed."""
    newline = line[len(stripped) :]
    prefix, sep, rest = stripped.partition(":")
    ws_len = len(rest) - len(rest.lstrip(" \t"))
    ws = rest[:ws_len]
    after_token = rest[ws_len:].split(None, 1)
    trailing = f" {after_token[1]}" if len(after_token) > 1 else ""
    updated = f"{prefix}{sep}{ws}0{trailing}{newline}"
    return updated, updated != line


def _trim_trailing_blanks(lines: list[str]) -> list[str]:
    """Drop trailing blank lines left before a removed %changelog section."""
    while lines and lines[-1].strip() == "":
        lines.pop()
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    return lines


def reset_spec_text(content: str) -> tuple[str, bool, bool]:
    """Return (updated_content, version_changed, changelog_removed)."""
    version_changed = False
    changelog_removed = False
    output: list[str] = []

    for line in content.splitlines(keepends=True):
        if CHANGELOG_RE.match(line):
            changelog_removed = True
            break

        stripped = line.rstrip("\r\n")
        if VERSION_RE.match(stripped):
            rewritten, changed = _rewrite_version_line(line, stripped)
            version_changed = version_changed or changed
            output.append(rewritten)
        else:
            output.append(line)

    if changelog_removed:
        output = _trim_trailing_blanks(output)

    return "".join(output), version_changed, changelog_removed


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="reset_spec",
        description="Reset Version to 0 and strip %changelog in apps/<app>/<app>.spec.",
    )
    parser.add_argument(
        "apps",
        nargs="+",
        metavar="app_name",
        help="One or more app directory/spec names under apps/.",
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path("apps"),
        help="Root directory containing app folders (default: apps).",
    )
    parser.add_argument(
        "--color",
        choices=("auto", "always", "never"),
        default="auto",
        help="Colorize output (default: auto).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without writing files.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    palette = Palette(supports_color(args.color))

    failures = 0
    for app_name in args.apps:
        spec_path = args.base_dir / app_name / f"{app_name}.spec"
        if not spec_path.is_file():
            print(
                f"{palette.err('ERROR')} {palette.bold(app_name)}: missing {spec_path}",
                file=sys.stderr,
            )
            failures += 1
            continue

        original = spec_path.read_text(encoding="utf-8")
        updated, version_changed, changelog_removed = reset_spec_text(original)

        details: list[str] = []
        if version_changed:
            details.append(palette.info("Version -> 0"))
        if changelog_removed:
            details.append(palette.info("removed %changelog"))

        if not details:
            print(f"{palette.warn('SKIP')}  {palette.bold(app_name)}: already reset ({spec_path})")
            continue

        if args.dry_run:
            print(
                f"{palette.warn('DRY')}   {palette.bold(app_name)}: "
                f"{', '.join(details)} ({spec_path})"
            )
            continue

        spec_path.write_text(updated, encoding="utf-8")
        print(
            f"{palette.ok('RESET')} {palette.bold(app_name)}: "
            f"{', '.join(details)} ({spec_path})"
        )

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())