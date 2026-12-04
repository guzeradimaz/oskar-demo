"""Claude vision: фото дизайна -> параметры для расчёта (длина, покрытие, дизайн, число ногтей).

ИИ только распознаёт параметры из фиксированных списков config.json. Цену считает engine.estimate,
поэтому модель не может назвать клиенту свою цену.

  * ANTHROPIC_API_KEY задан -> официальный SDK `anthropic` (модель из config.json, по умолчанию claude-sonnet-5);
  * ключа нет или ошибка API -> None, бот предлагает анкету кнопками с теми же параметрами.
"""
from __future__ import annotations

import base64
import json
import logging
import re
from dataclasses import dataclass

from . import engine
from .config import Config

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ты помогаешь ногтевой студии оценить дизайн маникюра по фото клиентки.
Ты НЕ называешь цену и НЕ отвечаешь клиентке. Ты только определяешь параметры из списков ниже.

Определи:
- length: длина ногтей;
- coating: покрытие (наращивание - если ногти явно длиннее естественных или острой формы на типсах);
- designs: виды дизайна и на скольких ногтях из 10 каждый (одна рука на фото - умножь на две руки);
  однотонное покрытие без дизайна - пустой список;
- confidence: от 0 до 1, насколько уверенно ты определил параметры;
- is_nails: false, если на фото не маникюр (педикюр, лицо, скриншот прайса, размытое фото и т.п.).

Если сомневаешься - снижай confidence, не выдумывай.
Верни ровно JSON без пояснений:
{"is_nails": true, "length": "<id>", "coating": "<id>", "designs": [{"id": "<id>", "nails": 0}], "confidence": 0.0}"""


@dataclass
class VisionResult:
    ok: bool  # True - уверенно распознано, считаем цену; False - передать мастеру
    params: dict | None
    confidence: float
    reason: str = ""


def catalog(cfg: Config) -> str:
    c = cfg.calc
    return "\n".join(f"{g}: " + ", ".join(f"{o['id']} ({o['name']})" for o in c[g])
                     for g in ("length", "coating", "design"))


def make_client(cfg: Config):
    """AsyncAnthropic-клиент или None, если ключа нет."""
    if not cfg.anthropic_key:
        return None
    from anthropic import AsyncAnthropic

    return AsyncAnthropic(api_key=cfg.anthropic_key)


def parse(cfg: Config, raw: str) -> VisionResult:
    m = re.search(r"\{.*\}", raw, re.S)
    data = json.loads(m.group(0) if m else raw)
    conf = float(data.get("confidence", 0) or 0)
    if not data.get("is_nails", True):
        return VisionResult(False, None, conf, "not_nails")
    params = engine.clean_params(cfg, data)
    if params is None:
        return VisionResult(False, None, conf, "bad_params")
    if conf < cfg.calc["confidence_min"]:
        return VisionResult(False, params, conf, "low_confidence")
    return VisionResult(True, params, conf)


async def analyze_photo(cfg: Config, image: bytes, client, media_type: str = "image/jpeg") -> VisionResult | None:
    """VisionResult или None (нет ключа / ошибка API -> анкета кнопками). Исключения не выпускает."""
    if client is None:
        return None
    try:
        resp = await client.messages.create(
            model=cfg.ai_model,
            max_tokens=cfg.ai_max_tokens,
            system=SYSTEM_PROMPT + "\n\nСписки id:\n" + catalog(cfg),
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media_type,
                                             "data": base64.standard_b64encode(image).decode("ascii")}},
                {"type": "text", "text": "Фото дизайна от клиентки. Верни JSON."},
            ]}],
        )
        if resp.stop_reason == "refusal":
            return VisionResult(False, None, 0.0, "refusal")
        out = "".join(getattr(b, "text", "") for b in resp.content if getattr(b, "type", "") == "text")
        return parse(cfg, out)
    except Exception:  # noqa: BLE001 - любая ошибка API -> анкета, клиентка не остаётся без ответа
        log.exception("vision failed, falling back to questionnaire")
        return None
