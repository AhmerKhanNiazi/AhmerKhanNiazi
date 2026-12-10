"""Generate self-hosted glassmorphism SVGs (stats.svg, activity_matrix.svg, quote.svg) from local snapshots."""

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

BAR_COLORS = ["#00ff41", "#22d3ee", "#a3e635", "#34d399", "#facc15"]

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


def render_glass_shell(
    width: int,
    height: int,
    top_left: str,
    top_right: str,
    bottom_left: str,
    bottom_right: str,
    inner_body: str,
    split_x: int | None = None,
) -> str:
    """Wrap SVG body inside the shared Black + Neon Green glassmorphism frame."""
    px, py = 20, 16
    pw, ph = width - 40, height - 32
    mid_y = height // 2
    b_len = 34 if height >= 180 else 24
    right_x = px + pw
    bottom_y = py + ph

    divider_svg = ""
    if split_x is not None:
        divider_svg = (
            f'  <line x1="{split_x}" y1="{py + 32}" x2="{split_x}" y2="{bottom_y - 26}" '
            'stroke="#00ff41" stroke-width="0.8" stroke-opacity="0.18"/>\n'
        )

    return f"""<svg viewBox="0 0 {width} {height}" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="textGlow" x="-20%" y="-50%" width="140%" height="200%">
      <feGaussianBlur stdDeviation="3.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="panelGlow" x="-5%" y="-5%" width="110%" height="110%">
      <feGaussianBlur stdDeviation="6.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
      </feMerge>
    </filter>
    <filter id="bracketGlow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00ff41" stop-opacity="0.9"/>
      <stop offset="50%" stop-color="#00ff41" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#00ff41" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="topShine" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#00ff41" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#00ff41" stop-opacity="0.0"/>
    </linearGradient>
  </defs>

  <rect width="{width}" height="{height}" fill="#000000"/>
  <text x="0" y="11" font-family="'Courier New',monospace" font-size="8" fill="#00ff41" fill-opacity="0.07" letter-spacing="2">0 1 1 0 1 0 0 1 0 1 1 0 0 1 1 0 1 0 1 0 0 1 1 0 0 1 0 1 1 0 1 0 1 0 0 1 0 1 1 0 0 1 1 0 1 0 1 0 0 1 0 1 1 0 1 0 1 0 0 1 0 1 1 0 1 0 1 0 0 1 0 1 1 0</text>
  <text x="0" y="{height - 4}" font-family="'Courier New',monospace" font-size="8" fill="#00ff41" fill-opacity="0.07" letter-spacing="2">1 0 0 1 0 1 1 0 1 0 0 1 1 0 0 1 0 1 0 1 1 0 0 1 1 0 1 0 0 1 0 1 0 1 1 0 1 0 0 1 1 0 0 1 0 1 0 1 1 0 1 0 0 1 0 1 0 1 1 0 1 0 0 1 0 1 0 1 1 0 1 0 0 1</text>

  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="18" fill="#00ff41" fill-opacity="0.05" filter="url(#panelGlow)"/>
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="18" fill="#020603" fill-opacity="0.9"/>
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="18" fill="none" stroke="url(#borderGrad)" stroke-width="1"/>
  <rect x="{px + 1}" y="{py + 1}" width="{pw - 2}" height="40" rx="17" fill="url(#topShine)"/>

  <line x1="{px}" y1="{mid_y}" x2="{right_x}" y2="{mid_y}" stroke="#00ff41" stroke-width="0.4" stroke-opacity="0.09"/>
{divider_svg}
  <!-- Corner Brackets -->
  <path d="M{px},{py + b_len} L{px},{py} L{px + b_len},{py}" fill="none" stroke="#00ff41" stroke-width="2.2" stroke-linecap="round" filter="url(#bracketGlow)"/>
  <path d="M{right_x},{py + b_len} L{right_x},{py} L{right_x - b_len},{py}" fill="none" stroke="#00ff41" stroke-width="2.2" stroke-linecap="round" filter="url(#bracketGlow)"/>
  <path d="M{px},{bottom_y - b_len} L{px},{bottom_y} L{px + b_len},{bottom_y}" fill="none" stroke="#00ff41" stroke-width="2.2" stroke-linecap="round" filter="url(#bracketGlow)"/>
  <path d="M{right_x},{bottom_y - b_len} L{right_x},{bottom_y} L{right_x - b_len},{bottom_y}" fill="none" stroke="#00ff41" stroke-width="2.2" stroke-linecap="round" filter="url(#bracketGlow)"/>
  <circle cx="{px}" cy="{py}" r="2.6" fill="#00ff41" filter="url(#bracketGlow)"/>
  <circle cx="{right_x}" cy="{py}" r="2.6" fill="#00ff41" filter="url(#bracketGlow)"/>
  <circle cx="{px}" cy="{bottom_y}" r="2.6" fill="#00ff41" filter="url(#bracketGlow)"/>
  <circle cx="{right_x}" cy="{bottom_y}" r="2.6" fill="#00ff41" filter="url(#bracketGlow)"/>

  <!-- Header & Footer Meta -->
  <text x="{px + 18}" y="{py + 21}" font-family="'Courier New',monospace" font-size="9" fill="#00ff41" fill-opacity="0.65">{html.escape(top_left)}</text>
  <text x="{right_x - 18}" y="{py + 21}" text-anchor="end" font-family="'Courier New',monospace" font-size="9" fill="#00ff41" fill-opacity="0.65">{html.escape(top_right)}</text>
  <text x="{px + 18}" y="{bottom_y - 10}" font-family="'Courier New',monospace" font-size="9" fill="#00ff41" fill-opacity="0.5">{html.escape(bottom_left)}</text>
  <text x="{right_x - 18}" y="{bottom_y - 10}" text-anchor="end" font-family="'Courier New',monospace" font-size="9" fill="#00ff41" fill-opacity="0.5">{html.escape(bottom_right)}</text>

{inner_body}
</svg>
"""


def build_stats_svg(data: dict[str, Any]) -> str:
    """Render 900x260 core GitHub KPI + language breakdown SVG."""
    stats = data.get("stats") or {}
    profile = data.get("profile") or {}
    generated_date = str(data.get("generated_date") or "LIVE")

    kpis = [
        ("PUBLIC REPOS", str(int(stats.get("total_public_repos", 0))), 46, 58),
        ("TOTAL STARS", str(int(stats.get("total_stars", 0))), 246, 58),
        ("TOTAL FORKS", str(int(stats.get("total_forks", 0))), 46, 136),
        ("FOLLOWERS", str(int(profile.get("followers", 0))), 246, 136),
    ]

    parts: list[str] = []
    for label, value, x, y in kpis:
        parts.append(
            f"""  <rect x="{x}" y="{y}" width="184" height="66" rx="10" fill="#030905" fill-opacity="0.92" stroke="#00ff41" stroke-opacity="0.28" stroke-width="1"/>
  <text x="{x + 16}" y="{y + 22}" font-family="'Courier New',monospace" font-size="10" fill="#00ff41" fill-opacity="0.7" letter-spacing="0.8">{html.escape(label)}</text>
  <text x="{x + 16}" y="{y + 52}" font-family="'Courier New',monospace" font-weight="900" font-size="26" fill="#00ff41" filter="url(#textGlow)">{html.escape(value)}</text>"""
        )

    languages: dict[str, int] = stats.get("languages") or {}
    sorted_langs = sorted(languages.items(), key=lambda kv: (-int(kv[1]), kv[0].lower()))
    total_lang_repos = sum(int(v) for _, v in sorted_langs) or 1

    parts.append(
        '  <text x="468" y="64" font-family="\'Courier New\',monospace" font-weight="700" font-size="11.5" fill="#00ff41" letter-spacing="1">LANGUAGE TELEMETRY</text>'
    )

    bar_track_width = 374
    if not sorted_langs:
        parts.append(
            '  <text x="468" y="106" font-family="\'Courier New\',monospace" font-size="12" fill="#00ff41" fill-opacity="0.65">No public language telemetry yet.</text>'
        )
    else:
        for idx, (lang_name, count) in enumerate(sorted_langs[:5]):
            y = 84 + idx * 26
            pct = (int(count) / total_lang_repos) * 100.0
            fill_w = max(8, round((pct / 100.0) * bar_track_width))
            color = BAR_COLORS[idx % len(BAR_COLORS)]
            parts.append(
                f"""  <text x="468" y="{y}" font-family="'Courier New',monospace" font-size="11" fill="#e6f5ea">{html.escape(str(lang_name))}</text>
  <text x="842" y="{y}" text-anchor="end" font-family="'Courier New',monospace" font-size="10.5" fill="#00ff41" fill-opacity="0.8">{html.escape(f"{int(count)} ({pct:.0f}%)")}</text>
  <rect x="468" y="{y + 5}" width="{bar_track_width}" height="7" rx="3.5" fill="#041008" stroke="#00ff41" stroke-opacity="0.2" stroke-width="0.6"/>
  <rect x="468" y="{y + 5}" width="{fill_w}" height="7" rx="3.5" fill="{color}" fill-opacity="0.9"/>"""
            )

    return render_glass_shell(
        width=900,
        height=260,
        top_left="[ TELEMETRY: SELF-HOSTED ]",
        top_right="[ UPTIME: 100% ]",
        bottom_left="root@ahmer-khan:~$ ./telemetry --live",
        bottom_right=f"SYNCED {generated_date} · PKT",
        inner_body="\n".join(parts),
        split_x=448,
    )


def build_activity_matrix_svg(data: dict[str, Any], threats_data: dict[str, Any] | None) -> str:
    """Render 900x220 engineering highlights + top starred repositories bar chart SVG."""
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
            "TOP STARRED REPO",
            f"{truncate(top_starred['name'], 26)} (⭐ {top_starred['stargazers_count']})"
            if top_starred
            else "N/A",
        ),
        (
            "LATEST PUBLIC PUSH",
            f"{truncate(latest_pushed['name'], 24)} · {(latest_pushed.get('pushed_at') or '')[:10]}"
            if latest_pushed
            else "N/A",
        ),
        ("PRIMARY LANGUAGE", f"{primary_lang} ({languages.get(primary_lang, 0)} repos)" if languages else "N/A"),
        ("CISA KEV TRACKED", f"{kev_total} active exploits" if kev_total else "Active Monitor"),
    ]

    parts: list[str] = [
        '  <text x="46" y="58" font-family="\'Courier New\',monospace" font-weight="700" font-size="11" fill="#00ff41" letter-spacing="1">ENGINEERING HIGHLIGHTS</text>'
    ]

    for idx, (label, val) in enumerate(highlights):
        y = 70 + idx * 29
        parts.append(
            f"""  <rect x="46" y="{y}" width="382" height="23" rx="6" fill="#030905" fill-opacity="0.9" stroke="#00ff41" stroke-opacity="0.2" stroke-width="0.8"/>
  <text x="56" y="{y + 15}" font-family="'Courier New',monospace" font-size="9.5" fill="#00ff41" fill-opacity="0.72">{html.escape(label)}</text>
  <text x="418" y="{y + 15}" text-anchor="end" font-family="'Courier New',monospace" font-size="10" fill="#e6f5ea">{html.escape(val)}</text>"""
        )

    parts.append(
        '  <text x="468" y="58" font-family="\'Courier New\',monospace" font-weight="700" font-size="11" fill="#00ff41" letter-spacing="1">TOP STARRED REPOSITORIES</text>'
    )

    top_four = repos[:4]
    max_stars = max((int(r.get("stargazers_count", 0)) for r in top_four), default=1) or 1
    track_w = 374

    if not top_four:
        parts.append(
            '  <text x="468" y="96" font-family="\'Courier New\',monospace" font-size="11" fill="#00ff41" fill-opacity="0.65">No public repositories available.</text>'
        )
    else:
        for idx, repo in enumerate(top_four):
            y = 78 + idx * 28
            stars = int(repo.get("stargazers_count", 0))
            fill_w = max(12, round((stars / max_stars) * track_w))
            r_name = truncate(repo.get("name") or "", 30)
            lang = repo.get("language") or "Code"
            parts.append(
                f"""  <text x="468" y="{y}" font-family="'Courier New',monospace" font-size="10.5" fill="#e6f5ea">{html.escape(r_name)}</text>
  <text x="842" y="{y}" text-anchor="end" font-family="'Courier New',monospace" font-size="10" fill="#00ff41">{html.escape(f"[{lang}] ★ {stars}")}</text>
  <rect x="468" y="{y + 5}" width="{track_w}" height="6" rx="3" fill="#041008" stroke="#00ff41" stroke-opacity="0.2" stroke-width="0.6"/>
  <rect x="468" y="{y + 5}" width="{fill_w}" height="6" rx="3" fill="#00ff41" fill-opacity="{0.95 - idx * 0.12:.2f}"/>"""
            )

    return render_glass_shell(
        width=900,
        height=220,
        top_left="[ MATRIX: ACTIVITY TELEMETRY ]",
        top_right="[ PUBLIC REPOS ONLY ]",
        bottom_left="root@ahmer-khan:~$ ./inspect --top-repos",
        bottom_right=f"SYNCED {generated_date} · PKT · 100% SELF-HOSTED",
        inner_body="\n".join(parts),
        split_x=448,
    )


def build_quote_svg(generated_date: str) -> str:
    """Render 900x120 deterministic daily cybersecurity/engineering quote SVG."""
    today_pkt = datetime.now(PKT_TZ).date()
    quote_text, author = QUOTES[today_pkt.toordinal() % len(QUOTES)]
    wrapped = textwrap.wrap(f'"{quote_text}"', width=76)[:2]

    parts: list[str] = []
    if len(wrapped) == 1:
        parts.append(
            f'  <text x="450" y="61" text-anchor="middle" font-family="\'Courier New\',monospace" font-weight="700" font-size="14" fill="#00ff41" filter="url(#textGlow)">{html.escape(wrapped[0])}</text>'
        )
        author_y = 82
    else:
        parts.append(
            f'  <text x="450" y="54" text-anchor="middle" font-family="\'Courier New\',monospace" font-weight="700" font-size="13" fill="#00ff41" filter="url(#textGlow)">{html.escape(wrapped[0])}</text>'
        )
        parts.append(
            f'  <text x="450" y="71" text-anchor="middle" font-family="\'Courier New\',monospace" font-weight="700" font-size="13" fill="#00ff41" filter="url(#textGlow)">{html.escape(wrapped[1])}</text>'
        )
        author_y = 88

    parts.append(
        f'  <text x="450" y="{author_y}" text-anchor="middle" font-family="\'Courier New\',monospace" font-size="11" fill="#e6f5ea" fill-opacity="0.78">— {html.escape(author)}</text>'
    )

    return render_glass_shell(
        width=900,
        height=120,
        top_left="[ DAILY TRANSMISSION ]",
        top_right="[ SELF-HOSTED QUOTE ]",
        bottom_left="root@ahmer-khan:~$ fortune --sec",
        bottom_right=f"ROTATED {generated_date} · PKT",
        inner_body="\n".join(parts),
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
    (ASSETS_DIR / "stats.svg").write_text(build_stats_svg(data), encoding="utf-8")
    (ASSETS_DIR / "activity_matrix.svg").write_text(
        build_activity_matrix_svg(data, threats_data), encoding="utf-8"
    )
    (ASSETS_DIR / "quote.svg").write_text(build_quote_svg(generated_date), encoding="utf-8")

    print("Generated stats.svg, activity_matrix.svg, and quote.svg successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
