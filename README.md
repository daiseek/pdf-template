# PDF-Template

원서 혹은 웹페이지를 pdf로 만드는 간단 기능

</br>

웹 페이지 PDF 변환 결과
![웹 페이지 PDF 변환 결과 예시](attached/project_example2.png)

논문 한국어 번역 및 PDF 변환 결과
![원서 논문과 한국어 PDF 변환 결과 예시](attached/project_example.png)


## Notification

1. 웹 링크를 줄 때 **크롤링 제한이 있는 페이지**일 경우 만들 수 없습니다. 

2. Codex CLI 혹은 CLAUDE의 agent를 사용합니다. 


## Project Architecture

```text
pdf-template/
├── AGENTS.md              # 프로젝트 작업 지침
├── ai/                    # 추출·번역·조판 작업별 지침
│   ├── paper.md           # 논문 처리 지침
│   ├── pdf-extraction.md  # PDF 원문 및 그림 추출 지침
│   ├── pdf-typesetting.md # 수학 PDF 조판 지침
│   └── web-page.md        # 웹페이지 처리 지침
├── templates/             # Markdown → PDF 템플릿 및 렌더러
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
    C -- 예 --> D[원문을 en.md로 추출]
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
