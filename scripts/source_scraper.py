#!/usr/bin/env python3
"""
SPDX-FileCopyrightText: 2026 Infiniti151
SPDX-License-Identifier: GPL-3.0-or-later
---
External Source Scraper & Spec Updater Utility

Fetches external dependency source URLs from JSON or YAML manifests and
updates RPM spec SourceX lines and backing %global version macros:
  - Short /packages/... URLs with a %{macro}: updates %global <macro> only
  - Hash-sharded /packages/... URLs: replaces SourceX and syncs embedded %global macros
  - Binary-to-source cases (.whl manifest with .tar.gz spec): resolves sdist via PyPI JSON
    while preserving %{macro} placeholders when present
  - Multi-arch manifests: prefers x86_64 entries
  - npm:<project> keywords: syncs registry.npmjs.org SourceX URLs and bundled(npm())
    Provides to the package-lock.json of the project the manifest builds

Usage:
    source_scraper.py <provider> <instance> <repo> <version> <spec_path> \\
      <file_path> <keyword1> [keyword2 ...]
"""

import json
import re
import sys
import urllib.request
from urllib.parse import urlparse

import yaml

# ANSI Color Codes
GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
CYAN = "\033[1;36m"
RED = "\033[1;31m"
RESET = "\033[0m"

USER_AGENT = "Flatpak2RPM-Tree-Scanner (+https://github.com/Infiniti151/flatpak-apps)"

TARBALL_EXT = ".tar.gz"


def fetch_url(url):
    try:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            return None
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.read().decode("utf-8")
    except Exception:
        return None


def _is_x86_64_entry(entry, url):
    if isinstance(entry, dict):
        arches = entry.get("only-arches")
        if isinstance(arches, list) and "x86_64" in arches:
            return True
    return "x86_64" in url


def _collect_matching_urls(data, keyword, matches):
    if isinstance(data, dict):
        url = data.get("url")
        if isinstance(url, str) and keyword in url:
            matches.append((data, url))
        for value in data.values():
            _collect_matching_urls(value, keyword, matches)
    elif isinstance(data, list):
        for item in data:
            _collect_matching_urls(item, keyword, matches)


def search_data_for_url(data, keyword):
    """Return the x86_64 source URL matching keyword when multiple arches are present."""
    matches = []
    _collect_matching_urls(data, keyword, matches)
    if not matches:
        return None

    if len(matches) > 1:
        for entry, url in matches:
            if _is_x86_64_entry(entry, url):
                return url

    return matches[0][1]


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


def is_hash_packages_url(url):
    return bool(re.search(r"/packages/[0-9a-fA-F]{2}/[0-9a-fA-F]{2}/[0-9a-fA-F]{64}/", url))


def detect_short_url_macro(spec_content, current_url):
    if "/packages/" not in current_url or is_hash_packages_url(current_url):
        return None

    macro_match = re.search(r"%\{(\w+)\}", current_url)
    if not macro_match:
        return None

    macro_name = macro_match.group(1)
    if re.search(rf"^%global\s+{re.escape(macro_name)}\s+\S+", spec_content, re.MULTILINE):
        return macro_name

    return None


def extract_package_version_from_manifest(data, keyword):
    """Find the first matching entry's version for keyword (wheel, archive, or explicit field)."""
    url = search_data_for_url(data, keyword)
    if not url:
        return None
    return extract_version_from_url(url)


def fetch_pypi_sdist_url(package_name, version):
    """Query PyPI's JSON metadata for the exact sdist (.tar.gz) URL and sha256."""
    api_url = f"https://pypi.org/pypi/{package_name}/{version}/json"
    raw = fetch_url(api_url)
    if not raw:
        return None

    payload = json.loads(raw)
    for item in payload.get("urls", []):
        if item.get("packagetype") == "sdist" and item.get("filename", "").endswith(TARBALL_EXT):
            return item.get("url")
    return None


def _extract_embedded_macro(url):
    match = re.search(r"%\{(\w+)\}", url)
    return match.group(1) if match else None


def _update_global_macro(spec_content, macro_name, new_ver):
    macro_pattern = re.compile(
        rf"^(%global\s+{re.escape(macro_name)}\s+)(\S+)(.*)$",
        re.MULTILINE,
    )
    macro_match = macro_pattern.search(spec_content)
    if not macro_match:
        return spec_content, False, None

    current_ver = macro_match.group(2)
    if current_ver == new_ver:
        return spec_content, False, current_ver

    updated = macro_pattern.sub(rf"\g<1>{new_ver}\g<3>", spec_content, count=1)
    return updated, True, current_ver


def _npm_locked_versions(manifest_data, keyword, file_path):
    """Versions and direct dependencies from the lock file of the project the manifest builds."""
    matches = []
    _collect_matching_urls(manifest_data, keyword, matches)
    for entry, url in matches:
        repo = re.match(r"https://github\.com/([^/]+/[^/]+?)(?:\.git)?$", url)
        ref = entry.get("tag") or entry.get("commit")
        if repo and ref:
            break
    else:
        print(f"::error::==> [ERROR] No tagged GitHub source for '{keyword}' in {file_path}")
        sys.exit(1)

    lock_url = f"https://raw.githubusercontent.com/{repo.group(1)}/{ref}/package-lock.json"
    raw = fetch_url(lock_url)
    if not raw:
        print(f"::error::==> [ERROR] Failed to fetch {lock_url}")
        sys.exit(1)

    packages = json.loads(raw).get("packages", {})
    versions = {
        path.removeprefix("node_modules/"): info["version"]
        for path, info in packages.items()
        if path.startswith("node_modules/") and "version" in info
    }
    # The project itself is not listed under node_modules, so take it from the tag
    if entry.get("tag"):
        versions[keyword] = entry["tag"].removeprefix("v")
    return versions, list(packages.get("", {}).get("dependencies", {}))


def process_npm_sources(spec_content, manifest_data, file_path, keyword):
    """Sync npm registry SourceX URLs and bundled(npm(...)) Provides to the lock file."""
    versions, dependencies = _npm_locked_versions(manifest_data, keyword, file_path)
    source_pattern = re.compile(
        r"^(Source\d+:\s+https://registry\.npmjs\.org/)((?:@[^/\s]+/)?[^/\s]+)"
        r"(/-/[^/\s]+?-)(\d[^/\s]*)(\.tgz)",
        re.MULTILINE,
    )
    if not source_pattern.search(spec_content):
        print("::error::==> [ERROR] No registry.npmjs.org Source lines found in spec")
        sys.exit(1)

    # The d3 bundle covers the d3-* modules; anything else needs its own Source
    packaged = {match.group(2) for match in source_pattern.finditer(spec_content)}
    missing = [d for d in dependencies if not d.startswith("d3-") and d not in packaged]
    if missing:
        print(
            f"::error::==> [ERROR] '{keyword}' has dependencies with no Source line: "
            f"{', '.join(missing)}. Add them to the spec (Source, %install, License)."
        )
        sys.exit(1)

    def bump(match):
        prefix, package, middle, old_ver, ext = match.groups()
        new_ver = versions.get(package)
        if not new_ver:
            print(f"::error::==> [ERROR] '{package}' is not in the lock file for '{keyword}'")
            sys.exit(1)
        if new_ver != old_ver:
            print(f"{CYAN}==> [INFO] {package}: {old_ver} -> {new_ver}{RESET}")
            if package == "@hpcc-js/wasm":
                print("::warning::hpcc-js wasm changed: check the bundled Graphviz version")
        return f"{prefix}{package}{middle}{new_ver}{ext}"

    updated = source_pattern.sub(bump, spec_content)

    for package, new_ver in versions.items():
        updated = re.sub(
            rf"^(Provides:\s+bundled\(npm\({re.escape(package)}\)\)\s*=\s*)\S+",
            rf"\g<1>{new_ver}",
            updated,
            flags=re.MULTILINE,
        )
    return updated


def process_spec_sources(spec_path, manifest_data, file_path, keywords):
    """Update spec SourceX lines and/or backing %global version macros."""
    try:
        with open(spec_path, encoding="utf-8") as f:
            spec_content = f.read()
    except Exception as e:
        print(f"::error::==> [ERROR] Failed to read spec file {spec_path}: {e}")
        sys.exit(1)

    updated_spec = spec_content
    changes_made = False

    for idx, keyword in enumerate(keywords, start=1):
        if keyword.startswith("npm:"):
            synced = process_npm_sources(
                updated_spec, manifest_data, file_path, keyword.removeprefix("npm:")
            )
            changes_made = changes_made or synced != updated_spec
            updated_spec = synced
            continue

        manifest_url = search_data_for_url(manifest_data, keyword)
        if not manifest_url:
            print(
                f"::error::==> [ERROR] Could not find source URL for keyword "
                f"'{keyword}' in {file_path}"
            )
            sys.exit(1)

        print(f"{CYAN}==> [INFO] Found source URL for '{keyword}': {manifest_url}{RESET}")

        source_pattern = re.compile(rf"^(Source{idx}:\s+)(.*)$", re.MULTILINE)
        match = source_pattern.search(updated_spec)
        if not match:
            print(f"::error::==> [ERROR] Source{idx} declaration not found in {spec_path}")
            sys.exit(1)

        current_url = match.group(2).strip()
        macro_name = detect_short_url_macro(updated_spec, current_url)
        is_hash_url = is_hash_packages_url(current_url) or is_hash_packages_url(manifest_url)

        manifest_ver = extract_version_from_url(manifest_url)
        wants_tarball = current_url.endswith(TARBALL_EXT) and manifest_url.endswith(".whl")
        resolved_sdist = (
            fetch_pypi_sdist_url(keyword, manifest_ver) if wants_tarball and manifest_ver else None
        )

        if wants_tarball and not resolved_sdist:
            # Keep the existing .tar.gz template URL (with %{macro}) instead of
            # clobbering SourceX with a binary wheel; still sync %global below.
            target_url = current_url
        else:
            target_url = resolved_sdist or manifest_url

        embedded_macro = _extract_embedded_macro(current_url)
        if embedded_macro and manifest_ver and target_url.endswith(TARBALL_EXT):
            # Preserve %{macro_name} in SourceX so the URL stays macro-driven.
            target_url = re.sub(
                rf"-{re.escape(manifest_ver)}(?=\.tar\.gz(?:[?#].*)?$)",
                f"-%{{{embedded_macro}}}",
                target_url,
            )

        if macro_name and not is_hash_url and not wants_tarball:
            if not manifest_ver:
                print(
                    f"::error::==> [ERROR] Could not extract version from '{manifest_url}' "
                    f"to update %global {macro_name}"
                )
                sys.exit(1)

            updated_spec, macro_changed, old_ver = _update_global_macro(
                updated_spec, macro_name, manifest_ver
            )
            if macro_changed:
                print(
                    f"{CYAN}==> [INFO] Detected short URL on Source{idx}; updating "
                    f"%global {macro_name}: {old_ver} -> {manifest_ver}{RESET}"
                )
                changes_made = True
            else:
                print(
                    f"{CYAN}==> [INFO] %global {macro_name} is already {manifest_ver} "
                    f"(short URL on Source{idx}).{RESET}"
                )
            continue

        slot_changed = False
        if not (wants_tarball and not resolved_sdist) and current_url != target_url:
            updated_spec = source_pattern.sub(rf"\g<1>{target_url}", updated_spec, count=1)
            print(
                f"{CYAN}==> [INFO] Updating Source{idx} for '{keyword}': "
                f"{current_url} -> {target_url}{RESET}"
            )
            changes_made = True
            slot_changed = True

        embedded_macro = _extract_embedded_macro(current_url)
        if embedded_macro and manifest_ver:
            updated_spec, macro_changed, old_ver = _update_global_macro(
                updated_spec, embedded_macro, manifest_ver
            )
            if macro_changed:
                print(
                    f"{CYAN}==> [INFO] Syncing %global {embedded_macro}: "
                    f"{old_ver} -> {manifest_ver}{RESET}"
                )
                changes_made = True
                slot_changed = True

        if not slot_changed:
            print(f"{CYAN}==> [INFO] Source{idx} for '{keyword}' is already up to date.{RESET}")

    if changes_made:
        try:
            with open(spec_path, "w", encoding="utf-8") as f:
                f.write(updated_spec)
            print(f"{GREEN}==> [SUCCESS] Updated external sources in {spec_path}{RESET}")
        except Exception as e:
            print(f"::error::==> [ERROR] Failed to write {spec_path}: {e}")
            sys.exit(1)
    else:
        print(
            f"{CYAN}==> [INFO] All external sources in {spec_path} are already up to date. "
            f"No changes made.{RESET}"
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
