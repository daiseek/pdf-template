# 스킬 공통 규약

외부 저장소나 독립 작업 환경에서 PDF 생성 스킬을 호출할 때 적용하는 렌더러 CLI 규약, 기본 출력 위치 규칙과 검증된 실행 환경 기준을 정리한다.

## 1. 렌더러 3종 CLI 옵션 비교

`math-gtm`과 `web`은 단일 Markdown 파일을 입력받아 XeLaTeX로 조판하며 `--output` 생략 시 입력 파일 옆에 PDF를 생성한다. 반면 `engineering-docs`는 단일 파일 또는 디렉터리 일괄 변환을 지원하며 `--output-dir` 지정이 필수다.

| 비교 항목 | `math-gtm` (`assets/templates/math-gtm/render.py`) | `web` (`assets/templates/web/render.py`) | `engineering-docs` (`assets/templates/engineering-docs/render.py`) |
| --- | --- | --- | --- |
| 입력 지정 (`--input`) | 필수. 단일 `.md`/`.markdown` 파일 | 필수. 단일 `.md`/`.markdown` 파일 | 렌더링 시 필수(`--check` 시 생략 가능). 단일 `.md` 파일 또는 디렉터리 |
| 출력 지정 | `--output` 선택. 생략 시 입력 옆 `<stem>.pdf` (`--sample`이면 `<stem> sample.pdf`) | `--output` 선택. 생략 시 입력 옆 `<stem>.pdf` | `--output-dir` 필수. 입력 파일명 기준 `<stem>.pdf` 생성 |
| 의존성 검사 (`--check`) | `--input`과 함께 실행. 파일·이미지·`$$` 및 TeX·글꼴 검사 | `--input`과 함께 실행. 이미지·`$$` 및 TeX·글꼴 검사 | 단독 실행 가능. `pandoc`·Chrome·`fc-match` 및 나눔고딕·JetBrains Mono 검사 |
| 서식·메타데이터 옵션 | `--config`, `--running-head`, `--sample` | `--config`, `--source-url` | `--project`, `--footer`, `--category` |
| 브라우저·샌드박스 옵션 | 해당 없음 (Pandoc + XeLaTeX) | 해당 없음 (Pandoc + XeLaTeX) | `--chrome` (미지정 시 자동 탐색), `--no-sandbox` |
| 기존 파일 덮어쓰기 | 불가 (`xb` 모드, 존재 시 오류 종료) | 불가 (`xb` 모드, 존재 시 오류 종료) | 불가 (`xb` 모드, 존재 시 오류 종료) |

세 렌더러 모두 Markdown 내부의 상대 이미지 경로를 입력 Markdown 파일이 위치한 디렉터리 기준으로 해석하며, Pandoc의 `implicit_figures`를 비활성화(`-f markdown-implicit_figures`)해 자동 `Figure N:` 이중 캡션을 방지한다. `engineering-docs`의 `--chrome`은 기본값이 `None`이며, 값을 생략하면 `google-chrome`, `chromium-browser`, `chromium` 순서로 `shutil.which`를 실행해 처음 찾은 실행 파일을 사용한다. `--chrome`을 명시하면 해당 실행 파일만 검사한다.

## 2. 외부 저장소 호출 시 기본 출력 위치 규칙

- 사용자가 특정 파일 또는 디렉터리 경로를 명시하면 해당 위치를 최우선으로 따른다.
- 출력 위치를 지정하지 않으면 요청을 받은 기준 경로(외부 저장소의 프로젝트 루트 또는 현재 작업 디렉터리)에 산출물을 생성한다. 이 저장소 전용 경로(`output/technical/`, `output/web/`, `output/papers/`)를 외부 저장소에 임의로 강제하지 않는다.
- 웹 URL 작업에서 출력 위치를 지정하지 않으면 요청 기준 경로(프로젝트 루트/CWD) 아래 페이지별 하위 폴더(`<페이지-슬러그>/`)를 생성해 `source.md`, 필요 시 `ko.md`, `images/`와 PDF를 저장한다. 웹 URL 작업의 기본 PDF 파일명은 원문 `article.pdf`, 한국어 `article-ko.pdf`로 분리한다(사용자 `--output` 지정 시 우선).
- 원서·논문 PDF 작업에서 출력 위치를 지정하지 않으면 다음과 같이 작업별 하위 폴더에 격리한다(50쪽 초과 시 `checkpoint.md` 포함):
  - 논문 URL: 요청 기준 경로 아래 `<논문-슬러그>/`에 `original.pdf`, `source.md`, `ko.md`, `images/`, `ko.pdf`를 저장한다.
  - 로컬 PDF: 원본 PDF 파일 옆 `<PDF-파일명>/`에 원본 PDF를 보존한 채 `source.md`, `ko.md`, `images/`, `ko.pdf`를 저장한다.
- `math-gtm`과 `web`은 `--output`을 생략하면 입력 Markdown과 같은 디렉터리에 PDF를 생성하므로, 입력 파일과 다른 위치나 파일명(`article.pdf`, `article-ko.pdf`, `ko.pdf` 등)으로 저장해야 할 때만 `--output`을 지정한다.
- `engineering-docs`는 `--output-dir`을 생략할 수 없으므로, 출력 위치 미지정 요청에서는 작업 기준 디렉터리(또는 사용자가 지정한 산출물 폴더)를 `--output-dir`에 전달한다.
- 세 렌더러 모두 기존 PDF 파일을 덮어쓰지 않고 오류를 반환한다. 재실행이 필요하면 기존 파일을 보존하고 새 파일명이나 별도 출력 디렉터리를 사용한다.

## 3. 실측된 도구·글꼴 조합과 Chromium 실행 조건

### 3.1. 확인된 도구 및 글꼴 버전

Phase 0~3 검증 환경에서 확인한 도구와 글꼴 구성은 다음과 같다.

- Python: `3.10.12`
- Pandoc: `2.9.2.1`
- XeLaTeX: `XeTeX 3.141592653-2.6-0.999993 (TeX Live 2022/dev/Debian)`
- Poppler 유틸리티: `26.02.0` (`pdfinfo`, `pdftotext`, `pdftoppm`, `pdfimages`, `pdftohtml`, `pdfseparate`, `pdfunite`)
- PDF/이미지/OCR 보조 도구: `qpdf`, `pikepdf` `5.0.1+dfsg`, `Pillow` `9.0.1`, `lxml` `6.0.2`, `tesseract` `4.1.1` (`eng`, `kor`, `osd`)
- 글꼴(`fc-match` 확인 결과):
  - `math-gtm`: `TeX Gyre Pagella`, `Noto Serif CJK KR`, `Noto Sans CJK KR`
  - `web`: `NanumGothic`
  - `engineering-docs`: `NanumGothic` (Regular, Bold), `JetBrains Mono` (Regular)

### 3.2. 렌더러별 검증 결과 및 Chromium 제약 사항

- `web`과 `math-gtm`: `--check` 통과 및 한글 본문·인라인 수식·독립 수식·코드 블록을 포함한 1페이지 A4 PDF 렌더링 성공. `pdftotext`로 한글과 수식·코드 텍스트 추출 확인 완료.
- `engineering-docs`: `--chrome` 미지정 `--check` 실행 시 `chromium-browser`(`/usr/bin/chromium-browser`) 자동 탐색과 글꼴 검사 통과. 그러나 실제 1페이지 샘플 렌더링에서는 기본 실행과 `--no-sandbox` 실행 모두 `Command '/usr/bin/chromium-browser' requires the chromium snap to be installed. Please install it with: snap install chromium` 오류로 실패했다. 반면 비-스냅 바이너리인 `/opt/google/chrome/chrome`을 `--chrome`으로 지정해 검증한 결과, 호스트 환경에서는 `--no-sandbox` 없이 1페이지 샘플 PDF 생성 및 `pdftotext` 추출에 성공했으나 제한된 에이전트 샌드박스 환경에서는 기본 실행과 `--no-sandbox` 모두 `setsockopt` 권한 오류로 실패했다.
- 제약 조건:
  - `/usr/bin/chromium-browser`가 스냅 래퍼 스크립트(`/snap/bin/chromium` 존재 여부만 검사)인 환경에서는 `shutil.which` 기반의 `--check`가 통과하더라도 실제 헤드리스 PDF 인쇄가 실패할 수 있다. 따라서 실행 가능한 비-스냅 Chrome/Chromium 바이너리 구동을 별도로 확인해야 한다.
  - 컨테이너나 제한된 샌드박스 환경에서 Chromium 실행 시 커널 네임스페이스·소켓 권한 제한(`setsockopt` 등)으로 기본 실행(및 `--no-sandbox`)이 실패할 수 있다. 에이전트 샌드박스에서 `setsockopt` 등으로 막히면 사용자에게 호스트(샌드박스 밖) 실행 승인을 요청한다. `--no-sandbox` 옵션은 실행 환경에서 샌드박스 사용이 불가능하고 입력 Markdown과 로컬 파일이 신뢰할 수 있는 경우에만 제한적으로 사용한다.
