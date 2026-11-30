# 📚 강의 자료 → 요약 + 퀴즈 + 복습 일정 자동 생성 Workflow

강의 PDF/텍스트를 넣으면 **챕터별 요약, 핵심 개념, 퀴즈, 복습 일정**이 담긴 학습 노트(Markdown)를 자동으로 만들어 주는 Workflow입니다.

## 1. 만든 이유
시험 기간마다 강의 자료를 직접 요약하고 문제를 만들어 보는 데 시간이 많이 들어서, 이 과정을 자동화했습니다.

## 2. 처리 흐름도

```mermaid
flowchart TD
    A[강의 PDF / TXT 입력] --> B[1. 텍스트 추출]
    B --> C[2. 챕터별 분할]
    C --> D[3. 챕터 요약 + 핵심 개념 추출 - LLM]
    D --> E{4. 핵심 개념 3개 이상}
    E -- 예 --> F[객관식 퀴즈 생성 - LLM]
    E -- 아니오 --> G[서술형 퀴즈 생성 - LLM]
    F --> H[5. 복습 일정 계산 - 규칙 기반]
    G --> H
    H --> I[학습 노트 .md 출력]
```

- **Workflow 방식을 선택한 이유:** 처리 순서가 정해져 있어 결과가 예측 가능하고 디버깅이 쉽기 때문입니다.
- **적용한 패턴:** 프롬프트 체이닝(요약 → 퀴즈), 라우팅(개념 수에 따른 퀴즈 유형 분기)

## 3. 사용 기술
- Python 3.10+
- Google Gemini API (google-genai) : 요약·퀴즈 생성용 LLM
- pypdf (PDF 텍스트 추출)
- python-dotenv (API Key 관리)

## 4. 실행 방법
```bash
git clone <저장소 URL>
cd study-workflow
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
```
`.env` 파일을 열어 Google AI Studio(aistudio.google.com)에서 발급받은 키를 입력합니다.
```
GEMINI_API_KEY=발급받은_키
MODEL=gemini-3.5-flash-lite
```
실행:
```bash
python src/main.py sample/lecture.txt
```
결과는 `output/lecture_study_note.md` 에 저장됩니다.

## 5. 실행 결과
`docs/results/` 폴더의 스크린샷 참고.

## 6. 폴더 구조
```
src/main.py       실행 진입점 (전체 흐름 제어)
src/extract.py    1단계: 텍스트 추출
src/chunk.py      2단계: 챕터 분할
src/pipeline.py   3~5단계: 요약, 퀴즈(분기), 복습 일정, 출력
src/llm.py        LLM 호출 모듈 (재시도, 대체 모델 처리 포함)
sample/           테스트용 샘플 강의자료
```

## 7. AI 도구 활용 및 출처
- 프로젝트 설계와 코드 초안 작성에 Claude(Anthropic)를 활용했습니다.
- 프로그램 실행 시 LLM으로는 Google Gemini API를 사용합니다.
- 복습 주기(1·3·7·14일)는 에빙하우스 망각곡선 개념을 참고했습니다.
- 직접 수정·설계한 부분:
  - Claude용 코드를 Gemini API로 바꾸고 llm.py를 수정함
  - 서버 과부하(503)를 만나 재시도와 대체 모델 로직을 추가함
  - 모델 목록을 조회해 사용할 모델을 선택함
  - 퀴즈 분기 기준을 3개로 조정함