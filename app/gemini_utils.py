import base64
from io import BytesIO
from typing import List, Dict, Any

from openai import OpenAI
import PIL.Image
from . import config


class SimpleResponse:
    def __init__(self, text: str):
        self.text = text


def _get_client() -> OpenAI:
    return OpenAI(api_key=config.LLM_API_KEY, base_url=config.LLM_API_BASE or None)


def _convert_messages(messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    converted = []
    for m in messages:
        role = m.get("role", "user")
        parts = m.get("parts")
        if parts:
            content = " ".join(str(p) for p in parts)
        else:
            content = m.get("content") or ""
        converted.append({"role": role, "content": content})
    return converted


def generate_gemini_text_complete(prompt: List[Dict[str, Any]]) -> SimpleResponse:
    """使用 OpenAI 相容 API 進行文字生成"""
    client = _get_client()
    messages = _convert_messages(prompt)
    completion = client.chat.completions.create(
        model=config.LLM_MODEL_TEXT,
        messages=messages,
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    content = completion.choices[0].message.content
    # content 可能是純字串或 list，統一成字串
    if isinstance(content, list):
        content = " ".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in content
        )
    return SimpleResponse(content or "")


def generate_json_from_image(img: PIL.Image.Image, prompt: str) -> SimpleResponse:
    """圖片 + prompt → 結構化 JSON"""
    client = _get_client()
    buffered = BytesIO()
    img.save(buffered, format="JPEG")
    img_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"},
                },
            ],
        }
    ]
    completion = client.chat.completions.create(
        model=config.LLM_MODEL_VISION,
        messages=messages,
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    content = completion.choices[0].message.content
    if isinstance(content, list):
        content = " ".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in content
        )
    return SimpleResponse(content or "")
