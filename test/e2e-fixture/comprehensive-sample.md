<!-- category: 종합 검증 문서 -->
# PDF 제작 스킬 종합 검증 문서

이 문서는 `pdf-production` 스킬의 3종 템플릿(`engineering-docs`, `web`, `math-gtm`)을 외부 저장소 환경에서 종합 검증하기 위한 기준 픽스처다. 한글 문단, 인라인·독립 수식, 상대 경로 이미지, 페이지를 넘어가는 긴 표와 멀티페이지 코드 블록이 모두 정상적으로 조판되는지 확인한다.

## 1. 한글 본문과 인라인·독립 수식

본문에서는 일반 한국어 서술과 함께 $E = mc^2$, $\alpha_i + \beta_i = 1$, 시간 복잡도 $O(n \log n)$ 같은 인라인 수식을 혼합해 사용한다. 또한 [Markdown 명세](https://commonmark.org/) 기반 링크와 목록을 함께 배치해 문단 간격과 줄바꿈을 점검한다.

- **핵심 목표**: 외부 디렉터리에서 상대 경로 이미지 해석과 한글 글꼴 렌더링 확인.
- **조판 범위**: A4 용지, 머리말·바닥글(또는 페이지 번호), 표 머리글 반복, 코드 블록 줄바꿈.

독립 수식은 별도의 줄에 `$$` 구분자를 두어 급수와 적분, 행렬이 깨지지 않는지 확인한다.

$$
\sum_{k=1}^{n} k^2 = \frac{n(n+1)(2n+1)}{6}, \qquad \int_{0}^{\infty} e^{-x^2}\,dx = \frac{\sqrt{\pi}}{2}
$$

선형 변환과 행렬 표현도 함께 점검한다.

$$
A = \begin{pmatrix}
a_{11} & a_{12} & a_{13} \\
a_{21} & a_{22} & a_{23}
\end{pmatrix}, \qquad
\|Ax\|_2 \le \|A\|_2 \|x\|_2
$$

## 2. 상대 경로 이미지 표시 확인

아래 그림은 입력 Markdown 파일이 위치한 디렉터리 기준 상대 경로(`images/pipeline-diagram.png`)로 연결한 테스트 다이어그램이다. 3종 렌더러 모두 이미지 누락 없이 페이지 폭 안에 맞춰 표시되어야 한다.

![PDF 렌더링 파이프라인 구조](images/pipeline-diagram.png)

그림 아래 설명 문단과 다음 절 제목 사이에 겹침이나 비정상적인 여백이 생기지 않는지 확인한다.

## 3. 페이지를 넘어가는 긴 표

아래 표는 40개 항목으로 구성되어 있으며 한 페이지를 넘어 다음 페이지로 이어질 때 표 머리글과 행 경계가 정상적으로 처리되는지 검증한다.

| 번호 | 검증 항목 | 대상 템플릿 | 확인 기준 |
| --- | --- | --- | --- |
| 01 | YAML frontmatter 파싱 | 전체 | `name` 및 `description` 유효성 |
| 02 | 한글 제목 및 본문 | 전체 | 나눔고딕/Noto 글꼴 정상 표시 |
| 03 | 인라인 수식 정렬 | web, math-gtm | 기준선 어긋남 없음 |
| 04 | 독립 수식 급수·분수 | web, math-gtm | `$$` 중앙 정렬 및 분수선 |
| 05 | 독립 수식 행렬 | web, math-gtm | 괄호 크기와 행 정렬 |
| 06 | 상대 경로 PNG 이미지 | 전체 | 누락 없이 페이지 폭 내 표시 |
| 07 | 기본 출력 경로 규칙 | 전체 | 미지정 시 기준 경로 생성 |
| 08 | 명시적 출력 경로 우선 | 전체 | `--output` / `--output-dir` 우선 |
| 09 | 기존 파일 덮어쓰기 방지 | 전체 | 동일 이름 시 오류 종료 및 보존 |
| 10 | A4 용지 규격 | 전체 | `pdfinfo` 기준 595 x 842 pts |
| 11 | 표 머리글 반복/유지 | 전체 | 페이지 전환 시 행 잘림 방지 |
| 12 | 표 4열 가로 폭 | 전체 | 우측 여백 침범 없음 |
| 13 | 긴 코드 블록 줄바꿈 | 전체 | 가로 잘림 없이 자동 줄바꿈 |
| 14 | 멀티페이지 코드 분할 | 전체 | 페이지 하단·상단 자연 분할 |
| 15 | 목록 들여쓰기 | 전체 | 중첩 및 줄바꿈 정돈 |
| 16 | 하이퍼링크 표시 | 전체 | URL 텍스트 및 색상 유지 |
| 17 | 머리말/바닥글 | eng, math-gtm | 본문과 겹치지 않음 |
| 18 | 페이지 번호 카운터 | 전체 | 연속 페이지 번호 증가 |
| 19 | `pdftotext` 한글 추출 | 전체 | 자모 분리·깨짐 없음 |
| 20 | `pdftotext` ASCII 코드 | 전체 | 식별자·들여쓰기 추출 |
| 21 | 첫 페이지 레이아웃 | 전체 | 제목·소개 문단 균형 |
| 22 | 마지막 페이지 여백 | 전체 | 고립된 기호나 잘림 없음 |
| 23 | Chrome `--check` | engineering-docs | 의존성·글꼴 탐색 통과 |
| 24 | Chrome 비-스냅 실행 | engineering-docs | 호스트 인쇄 정상 완료 |
| 25 | Pandoc 기본 템플릿 호환 | web, math-gtm | `unicode-math` 치환 정상 |
| 26 | `extarticle` 12.5pt | web | 1.38배 행간 및 여백 25mm |
| 27 | `book` twoside 여백 | math-gtm | 내측 24mm, 외측 30mm |
| 28 | `--running-head` 반영 | math-gtm | 머리말 문구 출력 |
| 29 | `--project`·`--footer` | engineering-docs | 상·하단 메타데이터 반영 |
| 30 | `category` HTML 주석 | engineering-docs | 바닥글 중앙 분류명 반영 |
| 31 | 외부 디렉터리 독립성 | 전체 | `AGENTS.md` 없이 동일 동작 |
| 32 | `--no-sandbox` 미사용 | engineering-docs | 호스트 기본 샌드박스 우선 |
| 33 | `references/` 경로 구분 | 전체 | 스킬 내부 폴더 보호 |
| 34 | `rtk` 명령 배제 | 전체 | 표준 `python3` 명령 유지 |
| 35 | 빈 출력 방지 | 전체 | 0바이트 PDF 생성 차단 |
| 36 | 임시 디렉터리 정리 | 전체 | 실행 후 임시 파일 미잔류 |
| 37 | 인코딩 UTF-8 유지 | 전체 | 한글 및 특수기호 보존 |
| 38 | 섹션 번호 계층 | 전체 | 1~5절 계층 일관성 |
| 39 | 쪽 나눔 균형 | 전체 | 제목 직후 단독 페이지 분할 회피 |
| 40 | 최종 완료 보고 기준 | 전체 | 실측 수치·검증 범위 기록 |

## 4. 여러 페이지에 걸친 코드 블록

아래 Python 예제는 약 105줄 분량으로 구성해 코드 블록이 한 페이지를 넘어 다음 페이지로 자연스럽게 분할되는지 확인한다.

```python
"""Sample pipeline verifier used for multi-page code rendering tests."""
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass
class RenderJob:
    template_name: str
    input_path: Path
    output_path: Path
    running_head: Optional[str] = None
    source_url: Optional[str] = None

    def validate_paths(self) -> List[str]:
        issues: List[str] = []
        if not self.input_path.is_file():
            issues.append(f"missing input: {self.input_path}")
        if self.output_path.exists():
            issues.append(f"output already exists: {self.output_path}")
        if self.output_path.suffix.lower() != ".pdf":
            issues.append(f"invalid suffix: {self.output_path}")
        return issues


def collect_markdown_files(root: Path) -> List[Path]:
    if not root.exists():
        return []
    if root.is_file():
        return [root] if root.suffix.lower() == ".md" else []
    return sorted(p for p in root.glob("*.md") if p.is_file())


def build_command(job: RenderJob, skill_root: Path) -> List[str]:
    renderer = (
        skill_root
        / "assets"
        / "templates"
        / job.template_name
        / "render.py"
    )
    cmd = ["python3", str(renderer), "--input", str(job.input_path)]
    if job.template_name == "engineering-docs":
        cmd.extend(["--output-dir", str(job.output_path.parent)])
    else:
        cmd.extend(["--output", str(job.output_path)])
    if job.template_name == "math-gtm" and job.running_head:
        cmd.extend(["--running-head", job.running_head])
    if job.template_name == "web" and job.source_url:
        cmd.extend(["--source-url", job.source_url])
    return cmd


def summarize_jobs(jobs: Iterable[RenderJob]) -> dict:
    summary = {"total": 0, "valid": 0, "blocked": 0}
    for job in jobs:
        summary["total"] += 1
        issues = job.validate_paths()
        if issues:
            summary["blocked"] += 1
        else:
            summary["valid"] += 1
    return summary


def format_report_lines(jobs: Iterable[RenderJob]) -> List[str]:
    lines: List[str] = []
    for index, job in enumerate(jobs, start=1):
        issues = job.validate_paths()
        status = "READY" if not issues else "BLOCKED"
        line = (
            f"[{index:02d}] {status} | {job.template_name} | "
            f"{job.input_path.name} -> {job.output_path.name}"
        )
        lines.append(line)
        for issue in issues:
            lines.append(f"     - {issue}")
    return lines


def run_dry_check(source_dir: Path, output_dir: Path) -> int:
    files = collect_markdown_files(source_dir)
    jobs: List[RenderJob] = []
    for md_file in files:
        for template in ("engineering-docs", "web", "math-gtm"):
            target = output_dir / template / f"{md_file.stem}.pdf"
            jobs.append(
                RenderJob(
                    template_name=template,
                    input_path=md_file,
                    output_path=target,
                    running_head=md_file.stem,
                )
            )
    stats = summarize_jobs(jobs)
    for line in format_report_lines(jobs):
        print(line)
    print(f"Summary: {stats}")
    return 0 if stats["blocked"] == 0 else 1


if __name__ == "__main__":
    sample_src = Path("docs")
    sample_out = Path("out")
    raise SystemExit(run_dry_check(sample_src, sample_out))
```

## 5. 마무리 점검

마지막 페이지에서는 이전 코드 블록과 본문 문단이 자연스럽게 이어지고 바닥글 또는 페이지 번호가 겹치지 않는지 확인한다. 이 문서가 3종 템플릿에서 모두 다중 페이지 PDF로 생성되고 `pdftotext`로 한글과 수식, 코드 텍스트가 추출되면 E2E 조판 기준을 충족한다.
