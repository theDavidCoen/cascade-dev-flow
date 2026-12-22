#!/usr/bin/env python3
"""Verify README anchor links and Hybrid doc consistency (R1-20)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# GitHub-style heading slug (approximation used by github-slugger)
def slugify(title: str) -> str:
    s = title.strip().lower()
    s = re.sub(r"<[^>]+>", "", s)  # drop HTML in headings if any
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"-+", "-", s)
    return s.strip("-")


def headings_by_file() -> dict[Path, set[str]]:
    out: dict[Path, set[str]] = {}
    for path in ROOT.rglob("*.md"):
        if ".git" in path.parts:
            continue
        slugs: set[str] = set()
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^#{1,6}\s+(.+)$", line)
            if m:
                slugs.add(slugify(m.group(1)))
        out[path] = slugs
    return out


LINK_RE = re.compile(
    r"\[[^\]]*\]\((?P<target>[^)#]+)(?:#(?P<anchor>[^)]+))?\)"
)


def resolve_link(from_file: Path, target: str) -> Path | None:
    if target.startswith("http://") or target.startswith("https://"):
        return None
    p = (from_file.parent / target).resolve()
    try:
        p.relative_to(ROOT.resolve())
    except ValueError:
        return None
    return p if p.exists() else None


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

    for md in check_files:
        if not md.exists():
            errors.append(f"missing file: {md.relative_to(ROOT)}")
            continue
        text = md.read_text(encoding="utf-8")
        for m in LINK_RE.finditer(text):
            target = m.group("target")
            anchor = m.group("anchor")
            if anchor is None:
                continue
            resolved = resolve_link(md, target)
            if resolved is None:
                continue
            slugs = heading_map.get(resolved, set())
            decoded = anchor.lower()
            if decoded not in slugs:
                errors.append(
                    f"{md.relative_to(ROOT)}: anchor #{anchor} -> {resolved.relative_to(ROOT)} "
                    f"(have: {sorted(slugs)[:8]}...)" if len(slugs) > 8 else
                    f"{md.relative_to(ROOT)}: anchor #{anchor} -> {resolved.relative_to(ROOT)} "
                    f"(have: {sorted(slugs)})"
                )

    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_slugs = {
        slugify(h) for h in re.findall(r"^#+\s+(.+)$", readme_text, re.M)
    }
    if "hybrid-variant-experimental" not in readme_slugs:
        errors.append("README missing Hybrid variant (experimental) heading slug")

    def has_marker(text: str, marker: str) -> bool:
        if marker in text:
            return True
        if marker == "H2" and ("H1-H3" in text or "H2," in text or "H2 " in text):
            return True
        if marker == "local ladder" and re.search(r"local ladder|H1[-–]H3|H2,\s*H3", text, re.I):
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
    print(f"  checked {len(check_files)} markdown files for internal #anchors")
    print(f"  checked Hybrid markers in {len(CONSISTENCY_FILES)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())