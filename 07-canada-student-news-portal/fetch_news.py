"""
Automated Multi-Source Canadian University & IRCC International Student News Aggregator
Author: Mohit Kumar
- Uses direct, public, sign-in-free RSS/Atom feeds (Official IRCC Newsroom API, CIC News,
  ICEF Monitor Canada, The PIE News Canada, and University Affairs).
- Resolves each article URL and scrapes its real OpenGraph (`og:image` / `twitter:image`)
  banner and detailed `og:description` / lead paragraph directly from the publisher page.
- Filters out login/account pages so every link opens a free, public article.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import html
import json
from pathlib import Path
import re
from urllib.parse import urljoin
import urllib.request
import xml.etree.ElementTree as ET

OUTPUT_FILE = Path(__file__).parent / "news_data.json"

# Direct, public, sign-in-free official & higher-education feeds
SOURCES = [
    {
        "name": "IRCC Official Newsroom",
        "category": "Immigration & Visas",
        "badge_color": "#b91c1c",
        "url": "https://api.io.canada.ca/io-server/gc/news/en/v2?dept=departmentofcitizenshipandimmigration&sort=publishedDate&orderBy=desc&pick=25&format=atom",
        "fallbacks": [
            "https://images.unsplash.com/photo-1517935706615-2717063c2225?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1503614472-8c93d56e92ce?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "name": "CIC News (Canada Immigration)",
        "category": "Immigration & Visas",
        "badge_color": "#1d4ed8",
        "url": "https://www.cicnews.com/feed",
        "fallbacks": [
            "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "name": "ICEF Monitor Canada",
        "category": "Universities & Admissions",
        "badge_color": "#0f766e",
        "url": "https://monitor.icef.com/category/regions/north-america/canada/feed/",
        "fallbacks": [
            "https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "name": "The PIE News Canada",
        "category": "Universities & Admissions",
        "badge_color": "#4338ca",
        "url": "https://thepienews.com/tag/canada/feed/",
        "fallbacks": [
            "https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1519452635265-7b1fbfd1e4e0?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "name": "University Affairs Canada",
        "category": "Work & Careers",
        "badge_color": "#b45309",
        "url": "https://universityaffairs.ca/feed/",
        "fallbacks": [
            "https://images.unsplash.com/photo-1498243691581-b145c3f54a5a?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=1200&q=80",
        ],
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

RELEVANT_KEYWORDS = (
    "student", "university", "universities", "college", "ircc", "study permit",
    "pgwp", "pal", "tal", "tuition", "campus", "international", "admission",
    "dli", "visa", "express entry", "post-graduation", "postgraduation", "graduate"
)

BLOCKED_URL_PARTS = ("/account.html", "/login", "/signin", "/sign-in", "accounts.google.com")


def clean_text(raw: str, max_len: int = 420) -> str:
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_len:
        text = text[:max_len].rsplit(" ", 1)[0] + "..."
    return text


def extract_meta_tag(page_html: str, prop_names: tuple[str, ...]) -> str:
    for prop in prop_names:
        patterns = [
            rf'<meta[^>]+(?:property|name)=["\']{re.escape(prop)}["\'][^>]+content=["\']([^"\']+)["\']',
            rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']{re.escape(prop)}["\']',
        ]
        for pat in patterns:
            m = re.search(pat, page_html, re.I)
            if m and m.group(1).strip():
                return html.unescape(m.group(1).strip())
    return ""


def enrich_from_article_page(article: dict, idx: int) -> dict:
    """Visit the real publisher URL to extract its actual og:image banner and detailed summary."""
    url = article["link"]
    fallback_list = article.pop("_fallbacks")
    fallback_img = fallback_list[idx % len(fallback_list)]

    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as resp:
            final_url = resp.geturl()
            if any(bad in final_url.lower() for bad in BLOCKED_URL_PARTS):
                article["_skip"] = True
                return article
            article["link"] = final_url
            raw_html = resp.read(250_000).decode("utf-8", errors="ignore")

        # 1. Extract real OpenGraph / Twitter banner image from the source website
        og_img = extract_meta_tag(raw_html, ("og:image", "og:image:secure_url", "twitter:image", "twitter:image:src"))
        if og_img:
            full_img = urljoin(final_url, og_img)
            # Skip generic Canada.ca small flag/wordmark icons so real article banners shine
            if not any(icon in full_img.lower() for icon in ("wmms", "sig-blk", "favicon", "logo-icon", "default-share")):
                article["banner"] = full_img

        # 2. Extract detailed description / lead paragraphs from the source webpage
        og_desc = clean_text(extract_meta_tag(raw_html, ("og:description", "description", "twitter:description")), max_len=420)
        paragraphs = re.findall(r"<p[^>]*>(.*?)</p>", raw_html, re.I | re.S)
        body_snippets = []
        for p in paragraphs:
            cleaned_p = clean_text(p, max_len=320)
            if len(cleaned_p) >= 85 and not any(skip in cleaned_p.lower() for skip in ("cookie", "subscribe", "sign in", "javascript", "all rights reserved")):
                body_snippets.append(cleaned_p)
            if len(body_snippets) == 2:
                break

        detailed_text = " ".join(body_snippets) if body_snippets else og_desc
        if len(detailed_text) > len(article["summary"]):
            article["summary"] = clean_text(detailed_text, max_len=440)

    except Exception:
        pass

    if not article.get("banner"):
        article["banner"] = fallback_img
    if len(article["summary"]) < 40:
        article["summary"] = (
            f"Official bulletin from {article['source']} covering Canadian study permits, "
            f"university admissions, or international student policy updates. Click 'Read Full Article' for complete details."
        )
    return article


def parse_feed(source: dict) -> list[dict]:
    articles = []
    try:
        req = urllib.request.Request(source["url"], headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)

        # Support both standard RSS (<item>) and Government of Canada Atom (<entry>)
        entries = root.findall(".//item")
        is_atom = False
        if not entries:
            entries = root.findall(".//{http://www.w3.org/2005/Atom}entry")
            is_atom = True

        for entry in entries[:14]:
            if is_atom:
                title = clean_text(entry.findtext("{http://www.w3.org/2005/Atom}title", ""), max_len=180)
                link_el = entry.find("{http://www.w3.org/2005/Atom}link")
                link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
                pub_date = (
                    entry.findtext("{http://www.w3.org/2005/Atom}updated")
                    or entry.findtext("{http://www.w3.org/2005/Atom}published")
                    or ""
                ).strip()
                desc_raw = (
                    entry.findtext("{http://www.w3.org/2005/Atom}summary")
                    or entry.findtext("{http://www.w3.org/2005/Atom}content")
                    or ""
                )
            else:
                title = clean_text(entry.findtext("title", ""), max_len=180)
                link = (entry.findtext("link") or "").strip()
                pub_date = (entry.findtext("pubDate") or "").strip()
                desc_raw = (
                    entry.findtext("{http://purl.org/rss/1.0/modules/content/}encoded")
                    or entry.findtext("description")
                    or ""
                )

            if not title or not link or any(bad in link.lower() for bad in BLOCKED_URL_PARTS):
                continue

            summary = clean_text(desc_raw, max_len=420)
            combined = f"{title} {summary}".lower()
            if not any(kw in combined for kw in RELEVANT_KEYWORDS):
                continue

            # Check RSS media tags first
            rss_banner = ""
            for elem in entry.iter():
                tag = elem.tag.split("}")[-1].lower()
                if tag in ("content", "thumbnail", "enclosure"):
                    u = elem.attrib.get("url", "")
                    if u.startswith("http"):
                        rss_banner = u
                        break
            if not rss_banner:
                img_match = re.search(r'<img[^>]+src=["\'](https?://[^"\']+)["\']', desc_raw, re.I)
                if img_match:
                    rss_banner = img_match.group(1)

            articles.append(
                {
                    "title": title,
                    "link": link,
                    "source": source["name"],
                    "category": source["category"],
                    "badge_color": source["badge_color"],
                    "published": pub_date or datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M GMT"),
                    "summary": summary,
                    "banner": rss_banner,
                    "_fallbacks": source["fallbacks"],
                }
            )
    except Exception as exc:
        print(f"[WARN] Could not fetch {source['name']}: {exc}")
    return articles


def main():
    raw_collected = []
    seen_titles = set()

    for src in SOURCES:
        for art in parse_feed(src):
            norm = re.sub(r"\W+", "", art["title"].lower())[:70]
            if norm not in seen_titles:
                seen_titles.add(norm)
                raw_collected.append(art)

    # Fetch real OpenGraph banners & detailed article descriptions concurrently
    with ThreadPoolExecutor(max_workers=8) as pool:
        enriched = list(pool.map(lambda pair: enrich_from_article_page(pair[1], pair[0]), enumerate(raw_collected[:28])))

    final_articles = [a for a in enriched if not a.get("_skip")][:24]

    payload = {
        "last_updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "total_articles": len(final_articles),
        "sources_count": len(SOURCES),
        "articles": final_articles,
    }

    OUTPUT_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(final_articles)} detailed articles with source banners to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()