#!/usr/bin/env python3
"""Render extracted web Markdown as an article PDF; extraction and translation are separate."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from string import Template
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent


def inspect(source, directory):
    warnings = []
    # Ignore fenced and inline code; this intentionally does not parse all Markdown.
    text = re.sub(r"(?ms)^\s*(`{3,}|~{3,}).*?^\s*\1\s*$", "", source)
    text = re.sub(r"`+[^`\n]*`+", "", text)
    if len(re.findall(r"(?<!\\)\$\$", text)) % 2:
        warnings.append("짝이 맞지 않는 $$ 수식 구분자")
    for match in re.finditer(r"!\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))", text):
        target = match.group(1) or match.group(2)
        parsed = urlsplit(target)
        if not parsed.scheme and not target.startswith("//") and not (directory / unquote(parsed.path)).is_file():
            warnings.append(f"이미지 파일 없음: {target}")
    return warnings


def check_dependencies(settings):
    errors = [f"실행 파일 없음: {name}" for name in ("pandoc", "xelatex", "kpsewhich", "fc-list") if not shutil.which(name)]
    if shutil.which("kpsewhich"):
        if subprocess.run(["kpsewhich", "extarticle.cls"], stdout=subprocess.DEVNULL).returncode:
            errors.append("TeX 클래스 없음: extarticle.cls")
        for package in ("kotex", "xetexko", "xeCJK", "setspace", "xurl", "listings", "titlesec", "xcolor"):
            if subprocess.run(["kpsewhich", package + ".sty"], stdout=subprocess.DEVNULL).returncode:
                errors.append(f"TeX 패키지 없음: {package}.sty")
    if shutil.which("fc-list"):
        fonts = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, check=True).stdout.casefold()
        for key in ("main_font", "korean_font", "korean_sans_font"):
            if settings[key].casefold() not in fonts:
                errors.append(f"글꼴 없음: {settings[key]}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="추출 또는 번역된 Markdown")
    parser.add_argument("--output", type=Path, help="출력 PDF 경로")
    parser.add_argument("--source-url", help="PDF에 표시할 원본 웹페이지 URL")
    parser.add_argument("--config", type=Path, help="기본 설정을 덮어쓸 JSON")
    parser.add_argument("--check", action="store_true", help="파일과 의존성만 확인")
    args = parser.parse_args()
    path = args.input.expanduser().resolve()
    if not path.is_file() or path.suffix.lower() not in (".md", ".markdown"):
        parser.error("--input에 존재하는 Markdown 파일을 지정하세요")
    if args.source_url:
        url = urlsplit(args.source_url)
        if url.scheme not in ("http", "https") or not url.netloc or re.search(r"[\s<>]", args.source_url):
            parser.error("--source-url은 공백이 없는 HTTP(S) URL이어야 합니다")
    try:
        settings = json.loads((HERE / "settings.json").read_text(encoding="utf-8"))
        if args.config:
            overrides = json.loads(args.config.read_text(encoding="utf-8"))
            if not isinstance(overrides, dict) or set(overrides) - set(settings):
                raise ValueError("설정은 알려진 키만 포함하는 JSON 객체여야 합니다")
            settings.update(overrides)
        source = path.read_text(encoding="utf-8")
        errors = inspect(source, path.parent) + check_dependencies(settings)
        if errors:
            for error in errors:
                print(f"검사 실패: {error}", file=sys.stderr)
            return 1
        if args.check:
            print("기본 검사 통과. 내용과 PDF 화면은 별도로 확인하세요.")
            return 0
        output = (args.output or path.with_suffix(".pdf")).expanduser().resolve()
        if output.suffix.lower() != ".pdf":
            parser.error("출력 파일 확장자는 .pdf여야 합니다")
        if output.exists():
            raise FileExistsError(f"출력 파일이 이미 존재합니다: {output}")
        with tempfile.TemporaryDirectory(prefix="web-pdf-") as tmp:
            temp = Path(tmp)
            markdown = temp / "source.md"
            # An autolink preserves URL punctuation without interpolating raw LaTeX.
            if args.source_url and re.match(r"^#\s+.+\n", source):
                title, rest = source.split("\n", 1)
                source = title + f"\n\n출처: <{args.source_url}>\n" + rest
            elif args.source_url:
                source = f"출처: <{args.source_url}>\n\n" + source
            markdown.write_text(source, encoding="utf-8")
            header = temp / "header.tex"
            header.write_text(Template((HERE / "header.tex").read_text(encoding="utf-8")).substitute(settings), encoding="utf-8")
            template_text = subprocess.run(["pandoc", "-D", "latex"], capture_output=True, text=True, check=True).stdout
            if r"\usepackage{unicode-math}" not in template_text:
                raise ValueError("지원하지 않는 Pandoc LaTeX 템플릿: unicode-math 설정을 찾을 수 없습니다")
            template = temp / "pandoc.tex"
            template.write_text(template_text.replace(r"\usepackage{unicode-math}", r"\usepackage{fontspec}"), encoding="utf-8")
            result = temp / "result.pdf"
            command = ["pandoc", str(markdown), "-f", "markdown-implicit_figures", "--pdf-engine=xelatex", "--template", str(template), "--listings",
                       "-H", str(header), "--resource-path", str(path.parent), "-V", "documentclass=extarticle",
                       "-V", f"papersize={settings['paper']}", "-V", "fontsize=12pt",
                       "-V", f"mainfont={settings['main_font']}", "-V", f"sansfont={settings['main_font']}", "-V", f"geometry=margin={settings['margin']}", "-o", str(result)]
            subprocess.run(command, cwd=path.parent, check=True)
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open("xb") as destination, result.open("rb") as rendered:
                shutil.copyfileobj(rendered, destination)
        print(output)
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(f"렌더링 실패: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
