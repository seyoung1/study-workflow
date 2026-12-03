"""1단계: 입력 파일(PDF/TXT/MD)에서 텍스트 추출"""
import re
from pathlib import Path

from pypdf import PdfReader

from llm import ask_pdf

PDF_PROMPT = """이 PDF는 강의 슬라이드입니다. 내용을 빠짐없이 한국어 텍스트로 옮겨 적으세요.
규칙:
- 주제별로 3~6개 섹션으로 나누고, 각 섹션은 '# 1. 제목' 형태의 줄로 시작하세요.
- 코드나 그림은 무엇을 하는지 문장으로 풀어서 설명하세요.
- 슬라이드 번호, 학교 로고, 교수 이메일 같은 장식 정보는 제외하세요."""


def _is_poor(text: str, pages: int) -> bool:
    """글자가 페이지당 150자 미만이면 텍스트 레이어가 없는 PDF로 본다."""
    letters = len(re.findall(r"[가-힣A-Za-z]", text))
    return letters < 150 * max(pages, 1)


def extract_text(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        reader = PdfReader(str(p))
        text = "\n\n".join((page.extract_text() or "") for page in reader.pages)
        if _is_poor(text, len(reader.pages)):
            print("      ! 글자가 거의 추출되지 않아 Gemini로 PDF를 직접 읽습니다...")
            return ask_pdf(str(p), PDF_PROMPT)
        return text
    return p.read_text(encoding="utf-8")