"""Paths and settings. All state lives in the git repository so that every
(ephemeral) run sees the same history."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "content" / "posts"
IMAGES_DIR = ROOT / "content" / "images"
SETTINGS_PATH = ROOT / "config" / "settings.json"
LOG_PATH = ROOT / "logs" / "engine.log"

# Asia/Kolkata has no DST, so a fixed offset is exact and needs no tzdata.
IST = timezone(timedelta(hours=5, minutes=30), name="IST")

# Weekly sequence (Shweta, 30 Dec 2026; first used in the 5 Jan 2027 batch).
# Older records keep their old keys (educational, save_worthy, health_wellness).
CATEGORY_BY_WEEKDAY = {
    0: "client_story",       # a client's exact problem and solution, told as a story
    1: "personal_story",     # her own past, present or future plans
    2: "client_takeaways",   # something to save: lessons from her work with clients
    3: "trending",           # what trended in fitness/health in the previous week, and her take
    4: "myth_busting",       # one myth broken with a bold claim that is true
}
WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_settings(path: Path | None = None) -> dict:
    with open(path or SETTINGS_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def save_settings(settings: dict, path: Path | None = None) -> None:
    p = path or SETTINGS_PATH
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(settings, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def now_ist() -> datetime:
    return datetime.now(IST)
