#!/usr/bin/env python3
"""Build and validate the pdf-production skill bundle from ai/ and templates/."""
import argparse
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
AI_DIR = ROOT / "ai"
TEMPLATES_DIR = ROOT / "templates"
SKILL_DIR = ROOT / "pdf-production"
REFERENCES_DIR = SKILL_DIR / "references"
ASSETS_TEMPLATES_DIR = SKILL_DIR / "assets" / "templates"
TEMPLATE_NAMES = ("engineering-docs", "math-gtm", "web")
EXCLUDED_NAMES = {"__pycache__", "examples", "fonts"}
FORBIDDEN_PATTERNS = ("/home/", "RTK.md", "../templates/")


def rewrite_ai_markdown(text: str) -> str:
    """Rewrite repository template paths in ai/*.md for pdf-production/references/."""
    # Single-pass replacement avoids turning '../templates/' into '../assets/assets/templates/'.
    return re.sub(
        r"(?<!assets/)(?<![\w/])(\.\./)?templates/",
        lambda m: f"{m.group(1) or ''}assets/templates/",
        text,
    )


def rewrite_template_markdown(text: str) -> str:
    """Rewrite repository-root links inside template Markdown files for the skill bundle."""
    text = text.replace("../../ai/", "../../../references/")
    text = text.replace("[프로젝트 지침](../../AGENTS.md)", "프로젝트 지침")
    return text


def should_ignore(name: str) -> bool:
    """Return True if a file or directory name should be excluded from the bundle."""
    return name in EXCLUDED_NAMES or name.endswith(".pyc")


def copy_template_dir(src_dir: Path, dst_dir: Path) -> int:
    """Copy one template directory to assets/templates/, rewriting Markdown links."""
    copied = 0
    for item in sorted(src_dir.rglob("*")):
        rel = item.relative_to(src_dir)
        if any(should_ignore(part) for part in rel.parts):
            continue
        target = dst_dir / rel
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if item.suffix.lower() == ".md":
            content = rewrite_template_markdown(item.read_text(encoding="utf-8"))
            target.write_text(content, encoding="utf-8")
        else:
            shutil.copy2(item, target)
        copied += 1
    return copied


def build_bundle() -> tuple[int, int]:
    """Sync ai/*.md and templates/ into pdf-production/ while preserving SKILL.md."""
    if not AI_DIR.is_dir():
        raise FileNotFoundError(f"Source directory not found: {AI_DIR}")
    SKILL_DIR.mkdir(parents=True, exist_ok=True)

    if REFERENCES_DIR.exists():
        shutil.rmtree(REFERENCES_DIR)
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)

    ref_count = 0
    for md_path in sorted(AI_DIR.glob("*.md")):
        rewritten = rewrite_ai_markdown(md_path.read_text(encoding="utf-8"))
        (REFERENCES_DIR / md_path.name).write_text(rewritten, encoding="utf-8")
        ref_count += 1

    if ASSETS_TEMPLATES_DIR.exists():
        shutil.rmtree(ASSETS_TEMPLATES_DIR)
    ASSETS_TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

    asset_count = 0
    for name in TEMPLATE_NAMES:
        src = TEMPLATES_DIR / name
        if not src.is_dir():
            raise FileNotFoundError(f"Template directory not found: {src}")
        asset_count += copy_template_dir(src, ASSETS_TEMPLATES_DIR / name)

    return ref_count, asset_count


def strip_code(markdown: str) -> str:
    """Remove fenced and inline code spans before scanning Markdown links."""
    text = re.sub(r"(?ms)^\s*(`{3,}|~{3,}).*?^\s*\1\s*$", "", markdown)
    return re.sub(r"`+[^`\n]*`+", "", text)


def validate_markdown_file(md_path: Path, skill_root: Path) -> list[str]:
    """Validate one Markdown file inside pdf-production/ for forbidden paths and broken links."""
    errors = []
    rel_file = md_path.relative_to(skill_root)
    text = md_path.read_text(encoding="utf-8")

    for pattern in FORBIDDEN_PATTERNS:
        if pattern in text:
            errors.append(f"{rel_file}: forbidden pattern found: {pattern}")

    for match in re.finditer(r"!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))", strip_code(text)):
        raw_target = match.group(1) or match.group(2)
        parsed = urlsplit(raw_target)
        if parsed.scheme or raw_target.startswith("//") or not parsed.path:
            continue
        target_path = (md_path.parent / unquote(parsed.path)).resolve()
        try:
            target_path.relative_to(skill_root)
        except ValueError:
            errors.append(f"{rel_file}: relative link escapes skill bundle: {raw_target}")
            continue
        if not target_path.exists():
            errors.append(f"{rel_file}: broken relative link: {raw_target}")

    return errors


def check_bundle() -> list[str]:
    """Verify pdf-production/ structure, excluded artifacts, paths, and relative links."""
    errors = []
    skill_root = SKILL_DIR.resolve()
    if not skill_root.is_dir():
        return [f"Skill directory does not exist: {SKILL_DIR}"]
    if not REFERENCES_DIR.is_dir():
        errors.append(f"Missing references directory: {REFERENCES_DIR}")
    for name in TEMPLATE_NAMES:
        if not (ASSETS_TEMPLATES_DIR / name).is_dir():
            errors.append(f"Missing template assets directory: {ASSETS_TEMPLATES_DIR / name}")

    for path in sorted(skill_root.rglob("*")):
        if path.name == "__pycache__" or path.suffix == ".pyc":
            errors.append(f"Forbidden cache artifact in bundle: {path.relative_to(skill_root)}")

    md_files = sorted(skill_root.rglob("*.md"))
    if not md_files:
        errors.append("No Markdown files found in pdf-production/")
    for md_path in md_files:
        errors.extend(validate_markdown_file(md_path, skill_root))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate pdf-production/ links and forbidden paths without modifying files",
    )
    args = parser.parse_args()

    if args.check:
        errors = check_bundle()
        if errors:
            for err in errors:
                print(f"CHECK FAIL: {err}", file=sys.stderr)
            return 1
        md_count = len(list(SKILL_DIR.rglob("*.md")))
        print(f"CHECK PASS: validated {md_count} Markdown files in {SKILL_DIR}")
        return 0

    try:
        ref_count, asset_count = build_bundle()
    except OSError as exc:
        print(f"BUILD FAIL: {exc}", file=sys.stderr)
        return 1

    skill_md_status = "preserved" if (SKILL_DIR / "SKILL.md").is_file() else "not present yet"
    print(
        f"BUILD PASS: copied {ref_count} reference docs and {asset_count} template files "
        f"to {SKILL_DIR} (SKILL.md: {skill_md_status})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
