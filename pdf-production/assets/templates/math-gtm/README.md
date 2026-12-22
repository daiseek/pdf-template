# 수학 원서 PDF 템플릿

한국어 수학 Markdown을 고전적인 수학 서적 스타일로 조판한다. `settings.json`은 글꼴·여백·행간, `header.tex`는 LaTeX 서식, `render.py`는 범용 렌더러다. Springer 공식 템플릿이나 원본 판면의 복제본은 아니다.

Pandoc, XeLaTeX, ko.TeX, `xeCJK`, `setspace`, `titlesec`, `fancyhdr` 및 설정된 글꼴이 필요하다. 임시 TeX 경로는 계속 존재한다고 가정하지 않는다. 원문 추출과 번역은 [스킬 진입점](../../../SKILL.md) 및 [추출 지침](../../../references/pdf-extraction.md)을 따른다.

프로젝트 루트에서:

```bash
python3 assets/templates/math-gtm/render.py --input '경로/ko.md' --check
python3 assets/templates/math-gtm/render.py --input '경로/ko.md' --sample
python3 assets/templates/math-gtm/render.py --input '경로/ko.md' --output '경로/ko.pdf'
```

`--output`을 생략하면 입력 옆에 같은 이름의 PDF를 생성한다. 기존 출력은 덮어쓰지 않는다. `--config`로 `book.example.json`처럼 기본 설정의 일부를 덮어쓸 수 있고 `--running-head`로 머리말을 지정할 수 있다. `packages`는 추가 TeX 패키지 목록이며 `\fint`, `\bm`, `\mathscr`, `\cancel`, `\coloneqq` 등 대표 확장 수식 명령이 본문에 사용된 경우에는 해당 패키지(`esint`, `bm`, `mathrsfs`, `cancel`, `mathtools`)를 자동 감지해 로드·점검한다. `latex_preamble`은 신뢰할 수 있는 LaTeX만 넣는다. 이미지 상대 경로는 입력 Markdown 기준이다. `--sample`은 대략 100행 이후 첫 2·3단계 제목 앞까지 렌더링하며 경계가 없으면 전체를 렌더링한다.

`--check`는 실행 파일, 주요 TeX 패키지·글꼴, 일부 이미지 경로와 짝이 맞지 않는 `$$`를 점검한다. Markdown 전체나 수학적 정확성을 보장하지 않으므로 원본 및 실제 PDF를 대조한다. 긴 수식과 큰 표의 잘림, 그림과 페이지 경계를 확인한다.

`legacy-render.py`는 기존 Hungerford 장별 작업을 위한 호환 스크립트다. `--chapter`는 프로젝트 루트의 `references/Hungerford/`에 기존 원문 파일이 있어야 하며, 이 저장소에는 포함되어 있지 않다. 일반 문서에는 범용 `render.py --input`을 사용한다.
