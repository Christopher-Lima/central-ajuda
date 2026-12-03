"""Aplicação WSGI para montar em /api/visitas junto da central estática."""
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

CONFIG = Path(__file__).with_name("config.json")


def application(environ, start_response):
    def reply(status, payload=None):
        start_response(status, [("Content-Type", "application/json"), ("Cache-Control", "no-store")])
        return [] if payload is None else [json.dumps(payload).encode()]

    method = environ["REQUEST_METHOD"]
    if method not in ("GET", "POST"):
        return reply("405 Method Not Allowed")
    try:
        config = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
        valid = {article["slug"] for article in config["artigos"]}
        if method == "POST":
            if environ.get("CONTENT_TYPE", "").split(";")[0] != "application/json":
                return reply("415 Unsupported Media Type")
            length = int(environ.get("CONTENT_LENGTH") or 0)
            if not 0 < length <= 512:
                return reply("400 Bad Request")
            data = json.loads(environ["wsgi.input"].read(length))
            if not isinstance(data, dict) or not isinstance(data.get("slug"), str) or data["slug"] not in valid:
                return reply("400 Bad Request")
        today = datetime.now(timezone.utc).date()
        cutoff = (today - timedelta(days=29)).isoformat()
        with closing(sqlite3.connect(os.environ["CENTRAL_VISITAS_DB"])) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS visitas (dia TEXT, slug TEXT, total INTEGER, PRIMARY KEY(dia,slug))")
            if method == "POST":
                db.execute("DELETE FROM visitas WHERE dia < ?", (cutoff,))
                db.execute("INSERT INTO visitas VALUES (?, ?, 1) ON CONFLICT(dia,slug) DO UPDATE SET total=total+1",
                           (today.isoformat(), data["slug"]))
                ranking = None
            else:
                rows = db.execute("SELECT slug FROM visitas WHERE dia BETWEEN ? AND ? GROUP BY slug ORDER BY SUM(total) DESC, slug",
                                  (cutoff, today.isoformat()))
                ranking = [slug for slug, in rows if slug in valid][:len(config["destaques"])]
    except (ValueError, UnicodeError):
        return reply("400 Bad Request")
    except (OSError, KeyError, sqlite3.Error):
        return reply("503 Service Unavailable")
    return reply("204 No Content") if method == "POST" else reply("200 OK", ranking)
