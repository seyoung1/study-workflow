import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

load_dotenv()
MODEL = os.getenv("MODEL", "gemini-3.5-flash-lite")
FALLBACK = os.getenv("FALLBACK_MODEL", "")
_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY"),
            http_options=types.HttpOptions(timeout=60000),
        )
    return _client


def _call(model: str, contents, system: str = "", json_mode: bool = False) -> str:
    config_args = {"system_instruction": system or None}
    if json_mode:
        config_args["response_mime_type"] = "application/json"

    resp = _get_client().models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(**config_args),
    )
    return resp.text


def _run_with_retry(contents, system: str = "", json_mode: bool = False) -> str:
    models = [m for m in (MODEL, FALLBACK) if m]
    for model in models:
        for attempt in range(4):
            try:
                return _call(model, contents, system=system, json_mode=json_mode)
            except (errors.ServerError, errors.ClientError) as e:
                code = getattr(e, "code", None)
                if code not in (429, 500, 503, 504):
                    raise
                wait = 5 * (2 ** attempt)
                print(f"      ! {model} 응답 지연/과부하({code}), {wait}초 후 재시도 ({attempt + 1}/4)")
                time.sleep(wait)
        print(f"      ! {model} 실패, 다음 모델 시도")
    raise RuntimeError("모든 모델 호출에 실패했습니다. 잠시 후 다시 실행해 주세요.")


def ask(prompt: str, system: str = "", max_tokens: int = 2000) -> str:
    return _run_with_retry(prompt, system=system, json_mode=False)


def ask_pdf(pdf_path: str, prompt: str, system: str = "") -> str:
    pdf_bytes = Path(pdf_path).read_bytes()
    pdf_part = types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf")
    return _run_with_retry([pdf_part, prompt], system=system, json_mode=False)


def ask_json(prompt: str, system: str = "", max_tokens: int = 2500):
    for attempt in range(3):
        text = _run_with_retry(
            prompt + "\n\n반드시 유효한 JSON 객체만 출력하세요.",
            system=system,
            json_mode=True,
        )
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            if attempt == 2:
                print(f"\n[디버깅용 원본 응답]\n{text}\n")
                raise
            print(f"      ! JSON 형식 오류 발생, 재요청 중 ({attempt + 1}/3)...")
