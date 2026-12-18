# 모던 에디토리얼 기술문서 PDF

Markdown을 Pandoc과 Google Chrome의 인쇄 엔진으로 A4 PDF로 변환한다. 나눔고딕 본문, JetBrains Mono 코드, 무채색 머리말·바닥글 및 라이트 코드 블록을 사용한다. `style.css`에서 서식을 변경할 수 있다.

## 자연어로 요청하기

Codex CLI 또는 Claude의 에이전트에게 입력 파일 또는 분석할 범위와 원하는 결과를 말한다.

```text
docs/api.md를 기술문서 양식의 PDF로 만들어줘.
이 프로젝트의 인증 흐름을 분석해서 설계 문서 PDF로 만들어줘.
src/api/의 엔드포인트를 확인하고 API 명세를 Markdown으로 작성해줘.
```

기존 Markdown을 PDF로 변환할 수도 있고, 지정한 자료를 토대로 새 문서 작성을 요청할 수도 있다. 필요한 경우 출력 경로와 문서 범위를 함께 지정한다.

## 준비

Python 3.9 이상, Pandoc, Google Chrome, fontconfig(`fc-match`), 나눔고딕 일반·굵은 글꼴 및 JetBrains Mono 일반 글꼴이 시스템에 설치되어 있어야 한다. 폰트는 저장소에 포함하지 않는다. 필요한 글꼴이 없다면 사용자에게 설치가 필요하다고 안내한다. JetBrains Mono는 [공식 사이트](https://www.jetbrains.com/lp/mono/)에서 받을 수 있다. Chrome의 CSS 페이지 여백 상자 지원이 필요하다.

## 직접 실행

프로젝트 루트에서 실행한다.

```bash
rtk proxy python3 templates/engineering-docs/render.py --check
rtk proxy python3 templates/engineering-docs/render.py --input my-documents/ --output-dir output/pdf/my-docs
rtk proxy python3 templates/engineering-docs/render.py --input my-document.md --output-dir output/pdf/my-docs
```

디렉터리를 입력하면 해당 디렉터리의 `.md` 파일을 이름순으로 각각 변환한다. 출력 파일이 이미 있으면 덮어쓰지 않고 중단한다. 상대 이미지 경로는 Markdown 파일의 위치를 기준으로 한다. Markdown 첫 줄에 `<!-- category: API 레퍼런스 -->`처럼 적으면 바닥글 가운데 분류명으로 사용하며, 생략하면 파일명을 사용한다. `--project`, `--footer`, `--category`로 머리말과 바닥글 문구를 지정할 수 있다. `--chrome`으로 Chrome 실행 파일을 지정한다.

기본적으로 Chrome 샌드박스를 사용한다. 실행 환경에서 샌드박스를 사용할 수 없을 때만 `--no-sandbox`를 명시하고, 이 경우 신뢰할 수 있는 Markdown과 로컬 파일만 처리한다. `--check`는 의존성 점검이며 실제 PDF의 표시 품질까지 보장하지 않는다.

긴 표·코드·이미지와 여러 페이지 문서는 실제 출력에서 잘림과 페이지 나눔을 검토한다.
