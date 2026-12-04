"""Сценарии через dispatcher с фейковой сессией: ни одного запроса в Telegram и Claude."""
import datetime as dt

from aiogram.methods import SendPhoto

from oskar_bot import scheduler
from oskar_bot.keyboards import BOOK

from .conftest import ADMIN, CLIENT, DIKIDI, NOW, OTHER, build_env, cb, msg, photo_msg
from .fakes import FRENCH_STONES, fake


def has_book(s, uid):
    return any(b.text == BOOK and b.url == DIKIDI for b in s.buttons(uid, last_only=True))


async def test_start_menu(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "/start"))
    assert "Oskar" in s.last(CLIENT).text and "фото дизайна" in s.last(CLIENT).text
    assert has_book(s, CLIENT)


async def test_photo_with_ai_gives_price_and_dikidi(cfg, repo):
    c = fake(text=FRENCH_STONES)
    dp, bot, s = build_env(cfg, repo, c)
    await dp.feed_update(bot, photo_msg(CLIENT, "хочу такой, сколько будет?"))
    t = s.last(CLIENT).text
    assert "френч ×10" in t and "стразы ×2" in t and "≈ 55-75 BYN, ~2 ч" in t
    assert has_book(s, CLIENT)
    assert len(c.messages.calls) == 1
    assert repo.stats_today()["photo"] == 1
    assert s.photos(ADMIN) == []  # мастера не дёргаем


async def test_photo_without_key_falls_back_to_questionnaire(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, photo_msg(CLIENT))
    assert "4 быстрым вопросам" in s.texts(CLIENT)[-2]
    assert "1/4" in s.last(CLIENT).text
    for data in ["q:medium", "q:medium:gel", "q:medium:gel:french"]:
        await dp.feed_update(bot, cb(CLIENT, data))
    assert "4/4" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "q:medium:gel:french:10"))
    t = s.last(CLIENT).text
    assert "Ваш вариант" in t and "BYN" in t
    assert has_book(s, CLIENT)
    assert repo.stats_today()["quiz"] == 1


async def test_questionnaire_plain_skips_nails_step(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "q:short:gel:plain"))
    assert "≈ 45-50 BYN, ~1 ч 30 мин" in s.last(CLIENT).text


async def test_questionnaire_garbage_restarts(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "q:huge:gel:plain"))
    assert "1/4" in s.last(CLIENT).text


async def test_low_confidence_photo_goes_to_master_with_photo(cfg, repo):
    dp, bot, s = build_env(cfg, repo, fake(text=FRENCH_STONES.replace("0.86", "0.35")))
    await dp.feed_update(bot, photo_msg(CLIENT, "а такой сделаете?"))
    assert "Передаю фото" in s.last(CLIENT).text and has_book(s, CLIENT)
    card = s.photos(ADMIN)[-1]
    assert isinstance(card, SendPhoto) and card.photo == "big-photo"
    assert "а такой сделаете?" in card.caption and "low_confidence" in card.caption and "55-75" in card.caption
    assert [b.callback_data for b in s.buttons(ADMIN, kinds=(SendPhoto,))] == [f"ar:{CLIENT}", f"ad:{CLIENT}", "hc:1"]


async def test_master_replies_from_bot(cfg, repo):
    dp, bot, s = build_env(cfg, repo, fake(text='{"is_nails": false, "confidence": 0.9}'))
    await dp.feed_update(bot, photo_msg(CLIENT))
    await dp.feed_update(bot, cb(ADMIN, f"ar:{CLIENT}"))
    await dp.feed_update(bot, msg(ADMIN, "Это педикюр, будет около 70 BYN. Записать?"))
    t = s.last(CLIENT).text
    assert "Мастер" in t and "70 BYN" in t and has_book(s, CLIENT)
    assert repo.handoff(1)["status"] == "answered"


async def test_auto_answers_have_dikidi(env):
    dp, bot, s = env
    for u, needle in [(msg(CLIENT, "где вы находитесь?"), "Короля 88"), (msg(CLIENT, "сколько держится покрытие"), "3-4 недели"),
                      (msg(CLIENT, "сколько стоит маникюр"), "Прайс"), (msg(CLIENT, "хочу такой дизайн"), "фото"),
                      (cb(CLIENT, "pr"), "примерно"), (cb(CLIENT, "f:wear"), "коррекция"), (cb(CLIENT, "ph"), "фото")]:
        await dp.feed_update(bot, u)
        assert needle in s.last(CLIENT).text, u
        assert has_book(s, CLIENT), u


async def test_unknown_and_handoff_button(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "абырвалг"))
    assert "Не поняла" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "hq"))
    assert "абырвалг" in s.last(ADMIN).text


async def test_ask_master_button(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "ho"))
    await dp.feed_update(bot, msg(CLIENT, "Можно прийти вдвоём с подругой?"))
    assert "вдвоём" in s.last(ADMIN).text


async def test_non_admin_cannot_mark_visit(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, cb(OTHER, f"dv:{CLIENT}:mani"))
    assert repo.pending_visits(CLIENT) == []


async def test_visit_then_correction_reminder_after_3_weeks(env, cfg, repo):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "/start"))
    await dp.feed_update(bot, cb(ADMIN, f"ad:{CLIENT}"))
    assert any(b.callback_data == f"dv:{CLIENT}:mani" for b in s.buttons(ADMIN, last_only=True))
    await dp.feed_update(bot, cb(ADMIN, f"dv:{CLIENT}:mani"))
    assert "26.12" in s.last(ADMIN).text and "21 дн" in s.last(ADMIN).text
    n = len(s.sent(CLIENT))
    cfg.now = lambda: NOW + dt.timedelta(days=20)
    assert await scheduler.tick(bot, cfg, repo) == 0
    cfg.now = lambda: NOW + dt.timedelta(days=21)
    assert await scheduler.tick(bot, cfg, repo) == 1
    assert len(s.sent(CLIENT)) == n + 1
    assert "Пора на коррекцию" in s.last(CLIENT).text and has_book(s, CLIENT)
    assert await scheduler.tick(bot, cfg, repo) == 0  # повторно не шлём


async def test_admin_home_and_clients(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "q:short:gel:plain"))
    await dp.feed_update(bot, msg(CLIENT, "где вы"))
    await dp.feed_update(bot, msg(ADMIN, "/admin"))
    assert "по анкете <b>1</b>" in s.last(ADMIN).text
    await dp.feed_update(bot, msg(ADMIN, "/clients"))
    assert any(b.callback_data == f"cl:{CLIENT}" for b in s.buttons(ADMIN, last_only=True))
    await dp.feed_update(bot, cb(ADMIN, f"cl:{CLIENT}"))
    assert "где вы" in s.last(ADMIN).text


async def test_demo_commands(env, cfg, repo):
    dp, bot, s = env
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER in cfg.admin_ids
    repo.touch_user(CLIENT, "U", "u")
    repo.mark_visit(CLIENT, "mani")
    await dp.feed_update(bot, msg(CLIENT, "/demo_remind"))
    assert "Пора на коррекцию" in s.last(CLIENT).text
    await dp.feed_update(bot, msg(CLIENT, "/demo_reset"))
    assert repo.user(CLIENT) is None and repo.history(CLIENT, 10) == []
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids


async def test_demo_commands_off_without_demo_mode(env, cfg):
    dp, bot, s = env
    cfg.demo_mode = False
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids
