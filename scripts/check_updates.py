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
  4. Compare versions and output a filtered JSON matrix for GitHub Actions workflow dispatch
     (each row: apps.json fields plus old_ver, new_ver, raw_new_ver, app_id and tag)

Usage:
    check_updates.py
"""

import concurrent.futures
import json
import os
import re
import subprocess

# ANSI Color Codes
GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
CYAN = "\033[1;36m"
RESET = "\033[0m"


def get_app_id(spec_path):
    try:
        result = (
            subprocess.check_output(
                f"grep -E '^\\s*%global\\s+(app_id|rdnn)\\s+' {spec_path} | awk '{{print $3}}'",
                shell=True,
            )
            .decode("utf-8")
            .strip()
        )
        return result
    except subprocess.CalledProcessError:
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
        print(f"{CYAN}[SKIP] {app_name}: {old_ver}{RESET}")
        return None

    # 2. Get APP_ID
    app_id = get_app_id(spec_path)
    if not app_id:
        return None

    # 3. Fetch Upstream Version
    provider = app.get("provider", "")
    instance = app.get("instance", "")
    repo = app.get("upstream_repo", "")

    try:
        raw_new_ver = (
            subprocess.check_output(
                [
                    "python3",
                    "scripts/changelog_scraper.py",
                    "get-version",
                    provider,
                    instance,
                    repo,
                    app_id,
                ],
                stderr=subprocess.DEVNULL,
            )
            .decode("utf-8")
            .strip()
        )
    except subprocess.CalledProcessError:
        return None

    if not raw_new_ver or raw_new_ver == "null":
        return None

    # Clean the version string (strip 'v' or 'V')
    clean_new_ver = re.sub(r"^[vV]\.?", "", raw_new_ver)

    # 4. Compare and return updated app dict if update is needed
    if old_ver != clean_new_ver:
        app["old_ver"] = old_ver
        app["new_ver"] = clean_new_ver
        app["raw_new_ver"] = raw_new_ver
        app["app_id"] = app_id
        app["tag"] = resolve_tag(spec_path, clean_new_ver, raw_new_ver)
        print(f"{YELLOW}[UPDATE] {app_name}: {old_ver} -> {clean_new_ver}{RESET}")
        return app
    else:
        print(f"{GREEN}[OK] {app_name}: {old_ver}{RESET}")
        return None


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
