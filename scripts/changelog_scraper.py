#!/usr/bin/env python3
"""
SPDX-FileCopyrightText: 2026 Infiniti151
SPDX-License-Identifier: GPL-3.0-or-later
---
AppStream Version & Changelog Scraper Utility

Extracts release version or changelogs for RPM spec file automation.
Priority order:
  1. AppStream Metainfo XML (.metainfo.xml / .appdata.xml); for changelogs it is
     read at the exact tag passed in, for versions from main/master
  2. Flathub API (for version resolution) / Forge Release API (for changelogs)
  3. Default fallback string ("- Update to <version>")

Usage:
    changelog_scraper.py get-version <provider> <instance> <repo> <app_id>
    changelog_scraper.py get-changelog <provider> <instance> <repo> <app_id> <version>
    changelog_scraper.py <provider> <instance> <repo> <app_id> <version> (Legacy fallback)
"""

import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

USER_AGENT = "Flatpak2RPM-Tree-Scanner (+https://github.com/Infiniti151/flatpak-apps)"

GITHUB_API_BASE = "https://api.github.com"
GITHUB_RAW_BASE = "https://raw.githubusercontent.com"
CODEBERG_BASE = "https://codeberg.org"
CODEBERG_API_BASE = f"{CODEBERG_BASE}/api/v1"
FLATHUB_API_BASE = "https://flathub.org/api/v2"

GITHUB_API_HOST = (urllib.parse.urlparse(GITHUB_API_BASE).hostname or "").lower()
CODEBERG_HOST = (urllib.parse.urlparse(CODEBERG_BASE).hostname or "").lower()

GIT_ONLY_HOSTS = {"gitlab.gnome.org"}

METAINFO_PATTERN = re.compile(
    r"(^|/).*\.(?:metainfo|appdata)(?:\.in)?\.xml(?:\.in)*$",
    re.IGNORECASE,
)

METAINFO_EXTS = [
    ".metainfo.xml",
    ".metainfo.xml.in",
    ".metainfo.xml.in.in",
    ".metainfo.in.xml",
    ".appdata.xml",
    ".appdata.xml.in",
    ".appdata.xml.in.in",
    ".appdata.in.xml",
]

METAINFO_DIRS = ["", "assets/", "data/", "data/metainfo/", "data/appdata/"]

SECTION_HEADERS = {
    "changelog",
    "release notes",
    "what's changed",
    "whats changed",
    "unreleased",
    "new features",
    "features",
    "feature",
    "ux improvements",
    "improvements",
    "bug fixes",
    "bug fix",
    "fixes",
    "fix",
    "other changes",
    "changes",
    "miscellaneous",
    "misc",
}

HTML_TAG_RE = re.compile(r"<[^>\r\n]*>")

VERSION_LINE_RE = re.compile(
    r"^v?\d+(?:\.\d+)+(?:[-+][0-9A-Za-z.-]+)?(?:\s*[-–—(].*)?$",
    re.IGNORECASE,
)

VERSION_PREFIX_RE = re.compile(r"^[vV]\.?")

BULLET_PREFIX_RE = re.compile(r"^[-*•+]\s+")


def fetch_url(url, timeout=1.5):
    headers = {"User-Agent": USER_AGENT}
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    token = os.environ.get("GITHUB_TOKEN")
    if token and host == GITHUB_API_HOST:
        headers["Authorization"] = f"Bearer {token}"
    codeberg_token = os.environ.get("CODEBERG_TOKEN")
    if codeberg_token and host == CODEBERG_HOST:
        headers["Authorization"] = f"Bearer {codeberg_token}"
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    try:
        req = urllib.request.Request(url, headers=headers)  # noqa: S310
        with urllib.request.urlopen(req, timeout=timeout) as response:  # noqa: S310
            return response.read().decode("utf-8")
    except Exception:
        return None


def _is_colon_label(text: str) -> bool:
    s = text.strip()
    if not s.endswith(":"):
        return False
    # Treat short intro/section labels like "Bigger release:" or "Changes:" as headers
    words = s[:-1].split()
    return 1 <= len(words) <= 4 and len(s) <= 40


def _strip_leading_bullet(text: str) -> str:
    return BULLET_PREFIX_RE.sub("", text.strip()).strip()


def _is_markdown_heading(text: str) -> tuple[bool, str]:
    s = text.strip()
    i = 0
    while i < len(s) and i < 6 and s[i] == "#":
        i += 1
    if i > 0 and (i == len(s) or s[i].isspace()):
        return True, s[i:].strip()
    return False, s


def _is_section_header(text: str) -> bool:
    s = text.strip()
    if s.endswith(":"):
        s = s[:-1].strip()
    # Strip optional leading ATX '#' markers without regex
    i = 0
    while i < len(s) and i < 6 and s[i] == "#":
        i += 1
    if i > 0 and (i == len(s) or s[i].isspace()):
        s = s[i:].strip()
    if s.startswith("[") and s.endswith("]"):
        s = s[1:-1].strip()
    return s.lower() in SECTION_HEADERS


def _is_version_line(text: str, target_ver: str | None = None) -> bool:
    s = text.strip().strip("*_`[]()").strip()
    if not s:
        return False
    norm_s = VERSION_PREFIX_RE.sub("", s).strip()
    if target_ver:
        norm_target = VERSION_PREFIX_RE.sub("", target_ver).strip()
        if (
            norm_s == norm_target
            or norm_s.startswith(f"{norm_target} ")
            or norm_s.startswith(f"{norm_target}-")
        ):
            return True
    return bool(VERSION_LINE_RE.match(s))


def _is_previous_release_heading(text: str, target_ver: str) -> bool:
    s = text.strip()
    if s.startswith("["):
        inner = s[1:].split("]", 1)[0].strip().lstrip("vV")
        clean_target = target_ver.lstrip("vV")
        return bool(inner) and inner != clean_target and "unreleased" not in inner.lower()
    return False


def parse_appstream_changelog(xml_content, target_ver):
    try:
        tree = ET.fromstring(xml_content)
        for release in tree.findall(".//release"):
            ver = release.get("version", "").strip()
            if ver == target_ver or ver == f"v{target_ver}":
                items = []
                skip_section = False

                for elem in release.iter():
                    if elem.tag not in ("p", "li"):
                        continue
                    text = "".join(elem.itertext()).strip()
                    if not text:
                        continue

                    if elem.tag == "p":
                        is_heading, title = _is_markdown_heading(text)
                        title_lower = title.lower()

                        if _is_previous_release_heading(title, target_ver) and items:
                            break

                        if "unreleased" in title_lower:
                            skip_section = True
                            continue

                        if is_heading:
                            skip_section = False
                            continue

                        if _is_section_header(text):
                            continue

                        if _is_colon_label(text):
                            continue

                        if _is_version_line(text, target_ver):
                            continue

                        skip_section = False
                        cleaned = _strip_leading_bullet(text)
                        if cleaned:
                            items.append(f"- {cleaned}")
                    elif elem.tag == "li" and not skip_section:
                        cleaned = _strip_leading_bullet(text)
                        if cleaned:
                            items.append(f"- {cleaned}")

                if items:
                    return "\n".join(items)
    except (OSError, ValueError) as exc:
        print(f"Warning: appstream parse failed: {exc}", file=sys.stderr)
    return None


def parse_appstream_version(xml_content):
    try:
        tree = ET.fromstring(xml_content)
        release = tree.find(".//release")
        if release is not None:
            ver = release.get("version", "").strip()
            if ver:
                return ver
    except (OSError, ValueError) as exc:
        print(f"Warning: appstream parse failed: {exc}", file=sys.stderr)
    return None


def find_metainfo_paths_in_git(files):
    # Prioritize paths matching candidate_paths order first, then any other matching file
    matched = [p for p in files if METAINFO_PATTERN.search(p)]
    return sorted(matched, key=lambda p: (0 if "/" not in p or p.startswith("data/") else 1, p))


def fetch_via_git(provider, instance, repo, app_id, mode, target_ver=None, ref=None):
    if not app_id:
        return None
    host = {"github": GITHUB_API_HOST.replace("api.", ""), "codeberg": CODEBERG_HOST}.get(
        provider, instance
    )
    if provider == "github":
        host = (urllib.parse.urlparse(GITHUB_RAW_BASE).hostname or "github.com").lower()
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    with tempfile.TemporaryDirectory() as tmp:
        git_path = shutil.which("git")

        def git(*args):
            return subprocess.run(
                [git_path, "-C", tmp, *args], capture_output=True, text=True, timeout=60, env=env
            )

        try:
            clone = subprocess.run(
                [
                    git_path,
                    "clone",
                    "--depth",
                    "1",
                    "--filter=blob:none",
                    "--no-checkout",
                    *(["--branch", ref] if ref else []),
                    f"https://{host}/{repo}.git",
                    tmp,
                ],
                capture_output=True,
                timeout=60,
                env=env,
            )
            if clone.returncode != 0:
                return None
            ls = git("ls-tree", "-r", "--name-only", "HEAD")
            if ls.returncode != 0:
                return None
            files = set(ls.stdout.splitlines())
            for path in find_metainfo_paths_in_git(files):
                if path in files:
                    content = git("show", f"HEAD:{path}").stdout
                    if mode == "get-version":
                        result = parse_appstream_version(content)
                    else:
                        result = parse_appstream_changelog(content, target_ver)
                    if result:
                        return result
        except (OSError, ValueError) as exc:
            print(f"Warning: git clone failed: {exc}", file=sys.stderr)
    return None


def fetch_and_parse(url, mode, target_ver=None):
    content = fetch_url(url)
    if content:
        if mode == "get-changelog":
            return parse_appstream_changelog(content, target_ver)
        elif mode == "get-version":
            return parse_appstream_version(content)
    return None


def candidate_paths(app_id, repo=""):
    app_short = app_id.split(".")[-1] if app_id else ""
    repo_short = repo.split("/")[-1] if repo else ""
    names = list(
        dict.fromkeys(
            [
                n
                for n in [
                    app_id,
                    app_short.lower(),
                    app_short,
                    repo_short.lower(),
                    repo_short,
                    "app",
                ]
                if n
            ]
        )
    )

    paths = []
    for name in names:
        for directory in METAINFO_DIRS:
            for ext in METAINFO_EXTS:
                paths.append(f"{directory}{name}{ext}")
    return list(dict.fromkeys(paths))


def raw_url(provider, instance, repo, ref, path, ref_type="branch"):
    """Raw-file URL for one path at a ref (branch or tag)."""
    if provider == "github":
        return f"{GITHUB_RAW_BASE}/{repo}/{ref}/{path}"
    if provider == "gitlab":
        return f"https://{instance}/{repo}/-/raw/{ref}/{path}"
    if provider == "codeberg":
        return f"{CODEBERG_BASE}/{repo}/raw/{ref_type}/{ref}/{path}"
    return None


def generate_candidate_urls(
    provider, instance, repo, app_id, refs=("main", "master"), ref_type="branch"
):
    """Build raw-file URLs for every candidate metainfo path.

    refs:     git refs to try (branches by default, or an exact tag)
    ref_type: "branch" or "tag" (only Codeberg/Gitea encodes this in the URL)
    """
    if not app_id or provider not in ("github", "gitlab", "codeberg"):
        return []

    paths = candidate_paths(app_id, repo)
    return [
        raw_url(provider, instance, repo, ref, path, ref_type) for ref in refs for path in paths
    ]


def list_tree_via_api(provider, repo, ref):
    """List every file path at a ref with ONE API call (GitHub/Codeberg only)."""
    quoted = urllib.parse.quote(ref, safe="")
    if provider == "github":
        url = f"{GITHUB_API_BASE}/repos/{repo}/git/trees/{quoted}?recursive=1"
    elif provider == "codeberg":
        url = f"{CODEBERG_API_BASE}/repos/{repo}/git/trees/{quoted}?recursive=true&per_page=10000"
    else:
        return None
    raw = fetch_url(url, timeout=8)
    if not raw:
        return None
    try:
        tree = json.loads(raw).get("tree") or []
        return {e["path"] for e in tree if e.get("type") == "blob" and "path" in e}
    except Exception:
        return None


def fetch_via_tree(provider, instance, repo, mode, ref, ref_type, target_ver=None):
    """Find the metainfo in the repo's file list instead of guessing ~100 names."""
    files = list_tree_via_api(provider, repo, ref)
    if not files:
        return None
    paths = find_metainfo_paths_in_git(files)[:12]
    urls = [raw_url(provider, instance, repo, ref, p, ref_type) for p in paths]
    return fetch_first_valid_match(urls, mode, target_ver)


def fetch_first_valid_match(urls, mode, target_ver=None, workers=16):
    if not urls:
        return None
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=min(workers, len(urls)))
    try:
        futures = [executor.submit(fetch_and_parse, url, mode, target_ver) for url in urls]
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result:
                return result
    finally:
        executor.shutdown(wait=False, cancel_futures=True)
    return None


def _strip_html_tags(text: str) -> str:
    """Remove HTML tags in O(n) without regex backtracking."""
    if "<" not in text:
        return text

    out: list[str] = []
    i = 0
    n = len(text)

    while i < n:
        lt = text.find("<", i)
        if lt == -1:
            out.append(text[i:])
            break

        out.append(text[i:lt])
        gt = text.find(">", lt + 1)
        if gt == -1:
            out.append(text[lt:])
            break

        i = gt + 1

    return "".join(out)


def _normalize_release_notes(body: str, target_ver: str | None = None) -> str | None:
    items = []
    in_unreleased = False
    current_section = None

    for raw_line in body.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        # Skip horizontal rules / HTML comments
        if re.fullmatch(r"[-*_]{3,}", line) or line.startswith("<!--"):
            continue

        # Handle Markdown headings
        heading_match = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading_match:
            title = _strip_html_tags(heading_match.group(2)).strip()
            title_lower = title.lower()
            if "unreleased" in title_lower:
                in_unreleased = True
                current_section = None
                continue
            in_unreleased = False
            if title_lower in {"changelog", "release notes", "what's changed"}:
                current_section = None
                continue
            if _is_version_line(title, target_ver):
                current_section = None
                continue
            current_section = title.strip("[]")
            continue

        if in_unreleased:
            continue

        # Strip HTML tags and common Markdown list markers
        cleaned = re.sub(r"<[^>]*>", "", line)
        cleaned = re.sub(r"^\s*[-*•+]\s+", "", cleaned).strip()
        if not cleaned:
            continue

        # Skip standalone version lines/headers (e.g., "1.2.0" or "v1.2.0")
        if _is_version_line(cleaned, target_ver):
            continue

        # Optional: keep section context on the first item or prefix lightly
        if current_section and current_section.lower() not in {"changes", "other changes"}:
            items.append(f"- {current_section}: {cleaned}")
            current_section = None
        else:
            items.append(f"- {cleaned}")

    return "\n".join(items) if items else None


def get_release_by_tag_api(provider, repo, raw_ver, clean_ver):
    if provider != "codeberg":
        return None
    for tag in dict.fromkeys([raw_ver, clean_ver, f"v{clean_ver}"]):
        if not tag:
            continue
        quoted = urllib.parse.quote(tag, safe="")
        raw = fetch_url(f"{CODEBERG_API_BASE}/repos/{repo}/releases/tags/{quoted}", timeout=8)
        if not raw:
            continue
        try:
            body = (json.loads(raw).get("body") or "").strip()
            if body:
                normalized = _normalize_release_notes(body, clean_ver)
                if normalized:
                    return normalized
        except (OSError, ValueError) as exc:
            print(f"Warning: failed to normalize release notes: {exc}", file=sys.stderr)
            continue
    return None


def _forge_latest_release_config(provider, instance, repo):
    encoded_repo = urllib.parse.quote(repo, safe="")
    return {
        "github": (
            f"{GITHUB_API_BASE}/repos/{repo}/releases/latest",
            lambda data: (data.get("tag_name", "") or data.get("name", ""), data.get("body", "")),
        ),
        "gitlab": (
            f"https://{instance}/api/v4/projects/{encoded_repo}/releases",
            lambda data: (
                (
                    data[0].get("tag_name", "") or data[0].get("name", ""),
                    data[0].get("description", ""),
                )
                if isinstance(data, list) and data
                else ("", "")
            ),
        ),
        "codeberg": (
            f"{CODEBERG_API_BASE}/repos/{repo}/releases/latest",
            lambda data: (data.get("tag_name", "") or data.get("name", ""), data.get("body", "")),
        ),
    }.get(provider)


def get_api_changelog(provider, instance, repo, target_ver):
    api_entry = _forge_latest_release_config(provider, instance, repo)
    if not api_entry:
        return None

    url, extract_info = api_entry

    try:
        raw = fetch_url(url, timeout=8)
        if not raw:
            return None

        tag_name, body = extract_info(json.loads(raw))
        if not tag_name or not body:
            return None

        # Confirm the forge's latest release tag corresponds to the requested version
        clean_tag = VERSION_PREFIX_RE.sub("", tag_name).strip()
        if clean_tag != target_ver:
            return None

        return _normalize_release_notes(body, target_ver)
    except Exception:
        return None


def main():
    if len(sys.argv) < 2:
        sys.exit(1)

    first_arg = sys.argv[1].lower()

    if first_arg == "get-version":
        if len(sys.argv) < 6:
            sys.exit(1)

        provider, instance, repo, app_id = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]

        version = None

        # 1. PRIMARY: Flathub Appstream API
        try:
            raw = fetch_url(f"{FLATHUB_API_BASE}/appstream/{app_id}", timeout=8)
            if raw:
                data = json.loads(raw)
                releases = data.get("releases", [])
                if releases:
                    version = releases[0].get("version", "").strip()
        except (OSError, ValueError) as exc:
            print(f"Warning: failed to fetch Flathub version: {exc}", file=sys.stderr)

        git_only = instance in GIT_ONLY_HOSTS

        # 2. SECONDARY: AppStream XML from upstream repo
        if not version and not git_only:
            urls = generate_candidate_urls(provider, instance, repo, app_id)
            if urls:
                version = fetch_first_valid_match(urls, "get-version")

        if not version and git_only:
            version = fetch_via_git(provider, instance, repo, app_id, "get-version")

        if version:
            print(version)

        sys.exit(0)

    elif first_arg == "get-changelog" or len(sys.argv) >= 6:
        if first_arg == "get-changelog":
            if len(sys.argv) < 7:
                sys.exit(0)
            provider, instance, repo, app_id, raw_ver = (
                sys.argv[2],
                sys.argv[3],
                sys.argv[4],
                sys.argv[5],
                sys.argv[6],
            )
        else:
            # Legacy command interface support
            provider, instance, repo, app_id, raw_ver = (
                sys.argv[1],
                sys.argv[2],
                sys.argv[3],
                sys.argv[4],
                sys.argv[5],
            )

        clean_ver = VERSION_PREFIX_RE.sub("", raw_ver)

        git_only = instance in GIT_ONLY_HOSTS

        changelog = None
        if git_only:
            changelog = fetch_via_git(
                provider, instance, repo, app_id, "get-changelog", clean_ver, ref=raw_ver
            )
        else:
            if provider == "codeberg":
                changelog = get_release_by_tag_api(provider, repo, raw_ver, clean_ver)
            if not changelog:
                changelog = fetch_via_tree(
                    provider, instance, repo, "get-changelog", raw_ver, "tag", clean_ver
                )
            if not changelog:
                urls = generate_candidate_urls(
                    provider, instance, repo, app_id, refs=(raw_ver,), ref_type="tag"
                )
                changelog = fetch_first_valid_match(urls, "get-changelog", clean_ver)
            if not changelog:
                changelog = get_api_changelog(provider, instance, repo, clean_ver)
        if not changelog:
            changelog = f"- Update to {clean_ver}"

        lines = changelog.splitlines()
        if len(lines) > 10:
            changelog = "\n".join(lines[:10]) + "\n- ... (see upstream for full release notes)"

        print(changelog)
        sys.exit(0)


if __name__ == "__main__":
    main()
