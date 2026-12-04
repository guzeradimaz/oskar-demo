"""Инлайн-клавиатуры. Под каждым ответом клиенту - «Записаться» (ссылка на их DIKIDI). Своей записи у бота нет."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton as Btn
from aiogram.types import InlineKeyboardMarkup as Kb

from .config import Config

BOOK = "🗓 Записаться"


def book_btn(cfg: Config) -> Btn:
    return Btn(text=BOOK, url=cfg.booking_url)


def main_menu(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="📸 Рассчитать по фото", callback_data="ph")],
        [Btn(text="📝 Рассчитать без фото", callback_data="q")],
        [Btn(text="💰 Цены", callback_data="pr"), Btn(text="📍 Адрес", callback_data="f:address")],
        [Btn(text="⏳ Сколько держится", callback_data="f:wear"), Btn(text="💬 Мастеру", callback_data="ho")],
        [book_btn(cfg)],
    ])


def answer_kb(cfg: Config, *, master: bool = False) -> Kb:
    rows = [[book_btn(cfg)]]
    second = [Btn(text="← Меню", callback_data="m")]
    if master:
        second.append(Btn(text="💬 Мастеру", callback_data="ho"))
    rows.append(second)
    return Kb(inline_keyboard=rows)


def estimate_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [book_btn(cfg)],
        [Btn(text="✏️ Не так? Уточнить", callback_data="q"), Btn(text="💬 Мастеру", callback_data="hq")],
    ])


def address_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="🗺 Яндекс.Карты", url=cfg.business["maps"]["yandex"])],
        [book_btn(cfg)],
        [Btn(text="← Меню", callback_data="m")],
    ])


def quiz_kb(cfg: Config, step: int, prefix: str) -> Kb:
    c = cfg.calc
    if step == 3:
        opts = [(f"{n}" if n < 10 else "Все 10", str(n)) for n in c["nails_options"]]
        rows = [[Btn(text=t, callback_data=f"{prefix}:{v}") for t, v in opts]]
    else:
        group = ["length", "coating", "design"][step]
        rows = [[Btn(text=o["name"], callback_data=f"{prefix}:{o['id']}")] for o in c[group]]
    rows.append([Btn(text="← Меню", callback_data="m")])
    return Kb(inline_keyboard=rows)


def unknown_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="📸 Рассчитать по фото", callback_data="ph"), Btn(text="💰 Цены", callback_data="pr")],
        [Btn(text="💬 Передать мастеру", callback_data="hq")],
        [book_btn(cfg)],
    ])


def handoff_admin_kb(uid: int, hid: int) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="✍️ Ответить", callback_data=f"ar:{uid}"), Btn(text="✅ Визит проведён", callback_data=f"ad:{uid}")],
        [Btn(text="Закрыть вопрос", callback_data=f"hc:{hid}")],
    ])


def client_admin_kb(uid: int) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="✍️ Ответить", callback_data=f"ar:{uid}"), Btn(text="✅ Визит проведён", callback_data=f"ad:{uid}")],
    ])


def clients_kb(rows) -> Kb:
    return Kb(inline_keyboard=[[Btn(text=(r["name"] or str(r["id"]))[:40], callback_data=f"cl:{r['id']}")] for r in rows])


def visits_kb(cfg: Config, uid: int) -> Kb:
    rows = [[Btn(text=f"{v['name']} · {v['remind_days']} дн.", callback_data=f"dv:{uid}:{v['id']}")]
            for v in cfg.raw["visits"]]
    rows.append([Btn(text="Отмена", callback_data="ax")])
    return Kb(inline_keyboard=rows)
