# 웹 문서 PDF 템플릿

웹페이지에서 추출하거나 번역한 Markdown을 리포트 형식 PDF로 조판한다. 기본 본문은 나눔고딕 12.5pt다. 이 프로그램은 웹페이지 추출이나 번역을 수행하지 않는다. 원문과 번역본 작성은 프로젝트 루트의 `AGENTS.md`와 `ai/web-page.md`에 따른다.

Pandoc, XeLaTeX, `extarticle`, ko.TeX, `xeCJK`, `setspace`, `xurl`, `listings`, `titlesec`, `xcolor`, fontconfig 및 `settings.json`의 글꼴이 필요하다. TeX 검색 경로는 실행 환경을 따른다. 임시 TeX 트리를 사용하는 경우 해당 환경에서 `TEXINPUTS`를 설정한다.

프로젝트 루트에서:

```bash
rtk proxy python3 templates/web/render.py --input 작업폴더/source.md --source-url 'https://example.com/article' --check
rtk proxy python3 templates/web/render.py --input 작업폴더/source.md --source-url 'https://example.com/article' --output 작업폴더/article.pdf
rtk proxy python3 templates/web/render.py --input 작업폴더/ko.md --source-url 'https://example.com/article' --output 작업폴더/article-ko.pdf
```

`--config`는 `settings.json`의 일부만 지정한 JSON을 받는다. `--output`을 생략하면 입력 파일과 같은 이름의 PDF가 생성된다. 기존 파일을 덮어쓰지 않는다. 이미지 상대 경로는 입력 Markdown의 디렉터리 기준이다. `--source-url`을 지정하면 PDF 첫 부분에 출처 링크를 표시한다. 본문에 이미 출처가 있다면 중복을 피하도록 하나만 사용한다.

기본 검사는 필요한 도구·글꼴·주요 패키지, 일부 Markdown 이미지 경로와 `$$` 수식 구분자만 확인한다. 참고식·HTML 이미지, 복잡한 Markdown과 수식의 정확성, 웹 원본과의 일치, PDF의 시각 품질은 직접 확인해야 한다. 긴 코드와 표, 특수 문자 및 복잡한 수식은 원본과 조판 결과를 비교해 조정한다.
