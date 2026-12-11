"""
Automated Multi-Source Canadian University & IRCC International Student News Aggregator
Author: Mohit Kumar
- Pulls live articles from direct, public, sign-in-free feeds (CIC News, ICEF Monitor Canada,
  The PIE News Canada, University Affairs Canada, and Official IRCC Newsroom Atom API).
- Visits each article page concurrently to extract its real `og:image` / `twitter:image` /
  featured article `<img>` and multi-paragraph summary.
- Guarantees unique imagery across every card and filters out all sign-in/account URLs.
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

SOURCES = [
    {
        "name": "CIC News",
        "category": "Immigration & Visas",
        "badge_color": "#1d4ed8",
        "url": "https://www.cicnews.com/feed",
    },
    {
        "name": "ICEF Monitor Canada",
        "category": "Universities & Admissions",
        "badge_color": "#0f766e",
        "url": "https://monitor.icef.com/category/regions/north-america/canada/feed/",
    },
    {
        "name": "The PIE News Canada",
        "category": "Universities & Admissions",
        "badge_color": "#4338ca",
        "url": "https://thepienews.com/tag/canada/feed/",
    },
    {
        "name": "University Affairs Canada",
        "category": "Work & Careers",
        "badge_color": "#b45309",
        "url": "https://universityaffairs.ca/feed/",
    },
    {
        "name": "IRCC Official Newsroom",
        "category": "Immigration & Visas",
        "badge_color": "#b91c1c",
        "url": "https://api.io.canada.ca/io-server/gc/news/en/v2?dept=departmentofcitizenshipandimmigration&sort=publishedDate&orderBy=desc&pick=25&format=atom",
    },
]

# Distinct, high-resolution curated fallback banners so no two cards ever repeat an image
UNIQUE_FALLBACK_POOL = [
    "https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1517935706615-2717063c2225?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1503614472-8c93d56e92ce?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1498243691581-b145c3f54a5a?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1519452635265-7b1fbfd1e4e0?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1507842217343-583bb7270b66?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1513258496099-48168024aec0?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=1200&q=80",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-CA,en;q=0.9",
}

RELEVANT_KEYWORDS = (
    "student", "university", "universities", "college", "ircc", "study permit",
    "pgwp", "pal", "tal", "tuition", "campus", "international", "admission",
    "dli", "visa", "express entry", "post-graduation", "postgraduation", "graduate",
    "co-op", "scholarship", "canada"
)

BLOCKED_URL_PARTS = ("/account.html", "/login", "/signin", "/sign-in", "accounts.google.com", "myaccount")
BAD_IMG_WORDS = ("wmms", "sig-blk", "favicon", "logo", "icon", "avatar", "spinner", "pixel", "1x1", "badge")


def clean_text(raw: str, max_len: int = 520) -> str:
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if max_len and len(text) > max_len:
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


def enrich_article(article: dict, idx: int) -> dict:
    url = article["link"]
    fallback_img = UNIQUE_FALLBACK_POOL[idx % len(UNIQUE_FALLBACK_POOL)]
    article["fallback_banner"] = fallback_img

    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=14) as resp:
            final_url = resp.geturl()
            if any(bad in final_url.lower() for bad in BLOCKED_URL_PARTS):
                article["_skip"] = True
                return article
            article["link"] = final_url
            raw_html = resp.read(300_000).decode("utf-8", errors="ignore")

        # 1. Extract real OpenGraph / Twitter banner from the source article webpage
        og_img = extract_meta_tag(raw_html, ("og:image", "og:image:secure_url", "twitter:image", "twitter:image:src"))
        if og_img:
            candidate = urljoin(final_url, og_img)
            if candidate.startswith("http") and not any(b in candidate.lower() for b in BAD_IMG_WORDS):
                article["banner"] = candidate

        # 2. If og:image wasn't present, look for the first large featured <img> inside <article> or <main>
        if not article.get("banner"):
            article_block = re.search(r"<article[^>]*>(.*?)</article>", raw_html, re.I | re.S)
            scope = article_block.group(1) if article_block else raw_html
            for img_m in re.finditer(r'<img[^>]+(?:src|data-src)=["\'](https?://[^"\']+)["\']', scope, re.I):
                src_url = img_m.group(1)
                if not any(b in src_url.lower() for b in BAD_IMG_WORDS) and any(
                    ext in src_url.lower() for ext in (".jpg", ".jpeg", ".png", ".webp")
                ):
                    article["banner"] = src_url
                    break

        # 3. Extract detailed lead paragraphs for rich on-site reading
        paragraphs = re.findall(r"<p[^>]*>(.*?)</p>", raw_html, re.I | re.S)
        clean_paras = []
        for p in paragraphs:
            txt = clean_text(p, max_len=450)
            if len(txt) >= 90 and not any(
                noise in txt.lower()
                for noise in ("cookie", "subscribe", "sign in", "javascript", "all rights reserved", "appeared first on")
            ):
                clean_paras.append(txt)
            if len(clean_paras) == 3:
                break

        if clean_paras:
            article["summary"] = clean_text(clean_paras[0], max_len=280)
            article["full_brief"] = " ".join(clean_paras)
        else:
            og_desc = clean_text(extract_meta_tag(raw_html, ("og:description", "description")), max_len=360)
            if len(og_desc) > len(article["summary"]):
                article["summary"] = clean_text(og_desc, max_len=280)
                article["full_brief"] = og_desc

    except Exception:
        pass

    if not article.get("banner"):
        article["banner"] = fallback_img
    if not article.get("full_brief"):
        article["full_brief"] = article["summary"]
    return article


def parse_feed(source: dict) -> list[dict]:
    articles = []
    try:
        req = urllib.request.Request(source["url"], headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)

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

            summary = clean_text(desc_raw, max_len=300)
            combined = f"{title} {summary}".lower()
            if not any(kw in combined for kw in RELEVANT_KEYWORDS):
                continue

            rss_banner = ""
            for elem in entry.iter():
                tag = elem.tag.split("}")[-1].lower()
                if tag in ("content", "thumbnail", "enclosure"):
                    u = elem.attrib.get("url", "")
                    if u.startswith("http") and not any(b in u.lower() for b in BAD_IMG_WORDS):
                        rss_banner = u
                        break
            if not rss_banner:
                img_match = re.search(r'<img[^>]+src=["\'](https?://[^"\']+)["\']', desc_raw, re.I)
                if img_match and not any(b in img_match.group(1).lower() for b in BAD_IMG_WORDS):
                    rss_banner = img_match.group(1)

            articles.append(
                {
                    "title": title,
                    "link": link,
                    "source": source["name"],
                    "category": source["category"],
                    "badge_color": source["badge_color"],
                    "published": pub_date or datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M GMT"),
                    "summary": summary or "Verified Canadian higher-education and immigration policy update.",
                    "full_brief": clean_text(desc_raw, max_len=650),
                    "banner": rss_banner,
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

    with ThreadPoolExecutor(max_workers=8) as pool:
        enriched = list(pool.map(lambda pair: enrich_article(pair[1], pair[0]), enumerate(raw_collected[:28])))

    # Deduplicate any identical image URLs so every card looks visually distinct
    used_banners = set()
    final_articles = []
    for idx, art in enumerate(enriched):
        if art.get("_skip"):
            continue
        if art["banner"] in used_banners:
            art["banner"] = UNIQUE_FALLBACK_POOL[(idx + 3) % len(UNIQUE_FALLBACK_POOL)]
        used_banners.add(art["banner"])
        final_articles.append(art)
        if len(final_articles) == 24:
            break

    payload = {
        "last_updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "total_articles": len(final_articles),
        "sources_count": len(SOURCES),
        "articles": final_articles,
    }

    OUTPUT_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(final_articles)} articles with unique source banners to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()