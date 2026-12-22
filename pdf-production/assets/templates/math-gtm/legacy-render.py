#!/usr/bin/env python3
"""Render the existing Korean chapter without changing its Markdown."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from string import Template
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CHAPTERS = {
    "03": ("03 환", r"제3장\quad 환"),
    "04": ("04 F[x]에서의 산술", r"제4장\quad $F[x]$에서의 산술"),
    "05": ("05 F[x]에서의 합동관계와 합동류 산술", r"제5장\quad $F[x]$에서의 합동"),
    "06": ("06 아이디얼과 몫환", r"제6장\quad 아이디얼과 몫환"),
    "11": ("11 체의 확장", r"제11장\quad 체의 확장"),
}
OUTPUT = ROOT / "references/Hungerford/Markdown PDF"

def latex_text(value):
    """Escape a plain-text running head before placing it in LaTeX."""
    replacements = {
        "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "#": r"\#",
        "$": r"\$", "%": r"\%", "&": r"\&", "_": r"\_",
        "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
    }
    return "".join(replacements.get(char, char) for char in value)


def main():
    # Generic documents use the shared renderer; retain historical chapter behavior.
    if "--input" in sys.argv[1:] or any(a.startswith("--input=") for a in sys.argv[1:]):
        os.execv(sys.executable, [sys.executable, str(HERE / "render.py"), *sys.argv[1:]])
    parser = argparse.ArgumentParser()
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument("--chapter", choices=CHAPTERS, help="Hungerford chapter number (default: 03)")
    source_group.add_argument("--input", type=Path, help="Korean Markdown input file")
    parser.add_argument("--output", type=Path, help="Output PDF path; defaults beside the input")
    parser.add_argument("--running-head", help="Plain-text running head; defaults to the input filename")
    parser.add_argument("--sample", action="store_true", help="Render the opening through a complete section boundary")
    parser.add_argument("--config", type=Path, default=HERE / "settings.json")
    args = parser.parse_args()
    settings = json.loads(args.config.read_text(encoding="utf-8"))
    chapter = args.chapter or (None if args.input else "03")
    if chapter:
        stem, settings["chapter_header"] = CHAPTERS[chapter]
        source_path = ROOT / "references/Hungerford" / (stem + ".md")
    else:
        source_path = args.input.expanduser().resolve()
        if source_path.suffix.lower() not in {".md", ".markdown"} or not source_path.is_file():
            parser.error("--input must name an existing Markdown file")
        stem = source_path.stem
        settings["chapter_header"] = latex_text(args.running_head or stem)
    if args.running_head and chapter:
        settings["chapter_header"] = latex_text(args.running_head)
    source = source_path.read_text(encoding="utf-8")
    # Chapter 6 starts with transcription metadata before its chapter heading.
    # Move only that metadata below the heading in the render copy so Pandoc's
    # book class does not leave it alone on a page before \chapter.
    if chapter == "06":
        intro, separator, remainder = source.partition("\n\n# CHAPTER 6 아이디얼과 몫환\n")
        if not separator or not intro.startswith("> 전사"):
            raise SystemExit("Chapter 6 metadata or heading changed; inspect before rendering.")
        source = "# CHAPTER 6 아이디얼과 몫환\n\n" + intro + "\n" + remainder
    if args.sample:
        marker = "\n### 예제 7\n" if chapter == "03" else None
        matches = list(re.finditer(r"(?m)^#{2,3} .+$", source))
        end = source.find(marker) if marker else next(
            (m.start() for m in matches if source.count("\n", 0, m.start()) >= 100), -1
        )
        if end >= 0:
            source = source[:end] + "\n"
        elif marker:
            raise SystemExit("Sample end marker not found; source was not modified.")
    if chapter == "04" and r"\begin{array}{rll}" in source:
        start = source.find("$$\n" + r"\begin{array}{rll}")
        end = source.find("\n$$", start + 3)
        if start < 0 or end < 0:
            raise SystemExit("Chapter 4 division display changed; inspect before rendering.")
        equation = source[start + 3:end]
        source = (source[:start] + "\n\\begin{center}\n"
                  + r"\resizebox{\linewidth}{!}{$\displaystyle " + equation
                  + "$}\n\\end{center}\n" + source[end + 3:])
    filename = stem + (" GTM 샘플.pdf" if args.sample else (".pdf" if chapter else " GTM.pdf"))
    output = args.output.expanduser().resolve() if args.output else (OUTPUT if chapter else source_path.parent) / filename
    if output.suffix.lower() != ".pdf":
        parser.error("--output must have a .pdf extension")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hungerford-gtm-") as directory:
        temp = Path(directory)
        markdown = temp / "chapter.md"
        markdown.write_text(source, encoding="utf-8")
        header = temp / "header.tex"
        header.write_text(Template((HERE / "header.tex").read_text(encoding="utf-8")).substitute(settings), encoding="utf-8")
        # Pandoc 2's unicode-math conflicts with this TeX Live version's
        # xetexko font switching. Keep its default math fonts and use
        # fontspec for the explicitly selected text fonts.
        template_text = subprocess.run(
            ["pandoc", "-D", "latex"], text=True, capture_output=True, check=True
        ).stdout
        if r"\usepackage{unicode-math}" not in template_text:
            raise SystemExit("Pandoc LaTeX template does not contain the expected font setup.")
        latex_template = temp / "pandoc.tex"
        latex_template.write_text(
            template_text.replace(r"\usepackage{unicode-math}", r"\usepackage{fontspec}"),
            encoding="utf-8",
        )
        geometry = ",".join(
            f"{key}={settings[name]}"
            for key, name in (("inner", "inner_margin"), ("outer", "outer_margin"),
                              ("top", "top_margin"), ("bottom", "bottom_margin"))
        )
        command = [
            "pandoc", str(markdown), "--pdf-engine=xelatex", "--template", str(latex_template),
            "-H", str(header),
            "--resource-path", str(source_path.parent),
            "-V", "documentclass=book", "-V", "classoption=twoside,openany",
            "-V", f"papersize={settings['paper']}", "-V", f"fontsize={settings['font_size']}",
            "-V", f"mainfont={settings['main_font']}", "-V", f"geometry={geometry}",
            "-o", str(output),
        ]
        subprocess.run(command, cwd=ROOT, env=os.environ.copy(), check=True)
    print(output)


if __name__ == "__main__":
    main()
