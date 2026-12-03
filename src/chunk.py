"""2단계: 텍스트를 챕터(섹션) 단위로 분할"""
import re

HEADING = re.compile(r"^(#{1,3}\s+.+|(?:Chapter|CHAPTER)\b.*|제?\s?\d+\s?(?:장|강|주차)\b.*|\d+\.\s+\S.*)$", re.M)


def _clean_title(raw_title: str) -> str:
    title = raw_title.lstrip("# ").strip()
    # "제목A제목A" 또는 "제목A 제목A"처럼 똑같은 문자열이 두 번 반복된 경우 절반만 사용
    m = re.match(r"^(.+?)\s*\1$", title)
    if m:
        return m.group(1).strip()
    return title


def split_chapters(text: str, max_chars: int = 6000) -> list[dict]:
    matches = list(HEADING.finditer(text))
    chapters = []
    if len(matches) >= 2:
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[m.end():end].strip()
            if len(body) > 100:
                chapters.append({"title": _clean_title(m.group()), "text": body})
    if not chapters:  # 제목을 못 찾으면 글자 수 기준으로 자른다
        for i in range(0, len(text), max_chars):
            chapters.append({"title": f"Part {i // max_chars + 1}", "text": text[i:i + max_chars]})
    for c in chapters:
        c["text"] = c["text"][:max_chars]
    return chapters