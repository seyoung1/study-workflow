"""실행 진입점: python src/main.py <파일경로>"""
import sys
from pathlib import Path

from extract import extract_text
from chunk import split_chapters
from pipeline import summarize, make_quiz, review_schedule, render_markdown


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
    print(f"완료! → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("사용법: python src/main.py <강의자료.pdf|txt|md>")
    main(sys.argv[1])
