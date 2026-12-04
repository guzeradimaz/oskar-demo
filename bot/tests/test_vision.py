"""Claude vision только распознаёт параметры. Реальный API не вызывается: клиент - подделка."""
import base64

from oskar_bot import engine, vision

from .conftest import PHOTO
from .fakes import FRENCH_STONES, fake


async def test_no_key_no_client(cfg):
    assert vision.make_client(cfg) is None
    assert await vision.analyze_photo(cfg, PHOTO, None) is None


async def test_request_shape_and_result(cfg):
    c = fake(text=FRENCH_STONES)
    r = await vision.analyze_photo(cfg, PHOTO, c)
    assert r.ok and r.params["designs"][1] == {"id": "rhinestones", "nails": 2}
    call = c.messages.calls[0]
    assert call["model"] == "claude-sonnet-5"
    img = call["messages"][0]["content"][0]
    assert img["type"] == "image" and base64.b64decode(img["source"]["data"]) == PHOTO
    assert "НЕ называешь цену" in call["system"] and "rhinestones" in call["system"]


async def test_model_price_never_used(cfg):
    # даже если модель «назовёт цену», считается она только по config.json
    c = fake(text='Это стоит 20 BYN. ' + FRENCH_STONES)
    r = await vision.analyze_photo(cfg, PHOTO, c)
    e = engine.estimate(cfg, r.params)
    assert (e.price_min, e.price_max) == (55, 75)


async def test_low_confidence_not_nails_and_errors(cfg):
    low = await vision.analyze_photo(cfg, PHOTO, fake(text=FRENCH_STONES.replace("0.86", "0.3")))
    assert not low.ok and low.reason == "low_confidence" and low.params
    nn = await vision.analyze_photo(cfg, PHOTO, fake(text='{"is_nails": false, "confidence": 0.9}'))
    assert not nn.ok and nn.reason == "not_nails"
    assert (await vision.analyze_photo(cfg, PHOTO, fake(text="", stop="refusal"))).reason == "refusal"
    assert await vision.analyze_photo(cfg, PHOTO, fake(exc=RuntimeError("network"))) is None
    assert await vision.analyze_photo(cfg, PHOTO, fake(text="не JSON")) is None


def test_make_client_with_key_builds_sdk_client(cfg):
    cfg.anthropic_key = "sk-test-not-real"
    from anthropic import AsyncAnthropic
    assert isinstance(vision.make_client(cfg), AsyncAnthropic)  # объект создаётся, запросов не делаем
