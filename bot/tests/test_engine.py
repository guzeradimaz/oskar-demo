from oskar_bot import engine, texts

FS = {"length": "medium", "coating": "gel", "designs": [{"id": "french", "nails": 10}, {"id": "rhinestones", "nails": 2}]}


def test_french_with_rhinestones_estimate(cfg):
    e = engine.estimate(cfg, engine.clean_params(cfg, FS))
    assert (e.price_min, e.price_max, e.minutes) == (55, 75, 120)
    assert "≈ 55-75 BYN, ~2 ч" in texts.estimate(cfg, e, True)


def test_plain_short_is_base_price(cfg):
    e = engine.estimate(cfg, engine.clean_params(cfg, {"length": "short", "coating": "gel", "designs": []}))
    assert (e.price_min, e.price_max, e.minutes) == (45, 50, 90)


def test_extension_painting_is_more_expensive_and_longer(cfg):
    a = engine.estimate(cfg, engine.clean_params(cfg, {"length": "long", "coating": "ext",
                                                       "designs": [{"id": "painting", "nails": 4}]}))
    assert a.price_min >= 95 and a.minutes >= 180


def test_clean_params_rejects_unknown_and_clamps(cfg):
    assert engine.clean_params(cfg, {"length": "xxl", "coating": "gel"}) is None
    p = engine.clean_params(cfg, {"length": "short", "coating": "gel",
                                  "designs": [{"id": "french", "nails": 25}, {"id": "glitter", "nails": 2}, {"id": "plain", "nails": 10}]})
    assert p["designs"] == [{"id": "french", "nails": 10}]


def test_analyze(cfg):
    a = lambda t: engine.analyze(cfg, t)
    assert a("Где вы находитесь?").faq == ["address"]
    assert a("сколько держится гель-лак").faq == ["wear"]
    assert a("хочу такой, сколько будет?").kind == "photo"
    assert a("сколько стоит маникюр").kind == "price"
    assert a("позовите мастера").kind == "handoff"
    assert a("Добрый день").kind == "greeting"
    assert a("абырвалг").kind == "unknown"


def test_every_price_marked_approximate(cfg):
    assert "примерн" in texts.price_list(cfg).lower()
    assert "примерн" in cfg.raw["_note"].lower()
