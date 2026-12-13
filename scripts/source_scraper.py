#!/usr/bin/env python3
"""
    SPDX-FileCopyrightText: 2026 Infiniti151
    SPDX-License-Identifier: GPL-3.0-or-later
    ---
    External Source Scraper & Spec Updater Utility

    Fetches external dependency source URLs from JSON or YAML configuration files
    and updates spec files automatically based on how each SourceX line is written:
      - Short /packages/... URLs with a %{macro}: updates the matching %global <macro>
      - Full hash URLs (or non-macro URLs): updates the SourceX URL directly

    Usage:
        source_scraper.py <provider> <instance> <repo> <version> <spec_path> <file_path> <keyword1> [keyword2 ...]
"""
import json
import re
import sys
import urllib.request
import yaml

# ANSI Color Codes
GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
CYAN = "\033[1;36m"
RED = "\033[1;31m"
RESET = "\033[0m"

USER_AGENT = "Flatpak2RPM-Tree-Scanner (+https://github.com/Infiniti151/flatpak-apps)"


def fetch_url(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.read().decode("utf-8")
    except Exception:
        return None


def search_data_for_url(data, keyword):
    """Recursively search parsed dicts or lists for a source URL containing the keyword."""
    if isinstance(data, dict):
        url = data.get("url")
        if isinstance(url, str) and keyword in url:
            return url
        for value in data.values():
            found = search_data_for_url(value, keyword)
            if found:
                return found
    elif isinstance(data, list):
        for item in data:
            found = search_data_for_url(item, keyword)
            if found:
                return found
    return None


def parse_manifest_data(raw_data, file_path):
    """Parse JSON or YAML manifest content."""
    if file_path.lower().endswith((".yml", ".yaml")):
        try:
            return yaml.safe_load(raw_data)
        except Exception as e:
            print(f"::error::==> [ERROR] Failed to parse YAML from {file_path}: {e}")
            sys.exit(1)

    try:
        return json.loads(raw_data)
    except Exception as e:
        print(f"::error::==> [ERROR] Failed to parse JSON from {file_path}: {e}")
        sys.exit(1)


def fetch_remote_manifest(provider, instance, repo, version, file_path):
    """Fetch and parse an external JSON/YAML manifest across candidate refs."""
    refs = list(dict.fromkeys([version, f"v{version}", "main", "master"]))
    templates = {
        "github": "https://raw.githubusercontent.com/{repo}/{ref}/{file_path}",
        "gitlab": f"https://{instance or 'gitlab.com'}/{{repo}}/-/raw/{{ref}}/{{file_path}}",
        "codeberg": "https://codeberg.org/{repo}/raw/branch/{ref}/{file_path}",
    }

    if provider not in templates:
        print(f"::error::==> [ERROR] Unsupported provider: {provider}")
        sys.exit(1)

    template = templates[provider]
    raw_data = None

    for ref in refs:
        url = template.format(repo=repo, ref=ref, file_path=file_path)
        raw_data = fetch_url(url)

        if not raw_data and provider == "codeberg":
            tag_url = f"https://codeberg.org/{repo}/raw/tag/{ref}/{file_path}"
            raw_data = fetch_url(tag_url)

        if raw_data:
            break

    if not raw_data:
        print(
            f"::error::==> [ERROR] Failed to fetch external source file '{file_path}' "
            f"from {repo} (refs tried: {refs})"
        )
        sys.exit(1)

    return parse_manifest_data(raw_data, file_path)


def extract_version_from_url(url):
    """Extract a wheel/archive version (e.g. 2.0.12) from a manifest source URL."""
    filename = url.split("?")[0].split("#")[0].rsplit("/", 1)[-1]
    parts = filename.split("-")
    wheel_ver = parts[1] if filename.endswith(".whl") and len(parts) >= 3 else None
    if wheel_ver:
        return wheel_ver

    archive_match = re.search(r"-(\d+(?:\.\d+)*)\.(?:tar\.(?:gz|bz2|xz)|zip)(?:[?#].*)?$", url)
    if archive_match:
        return archive_match.group(1)

    return None


def detect_short_url_macro(spec_content, current_url):
    """Return the %global macro name if current_url is a short /packages/ URL using % {macro}."""
    if "/packages/" not in current_url:
        return None

    macro_match = re.search(r"%\{(\w+)\}", current_url)
    if not macro_match:
        return None

    macro_name = macro_match.group(1)
    if re.search(rf"^%global\s+{re.escape(macro_name)}\s+\S+", spec_content, re.MULTILINE):
        return macro_name

    return None


def process_spec_sources(spec_path, manifest_data, file_path, keywords):
    """Update spec SourceX lines or their backing %global version macro when needed."""
    try:
        with open(spec_path, "r", encoding="utf-8") as f:
            spec_content = f.read()
    except Exception as e:
        print(f"::error::==> [ERROR] Failed to read spec file {spec_path}: {e}")
        sys.exit(1)

    updated_spec = spec_content
    changes_made = False

    for idx, keyword in enumerate(keywords, start=1):
        source_url = search_data_for_url(manifest_data, keyword)
        if not source_url:
            print(
                f"::error::==> [ERROR] Could not find source URL for keyword "
                f"'{keyword}' in {file_path}"
            )
            sys.exit(1)

        print(f"{CYAN}==> [INFO] Found source URL for '{keyword}': {source_url}{RESET}")

        source_pattern = re.compile(rf"^(Source{idx}:\s+)(.*)$", re.MULTILINE)
        match = source_pattern.search(updated_spec)
        if not match:
            print(f"::error::==> [ERROR] Source{idx} declaration not found in {spec_path}")
            sys.exit(1)

        current_url = match.group(2).strip()
        macro_name = detect_short_url_macro(updated_spec, current_url)

        if macro_name:
            new_ver = extract_version_from_url(source_url)
            if not new_ver:
                print(
                    f"::error::==> [ERROR] Could not extract version from '{source_url}' "
                    f"to update %global {macro_name}"
                )
                sys.exit(1)

            macro_pattern = re.compile(
                rf"^(%global\s+{re.escape(macro_name)}\s+)(\S+)(.*)$",
                re.MULTILINE,
            )
            macro_match = macro_pattern.search(updated_spec)
            current_ver = macro_match.group(2)

            if current_ver == new_ver:
                print(
                    f"{CYAN}==> [INFO] %global {macro_name} is already {new_ver} "
                    f"(short URL on Source{idx}).{RESET}"
                )
                continue

            updated_spec = macro_pattern.sub(
                rf"\g<1>{new_ver}\g<3>", updated_spec, count=1
            )
            print(
                f"{CYAN}==> [INFO] Detected short URL on Source{idx}; updating "
                f"%global {macro_name}: {current_ver} -> {new_ver}{RESET}"
            )
            changes_made = True
        else:
            if current_url == source_url:
                print(f"{CYAN}==> [INFO] Source{idx} for '{keyword}' is already up to date.{RESET}")
                continue

            updated_spec = source_pattern.sub(rf"\g<1>{source_url}", updated_spec, count=1)
            changes_made = True

    if changes_made:
        try:
            with open(spec_path, "w", encoding="utf-8") as f:
                f.write(updated_spec)
            print(f"{GREEN}==> [SUCCESS] Successfully updated external sources in {spec_path}{RESET}")
        except Exception as e:
            print(f"::error::==> [ERROR] Failed to write updated spec file {spec_path}: {e}")
            sys.exit(1)
    else:
        print(
            f"{CYAN}==> [INFO] All external sources in {spec_path} are already up to date. "
            "No changes made.{RESET}"
        )


def main():
    if len(sys.argv) < 8:
        print(
            "::error::==> [ERROR] Usage: source_scraper.py <provider> <instance> <repo> "
            "<version> <spec_path> <file_path> <keyword1> [keyword2 ...]"
        )
        sys.exit(1)

    provider = sys.argv[1].lower()
    instance = sys.argv[2]
    repo = sys.argv[3]
    version = sys.argv[4]
    spec_path = sys.argv[5]
    file_path = sys.argv[6]
    keywords = sys.argv[7:]

    manifest_data = fetch_remote_manifest(provider, instance, repo, version, file_path)
    process_spec_sources(spec_path, manifest_data, file_path, keywords)
    sys.exit(0)


if __name__ == "__main__":
    main()