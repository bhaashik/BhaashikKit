#!/usr/bin/env python3

from __future__ import annotations

import hashlib
import sys
import tomllib
from pathlib import Path
from urllib.parse import urlparse


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    registry_dir = repo_root / "registries" / "data" / "examples"

    issues: list[str] = []
    checked = 0
    for entry_path in sorted(registry_dir.glob("*.toml")):
        payload = _load_toml(entry_path)
        source_urls = payload.get("source_urls", [])
        if not source_urls:
            issues.append(f"{entry_path.name}: missing source_urls")
            continue

        local_source = _find_local_source(repo_root, source_urls)
        if local_source is None:
            issues.append(f"{entry_path.name}: no local fallback source found")
            continue

        checked += 1
        declared_size = payload.get("size_bytes")
        actual_size = local_source.stat().st_size
        if declared_size != actual_size:
            issues.append(
                f"{entry_path.name}: size mismatch declared={declared_size} actual={actual_size}"
            )

        declared_checksum = str(payload.get("checksum", ""))
        normalized_checksum = declared_checksum.removeprefix("sha256:")
        actual_checksum = _sha256(local_source)
        if normalized_checksum != actual_checksum:
            issues.append(
                f"{entry_path.name}: checksum mismatch declared={normalized_checksum} actual={actual_checksum}"
            )

    print(f"registry_entries_checked: {checked}")
    if issues:
        print(f"issues_found: {len(issues)}")
        for issue in issues:
            print(issue)
        return 1

    print("issues_found: 0")
    return 0


def _load_toml(path: Path) -> dict[str, object]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def _find_local_source(repo_root: Path, source_urls: list[object]) -> Path | None:
    for source_url in source_urls:
        if not isinstance(source_url, str):
            continue
        parsed = urlparse(source_url)
        if parsed.scheme in ("http", "https"):
            continue
        candidate = repo_root / source_url
        if candidate.exists():
            return candidate
    return None


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    sys.exit(main())
