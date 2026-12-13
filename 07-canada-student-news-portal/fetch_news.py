import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

FEEDS = [
    {
        "source": "CIC News (Canada Immigration)",
        "category": "Immigration & Visas",
        "url": "https://www.cicnews.com/feed",
        "badge_color": "#b91c1c",
    },
    {
        "source": "ICEF Monitor Canada",
        "category": "Universities & Admissions",
        "url": "https://monitor.icef.com/tag/canada/feed/",
        "badge_color": "#0f766e",
    },
    {
        "source": "University Affairs Canada",
        "category": "Universities & Admissions",
        "url": "https://universityaffairs.ca/feed/",
        "badge_color": "#1d4ed8",
    },
    {
        "source": "The PIE News (North America)",
        "category": "Work & Careers",
        "url": "https://thepienews.com/region/north-america/feed/",
        "badge_color": "#6d28d9",
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def strip_tags(raw_html: str) -> str:
    if not raw_html:
        return ""
    cleaned = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", raw_html, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = html.unescape(cleaned)
    cleaned = re.sub(r"document\.addEventListener\(.*?\}\);?", " ", cleaned, flags=re.DOTALL)
    return re.sub(r"\s+", " ", cleaned).strip()


def extract_article_details(url: str) -> tuple[str, str]:
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as resp:
            page = resp.read().decode("utf-8", errors="ignore")

        og_match = (
            re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', page, re.I)
            or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']', page, re.I)
        )
        banner = og_match.group(1).strip() if og_match else ""

        clean_page = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", page, flags=re.I | re.S)
        paragraphs = re.findall(r"<p[^>]*>(.*?)</p>", clean_page, flags=re.I | re.S)
        clean_paras = []
        for p in paragraphs:
            txt = strip_tags(p)
            if (
                len(txt) >= 65
                and not txt.lower().startswith(("cookie", "subscribe", "sign up", "log in", "advertisement", "share this"))
                and "addEventListener" not in txt
                and "querySelector" not in txt
            ):
                clean_paras.append(txt)
            if len(clean_paras) == 3:
                break

        return banner, " ".join(clean_paras)
    except Exception:
        return "", ""


def fetch_feed(feed: dict) -> list[dict]:
    items_out = []
    try:
        req = urllib.request.Request(feed["url"], headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)

        for item in root.findall(".//item")[:6]:
            title = strip_tags(item.findtext("title", ""))
            link = (item.findtext("link") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            summary = strip_tags(item.findtext("description", ""))
            if len(summary) > 260:
                summary = summary[:257].rsplit(" ", 1)[0] + "..."

            banner = ""
            for elem in item:
                tag = elem.tag.lower()
                if tag.endswith("content") or tag.endswith("thumbnail") or tag == "enclosure":
                    cand = elem.attrib.get("url", "")
                    if cand.startswith("http") and any(ext in cand.lower() for ext in (".jpg", ".jpeg", ".png", ".webp")):
                        banner = cand
                        break

            if title and link:
                items_out.append({
                    "title": title,
                    "link": link,
                    "published": pub_date,
                    "source": feed["source"],
                    "category": feed["category"],
                    "badge_color": feed["badge_color"],
                    "summary": summary,
                    "full_brief": summary,
                    "banner": banner,
                })
    except Exception as exc:
        print(f"[WARN] Failed {feed['source']}: {exc}")
    return items_out


def main():
    raw_articles = []
    for feed in FEEDS:
        raw_articles.extend(fetch_feed(feed))

    seen = set()
    unique_articles = []
    for art in raw_articles:
        if art["link"] not in seen:
            seen.add(art["link"])
            unique_articles.append(art)

    def enrich(art: dict) -> dict:
        og_img, full_brief = extract_article_details(art["link"])
        if og_img and og_img.startswith("http"):
            art["banner"] = og_img
        if full_brief and len(full_brief) > len(art["summary"]):
            art["full_brief"] = full_brief
            if len(art["summary"]) < 80 or "addEventListener" in art["summary"]:
                art["summary"] = (full_brief[:257].rsplit(" ", 1)[0] + "...") if len(full_brief) > 260 else full_brief
        return art

    with ThreadPoolExecutor(max_workers=8) as pool:
        enriched = list(pool.map(enrich, unique_articles))

    payload = {
        "last_updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "sources_count": len(FEEDS),
        "articles": enriched,
    }

    with open("07-canada-student-news-portal/news_data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(enriched)} clean articles to news_data.json")


if __name__ == "__main__":
    main()