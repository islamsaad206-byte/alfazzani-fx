from pathlib import Path
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import httpx
from pydantic import BaseModel, Field
from app.commodities import get_energy_headlines
from app.dashboard import DASHBOARD_HTML
from app.db import (
    get_fx_history,
    get_parallel_fx_rates,
    get_pre_market_history,
    save_fx_snapshot,
    save_parallel_fx_rate,
    save_pre_market_brief,
)
from app.intelligence import build_pre_market_brief, classify_news_items
from app.news import fetch_rss_news

app = FastAPI(title="LIBYA FX RADAR API", version="0.1.0")

class ParallelRateInput(BaseModel):
    currency: str = Field(default="LYD", min_length=3, max_length=6)
    rate_per_usd: float = Field(gt=0)
    source: str = Field(min_length=2, max_length=120)
    note: str = Field(default="", max_length=300)

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return DASHBOARD_HTML

@app.get("/health")
def health():
    return {"status": "ok", "service": "libya-fx-radar", "environment": "termux-dev"}

@app.get("/radar/overview")
def overview():
    return {
        "project": "LIBYA FX RADAR",
        "modules": [
            "news-intelligence",
            "fx-analysis",
            "equities-analysis",
            "commodities-analysis",
            "libya-market",
            "pre-market-libya-intelligence",
            "smart-buy-sell-signals",
        ],
    }

@app.get("/fx/latest")
def fx_latest():
    url = "https://open.er-api.com/v6/latest/USD"
    try:
        resp = httpx.get(url, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"FX upstream error: {exc}")

    rates = data.get("rates", {})
    tracked = ["EUR", "GBP", "LYD", "SAR", "AED", "KWD", "TRY"]
    filtered_rates = {code: rates.get(code) for code in tracked if code in rates}
    provider_update = data.get("time_last_update_utc")
    fetched_at = datetime.now(timezone.utc).isoformat()

    save_fx_snapshot("USD", "open.er-api.com", provider_update, fetched_at, filtered_rates)

    return {
        "base": "USD",
        "source": "open.er-api.com",
        "provider_update_utc": provider_update,
        "fetched_at_utc": fetched_at,
        "rates": filtered_rates,
        "saved_to_db": True,
        "note": "Reference market rates only; Libyan parallel market rates require separate verified feeds.",
    }

@app.get("/fx/history")
def fx_history(limit: int = 10):
    items = get_fx_history(limit=limit)
    return {"count": len(items), "items": items}

@app.post("/fx/parallel")
def fx_parallel_create(payload: ParallelRateInput):
    recorded_at = datetime.now(timezone.utc).isoformat()
    row_id = save_parallel_fx_rate(
        currency=payload.currency,
        rate_per_usd=payload.rate_per_usd,
        source=payload.source,
        recorded_at_utc=recorded_at,
        note=payload.note,
    )
    return {
        "id": row_id,
        "currency": payload.currency.upper(),
        "rate_per_usd": payload.rate_per_usd,
        "source": payload.source,
        "recorded_at_utc": recorded_at,
        "note": payload.note,
        "market_type": "parallel_manual_verified",
    }

@app.get("/fx/parallel")
def fx_parallel_list(limit: int = 10):
    items = get_parallel_fx_rates(limit=limit)
    return {"count": len(items), "items": items}

@app.get("/news/latest")
def news_latest(limit: int = 10):
    items = classify_news_items(fetch_rss_news(limit=limit))
    return {
        "count": len(items),
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "items": items,
    }

@app.get("/commodities/energy")
def commodities_energy(limit: int = 5):
    return get_energy_headlines(limit=limit)

@app.get("/intelligence/pre-market-libya")
def pre_market_libya(news_limit: int = 5, energy_limit: int = 3, persist: bool = True):
    history = get_fx_history(limit=2)
    enriched_news = classify_news_items(fetch_rss_news(limit=news_limit))
    energy_watch = get_energy_headlines(limit=energy_limit)
    generated_at = datetime.now(timezone.utc).isoformat()
    brief = build_pre_market_brief(history, enriched_news, generated_at)
    brief["energy_watch"] = {
        "matched_count": energy_watch["matched_count"],
        "headlines": [i.get("title") for i in energy_watch["items"]],
    }
    brief_id = save_pre_market_brief(brief) if persist else None
    return {"brief_id": brief_id, "saved_to_db": persist, **brief}

@app.get("/intelligence/history")
def intelligence_history(limit: int = 10):
    items = get_pre_market_history(limit=limit)
    return {"count": len(items), "items": items}

from pydantic import BaseModel as _BM
from app.db import get_fx_candles, get_latest_parallel_by_market, save_fx_candle
from app.signals import compute_signal

class CandleInput(_BM):
    market: str = "mushir"
    bucket_label: str = "slot"
    open_rate: float
    high_rate: float
    low_rate: float
    close_rate: float

@app.get("/favicon.ico")
def favicon():
    return HTMLResponse(content="", status_code=204)

@app.post("/fx/candles")
def fx_candles_create(payload: CandleInput):
    from datetime import datetime, timezone
    row_id = save_fx_candle(
        market=payload.market,
        bucket_label=payload.bucket_label,
        open_rate=payload.open_rate,
        high_rate=payload.high_rate,
        low_rate=payload.low_rate,
        close_rate=payload.close_rate,
        created_at_utc=datetime.now(timezone.utc).isoformat(),
    )
    return {"id": row_id, "market": payload.market}


def _sync_auto_buckets(cbl_ref: float | None, black_base: float | None, score_signal: float, pressure: str, admin_shock: int) -> dict:
    from datetime import datetime, timezone
    from app.db import get_latest_parallel_by_market, save_fx_candle, save_parallel_fx_rate

    buckets = get_latest_parallel_by_market()
    now_iso = datetime.now(timezone.utc).isoformat()
    updates = []

    # 1) تقدير مصرف ليبيا المركزي (CBL) مبني على السعر المرجعي لليوم + أثر التحليل
    if cbl_ref and cbl_ref > 0:
        adj_cbl = 0.0
        if admin_shock < 0:
            adj_cbl -= 0.02
        elif admin_shock > 0:
            adj_cbl += 0.02
        if pressure == "elevated":
            adj_cbl += 0.01
        target_cbl = round(cbl_ref + adj_cbl, 2)
        prev_cbl = buckets["cbl_model"]["rate_per_usd"] if buckets.get("cbl_model") else None
        if prev_cbl is None or abs(target_cbl - float(prev_cbl)) >= 0.01:
            save_parallel_fx_rate("LYD", target_cbl, "CBL-تقدير-تلقائي", now_iso, "CBL auto-sync 0.01")
            updates.append({"bucket": "cbl_model", "old": prev_cbl, "new": target_cbl})

    # 2) تقدير السوق السوداء العام مبني على آخر قراءة/مرجع + الإشارة والضغط (عتبة 0.01 LYD)
    base_black = black_base if (black_base and black_base > 0) else (round(cbl_ref * 1.09, 2) if cbl_ref else None)
    if base_black:
        delta_step = 0.0
        if score_signal >= 1.2:
            delta_step = 0.02
        elif score_signal <= -1.2:
            delta_step = -0.02
        elif pressure == "elevated":
            delta_step = 0.01
        elif pressure == "calm":
            delta_step = -0.01

        target_black = round(base_black + delta_step, 2)
        prev_black = buckets["black_general"]["rate_per_usd"] if buckets.get("black_general") else None
        if prev_black is None or abs(target_black - float(prev_black)) >= 0.01:
            save_parallel_fx_rate("LYD", target_black, "عام-سوق-موازي-تلقائي", now_iso, "عام auto-sync 0.01")
            save_fx_candle("black_general", datetime.now(timezone.utc).strftime("%H:%M"), base_black, max(base_black, target_black), min(base_black, target_black), target_black, now_iso)
            updates.append({"bucket": "black_general", "old": prev_black, "new": target_black})

    if updates:
        buckets = get_latest_parallel_by_market()
    return {"buckets": buckets, "auto_updates": updates, "tick_threshold_lyd": 0.01}

def _infer_admin_shock(enriched_news: list[dict], pressure: str, candles: list[dict], cbl: float | None, black: float | None) -> tuple[int, str]:
    score = 0.0
    reasons = []
    text_blob = " ".join(
        f"{n.get('title', '')} {n.get('summary', '')}" for n in enriched_news
    ).lower()

    down_kw = ["rate hike", "tightening", "intervention", "liquidity", "crackdown", "peg", "stabilize", "مركزي", "تغطية"]
    up_kw = ["sanction", "embargo", "outage", "blockade", "deficit", "inflation", "devaluation", "عجز", "إغلاق", "تضخم"]

    down_hits = sum(1 for k in down_kw if k in text_blob)
    up_hits = sum(1 for k in up_kw if k in text_blob)
    if up_hits > down_hits:
        score += 1.0
        reasons.append("أخبار/قرارات تميل للصعود")
    elif down_hits > up_hits:
        score -= 1.0
        reasons.append("أخبار/قرارات تميل للهبوط")

    if pressure == "elevated":
        score += 0.6
    elif pressure == "calm":
        score -= 0.4

    if len(candles) >= 2:
        prev_c = candles[-2]["close_rate"]
        last_c = candles[-1]["close_rate"]
        if prev_c > 0:
            pct = ((last_c - prev_c) / prev_c) * 100.0
            if pct > 0.6:
                score += 0.7
            elif pct < -0.6:
                score -= 0.7

    if cbl and black and cbl > 0:
        spread = ((black - cbl) / cbl) * 100.0
        if spread > 25:
            score += 0.5
        elif spread < 3:
            score -= 0.5

    val = max(-2, min(2, int(round(score))))
    label = " · ".join(reasons) if reasons else "مستنتج من الضغط الإخباري وحركة الشموع"
    return val, label

@app.get("/signals/libya-fx")
def signals_libya_fx(admin_shock: str = "auto", news_limit: int = 5):
    buckets = get_latest_parallel_by_market()
    candles = get_fx_candles("mushir", limit=15)
    enriched_news = classify_news_items(fetch_rss_news(limit=news_limit))
    levels = [n.get("relevance") for n in enriched_news]
    pressure = "elevated" if levels.count("high") >= 2 else ("moderate" if "high" in levels else "calm")

    cbl = buckets["cbl_model"]["rate_per_usd"] if buckets.get("cbl_model") else None
    black = buckets["black_general"]["rate_per_usd"] if buckets.get("black_general") else None
    mushir = buckets["mushir"]["rate_per_usd"] if buckets.get("mushir") else None

    auto_shock, auto_reason = _infer_admin_shock(enriched_news, pressure, candles, cbl, black)
    mode = "auto"
    if str(admin_shock).lower() != "auto":
        try:
            effective_shock = max(-2, min(2, int(admin_shock)))
            mode = "manual"
        except ValueError:
            effective_shock = auto_shock
    else:
        effective_shock = auto_shock

    sig = compute_signal(cbl, black, mushir, pressure, effective_shock, candles)
    ref_hist = get_fx_history(limit=1)
    ref_lyd = None
    if ref_hist and isinstance(ref_hist[0].get("rates"), dict):
        ref_lyd = ref_hist[0]["rates"].get("LYD")
    sync_res = _sync_auto_buckets(
        cbl_ref=float(ref_lyd) if ref_lyd is not None else None,
        black_base=float(black) if black is not None else None,
        score_signal=float(sig.get("score", 0.0)),
        pressure=pressure,
        admin_shock=effective_shock,
    )
    buckets = sync_res["buckets"]
    cbl = buckets["cbl_model"]["rate_per_usd"] if buckets.get("cbl_model") else cbl
    black = buckets["black_general"]["rate_per_usd"] if buckets.get("black_general") else black
    sig = compute_signal(cbl, black, mushir, pressure, effective_shock, candles)
    return {
        "buckets": buckets,
        "auto_sync": sync_res,
        "candles": candles,
        "signal": sig,
        "admin_shock_meta": {
            "mode": mode,
            "effective_shock": effective_shock,
            "auto_shock": auto_shock,
            "auto_reason": auto_reason,
        },
        "stocks_watchlist": [
            {"symbol": "XAU/USD", "name": "الذهب الفوري", "role": "تحوط تضخمي"},
            {"symbol": "BZ=F", "name": "خام برنت", "role": "حساسية الإيرادات الليبية"},
            {"symbol": "DX-Y.NYB", "name": "مؤشر الدولار DXY", "role": "سيولة عالمية"},
        ],
    }

from pydantic import BaseModel as _JBM
from app.db import delete_journal_note, list_journal_notes, save_journal_note

class JournalNoteInput(_JBM):
    id: int | None = None
    title: str = "ملاحظة بدون عنوان"
    content_html: str = ""

@app.get("/journal/notes")
def journal_list(limit: int = 20):
    return {"items": list_journal_notes(limit=limit)}

@app.post("/journal/notes")
def journal_save(payload: JournalNoteInput):
    from datetime import datetime, timezone
    note_id = save_journal_note(
        title=payload.title.strip() or "ملاحظة بدون عنوان",
        content_html=payload.content_html,
        updated_at_utc=datetime.now(timezone.utc).isoformat(),
        note_id=payload.id,
    )
    return {"id": note_id}

@app.delete("/journal/notes/{note_id}")
def journal_delete(note_id: int):
    delete_journal_note(note_id)
    return {"deleted": note_id}

Path("app/static").mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
