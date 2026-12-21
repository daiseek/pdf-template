#!/usr/bin/env python3
"""Render a Markdown document using the shared mathematics-book style."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from string import Template
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
STYLE = HERE


def latex_text(value):
    replacements = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}",
                    "#": r"\#", "$": r"\$", "%": r"\%", "&": r"\&",
                    "_": r"\_", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}
    return "".join(replacements.get(c, c) for c in value)


def load_settings(config):
    settings = json.loads((STYLE / "settings.json").read_text(encoding="utf-8"))
    settings.update({"packages": [], "latex_preamble": "", "running_head": ""})
    if config:
        override = json.loads(config.read_text(encoding="utf-8"))
        unknown = set(override) - set(settings)
        if unknown:
            raise ValueError(f"Unknown settings: {', '.join(sorted(unknown))}")
        settings.update(override)
    if not isinstance(settings["packages"], list) or not all(
        isinstance(p, str) and re.fullmatch(r"[A-Za-z0-9_-]+", p) for p in settings["packages"]
    ):
        raise ValueError("packages must be a list of LaTeX package names")
    if not isinstance(settings["latex_preamble"], str) or not isinstance(settings["running_head"], str):
        raise ValueError("latex_preamble and running_head must be strings")
    return settings


OPTIONAL_MATH_PACKAGES = (
    ("esint", ("fint", "sqint", "ointclockwise", "ointctrclockwise", "varointclockwise", "varointctrclockwise", "oiint", "oiiint", "landupint", "landdownint")),
    ("bm", ("bm",)),
    ("mathrsfs", ("mathscr",)),
    ("cancel", ("cancel", "bcancel", "xcancel", "cancelto")),
    ("mathtools", ("coloneqq", "eqqcolon", "coloneq", "eqcolon", "dcases", "DeclarePairedDelimiter", "shortintertext", "mathclap", "mathllap", "mathrlap")),
)


def strip_code(source):
    """Remove fenced and inline code spans before scanning Markdown."""
    without_code = re.sub(r"(?ms)^\s*(`{3,}|~{3,}).*?^\s*\1\s*$", "", source)
    return re.sub(r"`+[^`\n]*`+", "", without_code)


def detect_math_packages(source):
    """Return optional LaTeX math packages required by macros used outside code."""
    text = strip_code(source)
    detected = []
    for package, macros in OPTIONAL_MATH_PACKAGES:
        pattern = r"\\(?:" + "|".join(macros) + r")(?![A-Za-z])"
        if re.search(pattern, text):
            detected.append(package)
    return detected


def inspect_markdown(source, directory):
    """Return actionable warnings; this is not a Markdown or LaTeX parser."""
    warnings = []
    without_code = strip_code(source)
    displays = re.findall(r"(?<!\\)\$\$", without_code)
    if len(displays) % 2:
        warnings.append("Unpaired $$ display-math delimiter; inspect the Markdown.")
    for match in re.finditer(r"!\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))", without_code):
        target = match.group(1) or match.group(2)
        parsed = urlsplit(target)
        if parsed.scheme or target.startswith("//"):
            continue
        path = directory / unquote(parsed.path)
        if not path.is_file():
            line = without_code.count("\n", 0, match.start()) + 1
            warnings.append(f"Missing image near line {line}: {target}")
    return warnings


def dependency_errors(settings):
    errors = []
    for name in ("pandoc", "xelatex", "kpsewhich", "fc-match"):
        if not shutil.which(name):
            errors.append(f"Missing executable: {name}")
    if shutil.which("kpsewhich"):
        for package in ["kotex", "xetexko", "xeCJK", "setspace", "titlesec", "fancyhdr", "etoolbox", "amsmath", "amssymb", *settings["packages"]]:
            if subprocess.run(["kpsewhich", package + ".sty"], stdout=subprocess.DEVNULL).returncode:
                errors.append(f"Missing TeX package: {package}.sty")
    if shutil.which("fc-list"):
        fonts = subprocess.run(["fc-list", ":", "family"], text=True, capture_output=True, check=True).stdout.casefold()
        for key in ("main_font", "korean_font", "korean_sans_font"):
            if str(settings[key]).casefold() not in fonts:
                errors.append(f"Font not found: {settings[key]} ({key})")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--config", type=Path, help="JSON settings overriding the defaults")
    parser.add_argument("--running-head", help="Plain-text running head")
    parser.add_argument("--sample", action="store_true", help="Render through a section boundary after line 100")
    parser.add_argument("--check", action="store_true", help="Check input and dependencies without rendering")
    args = parser.parse_args()
    source_path = args.input.expanduser().resolve()
    if not source_path.is_file() or source_path.suffix.lower() not in {".md", ".markdown"}:
        parser.error("--input must name an existing Markdown file")
    try:
        settings = load_settings(args.config)
        source = source_path.read_text(encoding="utf-8")
        for package in detect_math_packages(source):
            if package not in settings["packages"]:
                settings["packages"].append(package)
        warnings = inspect_markdown(source, source_path.parent)
        errors = dependency_errors(settings)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    for warning in warnings:
        print(f"Warning: {warning}", file=sys.stderr)
    for error in errors:
        print(f"Error: {error}", file=sys.stderr)
    if errors or warnings:
        return 1
    if args.check:
        print("Input and dependency checks passed. Visual and mathematical review is still required.")
        return 0
    if args.sample:
        matches = re.finditer(r"(?m)^#{2,3} .+$", source)
        end = next((m.start() for m in matches if source.count("\n", 0, m.start()) >= 100), None)
        if end is not None:
            source = source[:end] + "\n"
        else:
            print("Warning: no sample boundary found; rendering the whole document.", file=sys.stderr)
    output = (args.output or source_path.with_name(source_path.stem + (" sample.pdf" if args.sample else ".pdf"))).expanduser().resolve()
    if output.suffix.lower() != ".pdf":
        parser.error("--output must have a .pdf extension")
    if output.exists():
        parser.exit(2, f"Error: output already exists: {output}; choose a different --output.\n")
    settings["chapter_header"] = latex_text(args.running_head or settings["running_head"] or source_path.stem)
    try:
        with tempfile.TemporaryDirectory(prefix="math-pdf-") as directory:
            temp = Path(directory)
            markdown = temp / "source.md"
            markdown.write_text(source, encoding="utf-8")
            header = temp / "header.tex"
            header.write_text(Template((STYLE / "header.tex").read_text(encoding="utf-8")).substitute(settings)
                              + "\n" + "\n".join(r"\usepackage{" + p + "}" for p in settings["packages"])
                              + "\n" + settings["latex_preamble"] + "\n", encoding="utf-8")
            template_text = subprocess.run(["pandoc", "-D", "latex"], text=True, capture_output=True, check=True).stdout
            if r"\usepackage{unicode-math}" not in template_text:
                raise ValueError("Pandoc template font setup differs from the expected unicode-math setup")
            template = temp / "pandoc.tex"
            template.write_text(template_text.replace(r"\usepackage{unicode-math}", r"\usepackage{fontspec}"), encoding="utf-8")
            geometry = ",".join(f"{k}={settings[n]}" for k, n in (("inner", "inner_margin"), ("outer", "outer_margin"), ("top", "top_margin"), ("bottom", "bottom_margin")))
            rendered = temp / "output.pdf"
            command = ["pandoc", str(markdown), "-f", "markdown-implicit_figures", "--pdf-engine=xelatex", "--template", str(template), "-H", str(header),
                       "--resource-path", str(source_path.parent), "-V", "documentclass=book", "-V", "classoption=twoside,openany",
                       "-V", f"papersize={settings['paper']}", "-V", f"fontsize={settings['font_size']}",
                       "-V", f"mainfont={settings['main_font']}", "-V", f"geometry={geometry}", "-o", str(rendered)]
            subprocess.run(command, cwd=source_path.parent, env=os.environ.copy(), check=True)
            output.parent.mkdir(parents=True, exist_ok=True)
            # Exclusive creation prevents accidental replacement of a user file.
            with output.open("xb") as destination, rendered.open("rb") as result:
                shutil.copyfileobj(result, destination)
    except (OSError, ValueError, subprocess.CalledProcessError, KeyError) as exc:
        print(f"Rendering failed: {exc}", file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
