import xml.etree.ElementTree as ET
import httpx

DEFAULT_FEEDS = [
    ("BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml"),
    ("CNBC Top News", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114"),
]

def fetch_rss_news(limit: int = 10) -> list[dict]:
    items: list[dict] = []
    seen_links: set[str] = set()

    for source_name, url in DEFAULT_FEEDS:
        try:
            resp = httpx.get(url, timeout=15, follow_redirects=True)
            resp.raise_for_status()
            root = ET.fromstring(resp.text)
        except Exception:
            continue

        for node in root.findall(".//item"):
            title = (node.findtext("title") or "").strip()
            link = (node.findtext("link") or "").strip()
            pub_date = (node.findtext("pubDate") or "").strip()
            if not title or link in seen_links:
                continue
            seen_links.add(link)
            items.append(
                {
                    "source": source_name,
                    "title": title,
                    "link": link,
                    "published_at": pub_date,
                }
            )
            if len(items) >= limit:
                return items
    return items
