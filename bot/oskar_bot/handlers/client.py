"""Клиентка: фото дизайна -> цена «от-до» и время, анкета без фото, цены/адрес/носка, вопрос мастеру."""
from __future__ import annotations

import io

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import engine, ops, texts, vision
from .. import keyboards as kb
from ..config import Config
from ..db import Repo
from ..states import Client

router = Router(name="client")


def _seen(repo: Repo, u) -> None:
    repo.touch_user(u.id, ops.user_name(u), u.username)


async def _menu(bot: Bot, cfg: Config, repo: Repo, uid: int, first: bool = False) -> None:
    await ops.send(bot, repo, uid, texts.greeting(cfg) if first else texts.menu(), kb.main_menu(cfg))


@router.message(CommandStart())
async def start(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", "/start")
    await _menu(bot, cfg, repo, m.from_user.id, first=True)


@router.message(Command("menu"))
async def menu_cmd(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    await _menu(bot, cfg, repo, m.from_user.id)


@router.message(Command("price"))
async def price_cmd(m: Message, bot: Bot, cfg: Config, repo: Repo):
    _seen(repo, m.from_user)
    await ops.send(bot, repo, m.from_user.id, texts.price_list(cfg), kb.answer_kb(cfg))


@router.callback_query(F.data == "m")
async def menu_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    await c.answer()
    await _menu(bot, cfg, repo, c.from_user.id)


@router.callback_query(F.data == "pr")
async def price_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    await ops.send(bot, repo, c.from_user.id, texts.price_list(cfg), kb.answer_kb(cfg))


@router.callback_query(F.data == "ph")
async def photo_hint_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    await ops.send(bot, repo, c.from_user.id, texts.photo_hint(), kb.answer_kb(cfg))


async def send_faq(bot: Bot, cfg: Config, repo: Repo, uid: int, fid: str) -> None:
    markup = kb.address_kb(cfg) if fid == "address" else kb.answer_kb(cfg)
    await ops.send(bot, repo, uid, texts.faq_answer(cfg, fid), markup)


@router.callback_query(F.data.startswith("f:"))
async def faq_item(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    if c.data[2:] in cfg.faq_items:
        await send_faq(bot, cfg, repo, c.from_user.id, c.data[2:])


# --- расчёт ---
async def send_estimate(bot: Bot, cfg: Config, repo: Repo, uid: int, params: dict, source: str) -> engine.Estimate:
    e = engine.estimate(cfg, params)
    repo.save_estimate(uid, source, e)
    await ops.send(bot, repo, uid, texts.estimate(cfg, e, from_photo=source == "photo"), kb.estimate_kb(cfg))
    return e


def quiz_params(parts: list[str]) -> dict | None:
    """q:<length>:<coating>:<design>[:<nails>] -> параметры, если анкета закончена."""
    if len(parts) == 3 and parts[2] == "plain":
        return {"length": parts[0], "coating": parts[1], "designs": []}
    if len(parts) == 4:
        return {"length": parts[0], "coating": parts[1], "designs": [{"id": parts[2], "nails": parts[3]}]}
    return None


@router.callback_query(F.data.startswith("q"))
async def quiz(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    parts = c.data.split(":")[1:]
    uid = c.from_user.id
    done = quiz_params(parts)
    if done is not None:
        params = engine.clean_params(cfg, done)
        if params is not None:
            await send_estimate(bot, cfg, repo, uid, params, "quiz")
            return
        parts = []
    await ops.send(bot, repo, uid, texts.quiz_q(cfg, len(parts)), kb.quiz_kb(cfg, len(parts), ":".join(["q", *parts])))


async def photo_bytes(bot: Bot, file_id: str) -> bytes:
    buf = io.BytesIO()
    await bot.download(file_id, destination=buf)
    return buf.getvalue()


@router.message(F.photo)
async def on_photo(m: Message, bot: Bot, cfg: Config, repo: Repo, ai_client=None):
    _seen(repo, m.from_user)
    uid, file_id = m.from_user.id, m.photo[-1].file_id
    repo.log(uid, "client", "[фото дизайна]" + (f" {m.caption}" if m.caption else ""))
    res = None
    if ai_client is not None:
        res = await vision.analyze_photo(cfg, await photo_bytes(bot, file_id), ai_client)
    if res is None:  # нет ключа или ошибка API -> анкета с теми же параметрами
        await ops.send(bot, repo, uid, texts.no_ai_fallback())
        await ops.send(bot, repo, uid, texts.quiz_q(cfg, 0), kb.quiz_kb(cfg, 0, "q"))
        return
    if not res.ok:
        extra = f"Бот не уверен ({res.reason}, {res.confidence:.0%})"
        if res.params:
            e = engine.estimate(cfg, res.params)
            extra += f": похоже на {texts.params_line(cfg, res.params)}, ≈ {e.price_min}-{e.price_max} BYN"
        await ops.handoff(bot, cfg, repo, m.from_user, m.caption or "Фото дизайна: сколько будет?",
                          photo=file_id, extra=extra, client_text=texts.unsure_client())
        return
    await send_estimate(bot, cfg, repo, uid, res.params, "photo")


# --- вопрос мастеру ---
@router.callback_query(F.data == "ho")
async def ask_master(c: CallbackQuery, bot: Bot, repo: Repo, state: FSMContext):
    await c.answer()
    await state.set_state(Client.ask_master)
    await ops.send(bot, repo, c.from_user.id, "Напишите вопрос одним сообщением - передам мастеру.")


@router.callback_query(F.data == "hq")
async def handoff_last(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    last = next((t for r, t in reversed(repo.history(c.from_user.id, 20)) if r == "client" and not t.startswith("/")),
                "(вопрос в истории диалога)")
    await ops.handoff(bot, cfg, repo, c.from_user, last)


@router.message(StateFilter(Client.ask_master), F.text)
async def ask_master_text(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", m.text)
    await ops.handoff(bot, cfg, repo, m.from_user, m.text)


# --- свободный текст ---
async def respond(bot: Bot, cfg: Config, repo: Repo, user, text: str) -> engine.Result:
    res = engine.analyze(cfg, text)
    uid = user.id
    if res.kind == "handoff":
        await ops.handoff(bot, cfg, repo, user, text)
    elif res.kind == "photo":
        await ops.send(bot, repo, uid, texts.photo_hint(), kb.answer_kb(cfg))
    elif res.kind == "price":
        await ops.send(bot, repo, uid, texts.price_list(cfg), kb.answer_kb(cfg))
    elif res.kind == "greeting":
        await _menu(bot, cfg, repo, uid, first=True)
    elif res.kind == "answer":
        if res.faq == ["address"]:
            await send_faq(bot, cfg, repo, uid, "address")
        else:
            await ops.send(bot, repo, uid, texts.answer(cfg, res), kb.answer_kb(cfg, master=True))
    else:
        await ops.send(bot, repo, uid, texts.unknown(), kb.unknown_kb(cfg))
    return res


@router.message(F.text & ~F.text.startswith("/"))
async def free_text(m: Message, bot: Bot, cfg: Config, repo: Repo):
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", m.text)
    await respond(bot, cfg, repo, m.from_user, m.text)
