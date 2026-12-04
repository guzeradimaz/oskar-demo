"""Тексты бота (HTML). Короткие: не больше 3 строк на сообщение, где возможно."""
from __future__ import annotations

from html import escape

from .config import Config
from .engine import Estimate, Result


def dur(m: int) -> str:
    h, r = divmod(int(m), 60)
    return f"{h} ч {r} мин" if h and r else f"{h} ч" if h else f"{r} мин"


def num(x: float) -> str:
    return (f"{x:g}").replace(".", ",")


def rng(p: list) -> str:
    return num(p[0]) if p[0] == p[1] else f"{num(p[0])}-{num(p[1])}"


def greeting(cfg: Config) -> str:
    return (f"Здравствуйте! Это бот студии <b>{escape(cfg.business['name'])}</b> 💅\n"
            "Пришлите фото дизайна - посчитаю цену и время.\n"
            "Или выберите кнопку ниже.")


def menu() -> str:
    return "Пришлите фото дизайна или выберите кнопку 👇"


def params_line(cfg: Config, p: dict) -> str:
    parts = [cfg.option("length", p["length"])["name"], cfg.option("coating", p["coating"])["name"].lower()]
    if p["designs"]:
        parts += [f"{cfg.option('design', d['id'])['name'].lower()} ×{d['nails']}" for d in p["designs"]]
    else:
        parts.append("однотон")
    return ", ".join(parts)


def estimate(cfg: Config, e: Estimate, from_photo: bool) -> str:
    head = "Вижу на фото" if from_photo else "Ваш вариант"
    return (f"{head}: {escape(params_line(cfg, e.params))}\n"
            f"<b>≈ {e.price_min}-{e.price_max} BYN, ~{dur(e.minutes)}</b>\n"
            "<i>Цена примерная, точно скажет мастер.</i>")


def quiz_q(cfg: Config, step: int) -> str:
    q = ["Какая длина?", "Какое покрытие?", "Какой дизайн?", "На скольких ногтях дизайн?"][step]
    return f"<b>Расчёт без фото</b> · {step + 1}/4\n{q}"


def photo_hint() -> str:
    return "Пришлите фото дизайна сюда в чат 📸\nПосчитаю цену и время за пару секунд."


def no_ai_fallback() -> str:
    return "Фото получила 👍 Посчитаю по 4 быстрым вопросам:"


def unsure_client() -> str:
    return "Тут нужен взгляд мастера 🙂 Передаю фото - ответ придёт сюда."


def handoff_client() -> str:
    return "Передаю мастеру - ответ придёт сюда."


def price_list(cfg: Config) -> str:
    out = ["<b>Прайс</b> <i>(примерно, демо)</i>"]
    for c in cfg.raw["categories"]:
        out.append(f"\n<b>{escape(c['name'])}</b>")
        for s in cfg.raw["services"]:
            if s["category"] == c["id"]:
                tail = "" if c["id"] == "design" else f", ~{dur(s['minutes'])}"
                out.append(f"• {escape(s['name'])} - {rng(s['price'])} BYN{tail}")
    out.append(f"\n<i>{escape(cfg.raw['price_note'])}</i>")
    return "\n".join(out)


def faq_answer(cfg: Config, fid: str) -> str:
    return escape(cfg.faq_items[fid]["answer"])


def answer(cfg: Config, r: Result) -> str:
    return "\n".join(faq_answer(cfg, f) for f in r.faq)


def unknown() -> str:
    return "Не поняла вопрос 🙈 Пришлите фото дизайна или выберите кнопку."


def reminder(cfg: Config, visit: dict, days: int) -> str:
    return (f"Пора на коррекцию 💅\nПосле визита прошло {days} дн. - {escape(visit['name'].lower())} уже отрастает.\n"
            "Выберите время:")


def admin_reply_to_client(text: str) -> str:
    return f"💬 <b>Мастер:</b>\n{escape(text)}"


def handoff_admin(name: str, username: str | None, question: str, history: list[tuple[str, str]],
                  extra: str = "") -> str:
    who = escape(name) + (f" (@{escape(username)})" if username else "")
    role = {"client": "👤", "bot": "🤖", "admin": "💅"}
    hist = "\n".join(f"{role.get(r, '•')} {escape(t[:160])}" for r, t in history[-6:])
    return (f"🔔 <b>Вопрос мастеру</b> от {who}\n«{escape(question[:300])}»"
            + (f"\n{escape(extra)}" if extra else "") + (f"\n\n<b>История:</b>\n{hist}" if hist else ""))
