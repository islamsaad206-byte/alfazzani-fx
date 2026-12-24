import json
import sqlite3
from pathlib import Path

DB_PATH = Path("radar.db")

def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS fx_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                base_currency TEXT NOT NULL,
                source TEXT NOT NULL,
                provider_update_utc TEXT,
                fetched_at_utc TEXT NOT NULL,
                rates_json TEXT NOT NULL
            )
            """
        )
        conn.commit()

def save_fx_snapshot(base: str, source: str, provider_update: str | None, fetched_at: str, rates: dict) -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO fx_snapshots (base_currency, source, provider_update_utc, fetched_at_utc, rates_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (base, source, provider_update, fetched_at, json.dumps(rates, ensure_ascii=False)),
        )
        conn.commit()

def get_fx_history(limit: int = 10) -> list[dict]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, base_currency, source, provider_update_utc, fetched_at_utc, rates_json
            FROM fx_snapshots
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [
        {
            "id": r["id"],
            "base": r["base_currency"],
            "source": r["source"],
            "provider_update_utc": r["provider_update_utc"],
            "fetched_at_utc": r["fetched_at_utc"],
            "rates": json.loads(r["rates_json"]),
        }
        for r in rows
    ]

def save_pre_market_brief(brief: dict) -> int:
    init_db()
    generated_at = brief.get("generated_at_utc", "")
    pressure = brief.get("news_pressure_level", "calm")
    payload_json = json.dumps(brief, ensure_ascii=False)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pre_market_briefs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                generated_at_utc TEXT NOT NULL,
                news_pressure_level TEXT NOT NULL,
                payload_json TEXT NOT NULL
            )
            """
        )
        cur = conn.execute(
            """
            INSERT INTO pre_market_briefs (generated_at_utc, news_pressure_level, payload_json)
            VALUES (?, ?, ?)
            """,
            (generated_at, pressure, payload_json),
        )
        conn.commit()
        return int(cur.lastrowid)

def get_pre_market_history(limit: int = 10) -> list[dict]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pre_market_briefs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                generated_at_utc TEXT NOT NULL,
                news_pressure_level TEXT NOT NULL,
                payload_json TEXT NOT NULL
            )
            """
        )
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, generated_at_utc, news_pressure_level, payload_json
            FROM pre_market_briefs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [
        {
            "id": r["id"],
            "generated_at_utc": r["generated_at_utc"],
            "news_pressure_level": r["news_pressure_level"],
            "brief": json.loads(r["payload_json"]),
        }
        for r in rows
    ]

def save_parallel_fx_rate(currency: str, rate_per_usd: float, source: str, recorded_at_utc: str, note: str = "") -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS parallel_fx_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                currency TEXT NOT NULL,
                rate_per_usd REAL NOT NULL,
                source TEXT NOT NULL,
                recorded_at_utc TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            )
            """
        )
        cur = conn.execute(
            """
            INSERT INTO parallel_fx_rates (currency, rate_per_usd, source, recorded_at_utc, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (currency.upper(), float(rate_per_usd), source.strip(), recorded_at_utc, note.strip()),
        )
        conn.commit()
        return int(cur.lastrowid)

def get_parallel_fx_rates(limit: int = 10) -> list[dict]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS parallel_fx_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                currency TEXT NOT NULL,
                rate_per_usd REAL NOT NULL,
                source TEXT NOT NULL,
                recorded_at_utc TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            )
            """
        )
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, currency, rate_per_usd, source, recorded_at_utc, note
            FROM parallel_fx_rates
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]

def init_radar_v2_tables() -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS fx_candles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                market TEXT NOT NULL,
                bucket_label TEXT NOT NULL,
                open_rate REAL NOT NULL,
                high_rate REAL NOT NULL,
                low_rate REAL NOT NULL,
                close_rate REAL NOT NULL,
                created_at_utc TEXT NOT NULL
            )
            """
        )
        conn.commit()

def save_fx_candle(
    market: str,
    bucket_label: str,
    open_rate: float,
    high_rate: float,
    low_rate: float,
    close_rate: float,
    created_at_utc: str,
) -> int:
    init_radar_v2_tables()
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            """
            INSERT INTO fx_candles (market, bucket_label, open_rate, high_rate, low_rate, close_rate, created_at_utc)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (market, bucket_label, open_rate, high_rate, low_rate, close_rate, created_at_utc),
        )
        conn.commit()
        return int(cur.lastrowid)

def get_fx_candles(market: str, limit: int = 20) -> list[dict]:
    init_radar_v2_tables()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, market, bucket_label, open_rate, high_rate, low_rate, close_rate, created_at_utc
            FROM fx_candles
            WHERE market = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (market, limit),
        ).fetchall()
    items = [dict(r) for r in rows]
    items.reverse()
    return items

def get_latest_parallel_by_market() -> dict:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS parallel_fx_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                currency TEXT NOT NULL,
                rate_per_usd REAL NOT NULL,
                source TEXT NOT NULL,
                recorded_at_utc TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            )
            """
        )
        conn.row_factory = sqlite3.Row
        out = {}
        for key, pattern in [
            ("cbl_model", "%CBL%"),
            ("black_general", "%عام%"),
            ("mushir", "%المشير%"),
        ]:
            row = conn.execute(
                """
                SELECT id, currency, rate_per_usd, source, recorded_at_utc, note
                FROM parallel_fx_rates
                WHERE source LIKE ? OR note LIKE ?
                ORDER BY id DESC
                LIMIT 1
                """,
                (pattern, pattern),
            ).fetchone()
            out[key] = dict(row) if row else None
        latest_any = conn.execute(
            """
            SELECT id, currency, rate_per_usd, source, recorded_at_utc, note
            FROM parallel_fx_rates
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()
        out["latest_any"] = dict(latest_any) if latest_any else None
    return out

def init_journal_table() -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS fx_journal_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content_html TEXT NOT NULL,
                updated_at_utc TEXT NOT NULL
            )
            """
        )
        conn.commit()

def save_journal_note(title: str, content_html: str, updated_at_utc: str, note_id: int | None = None) -> int:
    init_journal_table()
    with sqlite3.connect(DB_PATH) as conn:
        if note_id:
            conn.execute(
                "UPDATE fx_journal_notes SET title = ?, content_html = ?, updated_at_utc = ? WHERE id = ?",
                (title, content_html, updated_at_utc, note_id),
            )
            conn.commit()
            return int(note_id)
        cur = conn.execute(
            "INSERT INTO fx_journal_notes (title, content_html, updated_at_utc) VALUES (?, ?, ?)",
            (title, content_html, updated_at_utc),
        )
        conn.commit()
        return int(cur.lastrowid)

def list_journal_notes(limit: int = 20) -> list[dict]:
    init_journal_table()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, title, content_html, updated_at_utc FROM fx_journal_notes ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]

def delete_journal_note(note_id: int) -> None:
    init_journal_table()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM fx_journal_notes WHERE id = ?", (note_id,))
        conn.commit()
