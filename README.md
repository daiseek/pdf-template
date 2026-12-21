# PDF-Template

원서·논문·웹페이지와 기술문서를 Markdown으로 정리하고 PDF로 만드는 도구입니다.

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
├── output/                # 웹페이지 및 논문 작업 산출물
│   ├── papers/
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

Codex CLI 혹은 CLAUDE의 agent에게 다음을 요청합니다. 

1. 원서를 한국어 pdf로 만들고 싶은 경우

``` 
[원서 링크 혹은 원서 저장 위치]를 한국어 pdf로 만들어줘
```


2. 외국 논문을 한국어 pdf로 만들고 싶은 경우

```
[논문 링크] 해당 논문을 한국어 pdf로 만들어줘.
```

3. 웹 페이지를 pdf로 만들고 싶은 경우

[링크] 웹 페이지를 (한국어) pdf로 만들어줘.

- 영어로 된 페이지를 번역된 버전으로 만들고 싶을 경우 "한국어 pdf"를 만들어달라고 요청합니다.

4. 기존 기술문서를 PDF로 만들고 싶은 경우

```text
docs/api.md를 기술문서 양식의 PDF로 만들어줘.
```

5. 프로젝트 코드를 바탕으로 기술문서를 작성하고 싶은 경우

```text
이 프로젝트의 인증 흐름을 분석해서 설계 문서 PDF로 만들어줘.
src/api/의 엔드포인트를 확인하고 API 명세를 Markdown으로 작성해줘.
```

PDF 변환만 요청하면 기존 문서를 바탕으로 조판하고, 분석·작성을 요청하면 지정한 자료를 확인해 문서를 작성합니다. 작업 범위, 포함할 내용, 출력 위치 또는 원하는 형식이 있으면 요청에 함께 적어 주세요. 예시와 직접 실행 방법은 [기술문서 템플릿 안내](templates/engineering-docs/README.md)를 참고하세요.
