# PDF-Template

원서·논문·웹페이지와 기술문서를 Markdown으로 정리하고 PDF로 만드는 에이전트 Skill

</br>

웹 페이지 PDF 변환 결과
![웹 페이지 PDF 변환 결과 예시](attached/project_example2.png)

논문 한국어 번역 및 PDF 변환 결과
![원서 논문과 한국어 PDF 변환 결과 예시](attached/project_example.png)


## Notification

1. 웹 링크를 줄 때 **크롤링 제한이 있는 페이지**일 경우 만들 수 없습니다. 

2. Codex CLI 혹은 CLAUDE의 agent를 사용합니다. 

3. 기술문서 PDF(`engineering-docs`)를 생성할 때는 Headless Chrome/Chromium을 사용하므로, 에이전트 샌드박스 환경의 권한 제한이 걸리는 경우 호스트(샌드박스 밖) 실행에 대한 **사용자 승인**이 필요할 수 있습니다.


## Project Architecture

```text
pdf-template/
├── AGENTS.md              # 프로젝트 작업 지침
├── ai/                    # 추출·번역·조판 작업별 지침
│   ├── engineering-docs.md # 기술문서 작성·검증 지침
│   ├── paper.md           # 논문 처리 지침
│   ├── pdf-extraction.md  # PDF 원문 및 그림 추출 지침
│   ├── pdf-typesetting.md # 수학 PDF 조판 지침
│   └── web-page.md        # 웹페이지 처리 지침
├── templates/             # Markdown → PDF 템플릿 및 렌더러
│   ├── engineering-docs/  # 기술문서 양식
│   ├── math-gtm/          # 수학 원서·논문용 GTM 양식
│   └── web/               # 웹 아티클 양식
├── output/                # 논문·기술문서·웹페이지 작업 산출물
│   ├── papers/
│   ├── technical/
│   └── web/
└── test/                  # 테스트용 PDF 및 작업 산출물
```

```mermaid
%%{init: {'themeVariables': {'fontSize': '8px'}, 'flowchart': {'useMaxWidth': false, 'nodeSpacing': 20, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart TD
    A[사용자 요청 접수] --> B[에이전트가 templates에서 알맞은 템플릿 설정]
    B --> C{한국어 PDF 요청?}
    C -- 예 --> D[원문을 source.md로 추출]
    D --> E[한국어로 번역하여 ko.md 생성]
    C -- 아니요 --> F[원문을 Markdown으로 추출]
    E --> G[Markdown을 PDF로 렌더링]
    F --> G
    G --> H[PDF 완성]
```


## How to use?

### 스킬 설치 및 갱신

Linux 또는 macOS에서 저장소를 내려받은 후 Bash와 Python 3으로 실행합니다.
설치할 에이전트를 지정하거나 스킬 디렉터리의 전체 경로를 직접 지정합니다.

```bash
./install.sh --target codex   # ${CODEX_HOME:-$HOME/.codex}/skills/pdf-production
./install.sh --target claude  # $HOME/.claude/skills/pdf-production
./install.sh --dest /path/to/skills/pdf-production
```

이미 설치된 경로는 덮어쓰지 않습니다. 에이전트가 스킬을 인식하지 못하면 세션을 다시 시작하세요.
PDF 생성에 필요한 Pandoc, TeX, 글꼴, Chrome 등은 작업 유형에 따라 다르며 자동 설치하지 않습니다.
설치된 스킬의 템플릿 README와 `--check` 명령으로 필요한 도구를 확인하세요.

갱신은 현재 저장소의 번들을 사용하며 `git pull`을 실행하지 않습니다. 먼저 저장소를 원하는 버전으로 갱신한 후 설치 때와 같은 대상을 지정합니다.

```bash
./update.sh --target codex
./update.sh --target claude
./update.sh --dest /path/to/skills/pdf-production
```

설치된 파일에 수정 또는 추가가 있으면 갱신을 중단합니다. 변경 사항을 확인한 뒤 `--force`를 지정하면 기존 설치 디렉터리를 같은 위치에 백업하고 갱신합니다. 설치 메타데이터가 없으면 자동 갱신하지 않습니다.

Codex CLI 혹은 CLAUDE의 agent에게 다음을 요청합니다. 

스킬을 설치했다면 요청에 `$pdf-production`을 붙여 호출할 수 있습니다.

1. 원서를 한국어 pdf로 만들고 싶은 경우

``` 
[원서 링크 혹은 원서 저장 위치]를 한국어 pdf로 만들어줘
```

```text
$pdf-production [원서 링크 혹은 원서 저장 위치]를 한국어 pdf로 만들어줘
```


2. 외국 논문을 한국어 pdf로 만들고 싶은 경우

```
[논문 링크] 해당 논문을 한국어 pdf로 만들어줘.
```

```text
$pdf-production [논문 링크] 해당 논문을 한국어 pdf로 만들어줘.
```

3. 웹 페이지를 pdf로 만들고 싶은 경우

[링크] 웹 페이지를 (한국어) pdf로 만들어줘.

```text
$pdf-production [링크] 웹 페이지를 한국어 pdf로 만들어줘.
```

- 영어로 된 페이지를 번역된 버전으로 만들고 싶을 경우 "한국어 pdf"를 만들어달라고 요청합니다.

4. 기존 기술문서를 PDF로 만들고 싶은 경우

```text
docs/api.md를 기술문서 양식의 PDF로 만들어줘.
```

```text
$pdf-production docs/api.md를 기술문서 양식의 PDF로 만들어줘.
```

5. 프로젝트 코드를 바탕으로 기술문서를 작성하고 싶은 경우

```text
이 프로젝트의 인증 흐름을 분석해서 설계 문서 PDF로 만들어줘.
src/api/의 엔드포인트를 확인하고 API 명세를 Markdown으로 작성해줘.
```

```text
$pdf-production 이 프로젝트의 인증 흐름을 분석해서 설계 문서 PDF로 만들어줘.
$pdf-production src/api/의 엔드포인트를 확인하고 API 명세를 Markdown으로 작성해줘.
```

PDF 변환만 요청하면 기존 문서를 바탕으로 조판하고, 분석·작성을 요청하면 지정한 자료를 확인해 문서를 작성합니다. 작업 범위, 포함할 내용, 출력 위치 또는 원하는 형식이 있으면 요청에 함께 적어 주세요. 예시와 직접 실행 방법은 [기술문서 템플릿 안내](templates/engineering-docs/README.md)를 참고하세요.

## 작업별 산출물과 기본 출력 위치

출력 파일이나 폴더를 지정하면 그 경로를 우선 사용합니다. 기본 위치는 이 저장소에서 작업할 때와 외부 프로젝트에서 `pdf-production` 스킬을 호출할 때가 다릅니다. 외부 프로젝트의 작업 기준 폴더는 요청을 받은 프로젝트 루트 또는 현재 작업 디렉터리입니다.

| 작업 | 산출물 | 이 저장소에서의 기본 위치 | 외부 프로젝트에서의 기본 위치 |
| --- | --- | --- | --- |
| 기존 Markdown → 기술문서 PDF (`engineering-docs`) | `<입력 파일명>.pdf` | `output/technical/` 아래 작업별 폴더 | 작업 기준 폴더 |
| 기존 Markdown → 웹·수학 양식 PDF (`web`, `math-gtm`) | `<입력 파일명>.pdf` | 입력 Markdown 옆 | 입력 Markdown 옆 |
| 웹페이지 → 원문 PDF | `source.md`, `images/`, `article.pdf` | `output/web/<페이지-슬러그>/` | 작업 기준 폴더 아래 `<페이지-슬러그>/` |
| 웹페이지 → 한국어 PDF | `source.md`, `ko.md`, `images/`, `article-ko.pdf` | `output/web/<페이지-슬러그>/` | 작업 기준 폴더 아래 `<페이지-슬러그>/` |
| 영어 논문 URL → 한국어 PDF | `original.pdf`, `source.md`, `ko.md`, `images/`, `ko.pdf` | `output/papers/<논문-슬러그>/` | 작업 기준 폴더 아래 `<논문-슬러그>/` |
| 로컬 영어 원서·논문 PDF → 한국어 PDF | `source.md`, `ko.md`, `images/`, `ko.pdf` | 입력 PDF 옆 `<PDF-확장자를 뺀 파일명>/` | 입력 PDF 옆 `<PDF-확장자를 뺀 파일명>/` |

`source.md`는 원문, `ko.md`는 한국어 번역본입니다. 작업에서 확보한 그림은 `images/`에 저장하고 Markdown에서 상대 경로로 연결합니다. 같은 이름의 산출물이 있으면 기존 파일을 보존하고 새 파일명이나 별도 폴더를 사용합니다.

렌더러를 직접 실행할 때 `engineering-docs`는 `--output-dir`이 필요합니다. `web`과 `math-gtm`은 `--output`으로 PDF 경로를 지정하며, 생략하면 입력 Markdown 옆에 저장합니다. [스킬 공통 규약](ai/skill-conventions.md)
