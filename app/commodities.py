from datetime import datetime, timezone
from app.news import fetch_rss_news

ENERGY_KEYWORDS = ("oil", "brent", "crude", "opec", "gas", "lng", "refinery", "energy", "libya")

def get_energy_headlines(limit: int = 8) -> dict:
    raw = fetch_rss_news(limit=limit * 3)
    matched = []
    for item in raw:
        hay = f"{item.get('title', '')} {item.get('source', '')}".lower()
        if any(k in hay for k in ENERGY_KEYWORDS):
            matched.append(item)
        if len(matched) >= limit:
            break

    return {
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "matched_count": len(matched),
        "items": matched,
        "note": "Headline energy/oil tracker; connect a verified Brent/WTI market feed for numeric spot prices.",
    }
