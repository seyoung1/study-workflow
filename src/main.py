"""실행 진입점: python src/main.py <파일경로>"""
import webbrowser
import markdown
import sys
from pathlib import Path

from extract import extract_text
from chunk import split_chapters
from pipeline import summarize, make_quiz, review_schedule, render_markdown

STYLE = """
/* ── 색상 변수 ── */
:root {
    --bg: #f5f3ff;
    --card: #ffffff;
    --ink: #1f2540;
    --mute: #6b7394;
    --line: #e4e0f5;

    --indigo: #5b5bd6;
    --teal: #14b8a6;
    --amber: #f59e0b;
    --pink: #ec4899;
    --sky: #0ea5e9;

    --summary-bg: #fff7e6;
    --answer-bg: #e6f7f4;
    --option-bg: #f1f0ff;
}

@media (prefers-color-scheme: dark) {
    :root {
        --bg: #12122b;
        --card: #1c1c3d;
        --ink: #ecebff;
        --mute: #a3a8cf;
        --line: #33336b;
        --summary-bg: #33280f;
        --answer-bg: #0f3330;
        --option-bg: #26264f;
    }
}

/* ── 기본 ── */
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    color: var(--ink);
    background:
        radial-gradient(circle at 10% 0%, rgba(91, 91, 214, 0.18), transparent 40%),
        radial-gradient(circle at 90% 10%, rgba(236, 72, 153, 0.14), transparent 40%),
        var(--bg);
    font-family: 'Pretendard', 'Noto Sans KR', 'Malgun Gothic', sans-serif;
    line-height: 1.75;
    font-size: 17px;
}

main {
    max-width: 860px;
    margin: 0 auto;
    padding: 48px 24px 80px;
}

p {
    margin: 10px 0;
}

strong {
    font-weight: 700;
}

hr {
    border: none;
    border-top: 2px dotted var(--line);
    margin: 44px 0 0;
}

/* ── 제목 ── */
h1 {
    background: linear-gradient(120deg, var(--indigo), var(--pink));
    color: #fff;
    margin: 0 0 8px;
    padding: 36px 40px;
    border-radius: 20px;
    font-size: 32px;
    box-shadow: 0 10px 30px rgba(91, 91, 214, 0.35);
}

/* 챕터마다 색이 바뀌는 h2 */
h2 {
    --c: var(--indigo);
    margin: 48px 0 16px;
    padding: 12px 18px;
    border-left: 8px solid var(--c);
    border-radius: 0 14px 14px 0;
    background: linear-gradient(90deg, color-mix(in srgb, var(--c) 18%, transparent), transparent);
    font-size: 24px;
}
h2:nth-of-type(5n+2) { --c: var(--teal); }
h2:nth-of-type(5n+3) { --c: var(--amber); }
h2:nth-of-type(5n+4) { --c: var(--pink); }
h2:nth-of-type(5n+5) { --c: var(--sky); }

h3 {
    display: inline-block;
    margin: 28px 0 12px;
    padding: 4px 14px;
    border-radius: 999px;
    background: var(--option-bg);
    color: var(--indigo);
    font-size: 16px;
}

/* ── 요약(인용 블록) ── */
blockquote {
    background: var(--summary-bg);
    border: 1px solid var(--amber);
    border-left: 6px solid var(--amber);
    border-radius: 14px;
    margin: 12px 0 20px;
    padding: 14px 20px;
}

blockquote p {
    margin: 0;
}

/* 맨 위 "챕터 N개 · 생성일" 줄은 카드 없이 작게 */
h1 + blockquote {
    background: none;
    border: none;
    padding: 0 4px;
    margin: 0 0 32px;
    color: var(--mute);
    font-size: 15px;
}

/* ── 핵심 개념 표 ── */
table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    overflow: hidden;
    margin: 8px 0 20px;
    box-shadow: 0 4px 14px rgba(91, 91, 214, 0.10);
}

th {
    background: linear-gradient(90deg, var(--indigo), var(--sky));
    color: #fff;
    text-align: left;
    padding: 10px 16px;
    font-size: 15px;
}

td {
    padding: 10px 16px;
    border-top: 1px solid var(--line);
    vertical-align: top;
}

tr:nth-child(even) td {
    background: var(--option-bg);
}

td:first-child {
    width: 28%;
    white-space: nowrap;
    color: var(--indigo);
    font-weight: 700;
}

/* ── 목록(보기, 복습 일정) ── */
ul {
    padding-left: 0;
    list-style: none;
    margin: 6px 0 12px;
}

ul li {
    padding: 8px 16px;
    margin: 6px 0;
    background: var(--option-bg);
    border: 1px solid var(--line);
    border-left: 5px solid var(--indigo);
    border-radius: 10px;
    transition: transform 0.15s, border-color 0.15s;
}

ul li:hover {
    transform: translateX(4px);
    border-left-color: var(--pink);
}

input[type=checkbox] {
    width: 18px;
    height: 18px;
    margin-right: 10px;
    vertical-align: middle;
    accent-color: var(--pink);
}

/* ── 정답 보기 ── */
details {
    background: var(--answer-bg);
    border: 1px solid var(--teal);
    border-radius: 14px;
    padding: 10px 18px;
    margin: 6px 0 28px;
}

summary {
    cursor: pointer;
    font-weight: 700;
    color: var(--teal);
}

details[open] summary {
    margin-bottom: 8px;
}

details[open] {
    border-left: 6px solid var(--teal);
}

/* ── 인쇄 ── */
@media print {
    body {
        background: #fff;
        color: #000;
    }
    h1 {
        box-shadow: none;
    }
    details {
        border-color: #999;
    }
}
"""


def main(path: str):
    print("[1/5] 텍스트 추출 중...")
    text = extract_text(path)
    print("[2/5] 챕터 분할 중...")
    chapters = split_chapters(text)
    print(f"      → {len(chapters)}개 챕터 발견")

    results = []
    for i, ch in enumerate(chapters, 1):
        print(f"[3/5] ({i}/{len(chapters)}) '{ch['title']}' 요약 중...")
        info = summarize(ch)
        print(f"[4/5] 핵심 개념 {len(info['concepts'])}개 → 퀴즈 생성 중...")
        quiz = make_quiz(ch, info)
        print(f"      → {quiz['type']} 선택됨")
        results.append({"title": ch["title"], "info": info, "quiz": quiz})

    print("[5/5] 복습 일정 및 결과 파일 생성 중...")
    md = render_markdown(Path(path).stem, results, review_schedule())
    out = Path("output")
    out.mkdir(exist_ok=True)
    out_file = out / f"{Path(path).stem}_study_note.md"
    out_file.write_text(md, encoding="utf-8")
    html_body = markdown.markdown(md, extensions=["tables"])
    html_body = html_body.replace("[ ]", '<input type="checkbox">')  # 복습 일정을 체크박스로
    html = (
        '<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{Path(path).stem} 학습 노트</title>\n"
        f"<style>{STYLE}</style></head><body><main>{html_body}</main></body></html>"
    )
    html_file = out / f"{Path(path).stem}_study_note.html"
    html_file.write_text(html, encoding="utf-8")
    webbrowser.open(html_file.resolve().as_uri())
    print(f"완료! → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("사용법: python src/main.py <강의자료.pdf|txt|md>")
    main(sys.argv[1])
