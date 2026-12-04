"""Правила без ИИ: расчёт цены дизайна по параметрам и разбор текстовых вопросов.

Те же правила портированы в public/shared/engine.js (эмуляторы); tests/test_js_engine.py сверяет результаты.
"""
from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass, field

from .config import Config

MAX_FAQ = 2


@dataclass
class Result:
    kind: str  # answer | price | photo | greeting | handoff | unknown
    faq: list[str] = field(default_factory=list)
    reason: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class Estimate:
    price_min: int
    price_max: int
    minutes: int
    params: dict

    def as_dict(self) -> dict:
        return asdict(self)


def norm(text: str) -> str:
    t = (text or "").lower().replace("ё", "е")
    t = re.sub(r"[^\w\s]", " ", t)
    return " " + re.sub(r"\s+", " ", t).strip() + " "


def _has(t: str, keys: list[str]) -> bool:
    return any(k in t for k in keys)


def analyze(cfg: Config, text: str) -> Result:
    t, f = norm(text), cfg.faq
    if _has(t, cfg.handoff["human_keys"]):
        return Result("handoff", reason="human")
    if _has(t, f["photo_keys"]):
        return Result("photo")
    faq = [it["id"] for it in f["items"] if _has(t, it["keys"])][:MAX_FAQ]
    if faq:
        return Result("answer", faq=faq)
    if _has(t, f["price_keys"]):
        return Result("price")
    if _has(t, f["greeting_keys"]):
        return Result("greeting")
    return Result("unknown")


def clean_params(cfg: Config, p: dict) -> dict | None:
    """Проверяет параметры (из анкеты или от ИИ) по config.json. None - если что-то не из списка."""
    c = cfg.calc
    length, coating = p.get("length"), p.get("coating")
    if not cfg.option("length", length) or not cfg.option("coating", coating):
        return None
    designs = []
    for d in p.get("designs") or []:
        did = d.get("id")
        if did == "plain" or not cfg.option("design", did):
            continue
        try:
            n = int(d.get("nails", 0))
        except (TypeError, ValueError):
            return None
        n = max(0, min(10, n))
        if n:
            designs.append({"id": did, "nails": n})
    return {"length": length, "coating": coating, "designs": designs}


def estimate(cfg: Config, params: dict) -> Estimate:
    c = cfg.calc
    ln, co = cfg.option("length", params["length"]), cfg.option("coating", params["coating"])
    lo = c["base"]["price"][0] + ln["price"][0] + co["price"][0]
    hi = c["base"]["price"][1] + ln["price"][1] + co["price"][1]
    mins = c["base"]["minutes"] + ln["minutes"] + co["minutes"]
    for d in params["designs"]:
        o = cfg.option("design", d["id"])
        lo += o["per_nail"][0] * d["nails"]
        hi += o["per_nail"][1] * d["nails"]
        mins += o["minutes_per_nail"] * d["nails"]
    r, mr = c["round_to"], c["minutes_round_to"]
    lo_r = int(math.floor(lo / r + 1e-9) * r)
    hi_r = int(math.ceil(hi / r - 1e-9) * r)
    mins_r = int(math.floor(mins / mr + 0.5) * mr)
    return Estimate(lo_r, hi_r, mins_r, params)
