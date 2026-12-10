"""Fetch latest CISA Known Exploited Vulnerabilities (KEV) and sync README.md + docs/data/threats.json."""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

CISA_KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
PKT_TZ = timezone(timedelta(hours=5))

ROOT_DIR = Path(__file__).resolve().parent
README_PATH = ROOT_DIR / "README.md"
THREATS_JSON_PATH = ROOT_DIR / "docs" / "data" / "threats.json"


def truncate_text(text: str, limit: int = 105) -> str:
    """Collapse whitespace and truncate text safely."""
    cleaned = re.sub(r"\s+", " ", (text or "")).strip()
    if not cleaned:
        return ""
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3].rstrip() + "..."


def escape_md_cell(text: str) -> str:
    """Escape characters that could break Markdown table cells."""
    return (text or "").replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def fetch_cisa_kev() -> tuple[list[dict[str, Any]], int]:
    """Fetch CISA KEV vulnerabilities sorted by dateAdded descending."""
    req = urllib.request.Request(
        CISA_KEV_URL,
        headers={"User-Agent": "AhmerKhanNiazi-ThreatIntel-Updater"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    vulnerabilities = payload.get("vulnerabilities") or []
    total_count = len(vulnerabilities)
    vulnerabilities.sort(key=lambda item: item.get("dateAdded") or "", reverse=True)

    threats: list[dict[str, Any]] = []
    for item in vulnerabilities[:5]:
        cve_id = (item.get("cveID") or "").strip()
        if not cve_id:
            continue
        vendor = (item.get("vendorProject") or "").strip()
        product = (item.get("product") or "").strip()
        vendor_product = f"{vendor} — {product}".strip(" —") or "Unknown Vendor"
        ransomware = (item.get("knownRansomwareCampaignUse") or "Unknown").strip()
        status = "🚨 RANSOMWARE" if ransomware.lower() == "known" else "🔥 EXPLOITED"
        raw_summary = item.get("shortDescription") or item.get("vulnerabilityName") or ""
        summary = truncate_text(raw_summary, 105) or "Actively exploited vulnerability."

        threats.append(
            {
                "cve_id": cve_id,
                "nvd_url": f"https://nvd.nist.gov/vuln/detail/{cve_id}",
                "vendor_product": vendor_product,
                "date_added": (item.get("dateAdded") or "").strip(),
                "ransomware": ransomware,
                "status": status,
                "summary": summary,
            }
        )
    return threats, total_count


def render_threat_table(threats: list[dict[str, Any]], total_count: int, sync_date: str) -> str:
    """Render Markdown table + summary footer for README.md."""
    lines = [
        "### 🔴 LIVE CISA KEV THREAT INTEL FEED (Actively Exploited)",
        "",
        "| CVE ID | Status | Vendor / Product | Date Added | Summary |",
        "|---|---|---|---|---|",
    ]
    for item in threats:
        cve_id = escape_md_cell(item["cve_id"])
        nvd_url = item["nvd_url"]
        status = escape_md_cell(item["status"])
        vp = escape_md_cell(item["vendor_product"])
        date_added = escape_md_cell(item["date_added"])
        summary = escape_md_cell(item["summary"])
        lines.append(
            f"| [**{cve_id}**]({nvd_url}) | {status} | {vp} | `{date_added}` | {summary} |"
        )
    lines.append("")
    lines.append(
        '<p align="center">'
        "<code>🛰️ Official CISA KEV Catalog</code> · "
        f"<code>📊 {total_count} Tracked KEVs</code> · "
        f"<code>🕒 Synced {sync_date} (PKT)</code>"
        "</p>"
    )
    return "\n".join(lines)


def main() -> int:
    sync_date = datetime.now(PKT_TZ).strftime("%Y-%m-%d")

    try:
        threats, total_count = fetch_cisa_kev()
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Error fetching CISA KEV feed: {exc}", file=sys.stderr)
        return 1

    if not threats:
        print("Error: CISA KEV feed returned 0 vulnerabilities.", file=sys.stderr)
        return 1

    THREATS_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    json_payload = {
        "generated_date": sync_date,
        "total_kev_count": total_count,
        "source": "CISA KEV Catalog",
        "threats": threats,
    }
    THREATS_JSON_PATH.write_text(
        json.dumps(json_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    if not README_PATH.exists():
        print(f"Error: {README_PATH} not found.", file=sys.stderr)
        return 1

    content = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        r"<!-- THREAT_FEED_START -->.*?<!-- THREAT_FEED_END -->",
        flags=re.DOTALL,
    )
    if not pattern.search(content):
        print("Error: THREAT_FEED markers not found in README.md.", file=sys.stderr)
        return 1

    table_md = render_threat_table(threats, total_count, sync_date)
    replacement = f"<!-- THREAT_FEED_START -->\n{table_md}\n<!-- THREAT_FEED_END -->"
    updated = pattern.sub(lambda _: replacement, content, count=1)
    README_PATH.write_text(updated, encoding="utf-8")

    print(f"Synced {len(threats)} CISA KEV threats (total tracked: {total_count}) on {sync_date} PKT.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
