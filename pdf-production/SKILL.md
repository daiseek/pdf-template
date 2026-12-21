---
name: pdf-production
description: 기존 Markdown 문서 또는 웹페이지 URL을 목적에 맞는 A4 PDF(기술문서 engineering-docs, 웹 아티클 web, 수학 원서·논문 math-gtm)로 변환하고 의존성 점검 및 시각 품질 검증까지 수행한다. 기존 Markdown의 PDF 변환, 웹페이지 원문·한국어 PDF 생성, 또는 향후 논문 PDF 작업 흐름 분기가 필요할 때 사용한다.
---

# PDF Production

기존 Markdown 문서를 목적에 맞는 PDF로 조판하고 웹페이지를 원문·한국어 아티클 PDF로 추출·번역·조판한 뒤 텍스트·이미지·페이지 레이아웃까지 검증한다. 현재 지원 범위(v2)는 **기존 Markdown → PDF 변환(v1)**과 **웹페이지 → Markdown → PDF 변환(v2)**이며, 원서·논문 추출·번역(Phase 3)은 아래 분기표에 따라 확장 지침으로 연결한다.

## 1. 진입 원칙과 요청 분기

파일 경로나 URL을 단순히 언급한 것만으로는 작업을 시작하지 않는다. 먼저 사용자의 요청이 어떤 산출물을 원하는지 확인한다.

| 요청 유형 | 작업 흐름 및 참조 지침 | 완료 조건 및 종료 지점 |
| --- | --- | --- |
| **기존 Markdown → PDF** (v1 핵심) | 원문 내용·순서·표·코드·수식·링크·그림을 보존해 3종 템플릿 중 하나로 조판 | `--check`, PDF 생성, 텍스트 추출 및 시각 검증 완료 후 종료 |
| **Markdown 작성만 요청** | 근거 자료를 확인해 Markdown 문서를 작성 | Markdown 저장 후 **렌더러 미호출·PDF 미생성으로 종료** |
| **PDF 추출만 요청** | 인쇄 쪽수와 PDF 페이지 번호를 구분해 해당 범위 Markdown과 그림을 추출([references/pdf-extraction.md](references/pdf-extraction.md)) | 원본 대조 후 **렌더러 미호출·PDF 미생성으로 종료** |
| **웹페이지 → 원문 PDF** (v2) | [references/web-page.md](references/web-page.md) 및 [assets/templates/web/README.md](assets/templates/web/README.md) 참조. 비본문 제외·그림 확보 후 번역 없이 `web` 템플릿 조판 | `source.md`·`images/` 확보 후 `--source-url` 포함 `article.pdf` 생성·원본 대조·시각 검증 완료 후 종료 |
| **웹페이지 → 한국어 PDF** (v2) | [references/web-page.md](references/web-page.md) 및 [assets/templates/web/README.md](assets/templates/web/README.md) 참조. `source.md` 보존 후 한국어 `ko.md` 번역·`web` 템플릿 조판 | `source.md`·`ko.md`·`images/` 확보 후 `--source-url` 포함 `article-ko.pdf` 생성·원본 대조·시각 검증 완료 후 종료 |
| **영어 원서·논문 → 한국어 PDF** *(Phase 3 확장 예정)* | [references/paper.md](references/paper.md), [references/pdf-extraction.md](references/pdf-extraction.md), [references/pdf-typesetting.md](references/pdf-typesetting.md) 참조 | 원문 `source.md`·그림 추출, `ko.md` 번역 후 `math-gtm`으로 `ko.pdf` 생성·검증 |

- **원본 화면 PDF 캡처 분기**: 웹페이지의 원문/한국어 아티클 조판과 별개로, 웹 브라우저 화면 그대로의 PDF 캡처는 사용자가 명시적으로 요청한 경우에만 별도로 생성한다.

## 2. 템플릿 3종 선택 기준

사용자가 특정 서식을 지정하면 그 요청을 최우선으로 따른다. 서식이 생략된 기존 Markdown은 아래 기준으로 선택한다.

| 템플릿 | 기본 적용 대상 | 수식·환경 제약 | 렌더러 및 상세 문서 |
| --- | --- | --- | --- |
| **`engineering-docs`** | 서식 미지정 일반 기술문서(API 명세, 설계 문서, 가이드, 보고서) 기본값 | Pandoc HTML5 기본 변환을 사용하므로 `\sum`, `\frac` 같은 복잡한 LaTeX 수식이 원문 TeX로 출력됨. Headless Chrome 실행 필요 | [render.py](assets/templates/engineering-docs/render.py) · [README](assets/templates/engineering-docs/README.md) · [지침](references/engineering-docs.md) |
| **`web`** | 웹 아티클·리포트 형식, 단일 단 읽기형 문서, 나눔고딕 12.5pt + 수식 혼합 문서 | XeLaTeX 기반. 수식·한글·장문 표·코드 지원. Chrome 없이 실행 가능 | [render.py](assets/templates/web/render.py) · [README](assets/templates/web/README.md) · [지침](references/web-page.md) |
| **`math-gtm`** | 수학 교재·논문·명조체 중심 학술 문서, 수식 비중이 높은 문서 | XeLaTeX + `amsmath`/`amssymb` 기반. 양면(`twoside`) 고전 수학 서적 스타일 | [render.py](assets/templates/math-gtm/render.py) · [README](assets/templates/math-gtm/README.md) · [지침](references/pdf-typesetting.md) |

- **수식 중심 문서 예외 규칙**: `engineering-docs` 요청이더라도 문서에 복잡한 LaTeX 수식이 많거나 Headless Chrome 인쇄가 불가능한 환경이면 `web` 또는 `math-gtm` 선택을 우선 검토한다.

## 3. 출력 경로 우선순위와 파일 보존 규약

1. **사용자 지정 경로 최우선**: 사용자가 출력 파일(`--output`)이나 출력 디렉터리(`--output-dir`)를 명시하면 그 경로를 사용한다.
2. **외부 저장소·일반 호출 기본값(기준 경로/CWD)**: 출력 위치를 지정하지 않으면 요청을 받은 기준 경로(프로젝트 루트 또는 현재 작업 디렉터리)에 산출물을 생성한다.
   - 기존 Markdown (`web`·`math-gtm`): `--output`을 생략하면 입력 Markdown과 같은 디렉터리에 `<stem>.pdf`를 생성한다. 다른 위치나 파일명으로 저장해야 할 때만 `--output`을 지정한다.
   - 웹페이지 URL (`web`): 요청 기준 경로(CWD) 아래 페이지별 하위 폴더(`<페이지-슬러그>/`)를 생성해 `source.md`, 필요 시 `ko.md`, `images/`와 PDF를 저장한다. 기본 PDF 파일명은 원문 `article.pdf`, 한국어 `article-ko.pdf`로 분리한다.
   - `engineering-docs`: `--output-dir` 생략이 불가능하므로 출력 위치 미지정 시 현재 작업 기준 디렉터리(예: `.`)를 `--output-dir`에 전달한다.
3. **원본 저장소 내부 기본값**: [references/engineering-docs.md](references/engineering-docs.md)(`output/technical/`), [references/web-page.md](references/web-page.md)(`output/web/`), [references/paper.md](references/paper.md)(`output/papers/`)의 기본 경로는 원본 저장소 내부 작업 전용이며 외부 저장소에 강제하지 않는다.
4. **`references/` 경로 혼동 방지**: [references/pdf-extraction.md](references/pdf-extraction.md)의 `references/{책이름}/` 표기는 과거 저장소 기준 출력 경로다. 스킬 패키지 내부 `references/` 디렉터리에 사용자 산출물을 저장하지 않는다.
5. **덮어쓰기 금지 및 이미지 경로**: 세 렌더러 모두 기존 PDF가 존재하면 덮어쓰지 않고 오류로 종료한다. 재실행 시 새 파일명이나 별도 출력 디렉터리를 사용한다. Markdown 내부의 상대 이미지 경로는 입력 Markdown 파일이 위치한 디렉터리 기준으로 해석된다.

## 4. 실행 절차와 Chrome 실행 조건

모든 명령은 이 `SKILL.md`가 위치한 스킬 설치 디렉터리 기준 상대 경로와 `python3`로 실행한다. CLI 옵션 상세 비교는 [references/skill-conventions.md](references/skill-conventions.md)를 확인한다.

### 4.1. 의존성 검사 (`--check`)

```bash
# engineering-docs
python3 assets/templates/engineering-docs/render.py --check

# web
python3 assets/templates/web/render.py --input docs/sample.md --check

# math-gtm
python3 assets/templates/math-gtm/render.py --input docs/sample.md --check
```

### 4.2. PDF 렌더링

```bash
# engineering-docs (출력 디렉터리 필수)
python3 assets/templates/engineering-docs/render.py --input docs/sample.md --output-dir .

# web (--output 생략 시 docs/sample.pdf 생성)
python3 assets/templates/web/render.py --input docs/sample.md --output out/article.pdf

# math-gtm (--output 생략 시 docs/sample.pdf 생성)
python3 assets/templates/math-gtm/render.py --input docs/sample.md --output out/book.pdf --running-head "문서 제목"
```

### 4.3. `engineering-docs` Chromium 실행 제약 대응

- `/usr/bin/chromium-browser`가 스냅 래퍼 스크립트인 환경에서는 `shutil.which` 기반 `--check`가 통과하더라도 실제 헤드리스 PDF 인쇄가 실패할 수 있다. 비-스냅 Chrome/Chromium 바이너리(예: `--chrome /opt/google/chrome/chrome`) 존재 여부를 확인한다.
- 격리된 샌드박스 환경에서 Chromium 실행 시 `setsockopt` 등 커널 권한 오류로 실패하면 **임의로 우회하지 말고 사용자에게 호스트(샌드박스 밖) 실행 승인을 요청한 뒤 비-스냅 Chrome 경로로 실행**한다. `--no-sandbox`는 샌드박스 사용이 불가능하고 신뢰할 수 있는 입력일 때만 제한적으로 사용한다.

### 4.4. 웹페이지 추출·번역·조판 절차 (v2)

1. **접근 확인 및 예외 보고**: 실제 웹페이지를 직접 조회해 제목, 출처 URL, 작성자·날짜와 처리 범위를 확인한다. 웹 검색 요약만으로 본문 추출을 대체하지 않고, 실제 HTML 페이지에서 원문 전체(`source.md`)와 본문 이미지(`images/`)를 먼저 확보한다. 접근 제한, 로그인, 유료 장벽, 봇 차단(CAPTCHA), 동적 렌더링(JS 필수)이나 누락된 자료는 우회·추측하지 않고 위치와 원인을 사실대로 보고한다.
2. **본문 추출 및 이미지 확보**: 탐색 메뉴, 사이드바, 광고 등 비본문 요소를 제외하고 본문 순서·제목·문단·목록·인용·표·코드·수식·링크·그림과 캡션을 보존해 `source.md`에 저장한다. 이미지는 작업 디렉터리의 `images/`에 내려받아 상대 경로로 연결하며, XeLaTeX 비지원 포맷 중 **WebP는 Python `Pillow`(`PIL`)**, **SVG는 비-스냅 Chrome/Chromium headless(`--screenshot`, `--force-device-scale-factor=2`, `viewBox`/`width`/`height` 기준 `--window-size` 지정; 샌드박스 차단 시 호스트 승인 요청; 미설치 시 `rsvg-convert` → `cairosvg` → `convert` 순 폴백)**로 PNG 변환 후 반드시 육안 확인한다. 확보 실패·글자 누락 이미지는 위치와 이유를 기록한다.
3. **번역 원칙 (`ko.md`)**: 한국어 요청 시 원문 `source.md`를 보존하고 `ko.md`를 별도 작성한다. 요약·생략 없이 전 본문을 번역하되 이미 한국어인 부분, 코드 블록 내용, 수식(`$...$`/`$$...$$`), 고유명사와 기술 명칭은 유지한다. 기존 문서 PDF 변환과 웹페이지 원문 추출·한국어 번역은 원문 보존 작업이므로 다른 문서 작성·윤문 스킬(예: `ai-writing`)을 임의로 적용해 본문을 요약하거나 재구성하지 않는다.
4. **`--source-url` 중복 방지 및 렌더링**: `assets/templates/web/render.py`는 `--source-url`을 첫 번째 `# 제목` 아래에 자동 삽입하므로 Markdown 본문에 `출처:` 줄을 중복 기재하지 않는다. `--check` 통과 후 원문은 `--output .../article.pdf`, 한국어 번역본은 `--output .../article-ko.pdf`로 조판한다. 상세 기준은 [references/web-page.md](references/web-page.md)를 따른다.

## 5. 시각 품질 검증과 완료 보고

PDF 생성 후 아래 항목을 확인하고 이상이 없을 때 완료로 보고한다.

1. **메타데이터 및 텍스트 추출 확인**:
   - `pdfinfo <출력.pdf>`: 페이지 수와 A4 용지 규격 확인.
   - `pdftotext <출력.pdf> -`: 한글, 수식, 코드 텍스트가 깨지지 않고 추출되는지 확인. 웹페이지 작업은 제목과 출처 URL이 상단에 1회만 표시되는지도 확인한다.
2. **시각 품질 점검**:
   - `pdftoppm -png -r 150 <출력.pdf> <미리보기_접두사>`로 페이지 이미지를 생성해 첫 페이지, 마지막 페이지, 이미지 표시, 긴 표·멀티페이지 코드·수식의 쪽 나눔과 잘림·겹침 여부를 확인한다.
3. **원본 대조 및 최종 보고**:
   - 웹페이지 작업은 원본 웹페이지와 `source.md`·`ko.md`를 대조해 본문 누락 여부와 번역 일관성을 확인한다.
   - 생성된 PDF 경로, 선택한 템플릿과 근거, `--check` 및 텍스트·시각 검증 범위, 확인한 한계(예: `engineering-docs` 수식 제약, 확보 실패 이미지, 미확인 페이지 등)를 사실대로 보고한다.
