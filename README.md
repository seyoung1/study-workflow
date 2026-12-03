# 📚 강의 자료 → 요약 + 퀴즈 + 복습 일정 자동 생성 Workflow

강의 PDF/텍스트를 넣으면 **챕터별 요약, 핵심 개념, 퀴즈, 복습 일정**이 담긴 학습 노트를 자동으로 만들어 주는 Workflow입니다. 결과는 Markdown 파일과 브라우저에서 바로 볼 수 있는 HTML 화면으로 저장됩니다.

## 1. 만든 이유
시험 기간마다 강의 자료를 직접 요약하고 문제를 만들어 보는 데 시간이 많이 들어서, 이 과정을 자동화했습니다.

## 2. 처리 흐름도

```mermaid
flowchart TD
    A[강의 PDF / TXT 입력] --> B[1. 텍스트 추출]
    B --> C[2. 챕터별 분할]
    C --> D[3. 챕터 요약 + 핵심 개념 추출 - LLM]
    D --> E{4. 핵심 개념 3개 이상?}
    E -- 예 --> F[객관식 퀴즈 생성 - LLM]
    E -- 아니오 --> G[서술형 퀴즈 생성 - LLM]
    F --> H[5. 복습 일정 계산 - 규칙 기반]
    G --> H
    H --> I[학습 노트 .md 저장]
    I --> J[HTML 변환 후 브라우저 자동 열기]
```

- **Workflow 방식을 선택한 이유:** 처리 순서가 정해져 있어 결과가 예측 가능하고 디버깅이 쉽기 때문입니다.
- **적용한 패턴:** 프롬프트 체이닝(요약 → 퀴즈), 라우팅(개념 수에 따른 퀴즈 유형 분기)
- **LLM을 쓰지 않는 단계:** 텍스트 추출, 챕터 분할, 복습 일정 계산, 화면 출력은 일반 코드로 처리해 비용과 불안정성을 줄였습니다.

## 3. 주요 기능
- PDF, TXT, MD 파일에서 텍스트를 추출하고 제목 기준으로 챕터를 나눕니다.
- 챕터마다 요약과 핵심 개념을 뽑습니다.
- 핵심 개념이 3개 이상이면 **객관식**, 그보다 적으면 **서술형** 퀴즈를 만듭니다.
- 복습 일정을 D+1, 3, 7, 14일로 계산합니다(에빙하우스 망각곡선 참고).
- 서버 과부하(503)나 한도 초과(429)가 나면 자동으로 재시도하고, 대체 모델로 넘어갑니다.
- 결과를 `.md`와 `.html`로 저장하고, HTML은 정답 접기, 복습 체크박스, 다크 모드를 지원합니다.

## 4. 사용 기술
- Python 3.10+
- Google Gemini API (google-genai): 요약, 개념 추출, 퀴즈 생성용 LLM
- pypdf: PDF 텍스트 추출
- markdown: Markdown을 HTML로 변환
- python-dotenv: API Key 관리

## 5. 실행 방법

```bash
git clone <저장소 URL>
cd study-workflow
pip install -r requirements.txt

!! 만약 경로가 너무 길다는 빨간색 에러가 뜬다면 
python -m venv C:\sw-venv
C:\sw-venv\Scripts\pip.exe install -r requirements.txt
```

**API 키 설정:** `.env.example`을 `.env`로 복사하고(Windows: `copy .env.example .env`), Google AI Studio(aistudio.google.com)에서 발급받은 키를 입력합니다.

```
GEMINI_API_KEY=발급받은_키
MODEL=gemini-3.5-flash-lite
FALLBACK_MODEL=gemini-3.5-flash
```

- `MODEL`: 사용할 모델입니다. 계정에서 쓸 수 있는 모델명은 AI Studio에서 확인하세요.
- `FALLBACK_MODEL`: 선택 사항입니다. 기본 모델이 계속 실패할 때 대신 사용합니다.

**실행:**
| Windows에서 pip 설치 시 긴 경로 오류 | 짧은 경로에 가상환경을 만들어 설치하세요. `python -m venv C:\sw-venv` |

```bash
C:\sw-venv\Scripts\python.exe src/main.py sample/lecture.txt
```

본인의 강의 PDF를 쓰려면 `input/` 폴더를 만들어 넣고 경로만 바꿔서 실행합니다.

```bash
C:\sw-venv\Scripts\python.exe src/main.py "input/컴퓨터사고.pdf
```

**결과:** `output/` 폴더에 `<파일이름>_study_note.md`와 `<파일이름>_study_note.html`이 저장되고, HTML은 브라우저에서 자동으로 열립니다. 같은 이름의 입력 파일로 다시 실행하면 이전 결과를 덮어씁니다.

> 저작권 때문에 실제 강의 PDF는 저장소에 포함하지 않았습니다(`input/`은 `.gitignore` 처리). 대신 직접 작성한 `sample/` 파일로 바로 실행해 볼 수 있습니다.

## 6. 실행 결과

샘플 강의자료(4개 챕터)로 실행한 결과입니다.

| 화면 | 설명 |
|---|---|
| ![터미널 실행](docs/results/terminal.png) | 5단계 진행 상황과 챕터별 퀴즈 유형 선택 |
| ![학습 노트](docs/results/note.png) | 브라우저에 생성된 학습 노트 |

- 결과 파일 예시: [`docs/results/sample_study_note.md`](docs/results/sample_study_note.md)

## 7. 폴더 구조

```
src/main.py       실행 진입점, HTML 변환과 화면 스타일
src/extract.py    1단계: 텍스트 추출
src/chunk.py      2단계: 챕터 분할
src/pipeline.py   3~5단계: 요약, 퀴즈(분기), 복습 일정, Markdown 생성
src/llm.py        LLM 호출 모듈 (재시도, 대체 모델 처리 포함)
sample/           테스트용 샘플 강의자료 (직접 작성)
docs/results/     실행 결과 스크린샷과 예시
```

## 8. 문제 해결

| 증상 | 원인과 해결 |
|---|---|
| `503` 또는 `504` 재시도 메시지 | 모델 서버 혼잡입니다. 자동 재시도하며, 계속 실패하면 `MODEL`을 다른 모델로 바꾸세요. |
| `404 model not found` | 모델명이 틀렸거나 제공이 종료된 경우입니다. AI Studio에서 쓸 수 있는 모델명을 확인하세요. |
| `429` | 무료 한도 초과입니다. 잠시 기다린 뒤 다시 실행하세요. |

## 9. AI 도구 활용 및 출처
- 프로젝트 설계와 코드 초안 작성에 Claude(Anthropic)를 활용했습니다.
- 프로그램 실행 시 LLM으로는 Google Gemini API를 사용합니다.
- 복습 주기(1·3·7·14일)는 에빙하우스 망각곡선 개념을 참고했습니다.
- 직접 수정·설계한 부분:
  - Claude용 코드를 Gemini API로 바꾸고 `llm.py`를 수정함
  - 서버 과부하(503)를 만나 재시도와 대체 모델 로직을 추가함
  - 모델 목록을 조회해 사용할 모델을 선택함
  - 퀴즈 분기 기준을 3개로 조정함
  - 결과 출력 형식을 정리하고 HTML 화면과 스타일을 추가함
  - 샘플 강의자료를 4챕터로 직접 확장함
  - Windows 긴 경로 오류와 GitHub 키 유출 차단 문제를 해결함