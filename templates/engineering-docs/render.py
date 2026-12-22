#!/usr/bin/env python3
"""Render one Markdown file or a directory of Markdown files as engineering PDFs."""
import argparse
import html
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def css_string(value):
    """Encode a plain text value as CSS, without allowing HTML or CSS injection."""
    value = ''.join(' ' if ord(c) < 32 or ord(c) == 127 else c for c in value)
    return json.dumps(value, ensure_ascii=False).replace('<', '\\003c ').replace('>', '\\003e ')


CHROME_CANDIDATES = ('google-chrome', 'chromium-browser', 'chromium')


def resolve_chrome(chrome):
    if chrome is not None:
        path = shutil.which(chrome)
        if not path:
            raise ValueError(f'Chrome 실행 파일을 찾을 수 없습니다: {chrome}. 실행 가능한 경로를 --chrome에 지정하세요.')
        return chrome, path
    for candidate in CHROME_CANDIDATES:
        path = shutil.which(candidate)
        if path:
            return candidate, path
    raise ValueError(
        'Chrome 실행 파일을 찾을 수 없습니다. 다음 후보 중 하나가 필요합니다: '
        + ', '.join(CHROME_CANDIDATES)
    )


def resolve_dependencies(chrome):
    paths = {}
    for program in ('pandoc', 'fc-match'):
        path = shutil.which(program)
        if not path:
            raise ValueError(f'프로그램을 찾을 수 없습니다: {program}')
        paths[program] = path
    chrome_name, chrome_path = resolve_chrome(chrome)
    paths[chrome_name] = chrome_path
    fonts = {}
    # Fontconfig can return Regular as a fallback for Bold within the same family.
    for key, style in [('__NANUM_REGULAR__', 'Regular'), ('__NANUM_BOLD__', 'Bold')]:
        pattern = f'NanumGothic:style={style}'
        match = subprocess.run(
            [paths['fc-match'], '-f', '%{family}\n%{file}\n%{style}', pattern],
            text=True, capture_output=True, check=True,
        ).stdout.splitlines()
        if (len(match) < 3 or 'NanumGothic' not in match[0].split(',')
                or not Path(match[1]).is_file() or style not in match[2].split(',')):
            raise ValueError(f'나눔고딕 글꼴 설치가 필요합니다: {pattern}')
        fonts[key] = Path(match[1]).resolve()
    match = subprocess.run([paths['fc-match'], '-f', '%{family}\n%{file}', 'JetBrains Mono:style=Regular'], text=True, capture_output=True, check=True).stdout.splitlines()
    if len(match) < 2 or 'JetBrains Mono' not in match[0] or not Path(match[1]).is_file():
        raise ValueError('JetBrains Mono 글꼴이 시스템에 없습니다. 설치한 뒤 다시 실행하세요.')
    mono = Path(match[1]).resolve()
    if not (HERE / 'style.css').is_file():
        raise ValueError('style.css를 찾을 수 없습니다')
    return paths, fonts, mono, chrome_path


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='Markdown file or directory')
    parser.add_argument('--output-dir', type=Path, help='Output PDF directory')
    parser.add_argument('--check', action='store_true', help='Check dependencies and exit')
    parser.add_argument('--project', default='SYSTEM', help='Project name in running header')
    parser.add_argument('--footer', default='SYSTEM / 기술문서', help='Bottom-left text')
    parser.add_argument('--category', help='Bottom-centre category (overrides Markdown comment)')
    parser.add_argument('--chrome', default=None, help='Chrome executable (auto-detected if omitted)')
    parser.add_argument('--no-sandbox', action='store_true', help='Disable Chrome sandbox for trusted input only')
    args = parser.parse_args()
    if not args.check and (args.input is None or args.output_dir is None):
        parser.error('--input 및 --output-dir이 필요합니다')
    return parser, args


def main():
    parser, args = parse_args()
    try:
        paths, fonts, mono, chrome_path = resolve_dependencies(args.chrome)
    except (ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    if args.check:
        for name, path in paths.items():
            print(f'{name}: {path}')
        for name, path in fonts.items():
            print(f'{name}: {path}')
        print(f'JetBrains Mono: {mono}')
        print('의존성 확인 완료. Chrome 실행 및 PDF 시각 품질은 별도 확인이 필요합니다.')
        return

    inputs = sorted(args.input.glob('*.md')) if args.input.is_dir() else [args.input]
    if not inputs or any(not p.is_file() or p.suffix.lower() != '.md' for p in inputs):
        parser.error('Markdown 파일을 찾을 수 없습니다')
    outputs = [args.output_dir / (p.stem + '.pdf') for p in inputs]
    existing = [str(p) for p in outputs if p.exists()]
    if existing:
        parser.error('출력 파일이 이미 있습니다: ' + ', '.join(existing))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    css = (HERE / 'style.css').read_text(encoding='utf-8')
    for placeholder, path in fonts.items():
        css = css.replace(placeholder, path.as_uri())
    css = css.replace('__JETBRAINS_MONO__', mono.as_uri())
    for md, output in zip(inputs, outputs):
        markdown = md.read_text(encoding='utf-8')
        category = md.stem
        if markdown.startswith('<!-- category:'):
            if '-->' not in markdown:
                parser.error(f'category 주석을 닫아야 합니다: {md}')
            first, markdown = markdown.split('-->', 1)
            category = first.removeprefix('<!-- category:').strip()
        if args.category is not None:
            category = args.category
        fragment = subprocess.run([paths['pandoc'], '--from=markdown-implicit_figures', '--to=html5', '--wrap=none', '--no-highlight'], input=markdown, text=True, capture_output=True, check=True).stdout
        variables = f'--doc-category:{css_string(category)};--doc-project:{css_string(args.project)};--doc-footer:{css_string(args.footer)};'
        base = html.escape(md.resolve().parent.as_uri() + '/', quote=True)
        doc = f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><base href="{base}"><style>{css}\n:root {{{variables}}}</style></head><body>{fragment}</body></html>'
        with tempfile.TemporaryDirectory(prefix='engineering-pdf-') as tmp:
            page, pdf = Path(tmp) / 'document.html', Path(tmp) / 'document.pdf'
            page.write_text(doc, encoding='utf-8')
            command = [chrome_path, '--headless', '--disable-gpu', '--disable-dev-shm-usage', '--allow-file-access-from-files', '--no-pdf-header-footer', f'--user-data-dir={tmp}/profile', f'--print-to-pdf={pdf}', page.as_uri()]
            if args.no_sandbox:
                command.insert(2, '--no-sandbox')
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=120)
            if result.returncode or not pdf.is_file() or not pdf.stat().st_size:
                raise RuntimeError(f'PDF 생성 실패 ({md}): {result.stderr}')
            # Exclusive creation prevents even concurrent processes from overwriting an existing file.
            with pdf.open('rb') as source, output.open('xb') as target:
                shutil.copyfileobj(source, target)
        print(output)


if __name__ == '__main__':
    try:
        main()
    except (OSError, subprocess.SubprocessError, RuntimeError, UnicodeError) as exc:
        print(f'오류: {exc}', file=sys.stderr)
        sys.exit(1)
