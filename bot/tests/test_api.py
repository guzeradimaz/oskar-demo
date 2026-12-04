from aiohttp.test_utils import TestClient, TestServer

from oskar_bot.api import create_app

from .conftest import PHOTO
from .fakes import FRENCH_STONES, fake


async def _client(cfg, ai=None):
    c = TestClient(TestServer(create_app(cfg, ai)))
    await c.start_server()
    return c


async def test_estimate_and_answer(cfg):
    c = await _client(cfg)
    try:
        r = await c.post("/api/estimate", json={"length": "medium", "coating": "gel",
                                                "designs": [{"id": "french", "nails": 10}, {"id": "rhinestones", "nails": 2}]})
        d = await r.json()
        assert (d["price_min"], d["price_max"], d["minutes"]) == (55, 75, 120) and d["booking_url"].startswith("https://dikidi")
        assert (await c.post("/api/estimate", json={"length": "x"})).status == 400
        d = await (await c.post("/api/answer", json={"text": "где вы"})).json()
        assert "Короля 88" in d["text"]
        assert (await (await c.get("/api/health")).json())["ok"]
    finally:
        await c.close()


async def test_photo_endpoint(cfg):
    c = await _client(cfg)
    try:
        assert (await (await c.post("/api/photo", data=PHOTO, headers={"Content-Type": "image/jpeg"})).json())["kind"] == "quiz"
    finally:
        await c.close()
    c = await _client(cfg, fake(text=FRENCH_STONES))
    try:
        d = await (await c.post("/api/photo", data=PHOTO, headers={"Content-Type": "image/jpeg"})).json()
        assert d["kind"] == "estimate" and d["price_min"] == 55
    finally:
        await c.close()
