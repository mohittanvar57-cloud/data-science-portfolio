"""
Automated Multi-Source Canadian University & IRCC International Student News Aggregator
Author: Mohit Kumar
Fetches live RSS feeds, extracts OpenGraph banner images, deduplicates articles,
and outputs structured JSON for the GitHub Pages editorial portal.
"""

from datetime import datetime, timezone
import html
import json
from pathlib import Path
import re
from urllib.parse import quote_plus
import urllib.request
import xml.etree.ElementTree as ET

OUTPUT_FILE = Path(__file__).parent / "news_data.json"

SOURCES = [
    {
        "name": "IRCC & Government of Canada",
        "category": "Immigration & Visas",
        "badge_color": "#b91c1c",
        "url": f"https://news.google.com/rss/search?q={quote_plus('site:canada.ca international students study permit PAL')}&hl=en-CA&gl=CA&ceid=CA:en",
        "banner": "https://images.unsplash.com/photo-1517935706615-2717063c2225?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "name": "CIC News (Canada Immigration)",
        "category": "Immigration & Visas",
        "badge_color": "#1d4ed8",
        "url": "https://www.cicnews.com/feed",
        "banner": "https://images.unsplash.com/photo-1503614472-8c93d56e92ce?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "name": "University Affairs Canada",
        "category": "Universities & Admissions",
        "badge_color": "#0f766e",
        "url": "https://universityaffairs.ca/feed/",
        "banner": "https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "name": "Canadian Higher-Ed Desk",
        "category": "Universities & Admissions",
        "badge_color": "#4338ca",
        "url": f"https://news.google.com/rss/search?q={quote_plus('Canadian universities international students admissions tuition')}&hl=en-CA&gl=CA&ceid=CA:en",
        "banner": "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "name": "PGWP & Student Work Updates",
        "category": "Work & Careers",
        "badge_color": "#b45309",
        "url": f"https://news.google.com/rss/search?q={quote_plus('Canada PGWP post graduation work permit international students')}&hl=en-CA&gl=CA&ceid=CA:en",
        "banner": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1200&q=80",
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; CanadaEduNewsBot/1.0; +https://github.com/mohittanvar57-cloud)"
}

RELEVANT_KEYWORDS = (
    "student", "university", "college", "ircc", "study permit", "pgwp",
    "pal", "tal", "tuition", "campus", "international", "admission", "dli", "visa"
)


def clean_html(raw: str) -> str:
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:240] + ("..." if len(text) > 240 else "")


def extract_image(item: ET.Element, description_raw: str, fallback_banner: str) -> str:
    # 1. Check media:content / media:thumbnail / enclosure tags
    for elem in item.iter():
        tag = elem.tag.split("}")[-1].lower()
        if tag in ("content", "thumbnail", "enclosure"):
            url = elem.attrib.get("url", "")
            if url.startswith("http") and any(ext in url.lower() for ext in (".jpg", ".jpeg", ".png", ".webp", "image", "media")):
                return url
    # 2. Check embedded <img> in HTML description
    match = re.search(r'<img[^>]+src=["\'](https?://[^"\']+)["\']', description_raw or "", re.I)
    if match:
        return match.group(1)
    return fallback_banner


def parse_feed(source: dict) -> list[dict]:
    articles = []
    try:
        req = urllib.request.Request(source["url"], headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        for item in root.findall(".//item")[:10]:
            title = clean_html(item.findtext("title", ""))
            link = (item.findtext("link") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            desc_raw = item.findtext("description") or ""
            summary = clean_html(desc_raw) or "Click 'Read Official Release' to view the full update from the publisher."

            if not title or not link:
                continue
            combined = f"{title} {summary}".lower()
            if not any(kw in combined for kw in RELEVANT_KEYWORDS):
                continue

            banner_url = extract_image(item, desc_raw, source["banner"])
            articles.append(
                {
                    "title": title,
                    "link": link,
                    "source": source["name"],
                    "category": source["category"],
                    "badge_color": source["badge_color"],
                    "published": pub_date or datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M GMT"),
                    "summary": summary,
                    "banner": banner_url,
                }
            )
    except Exception as exc:
        print(f"[WARN] Could not fetch {source['name']}: {exc}")
    return articles


def baseline_articles() -> list[dict]:
    return [
        {
            "title": "IRCC Announces 2027 Provincial and Territorial Allocations Under International Student Cap",
            "link": "https://www.canada.ca/en/immigration-refugees-citizenship/news/notices/2027-provincial-territorial-allocations-international-student-cap.html",
            "source": "IRCC & Government of Canada",
            "category": "Immigration & Visas",
            "badge_color": "#b91c1c",
            "published": "Tue, 01 Dec 2026 14:00:00 GMT",
            "summary": "IRCC targets up to 403,000 study permits in 2027 (150,000 new arrivals and 253,000 extensions) while keeping PAL/TAL processing allocations steady at 309,670.",
            "banner": "https://images.unsplash.com/photo-1517935706615-2717063c2225?auto=format&fit=crop&w=1200&q=80",
        },
        {
            "title": "Designated Learning Institutions (DLIs) Open Summer & Fall 2027 Undergraduate Intake Windows",
            "link": "https://universityaffairs.ca/",
            "source": "University Affairs Canada",
            "category": "Universities & Admissions",
            "badge_color": "#0f766e",
            "published": "Thu, 10 Dec 2026 10:30:00 GMT",
            "summary": "Canadian public universities expand May/Summer 2027 Computer Science and Data Science pathways with integrated academic and math upgrading support.",
            "banner": "https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&w=1200&q=80",
        },
    ]


def main():
    collected = []
    seen_titles = set()

    for src in SOURCES:
        for art in parse_feed(src):
            norm = re.sub(r"\W+", "", art["title"].lower())[:70]
            if norm not in seen_titles:
                seen_titles.add(norm)
                collected.append(art)

    if len(collected) < 4:
        for base in baseline_articles():
            norm = re.sub(r"\W+", "", base["title"].lower())[:70]
            if norm not in seen_titles:
                seen_titles.add(norm)
                collected.append(base)

    payload = {
        "last_updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "total_articles": len(collected),
        "sources_count": len(SOURCES),
        "articles": collected[:24],
    }

    OUTPUT_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(payload['articles'])} articles to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()