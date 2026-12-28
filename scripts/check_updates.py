#!/usr/bin/env python3
"""
SPDX-FileCopyrightText: 2026 Infiniti151
SPDX-License-Identifier: GPL-3.0-or-later
---
Concurrent App Update Checker Utility

Checks application versions concurrently against upstream sources for RPM spec file automation.
Process order:
  1. Load tracked applications configuration (apps.json)
  2. Read current version and App ID / RDNN from local .spec files
  3. Concurrently fetch upstream versions via changelog_scraper.py using a thread pool
  4. Compare versions (skipping equal, ahead/downgrade, or non-comparable
     entries) and output a filtered JSON matrix for GitHub Actions workflow dispatch

Usage:
    check_updates.py
"""

import concurrent.futures
import json
import os
import re
import subprocess
import sys

# ANSI Color Codes
GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
BLUE = "\033[1;34m"
MAGENTA = "\033[1;35m"
CYAN = "\033[1;36m"
RESET = "\033[0m"

_SAFE_TOKEN_RE = re.compile(r"^[A-Za-z0-9._/-]+$")
_ALLOWED_PROVIDERS = {"flathub", "github", "gitlab", "codeberg"}


def _is_safe_arg(value: str | None) -> bool:
    return bool(value) and not value.startswith("-") and bool(_SAFE_TOKEN_RE.match(value))


def get_app_id(spec_path):
    app_id_re = re.compile(r"^\s*%global\s+(?:app_id|rdnn)\s+(\S+)")
    with open(spec_path, encoding="utf-8") as f:
        for line in f:
            m = app_id_re.match(line)
            if m:
                return m.group(1)
    return None


def get_tag_template(spec_path):
    """Return the value of `%global tag ...` from the spec (e.g. 'v%{version}'), or None."""
    try:
        with open(spec_path) as f:
            for line in f:
                m = re.match(r"\s*%global\s+tag\s+(\S+)", line)
                if m:
                    return m.group(1)
    except OSError:
        pass
    return None


def resolve_tag(spec_path, new_ver, raw_new_ver):
    """Git tag the spec will fetch for new_ver, e.g. 'v1.1.1'."""
    template = get_tag_template(spec_path) or "%{version}"
    tag = template.replace("%{version}", new_ver)
    if "%{" in tag:
        # the spec builds its tag from other macros we can't expand here
        print(
            f"{YELLOW}[WARN] Cannot resolve tag '{template}' in {spec_path}; "
            f"using {raw_new_ver}{RESET}"
        )
        return raw_new_ver
    return tag


def _ver_tuple(ver: str) -> tuple[int, ...] | None:
    cleaned = re.sub(r"^[vV]\.?", "", ver.strip())
    parts = cleaned.split(".")
    if not parts or not all(p.isdigit() for p in parts):
        return None
    return tuple(int(p) for p in parts)


def _compare_versions(new_ver: str, old_ver: str) -> int | None:
    t_new, t_old = _ver_tuple(new_ver), _ver_tuple(old_ver)
    if t_new is None or t_old is None:
        return None
    width = max(len(t_new), len(t_old))
    p_new = t_new + (0,) * (width - len(t_new))
    p_old = t_old + (0,) * (width - len(t_old))
    return (p_new > p_old) - (p_new < p_old)


def fetch_upstream_version(
    provider: str,
    instance: str,
    repo: str,
    app_id: str,
) -> str | None:
    if provider not in _ALLOWED_PROVIDERS:
        return None
    # instance is empty for hosted providers such as github and codeberg
    if instance and not _is_safe_arg(instance):
        return None
    if not all(_is_safe_arg(v) for v in (repo, app_id)):
        return None

    cmd = [
        sys.executable,
        "scripts/changelog_scraper.py",
        "get-version",
        provider,
        instance,
        repo,
        app_id,
    ]

    try:
        output = subprocess.check_output(
            cmd,
            stderr=subprocess.DEVNULL,
            timeout=180,
        )
    except subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError:
        return None

    return output.decode("utf-8").strip() or None


def check_app(app):
    app_name = app["app_name"]
    spec_path = f"apps/{app_name}/{app_name}.spec"

    if not os.path.exists(spec_path):
        return None

    # 1. Get current version from spec
    old_ver = None
    with open(spec_path) as f:
        for line in f:
            if line.startswith("Version:"):
                old_ver = line.split()[1].strip()
                break

    if not old_ver:
        return None

    if not app.get("auto-update", True):
        print(f"{MAGENTA}[SKIP] {app_name}: {old_ver}{RESET}")
        return None

    # 2. Get APP_ID
    app_id = get_app_id(spec_path)
    if not app_id:
        return None

    # 3. Fetch Upstream Version
    provider = app.get("provider", "")
    instance = app.get("instance", "")
    repo = app.get("upstream_repo", "")

    raw_new_ver = fetch_upstream_version(provider, instance, repo, app_id)
    if not raw_new_ver or raw_new_ver == "null":
        print(f"{YELLOW}[WARN] {app_name}: could not fetch upstream version{RESET}")
        return None

    # Clean the version string (strip 'v' or 'V')
    clean_new_ver = re.sub(r"^[vV]\.?", "", raw_new_ver)

    # 4. Compare and return updated app dict if update is needed
    cmp = _compare_versions(clean_new_ver, old_ver)
    if cmp is not None:
        if cmp <= 0:
            if cmp < 0:
                print(f"{BLUE}[AHEAD] {app_name}: {old_ver} > {clean_new_ver}{RESET}")
            else:
                print(f"{GREEN}[OK] {app_name}: {old_ver}{RESET}")
            return None
    elif old_ver == clean_new_ver:
        print(f"{GREEN}[OK] {app_name}: {old_ver}{RESET}")
        return None
    else:
        print(
            f"{YELLOW}[WARN] {app_name}: non-comparable versions "
            f"({old_ver} vs {clean_new_ver}), skipping{RESET}"
        )
        return None

    app["old_ver"] = old_ver
    app["new_ver"] = clean_new_ver
    app["raw_new_ver"] = raw_new_ver
    app["app_id"] = app_id
    app["tag"] = resolve_tag(spec_path, clean_new_ver, raw_new_ver)
    print(f"{YELLOW}[UPDATE] {app_name}: {old_ver} -> {clean_new_ver}{RESET}")
    return app


def main():
    with open("apps.json") as f:
        apps = json.load(f)

    updates_needed = []

    # Run checks concurrently with 15 workers
    with concurrent.futures.ThreadPoolExecutor(max_workers=15) as executor:
        # Map the apps to the executor and collect results
        results = executor.map(check_app, apps)

        for result in results:
            if result is not None:
                updates_needed.append(result)

    matrix_json = json.dumps(updates_needed)
    github_output = os.environ.get("GITHUB_OUTPUT")

    # Output the dynamic matrix for GitHub Actions OR local console
    if github_output:
        with open(github_output, "a") as fh:
            fh.write(f"matrix={matrix_json}\n")
    else:
        print(f"\n{CYAN}--- LOCAL EXECUTION: GitHub Output ---{RESET}")
        print(f"matrix={matrix_json}")


if __name__ == "__main__":
    main()
