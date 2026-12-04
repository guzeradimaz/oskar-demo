"""Мини-HTTP API (aiohttp, порт 8821): здоровье, расчёт по параметрам, разбор фото и текста.

Задел под Instagram: обработчик вебхука Instagram Messaging API (Meta) скачивает фото из сообщения,
отправляет его в POST /api/photo и пересылает ответ через Graph API. См. README.
"""
from __future__ import annotations

from aiohttp import web

from . import engine, ops, texts, vision
from .config import Config

MAX_PHOTO = 8 * 1024 * 1024


def create_app(cfg: Config, ai_client=None) -> web.Application:
    app = web.Application(client_max_size=MAX_PHOTO + 1024)

    def est_json(e: engine.Estimate, source: str) -> dict:
        return {**e.as_dict(), "source": source, "text": ops.plain(texts.estimate(cfg, e, source == "photo")),
                "booking_url": cfg.booking_url}

    async def health(_req):
        return web.json_response({"ok": True, "ai": bool(ai_client), "booking_url": cfg.booking_url})

    async def estimate(req: web.Request):
        try:
            data = await req.json()
        except Exception:  # noqa: BLE001
            return web.json_response({"error": "json body expected"}, status=400)
        params = engine.clean_params(cfg, data if isinstance(data, dict) else {})
        if params is None:
            return web.json_response({"error": "unknown length/coating/design"}, status=400)
        return web.json_response(est_json(engine.estimate(cfg, params), "quiz"))

    async def photo(req: web.Request):
        body = await req.read()
        if not body:
            return web.json_response({"error": "image body expected"}, status=400)
        mt = req.content_type if req.content_type.startswith("image/") else "image/jpeg"
        res = await vision.analyze_photo(cfg, body, ai_client, mt)
        if res is None:
            return web.json_response({"kind": "quiz", "text": texts.no_ai_fallback()})
        if not res.ok:
            return web.json_response({"kind": "handoff", "reason": res.reason, "confidence": res.confidence,
                                      "text": ops.plain(texts.unsure_client())})
        return web.json_response({"kind": "estimate", **est_json(engine.estimate(cfg, res.params), "photo")})

    async def answer(req: web.Request):
        try:
            text = str((await req.json()).get("text", ""))[:1000]
        except Exception:  # noqa: BLE001
            return web.json_response({"error": "json body expected"}, status=400)
        r = engine.analyze(cfg, text)
        reply = {"answer": lambda: texts.answer(cfg, r), "price": lambda: texts.price_list(cfg),
                 "photo": texts.photo_hint, "greeting": lambda: texts.greeting(cfg),
                 "handoff": texts.handoff_client, "unknown": texts.unknown}[r.kind]()
        return web.json_response({**r.as_dict(), "text": ops.plain(reply), "booking_url": cfg.booking_url})

    app.router.add_get("/api/health", health)
    app.router.add_post("/api/estimate", estimate)
    app.router.add_post("/api/photo", photo)
    app.router.add_post("/api/answer", answer)
    return app
