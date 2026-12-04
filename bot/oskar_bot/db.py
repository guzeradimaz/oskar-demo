"""SQLite: клиентки, история диалога, расчёты, вопросы мастеру, визиты и напоминания о коррекции."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from .config import Config
from .engine import Estimate

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL DEFAULT '', username TEXT, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, role TEXT NOT NULL, text TEXT NOT NULL, at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS estimates (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, source TEXT NOT NULL, params TEXT NOT NULL,
  price_min INTEGER NOT NULL, price_max INTEGER NOT NULL, minutes INTEGER NOT NULL, at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS handoffs (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, question TEXT NOT NULL, photo TEXT,
  status TEXT NOT NULL DEFAULT 'open', at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS visits (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, kind TEXT NOT NULL,
  done_at TEXT NOT NULL, remind_at TEXT NOT NULL, sent_at TEXT
);
CREATE INDEX IF NOT EXISTS ix_msg_user ON messages(user_id, id);
CREATE INDEX IF NOT EXISTS ix_visit_due ON visits(sent_at, remind_at);
"""


@dataclass
class Visit:
    id: int
    user_id: int
    kind: str
    done_at: datetime
    remind_at: datetime
    sent_at: datetime | None


def _dt(s: str | None) -> datetime | None:
    return datetime.fromisoformat(s) if s else None


class Repo:
    def __init__(self, cfg: Config, path: str | None = None):
        self.cfg = cfg
        path = path or cfg.db_path
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def _now(self) -> str:
        return self.cfg.now().isoformat()

    # --- users / messages ---
    def touch_user(self, uid: int, name: str, username: str | None) -> None:
        self.db.execute(
            "INSERT INTO users(id, name, username, created_at) VALUES(?,?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET name=excluded.name, username=excluded.username",
            (uid, name, username, self._now()))
        self.db.commit()

    def user(self, uid: int) -> sqlite3.Row | None:
        return self.db.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()

    def recent_clients(self, limit: int = 8) -> list[sqlite3.Row]:
        return self.db.execute(
            "SELECT u.* FROM users u JOIN messages m ON m.user_id=u.id AND m.role='client' "
            "GROUP BY u.id ORDER BY MAX(m.id) DESC LIMIT ?", (limit,)).fetchall()

    def log(self, uid: int, role: str, text: str) -> None:
        self.db.execute("INSERT INTO messages(user_id, role, text, at) VALUES(?,?,?,?)", (uid, role, text, self._now()))
        self.db.commit()

    def history(self, uid: int, limit: int) -> list[tuple[str, str]]:
        rows = self.db.execute("SELECT role, text FROM messages WHERE user_id=? ORDER BY id DESC LIMIT ?",
                               (uid, limit)).fetchall()
        return [(r["role"], r["text"]) for r in reversed(rows)]

    # --- estimates ---
    def save_estimate(self, uid: int, source: str, e: Estimate) -> None:
        self.db.execute("INSERT INTO estimates(user_id, source, params, price_min, price_max, minutes, at) "
                        "VALUES(?,?,?,?,?,?,?)",
                        (uid, source, json.dumps(e.params, ensure_ascii=False), e.price_min, e.price_max,
                         e.minutes, self._now()))
        self.db.commit()

    def stats_today(self) -> dict:
        day = self.cfg.now().date().isoformat()
        rows = self.db.execute("SELECT source, COUNT(*) n FROM estimates WHERE substr(at,1,10)=? GROUP BY source",
                               (day,)).fetchall()
        out = {"photo": 0, "quiz": 0}
        out.update({r["source"]: r["n"] for r in rows})
        return out

    # --- handoffs ---
    def open_handoff(self, uid: int, question: str, photo: str | None = None) -> int:
        cur = self.db.execute("INSERT INTO handoffs(user_id, question, photo, at) VALUES(?,?,?,?)",
                              (uid, question, photo, self._now()))
        self.db.commit()
        return int(cur.lastrowid)

    def handoff(self, hid: int) -> sqlite3.Row | None:
        return self.db.execute("SELECT * FROM handoffs WHERE id=?", (hid,)).fetchone()

    def set_handoff(self, hid: int, status: str) -> None:
        self.db.execute("UPDATE handoffs SET status=? WHERE id=?", (status, hid))
        self.db.commit()

    def open_handoffs(self) -> list[sqlite3.Row]:
        return self.db.execute("SELECT * FROM handoffs WHERE status='open' ORDER BY id").fetchall()

    # --- visits / reminders ---
    def mark_visit(self, uid: int, kind: str, when: datetime | None = None) -> Visit:
        v = self.cfg.visits[kind]
        done = when or self.cfg.now()
        remind = done + timedelta(days=int(v["remind_days"]))
        cur = self.db.execute("INSERT INTO visits(user_id, kind, done_at, remind_at) VALUES(?,?,?,?)",
                              (uid, kind, done.isoformat(), remind.isoformat()))
        self.db.commit()
        return self.visit(int(cur.lastrowid))

    def visit(self, vid: int) -> Visit:
        r = self.db.execute("SELECT * FROM visits WHERE id=?", (vid,)).fetchone()
        return Visit(r["id"], r["user_id"], r["kind"], _dt(r["done_at"]), _dt(r["remind_at"]), _dt(r["sent_at"]))

    def due_visits(self, now: datetime) -> list[Visit]:
        rows = self.db.execute("SELECT id FROM visits WHERE sent_at IS NULL AND remind_at<=? ORDER BY remind_at",
                               (now.isoformat(),)).fetchall()
        return [self.visit(r["id"]) for r in rows]

    def pending_visits(self, uid: int) -> list[Visit]:
        rows = self.db.execute("SELECT id FROM visits WHERE sent_at IS NULL AND user_id=? ORDER BY remind_at",
                               (uid,)).fetchall()
        return [self.visit(r["id"]) for r in rows]

    def mark_sent(self, vid: int) -> None:
        self.db.execute("UPDATE visits SET sent_at=? WHERE id=?", (self._now(), vid))
        self.db.commit()

    # --- demo ---
    def reset_user(self, uid: int) -> None:
        for t in ("messages", "handoffs", "visits", "estimates"):
            self.db.execute(f"DELETE FROM {t} WHERE user_id=?", (uid,))
        self.db.execute("DELETE FROM users WHERE id=?", (uid,))
        self.db.commit()
