#!/usr/bin/env python3
"""Verify README anchor links and Hybrid doc consistency."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def slugify(title: str) -> str:
    s = title.strip().lower()
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"-+", "-", s)
    return s.strip("-")


def github_unique_slug(base: str, used: set[str], counts: dict[str, int]) -> str:
    """GitHub heading ids: first `slug`, then `slug-1`, `slug-2`, ..."""
    n = counts.get(base, 0)
    slug = base if n == 0 else f"{base}-{n}"
    while slug in used:
        n += 1
        slug = f"{base}-{n}"
    used.add(slug)
    counts[base] = n + 1
    return slug


def headings_by_file() -> dict[Path, set[str]]:
    out: dict[Path, set[str]] = {}
    for path in ROOT.rglob("*.md"):
        if ".git" in path.parts:
            continue
        slugs: set[str] = set()
        counts: dict[str, int] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^#{1,6}\s+(.+)$", line)
            if m:
                github_unique_slug(slugify(m.group(1)), slugs, counts)
        out[path] = slugs
    return out


LINK_RE = re.compile(r"\[[^\]]*\]\((?P<href>[^)]+)\)")


SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def resolve_link(from_file: Path, target: str) -> tuple[Path | None, str | None]:
    """Return (path, error). path is None for empty or external targets."""
    if not target or SCHEME_RE.match(target):
        return None, None
    p = (from_file.parent / target).resolve()
    try:
        p.relative_to(ROOT.resolve())
    except ValueError:
        return None, f"relative link escapes the repo: {target}"
    if not p.exists():
        return p, f"missing target file: {target}"
    return p, None


HYBRID_MARKERS = [
    "flow: hybrid",
    "flow: classic",
    "H1",
    "H2",
    "H3",
    "local ladder",
    "hybrid-variant-experimental",
]

CONSISTENCY_FILES = [
    ROOT / "README.md",
    ROOT / "templates/brief.md",
    ROOT / "docs/routing.md",
    ROOT / "docs/workflow.svg",
]


def parse_link(
    from_file: Path, href: str
) -> tuple[Path | None, str | None, str | None]:
    href = unquote(href.strip())
    if not href or SCHEME_RE.match(href):
        return None, None, None
    if href.startswith("#"):
        return from_file, href[1:], None
    if "#" in href:
        path_part, anchor = href.split("#", 1)
        if not path_part:
            return from_file, anchor, None
        resolved, err = resolve_link(from_file, path_part)
        return resolved, anchor, err
    resolved, err = resolve_link(from_file, href)
    return resolved, None, err


def main() -> int:
    errors: list[str] = []
    heading_map = headings_by_file()

    check_files = [
        ROOT / "README.md",
        ROOT / "docs/routing.md",
        ROOT / "templates/brief.md",
        ROOT / "templates/plan-review.md",
        ROOT / "templates/qa.md",
        ROOT / "templates/review.md",
    ]

    same_file_count = 0
    cross_file_count = 0

    for md in check_files:
        if not md.exists():
            errors.append(f"missing file: {md.relative_to(ROOT)}")
            continue
        text = md.read_text(encoding="utf-8")
        for m in LINK_RE.finditer(text):
            href = m.group("href")
            resolved, anchor, link_err = parse_link(md, href)
            if anchor is None:
                if resolved is None and not link_err:
                    continue
                if link_err:
                    errors.append(
                        f"{md.relative_to(ROOT)}: relative link {href!r} {link_err}"
                    )
                    continue
                if resolved is None or not resolved.exists():
                    errors.append(
                        f"{md.relative_to(ROOT)}: relative link {href!r} points to missing file"
                    )
                continue
            if link_err:
                errors.append(
                    f"{md.relative_to(ROOT)}: relative # link {href!r} {link_err}"
                )
                continue
            if resolved is None:
                errors.append(
                    f"{md.relative_to(ROOT)}: relative # link {href!r} has no target file"
                )
                continue
            if not resolved.exists():
                errors.append(
                    f"{md.relative_to(ROOT)}: relative # link {href!r} points to missing file "
                    f"{resolved}"
                )
                continue
            decoded = anchor.lower()
            slugs = heading_map.get(resolved, set())
            if decoded not in slugs:
                errors.append(
                    f"{md.relative_to(ROOT)}: anchor #{anchor} -> {resolved.relative_to(ROOT)} "
                    f"(have: {sorted(slugs)})"
                )
            if resolved == md:
                same_file_count += 1
            else:
                cross_file_count += 1

    readme_slugs = heading_map.get(ROOT / "README.md", set())
    if "hybrid-variant-experimental" not in readme_slugs:
        errors.append("README missing Hybrid variant (experimental) heading slug")

    def has_marker(text: str, marker: str) -> bool:
        if marker in text:
            return True
        if marker == "H2" and ("H1-H3" in text or "H2," in text or "H2 " in text):
            return True
        if marker == "local ladder" and re.search(
            r"local ladder|H1[-–]H3|H2,\s*H3", text, re.I
        ):
            return True
        if marker == "hybrid-variant-experimental" and re.search(
            r"hybrid-variant-experimental|Hybrid variant", text, re.I
        ):
            return True
        return False

    corpus = "\n".join(
        p.read_text(encoding="utf-8") for p in CONSISTENCY_FILES if p.exists()
    )
    for marker in HYBRID_MARKERS:
        if not has_marker(corpus, marker):
            errors.append(f"corpus missing Hybrid marker: {marker}")

    for path in CONSISTENCY_FILES:
        text = path.read_text(encoding="utf-8")
        required = ["flow: hybrid", "flow: classic", "H1"]
        missing = [m for m in required if not has_marker(text, m)]
        if missing:
            errors.append(
                f"{path.relative_to(ROOT)}: missing required Hybrid terms: {missing}"
            )

    if errors:
        print("verify-docs: FAIL")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("verify-docs: OK")
    print(f"  same-file anchors checked: {same_file_count}")
    print(f"  cross-file anchors checked: {cross_file_count}")
    print(f"  markdown files scanned: {len(check_files)}")
    print(f"  Hybrid consistency files: {len(CONSISTENCY_FILES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
