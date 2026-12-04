"""Общие действия: отправка с записью в историю, передача мастеру (с фото), напоминания о коррекции."""
from __future__ import annotations

import logging
import re

from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, User

from . import keyboards as kb
from . import texts
from .config import Config
from .db import Repo

log = logging.getLogger(__name__)


def plain(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html)


def user_name(u: User) -> str:
    return " ".join(x for x in (u.first_name, u.last_name) if x) or str(u.id)


async def send(bot: Bot, repo: Repo, uid: int, html: str, markup: InlineKeyboardMarkup | None = None,
               role: str = "bot") -> None:
    await bot.send_message(uid, html, reply_markup=markup)
    repo.log(uid, role, plain(html))


async def handoff(bot: Bot, cfg: Config, repo: Repo, user: User, question: str, *,
                  photo: str | None = None, extra: str = "", client_text: str | None = None) -> int:
    """Клиентке - «передаю мастеру», каждому админу - вопрос (и фото) с историей и кнопками."""
    hid = repo.open_handoff(user.id, question, photo)
    await send(bot, repo, user.id, client_text or texts.handoff_client(), kb.answer_kb(cfg))
    card = texts.handoff_admin(user_name(user), user.username, question,
                               repo.history(user.id, cfg.handoff["history_messages"]), extra)
    if not cfg.admin_ids:
        log.warning("handoff #%s: ADMIN_IDS пуст, вопрос никому не отправлен", hid)
    for aid in cfg.admin_ids:
        try:
            markup = kb.handoff_admin_kb(user.id, hid)
            if photo:
                await bot.send_photo(aid, photo, caption=card[:1024], reply_markup=markup)
            else:
                await bot.send_message(aid, card, reply_markup=markup)
        except Exception:  # noqa: BLE001 - один недоступный админ не должен ронять остальных
            log.exception("cannot notify admin %s", aid)
    return hid


async def send_reminders(bot: Bot, cfg: Config, repo: Repo, user_id: int | None = None, force: bool = False) -> int:
    """Отправить «Пора на коррекцию», у которых подошёл срок (или все ожидающие пользователя - force)."""
    visits = repo.pending_visits(user_id) if force and user_id is not None else repo.due_visits(cfg.now())
    n = 0
    for v in visits:
        kind = cfg.visits[v.kind]
        try:
            await send(bot, repo, v.user_id, texts.reminder(cfg, kind, int(kind["remind_days"])), kb.answer_kb(cfg))
        except Exception:  # noqa: BLE001 - клиентка заблокировала бота и т.п.
            log.exception("reminder %s failed", v.id)
        repo.mark_sent(v.id)
        n += 1
    return n
