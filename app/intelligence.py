import re

TOPIC_KEYWORDS = {
    "trade-policy": ["tariff", "trade", "truce", "sanction", "export", "import", "customs"],
    "energy-oil": ["oil", "opec", "brent", "crude", "gas", "lng", "refinery", "libya"],
    "central-banks-fx": ["fed", "ecb", "boe", "rate", "inflation", "currency", "fx", "dollar", "dinar"],
    "corporate-ma": ["takeover", "merger", "acquisition", "ipo", "earnings", "buyout"],
}

def _normalize_title(title: str) -> str:
    return re.sub(r"\s+", " ", title.strip().lower())

def classify_news_items(items: list[dict]) -> list[dict]:
    enriched: list[dict] = []
    for item in items:
        title = item.get("title", "")
        norm = _normalize_title(title)

        matched_topics = [
            topic for topic, keywords in TOPIC_KEYWORDS.items()
            if any(re.search(rf"\b{re.escape(kw)}\b", norm) for kw in keywords)
        ]
        if not matched_topics:
            matched_topics = ["general-macro"]

        if "trade-policy" in matched_topics or "energy-oil" in matched_topics:
            relevance = "high"
        elif "central-banks-fx" in matched_topics:
            relevance = "medium-high"
        else:
            relevance = "standard"

        enriched.append(
            {
                **item,
                "topics": matched_topics,
                "relevance": relevance,
            }
        )
    return enriched

def compute_fx_deltas(history: list[dict], symbols: list[str] | None = None) -> dict:
    symbols = symbols or ["EUR", "GBP", "LYD", "TRY"]
    if len(history) < 2:
        return {"available": False, "reason": "Need at least 2 snapshots", "deltas": {}}

    latest_rates = history[0].get("rates", {})
    prev_rates = history[1].get("rates", {})
    deltas: dict[str, dict] = {}

    for sym in symbols:
        cur = latest_rates.get(sym)
        prev = prev_rates.get(sym)
        if isinstance(cur, (int, float)) and isinstance(prev, (int, float)) and prev != 0:
            diff = cur - prev
            pct = (diff / prev) * 100.0
            deltas[sym] = {
                "previous": prev,
                "latest": cur,
                "diff": round(diff, 6),
                "pct_change": round(pct, 4),
            }

    return {
        "available": True,
        "compared_ids": {"latest": history[0].get("id"), "previous": history[1].get("id")},
        "deltas": deltas,
    }

def build_pre_market_brief(history: list[dict], enriched_news: list[dict], generated_at_utc: str) -> dict:
    counts = {"high": 0, "medium-high": 0, "standard": 0}
    for n in enriched_news:
        rel = n.get("relevance", "standard")
        counts[rel] = counts.get(rel, 0) + 1

    if counts["high"] >= 2:
        pressure = "elevated"
    elif counts["high"] == 1 or counts["medium-high"] >= 2:
        pressure = "moderate"
    else:
        pressure = "calm"

    high_headlines = [n.get("title") for n in enriched_news if n.get("relevance") == "high"]

    return {
        "generated_at_utc": generated_at_utc,
        "news_pressure_level": pressure,
        "relevance_counts": counts,
        "fx_reference_snapshot": history[0] if history else None,
        "fx_deltas": compute_fx_deltas(history),
        "high_impact_headlines": high_headlines,
        "regime_note": "Rule-based preliminary brief; verify parallel LYD feeds and oil/central-bank releases before trading.",
    }
