"""1단계: 입력 파일(PDF/TXT/MD)에서 텍스트 추출"""
from pathlib import Path

from pypdf import PdfReader


def extract_text(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        reader = PdfReader(str(p))
        return "\n\n".join((page.extract_text() or "") for page in reader.pages)
    return p.read_text(encoding="utf-8")
