"""Generate clean dual-theme (dark & light) editorial SVGs from local snapshots."""

from __future__ import annotations

import html
import json
import sys
import textwrap
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

PKT_TZ = timezone(timedelta(hours=5))
ROOT_DIR = Path(__file__).resolve().parent
DATA_JSON_PATH = ROOT_DIR / "docs" / "data" / "github_data.json"
THREATS_JSON_PATH = ROOT_DIR / "docs" / "data" / "threats.json"
ASSETS_DIR = ROOT_DIR / "assets"

PALETTES: dict[str, dict[str, Any]] = {
    "dark": {
        "bg": "#000000",
        "card": "#0a0a0a",
        "sub": "#141414",
        "border": "#27272a",
        "hairline": "#1c1c1f",
        "text": "#ffffff",
        "muted": "#a1a1aa",
        "subtle": "#71717a",
        "bars": ["#ffffff", "#d4d4d8", "#a1a1aa", "#71717a", "#52525b"],
    },
    "light": {
        "bg": "#ffffff",
        "card": "#fafafa",
        "sub": "#f4f4f5",
        "border": "#e4e4e7",
        "hairline": "#e4e4e7",
        "text": "#111111",
        "muted": "#52525b",
        "subtle": "#71717a",
        "bars": ["#111111", "#404040", "#71717a", "#a1a1aa", "#d4d4d8"],
    },
}

QUOTES: list[tuple[str, str]] = [
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("Amateurs hack systems, professionals hack people.", "Bruce Schneier"),
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    ("Security is a process, not a product.", "Bruce Schneier"),
    ("Given enough eyeballs, all bugs are shallow.", "Linus's Law"),
    ("Premature optimization is the root of all evil.", "Donald Knuth"),
    ("The quieter you become, the more you are able to hear.", "Kali Linux"),
    ("Controlling complexity is the essence of computer programming.", "Brian Kernighan"),
    ("To beat a system, first understand every instruction it executes.", "Kernel Mantra"),
    ("Zero trust is not paranoia; it is engineering discipline.", "Cloud Security"),
    ("A good debugger is worth a thousand guesses.", "Systems Craft"),
    ("Every abstraction leaks eventually; learn the layer below.", "Joel Spolsky"),
    ("Defense in depth assumes every single control can fail.", "Red Team Doctrine"),
    ("Code never lies, comments sometimes do.", "Ron Jeffries"),
    ("Know the kernel, and the entire machine makes sense.", "OS Internals"),
    ("Automate the mundane; reserve focus for hard threats.", "SecOps Rule"),
]


def truncate(text: str, limit: int) -> str:
    """Truncate text cleanly for fixed-width SVG labels."""
    clean = " ".join((text or "").split()).strip()
    if len(clean) <= limit:
        return clean
    return clean[: max(1, limit - 3)].rstrip() + "..."


def render_editorial_shell(
    width: int,
    height: int,
    top_left: str,
    top_right: str,
    bottom_left: str,
    bottom_right: str,
    inner_body: str,
    palette: dict[str, Any],
    split_x: int | None = None,
) -> str:
    """Wrap SVG content inside a minimal editorial card frame."""
    px, py = 20, 16
    pw, ph = width - 40, height - 32
    right_x = px + pw
    bottom_y = py + ph

    divider_svg = ""
    if split_x is not None:
        divider_svg = (
            f'  <line x1="{split_x}" y1="{py + 34}" x2="{split_x}" y2="{bottom_y - 28}" '
            f'stroke="{palette["border"]}" stroke-width="1"/>\n'
        )

    return f"""<svg viewBox="0 0 {width} {height}" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{width}" height="{height}" fill="{palette["bg"]}"/>
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14" fill="{palette["card"]}" stroke="{palette["border"]}" stroke-width="1"/>
{divider_svg}
  <!-- Header & Footer Meta -->
  <text x="{px + 22}" y="{py + 24}" font-family="'Courier New',monospace" font-size="10" fill="{palette["muted"]}" letter-spacing="0.8">{html.escape(top_left)}</text>
  <text x="{right_x - 22}" y="{py + 24}" text-anchor="end" font-family="'Courier New',monospace" font-size="10" fill="{palette["subtle"]}" letter-spacing="0.6">{html.escape(top_right)}</text>
  <line x1="{px + 22}" y1="{bottom_y - 28}" x2="{right_x - 22}" y2="{bottom_y - 28}" stroke="{palette["hairline"]}" stroke-width="1"/>
  <text x="{px + 22}" y="{bottom_y - 11}" font-family="'Courier New',monospace" font-size="9.5" fill="{palette["subtle"]}">{html.escape(bottom_left)}</text>
  <text x="{right_x - 22}" y="{bottom_y - 11}" text-anchor="end" font-family="'Courier New',monospace" font-size="9.5" fill="{palette["muted"]}">{html.escape(bottom_right)}</text>

{inner_body}
</svg>
"""


def build_stats_svg(data: dict[str, Any], palette: dict[str, Any]) -> str:
    """Render 900x250 core GitHub KPI + grayscale language breakdown SVG."""
    stats = data.get("stats") or {}
    profile = data.get("profile") or {}
    generated_date = str(data.get("generated_date") or "LIVE")

    kpis = [
        ("PUBLIC REPOS", str(int(stats.get("total_public_repos", 0))), 42, 56),
        ("TOTAL STARS", str(int(stats.get("total_stars", 0))), 242, 56),
        ("TOTAL FORKS", str(int(stats.get("total_forks", 0))), 42, 130),
        ("FOLLOWERS", str(int(profile.get("followers", 0))), 242, 130),
    ]

    parts: list[str] = []
    for label, value, x, y in kpis:
        parts.append(
            f"""  <rect x="{x}" y="{y}" width="184" height="62" rx="8" fill="{palette["sub"]}" stroke="{palette["border"]}" stroke-width="1"/>
  <text x="{x + 16}" y="{y + 21}" font-family="'Courier New',monospace" font-size="9.5" fill="{palette["muted"]}" letter-spacing="0.8">{html.escape(label)}</text>
  <text x="{x + 16}" y="{y + 49}" font-family="'Inter',-apple-system,sans-serif" font-weight="700" font-size="25" fill="{palette["text"]}">{html.escape(value)}</text>"""
        )

    languages: dict[str, int] = stats.get("languages") or {}
    sorted_langs = sorted(languages.items(), key=lambda kv: (-int(kv[1]), kv[0].lower()))
    total_lang_repos = sum(int(v) for _, v in sorted_langs) or 1

    parts.append(
        f'  <text x="468" y="64" font-family="\'Courier New\',monospace" font-weight="700" font-size="11" fill="{palette["text"]}" letter-spacing="0.8">LANGUAGE TELEMETRY</text>'
    )

    bar_track_width = 374
    bars = palette["bars"]
    if not sorted_langs:
        parts.append(
            f'  <text x="468" y="102" font-family="\'Courier New\',monospace" font-size="11.5" fill="{palette["muted"]}">No public language telemetry yet.</text>'
        )
    else:
        for idx, (lang_name, count) in enumerate(sorted_langs[:5]):
            y = 84 + idx * 25
            pct = (int(count) / total_lang_repos) * 100.0
            fill_w = max(8, round((pct / 100.0) * bar_track_width))
            color = bars[idx % len(bars)]
            parts.append(
                f"""  <text x="468" y="{y}" font-family="'Courier New',monospace" font-size="11" fill="{palette["text"]}">{html.escape(str(lang_name))}</text>
  <text x="842" y="{y}" text-anchor="end" font-family="'Courier New',monospace" font-size="10.5" fill="{palette["muted"]}">{html.escape(f"{int(count)} ({pct:.0f}%)")}</text>
  <rect x="468" y="{y + 5}" width="{bar_track_width}" height="7" rx="3.5" fill="{palette["sub"]}" stroke="{palette["border"]}" stroke-width="0.6"/>
  <rect x="468" y="{y + 5}" width="{fill_w}" height="7" rx="3.5" fill="{color}"/>"""
            )

    return render_editorial_shell(
        width=900,
        height=250,
        top_left="GITHUB TELEMETRY · SELF-HOSTED",
        top_right="PUBLIC REPOSITORIES",
        bottom_left="github.com/AhmerKhanNiazi",
        bottom_right=f"SYNCED {generated_date} · PKT",
        inner_body="\n".join(parts),
        palette=palette,
        split_x=446,
    )


def build_activity_matrix_svg(
    data: dict[str, Any],
    threats_data: dict[str, Any] | None,
    palette: dict[str, Any],
) -> str:
    """Render 900x220 engineering highlights + top starred repositories grayscale bar chart SVG."""
    repos: list[dict[str, Any]] = data.get("repos") or []
    stats = data.get("stats") or {}
    generated_date = str(data.get("generated_date") or "LIVE")

    top_starred = repos[0] if repos else None
    latest_pushed = max(
        repos,
        key=lambda r: r.get("pushed_at") or r.get("updated_at") or "",
        default=None,
    )
    languages: dict[str, int] = stats.get("languages") or {}
    primary_lang = max(languages.items(), key=lambda kv: int(kv[1]))[0] if languages else "N/A"
    kev_total = int((threats_data or {}).get("total_kev_count", 0))

    highlights = [
        (
            "TOP STARRED",
            f"{truncate(top_starred['name'], 24)} (★ {top_starred['stargazers_count']})"
            if top_starred
            else "N/A",
        ),
        (
            "LATEST PUSH",
            f"{truncate(latest_pushed['name'], 22)} · {(latest_pushed.get('pushed_at') or '')[:10]}"
            if latest_pushed
            else "N/A",
        ),
        ("PRIMARY LANG", f"{primary_lang} ({languages.get(primary_lang, 0)} repos)" if languages else "N/A"),
        ("CISA KEV", f"{kev_total} tracked CVEs" if kev_total else "Active Monitor"),
    ]

    parts: list[str] = [
        f'  <text x="42" y="58" font-family="\'Courier New\',monospace" font-weight="700" font-size="11" fill="{palette["text"]}" letter-spacing="0.8">ENGINEERING HIGHLIGHTS</text>'
    ]

    for idx, (label, val) in enumerate(highlights):
        y = 68 + idx * 27
        parts.append(
            f"""  <rect x="42" y="{y}" width="386" height="22" rx="6" fill="{palette["sub"]}" stroke="{palette["border"]}" stroke-width="0.8"/>
  <text x="52" y="{y + 14.5}" font-family="'Courier New',monospace" font-size="9.5" fill="{palette["muted"]}">{html.escape(label)}</text>
  <text x="418" y="{y + 14.5}" text-anchor="end" font-family="'Courier New',monospace" font-size="10" fill="{palette["text"]}">{html.escape(val)}</text>"""
        )

    parts.append(
        f'  <text x="468" y="58" font-family="\'Courier New\',monospace" font-weight="700" font-size="11" fill="{palette["text"]}" letter-spacing="0.8">TOP STARRED REPOSITORIES</text>'
    )

    top_four = repos[:4]
    max_stars = max((int(r.get("stargazers_count", 0)) for r in top_four), default=1) or 1
    track_w = 374
    bars = palette["bars"]

    if not top_four:
        parts.append(
            f'  <text x="468" y="92" font-family="\'Courier New\',monospace" font-size="11" fill="{palette["muted"]}">No public repositories available.</text>'
        )
    else:
        for idx, repo in enumerate(top_four):
            y = 76 + idx * 26
            stars = int(repo.get("stargazers_count", 0))
            fill_w = max(12, round((stars / max_stars) * track_w))
            r_name = truncate(repo.get("name") or "", 28)
            lang = repo.get("language") or "Code"
            color = bars[idx % len(bars)]
            parts.append(
                f"""  <text x="468" y="{y}" font-family="'Courier New',monospace" font-size="10.5" fill="{palette["text"]}">{html.escape(r_name)}</text>
  <text x="842" y="{y}" text-anchor="end" font-family="'Courier New',monospace" font-size="10" fill="{palette["muted"]}">{html.escape(f"[{lang}] ★ {stars}")}</text>
  <rect x="468" y="{y + 5}" width="{track_w}" height="6" rx="3" fill="{palette["sub"]}" stroke="{palette["border"]}" stroke-width="0.6"/>
  <rect x="468" y="{y + 5}" width="{fill_w}" height="6" rx="3" fill="{color}"/>"""
            )

    return render_editorial_shell(
        width=900,
        height=220,
        top_left="ACTIVITY MATRIX",
        top_right="OWNED PUBLIC REPOS",
        bottom_left="github.com/AhmerKhanNiazi",
        bottom_right=f"SYNCED {generated_date} · PKT",
        inner_body="\n".join(parts),
        palette=palette,
        split_x=446,
    )


def build_quote_svg(generated_date: str, palette: dict[str, Any]) -> str:
    """Render 900x116 deterministic daily quote SVG."""
    today_pkt = datetime.now(PKT_TZ).date()
    quote_text, author = QUOTES[today_pkt.toordinal() % len(QUOTES)]
    wrapped = textwrap.wrap(f'"{quote_text}"', width=76)[:2]

    parts: list[str] = []
    if len(wrapped) == 1:
        parts.append(
            f'  <text x="450" y="55" text-anchor="middle" font-family="\'Inter\',-apple-system,sans-serif" font-weight="600" font-size="15" fill="{palette["text"]}">{html.escape(wrapped[0])}</text>'
        )
        author_y = 75
    else:
        parts.append(
            f'  <text x="450" y="48" text-anchor="middle" font-family="\'Inter\',-apple-system,sans-serif" font-weight="600" font-size="14" fill="{palette["text"]}">{html.escape(wrapped[0])}</text>'
        )
        parts.append(
            f'  <text x="450" y="65" text-anchor="middle" font-family="\'Inter\',-apple-system,sans-serif" font-weight="600" font-size="14" fill="{palette["text"]}">{html.escape(wrapped[1])}</text>'
        )
        author_y = 82

    parts.append(
        f'  <text x="450" y="{author_y}" text-anchor="middle" font-family="\'Courier New\',monospace" font-size="11" fill="{palette["muted"]}">— {html.escape(author)}</text>'
    )

    return render_editorial_shell(
        width=900,
        height=116,
        top_left="DAILY NOTE",
        top_right="SYSTEMS & SECURITY",
        bottom_left="ahmerkhanniazi.github.io/AhmerKhanNiazi",
        bottom_right=f"ROTATED {generated_date} · PKT",
        inner_body="\n".join(parts),
        palette=palette,
    )


def main() -> int:
    if not DATA_JSON_PATH.exists():
        print(f"Error: {DATA_JSON_PATH} not found. Run update_github_activity.py first.", file=sys.stderr)
        return 1

    try:
        data = json.loads(DATA_JSON_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Error parsing {DATA_JSON_PATH}: {exc}", file=sys.stderr)
        return 1

    threats_data: dict[str, Any] | None = None
    if THREATS_JSON_PATH.exists():
        try:
            threats_data = json.loads(THREATS_JSON_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            threats_data = None

    generated_date = str(data.get("generated_date") or datetime.now(PKT_TZ).strftime("%Y-%m-%d"))

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode, suffix in [("dark", ""), ("light", "-light")]:
        palette = PALETTES[mode]
        (ASSETS_DIR / f"stats{suffix}.svg").write_text(
            build_stats_svg(data, palette), encoding="utf-8"
        )
        (ASSETS_DIR / f"activity_matrix{suffix}.svg").write_text(
            build_activity_matrix_svg(data, threats_data, palette), encoding="utf-8"
        )
        (ASSETS_DIR / f"quote{suffix}.svg").write_text(
            build_quote_svg(generated_date, palette), encoding="utf-8"
        )

    print("Generated dark & light SVGs (stats, activity_matrix, quote) successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
