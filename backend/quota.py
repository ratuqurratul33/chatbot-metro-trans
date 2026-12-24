"""Batas harian panggilan penyedia model."""

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

DAILY_LIMIT = 30
WIB = timezone(timedelta(hours=7))
DEFAULT_DB = Path(__file__).resolve().parents[1] / ".runtime" / "llm-quota.sqlite3"


class DailyQuotaExceeded(RuntimeError):
    def __init__(self, provider):
        super().__init__(f"Kuota {provider} hari ini sudah habis. Kuota kembali pukul 00.00 WIB.")


def quota_connection():
    path = Path(os.getenv("LLM_QUOTA_DB") or DEFAULT_DB)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=15)
    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS daily_calls (
                provider TEXT NOT NULL,
                day TEXT NOT NULL,
                calls INTEGER NOT NULL,
                PRIMARY KEY (provider, day)
            )
        """)
    except Exception:
        connection.close()
        raise
    return connection


def quota_status():
    day = datetime.now(WIB).date().isoformat()
    connection = quota_connection()
    try:
        counts = dict(connection.execute("SELECT provider, calls FROM daily_calls WHERE day = ?", (day,)))
    finally:
        connection.close()
    return {
        "limit": DAILY_LIMIT,
        "remaining": {
            provider: max(0, DAILY_LIMIT - counts.get(provider, 0))
            for provider in ("Gemini", "Groq")
        },
    }


def reserve_call(provider):
    day = datetime.now(WIB).date().isoformat()
    connection = quota_connection()
    try:
        with connection:
            result = connection.execute("""
                INSERT INTO daily_calls VALUES (?, ?, 1)
                ON CONFLICT(provider, day) DO UPDATE SET calls = calls + 1
                WHERE calls < ?
            """, (provider, day, DAILY_LIMIT))
            if result.rowcount == 0:
                raise DailyQuotaExceeded(provider)
    finally:
        connection.close()


def count_gemini(_request):
    reserve_call("Gemini")


def count_groq(_request):
    reserve_call("Groq")


def quota_error(error):
    while error is not None:
        if isinstance(error, DailyQuotaExceeded):
            return error
        error = error.__cause__ or error.__context__
    return None
