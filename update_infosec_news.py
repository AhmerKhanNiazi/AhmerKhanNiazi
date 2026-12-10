"""Fetch latest InfoSec & Red-Team briefings via RSS and sync README.md + docs/data/infosec_news.json."""

from __future__ import annotations

import email.utils
import html
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

RSS_FEEDS = [
    ("The Hacker News", "https://feeds.feedburner.com/TheHackersNews"),
    ("Dark Reading", "https://www.darkreading.com/rss.xml"),
]
SPONSORED_KEYWORDS = ("webinar", "sponsored", "advertisement", "whitepaper")
PKT_TZ = timezone(timedelta(hours=5))

ROOT_DIR = Path(__file__).resolve().parent
README_PATH = ROOT_DIR / "README.md"
NEWS_JSON_PATH = ROOT_DIR / "docs" / "data" / "infosec_news.json"


def clean_summary(raw_html: str | None, limit: int = 115) -> str:
    """Strip HTML tags, unescape entities, collapse whitespace, and truncate."""
    if not raw_html:
        return ""
    stripped = re.sub(r"<[^>]+>", " ", raw_html)
    unescaped = html.unescape(stripped)
    cleaned = re.sub(r"\s+", " ", unescaped).strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3].rstrip() + "..."


def escape_md_cell(text: str) -> str:
    """Escape characters that could break Markdown table cells."""
    return (text or "").replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def parse_pub_date(pub_date: str | None, fallback_dt: datetime) -> tuple[datetime, str]:
    """Parse RFC 2822 RSS pubDate into PKT datetime and YYYY-MM-DD string."""
    if pub_date:
        try:
            dt = email.utils.parsedate_to_datetime(pub_date.strip())
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            pkt_dt = dt.astimezone(PKT_TZ)
            return pkt_dt, pkt_dt.strftime("%Y-%m-%d")
        except (TypeError, ValueError, IndexError):
            pass
    pkt_fb = fallback_dt.astimezone(PKT_TZ)
    return pkt_fb, pkt_fb.strftime("%Y-%m-%d")


def fetch_feed_articles(source_name: str, url: str, fallback_dt: datetime) -> list[dict[str, Any]]:
    """Fetch and normalize non-promotional articles from a single RSS feed."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw_xml = resp.read()

    root = ET.fromstring(raw_xml)
    articles: list[dict[str, Any]] = []

    for item in root.findall(".//item"):
        title = html.unescape((item.findtext("title") or "").strip())
        link = (item.findtext("link") or "").strip()
        if not title or not link:
            continue

        lower_title = title.lower()
        if any(keyword in lower_title for keyword in SPONSORED_KEYWORDS):
            continue

        pkt_dt, pkt_date = parse_pub_date(item.findtext("pubDate"), fallback_dt)
        summary = clean_summary(item.findtext("description")) or "Cybersecurity news briefing."

        articles.append(
            {
                "_sort_ts": pkt_dt.timestamp(),
                "title": title,
                "url": link,
                "source": source_name,
                "published_pkt": pkt_date,
                "summary": summary,
            }
        )
    return articles


def collect_articles(limit: int = 6) -> tuple[list[dict[str, str]], list[str]]:
    """Collect, deduplicate, and sort latest articles across configured RSS feeds."""
    now_pkt = datetime.now(PKT_TZ)
    collected: list[dict[str, Any]] = []
    active_sources: list[str] = []

    for source_name, url in RSS_FEEDS:
        try:
            items = fetch_feed_articles(source_name, url, now_pkt)
            if items:
                collected.extend(items)
                active_sources.append(source_name)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ET.ParseError) as exc:
            print(f"Warning: failed to fetch {source_name} ({exc})", file=sys.stderr)

    collected.sort(key=lambda a: a["_sort_ts"], reverse=True)

    deduped: list[dict[str, str]] = []
    seen_prefixes: set[str] = set()
    for item in collected:
        prefix = re.sub(r"[^a-z0-9]+", "", item["title"].lower())[:48]
        if prefix and prefix in seen_prefixes:
            continue
        if prefix:
            seen_prefixes.add(prefix)
        deduped.append(
            {
                "title": item["title"],
                "url": item["url"],
                "source": item["source"],
                "published_pkt": item["published_pkt"],
                "summary": item["summary"],
            }
        )
        if len(deduped) >= limit:
            break

    return deduped, active_sources


def render_news_markdown(articles: list[dict[str, str]], sources: list[str], sync_date: str) -> str:
    """Render Markdown table + footer for README.md."""
    lines = [
        "| Date (PKT) | Source | Headline |",
        "|---|---|---|",
    ]
    for article in articles:
        date_cell = escape_md_cell(article["published_pkt"])
        source_cell = escape_md_cell(article["source"])
        title_cell = escape_md_cell(article["title"]).replace("[", "\\[").replace("]", "\\]")
        url = article["url"]
        lines.append(f"| `{date_cell}` | **{source_cell}** | [**{title_cell}**]({url}) |")

    sources_label = " · ".join(sources) if sources else "The Hacker News · Dark Reading"
    lines.append("")
    lines.append(
        '<p align="center">'
        f"<code>📰 Sources: {html.escape(sources_label)}</code> · "
        f"<code>🕒 Synced {sync_date} (PKT)</code>"
        "</p>"
    )
    return "\n".join(lines)


def main() -> int:
    sync_date = datetime.now(PKT_TZ).strftime("%Y-%m-%d")
    articles, active_sources = collect_articles(limit=6)

    if not articles:
        print("Error: could not fetch any InfoSec news articles.", file=sys.stderr)
        return 1

    NEWS_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_date": sync_date,
        "sources": active_sources,
        "articles": articles,
    }
    NEWS_JSON_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    if not README_PATH.exists():
        print(f"Error: {README_PATH} not found.", file=sys.stderr)
        return 1

    content = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        r"<!-- INFOSEC_NEWS_START -->.*?<!-- INFOSEC_NEWS_END -->",
        flags=re.DOTALL,
    )
    if not pattern.search(content):
        print("Error: INFOSEC_NEWS markers not found in README.md.", file=sys.stderr)
        return 1

    news_md = render_news_markdown(articles, active_sources, sync_date)
    replacement = f"<!-- INFOSEC_NEWS_START -->\n{news_md}\n<!-- INFOSEC_NEWS_END -->"
    updated = pattern.sub(lambda _: replacement, content, count=1)
    README_PATH.write_text(updated, encoding="utf-8")

    print(
        f"Synced {len(articles)} InfoSec news briefings from {', '.join(active_sources)} ({sync_date} PKT)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
