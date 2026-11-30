"""3~5단계: 요약 → (분기) 퀴즈 생성 → 복습 일정 → 마크다운 출력"""
from datetime import date, timedelta

from llm import ask_json

SYSTEM = "당신은 대학생의 시험 공부를 돕는 조교입니다. 한국어로 간결하고 정확하게 답합니다."
CONCEPT_THRESHOLD = 3  # 핵심 개념이 이 수 이상이면 객관식, 미만이면 서술형


def summarize(chapter: dict) -> dict:
    """3단계: 챕터별 요약과 핵심 개념 추출 (LLM)"""
    prompt = f"""다음 강의 내용을 분석하세요.

제목: {chapter['title']}
내용:
{chapter['text']}

JSON 형식:
{{"summary": "3문장 이내 요약", "concepts": [{{"term": "용어", "definition": "한 줄 설명"}}]}}"""
    return ask_json(prompt, SYSTEM)


def make_quiz(chapter: dict, info: dict) -> dict:
    """4단계: 개념 수에 따라 분기하여 퀴즈 생성"""
    n = len(info["concepts"])
    concepts = "\n".join(f"- {c['term']}: {c['definition']}" for c in info["concepts"])
    if n >= CONCEPT_THRESHOLD:
        qtype = "객관식"
        prompt = f"""아래 핵심 개념으로 4지선다 객관식 문제 3개를 만드세요.
{concepts}

JSON 형식: {{"questions": [{{"q": "문제", "choices": ["1","2","3","4"], "answer": "정답 번호와 내용", "explain": "해설"}}]}}"""
    else:
        qtype = "서술형"
        prompt = f"""아래 핵심 개념으로 서술형 문제 2개를 만드세요.
{concepts}

JSON 형식: {{"questions": [{{"q": "문제", "answer": "모범 답안", "explain": "채점 포인트"}}]}}"""
    result = ask_json(prompt, SYSTEM)
    result["type"] = qtype
    return result


def review_schedule(start: date | None = None) -> list[str]:
    """5단계: 에빙하우스 망각곡선 기반 복습일 계산 (LLM 없이 규칙 기반)"""
    start = start or date.today()
    return [f"D+{d} ({(start + timedelta(days=d)).isoformat()})" for d in (1, 3, 7, 14)]


def render_markdown(title: str, results: list[dict], schedule: list[str]) -> str:
    md = [f"# {title} 학습 노트\n"]
    for r in results:
        md.append(f"## {r['title']}\n")
        md.append(f"**요약:** {r['info']['summary']}\n")
        md.append("**핵심 개념**")
        md += [f"- **{c['term']}**: {c['definition']}" for c in r["info"]["concepts"]]
        quiz = r["quiz"]
        md.append(f"\n### 퀴즈 ({quiz['type']})")
        for i, q in enumerate(quiz["questions"], 1):
            md.append(f"\n**Q{i}. {q['q']}**")
            for j, ch in enumerate(q.get("choices", []), 1):
                md.append(f"   {j}) {ch}")
            md.append(f"\n<details><summary>정답 보기</summary>\n\n{q['answer']}\n\n{q['explain']}\n</details>")
        md.append("")
    md.append("## 복습 일정")
    md += [f"- [ ] {s}" for s in schedule]
    return "\n".join(md)
