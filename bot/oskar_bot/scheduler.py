"""Фоновая проверка напоминаний о коррекции."""
from __future__ import annotations

import asyncio
import logging

from aiogram import Bot

from .config import Config
from .db import Repo
from .ops import send_reminders

log = logging.getLogger(__name__)


async def tick(bot: Bot, cfg: Config, repo: Repo) -> int:
    return await send_reminders(bot, cfg, repo)


async def reminders_loop(bot: Bot, cfg: Config, repo: Repo, every: int = 60) -> None:
    while True:
        try:
            n = await tick(bot, cfg, repo)
            if n:
                log.info("sent %s correction reminders", n)
        except Exception:  # noqa: BLE001
            log.exception("reminders tick failed")
        await asyncio.sleep(every)
