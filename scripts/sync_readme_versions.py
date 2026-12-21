#!/usr/bin/env python3
"""
    SPDX-FileCopyrightText: 2026 Infiniti151
    SPDX-License-Identifier: GPL-3.0-or-later
    ---
    README Version & Icon Tag Sync Utility

    Updates app version columns and version-pinned icon URLs in README.md
    from RPM spec files for modified apps.
    Behavior:
      1. Reads Version: from apps/<app>/<app>.spec for each requested app
      2. Updates the Version column in the README table row
      3. Updates the <img> src ref only when it matches the previous version
         (or v-prefixed version), leaving branch refs like main/master intact

    Usage:
        sync_readme_versions.py [--readme README.md] [--apps-dir apps] <app_name> [app_name ...]
"""

import argparse
import os
import re
import sys


def read_spec_version(spec_path: str) -> str | None:
    if not os.path.isfile(spec_path):
        return None
    with open(spec_path, "r", encoding="utf-8") as f:
        match = re.search(r"^Version:\s*(\S+)", f.read(), re.MULTILINE)
    return match.group(1) if match else None


def update_icon_src(icon_col: str, old_ver: str, new_ver: str, app_name: str) -> str:
    img_match = re.search(r'(<img\b[^>]*\bsrc=")([^"]+)(")', icon_col)
    if not img_match:
        return icon_col

    prefix, src, suffix = img_match.groups()
    old_clean = old_ver.lstrip("vV")
    new_clean = new_ver.lstrip("vV")
    candidates = {old_ver, old_clean}
    candidates = {c for c in candidates if c}
    if not candidates:
        return icon_col

    escaped = "|".join(sorted((re.escape(c) for c in candidates), key=len, reverse=True))

    def repl_ref(match: re.Match) -> str:
        lead = match.group(1)
        v_prefix = match.group(2)
        trail = match.group(3)
        replacement_ver = new_ver if v_prefix else new_clean
        return f"{lead}{v_prefix}{replacement_ver}{trail}"

    new_src, count = re.subn(rf"(/)([vV]?)(?:{escaped})(?=/|$)", repl_ref, src)
    if not count:
        return icon_col

    print(f"Updated icon URL for {app_name}: {old_ver} -> {new_ver}")
    return (
        icon_col[: img_match.start()]
        + f"{prefix}{new_src}{suffix}"
        + icon_col[img_match.end() :]
    )


def sync_readme(readme_path: str, apps_dir: str, app_names: list[str]) -> bool:
    with open(readme_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    updated_any = False

    for app_name in app_names:
        spec_path = os.path.join(apps_dir, app_name, f"{app_name}.spec")
        new_ver = read_spec_version(spec_path)
        if not new_ver:
            print(f"Warning: could not read Version from {spec_path}, skipping.", file=sys.stderr)
            continue

        row_pattern = re.compile(rf"^\|\s*{re.escape(app_name)}\s*\|")
        matched_row = False

        for idx, line in enumerate(lines):
            if not row_pattern.match(line):
                continue
            matched_row = True

            parts = line.split("|")
            # Expected columns: ['', app, icon, links, version, badge, '\n']
            if len(parts) < 6:
                continue

            old_ver = parts[4].strip()
            parts[4] = f" {new_ver} "

            if old_ver and old_ver != new_ver:
                parts[2] = update_icon_src(parts[2], old_ver, new_ver, app_name)

            new_line = "|".join(parts)
            if new_line != line:
                lines[idx] = new_line
                updated_any = True
                print(f"Updating README row for {app_name}: {old_ver} -> {new_ver}")

        if not matched_row:
            print(f"Warning: no README row found for {app_name}, skipping.", file=sys.stderr)

    if updated_any:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.writelines(lines)

    return updated_any


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sync RPM spec versions and version-pinned icon URLs into README.md."
    )
    parser.add_argument("--readme", default="README.md", help="Path to README.md")
    parser.add_argument("--apps-dir", default="apps", help="Path to apps directory")
    parser.add_argument("app_names", nargs="+", help="App names to sync")
    args = parser.parse_args()

    if not os.path.isfile(args.readme):
        print(f"README.md not found at {args.readme}, skipping sync.")
        return 0

    sync_readme(args.readme, args.apps_dir, args.app_names)
    return 0


if __name__ == "__main__":
    sys.exit(main())