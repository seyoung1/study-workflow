import json
import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

load_dotenv()
MODEL = os.getenv("MODEL", "gemini-3.5-flash-lite")
FALLBACK = os.getenv("FALLBACK_MODEL", "")  # 선택: 대체 모델
_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY"),
            http_options=types.HttpOptions(timeout=60000),  # 60초
        )
    return _client


def _call(model: str, prompt: str, system: str) -> str:
    resp = _get_client().models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=system or None),
    )
    return resp.text


def ask(prompt: str, system: str = "", max_tokens: int = 2000) -> str:
    models = [m for m in (MODEL, FALLBACK) if m]
    for model in models:
        for attempt in range(4):
            try:
                return _call(model, prompt, system)
            except (errors.ServerError, errors.ClientError) as e:
                code = getattr(e, "code", None)
                if code not in (429, 500, 503, 504):
                    raise  # 키 오류, 모델명 오류 등은 바로 알려준다
                wait = 5 * (2 ** attempt)  # 5, 10, 20, 40초
                print(f"      ! {model} 응답 지연/과부하({code}), {wait}초 후 재시도 ({attempt + 1}/4)")
                time.sleep(wait)
        print(f"      ! {model} 실패, 다음 모델 시도")
    raise RuntimeError("모든 모델 호출에 실패했습니다. 잠시 후 다시 실행해 주세요.")


def ask_json(prompt: str, system: str = "", max_tokens: int = 2500):
    text = ask(prompt + "\n\n반드시 JSON만 출력하세요. 설명이나 ```는 쓰지 마세요.", system, max_tokens)
    text = re.sub(r"```(?:json)?", "", text).strip()
    return json.loads(text)