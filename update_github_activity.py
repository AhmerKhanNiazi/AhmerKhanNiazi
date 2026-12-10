"""Sync public GitHub repositories and recent public activity into README.md and docs/data/github_data.json."""

from __future__ import annotations

import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

USERNAME = os.environ.get("GITHUB_USERNAME", "AhmerKhanNiazi")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
PKT_TZ = timezone(timedelta(hours=5))
API_BASE = "https://api.github.com"

ROOT_DIR = Path(__file__).resolve().parent
README_PATH = ROOT_DIR / "README.md"
PORTFOLIO_JSON_PATH = ROOT_DIR / "docs" / "data" / "github_data.json"


def build_headers() -> dict[str, str]:
    """Return HTTP headers for GitHub REST API requests."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-Profile-Updater",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return headers


def fetch_json(url: str) -> Any:
    """Fetch and decode JSON from a GitHub API URL."""
    req = urllib.request.Request(url, headers=build_headers())
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_iso_to_pkt_date(iso_str: str | None) -> str:
    """Convert an ISO-8601 UTC timestamp to YYYY-MM-DD in PKT (+05:00)."""
    if not iso_str:
        return ""
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.astimezone(PKT_TZ).strftime("%Y-%m-%d")
    except ValueError:
        return iso_str.split("T")[0]


def truncate_text(text: str, limit: int = 115) -> str:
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


def make_language_badge(language: str | None, color: str = "18181b") -> str:
    """Build a Shields.io flat-square badge URL for a repository language."""
    label = (language or "Code").strip() or "Code"
    # Shields.io uses '-' as separator, so escape '-' -> '--' and '_' -> '__'
    shields_text = label.replace("-", "--").replace("_", "__")
    encoded = urllib.parse.quote(shields_text, safe="")
    return f"https://img.shields.io/badge/{encoded}-{color}?style=flat-square"


def render_adaptive_language_badge(language: str | None) -> str:
    """Render a Light/Dark adaptive <picture> language badge for GitHub README."""
    lang = language or "Code"
    alt = html.escape(lang, quote=True)
    dark_url = html.escape(make_language_badge(lang, "18181b"), quote=True)
    light_url = html.escape(make_language_badge(lang, "e4e4e7"), quote=True)
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset="{dark_url}" />'
        f'<source media="(prefers-color-scheme: light)" srcset="{light_url}" />'
        f'<img src="{dark_url}" alt="{alt}" />'
        f'</picture>'
    )


def filter_public_repos(raw_repos: list[dict[str, Any]], username: str) -> list[dict[str, Any]]:
    """Filter to owned, non-fork, non-private repositories excluding the profile repo."""
    filtered: list[dict[str, Any]] = []
    for repo in raw_repos:
        if repo.get("private", False):
            continue
        if repo.get("fork", False):
            continue
        name = repo.get("name", "")
        if not name or name.lower() == username.lower():
            continue
        filtered.append(repo)

    # Sort by pushed_at descending first, then stable-sort by stargazers_count descending
    filtered.sort(key=lambda r: r.get("pushed_at") or r.get("updated_at") or "", reverse=True)
    filtered.sort(key=lambda r: int(r.get("stargazers_count", 0)), reverse=True)
    return filtered


def format_event_entry(event: dict[str, Any]) -> tuple[str, str, str, str] | None:
    """Return (icon, action, detail, date_pkt) for a supported public GitHub event."""
    ev_type = event.get("type", "")
    payload = event.get("payload") or {}
    date_pkt = parse_iso_to_pkt_date(event.get("created_at"))

    if ev_type == "PushEvent":
        commits = payload.get("size") or len(payload.get("commits") or []) or 1
        noun = "commit" if commits == 1 else "commits"
        branch = (payload.get("ref") or "").replace("refs/heads/", "")
        detail = f"Pushed {commits} {noun}" + (f" to `{branch}`" if branch else "")
        return ("", "Push", detail, date_pkt)

    if ev_type == "CreateEvent":
        ref_type = payload.get("ref_type") or "resource"
        ref = payload.get("ref") or ""
        detail = f"Created {ref_type}" + (f" `{ref}`" if ref else "")
        return ("", "Create", detail, date_pkt)

    if ev_type == "WatchEvent":
        return ("", "Starred", "Starred repository", date_pkt)

    if ev_type == "PullRequestEvent":
        action = payload.get("action") or "updated"
        pr_num = (payload.get("pull_request") or {}).get("number")
        suffix = f" #{pr_num}" if pr_num else ""
        return ("", "PR", f"{action.capitalize()} PR{suffix}", date_pkt)

    if ev_type == "IssuesEvent":
        action = payload.get("action") or "updated"
        issue_num = (payload.get("issue") or {}).get("number")
        suffix = f" #{issue_num}" if issue_num else ""
        return ("", "Issue", f"{action.capitalize()} issue{suffix}", date_pkt)

    if ev_type == "ReleaseEvent":
        action = payload.get("action") or "published"
        tag = (payload.get("release") or {}).get("tag_name") or ""
        suffix = f" `{tag}`" if tag else ""
        return ("", "Release", f"{action.capitalize()} release{suffix}", date_pkt)

    if ev_type == "ForkEvent":
        fork_name = (payload.get("forkee") or {}).get("full_name") or ""
        detail = f"Forked to `{fork_name}`" if fork_name else "Forked repository"
        return ("", "Fork", detail, date_pkt)

    return None


def build_recent_activity(
    raw_events: list[dict[str, Any]],
    public_repos: list[dict[str, Any]],
    limit: int = 6,
) -> list[dict[str, str]]:
    """Build up to `limit` sanitized public activity items with repo-update backfill."""
    public_repo_map = {r["full_name"]: r for r in public_repos}
    collapsed: list[dict[str, Any]] = []

    for ev in raw_events:
        if ev.get("public") is not True:
            continue
        repo_full = (ev.get("repo") or {}).get("name", "")
        if repo_full not in public_repo_map:
            continue

        ev_type = ev.get("type", "")
        parsed = format_event_entry(ev)
        if not parsed:
            continue

        icon, action, detail, date_pkt = parsed
        payload = ev.get("payload") or {}
        push_commits = (
            int(payload.get("size") or len(payload.get("commits") or []) or 1)
            if ev_type == "PushEvent"
            else 0
        )

        # Collapse consecutive duplicate (type, repo_full) bursts
        if collapsed and collapsed[-1]["_type"] == ev_type and collapsed[-1]["_full_name"] == repo_full:
            if ev_type == "PushEvent":
                collapsed[-1]["_commits"] += push_commits
                total_c = collapsed[-1]["_commits"]
                noun = "commit" if total_c == 1 else "commits"
                collapsed[-1]["detail"] = f"Pushed {total_c} {noun}"
            continue

        repo_obj = public_repo_map[repo_full]
        collapsed.append(
            {
                "_type": ev_type,
                "_full_name": repo_full,
                "_commits": push_commits,
                "date": date_pkt,
                "icon": icon,
                "action": action,
                "repo_name": repo_obj["name"],
                "repo_url": repo_obj["html_url"],
                "detail": detail,
            }
        )
        if len(collapsed) >= limit:
            break

    activity: list[dict[str, str]] = [
        {
            "date": item["date"],
            "icon": item["icon"],
            "action": item["action"],
            "repo_name": item["repo_name"],
            "repo_url": item["repo_url"],
            "detail": item["detail"],
        }
        for item in collapsed
    ]

    # Backfill from most recently pushed public repos if fewer than `limit` events exist
    if len(activity) < limit:
        seen_names = {item["repo_name"] for item in activity}
        by_recent = sorted(
            public_repos,
            key=lambda r: r.get("pushed_at") or r.get("updated_at") or "",
            reverse=True,
        )
        for repo in by_recent:
            if len(activity) >= limit:
                break
            if repo["name"] in seen_names:
                continue
            lang = repo.get("language") or "Code"
            push_date = parse_iso_to_pkt_date(repo.get("pushed_at") or repo.get("updated_at"))
            activity.append(
                {
                    "date": push_date,
                    "icon": "",
                    "action": "Updated",
                    "repo_name": repo["name"],
                    "repo_url": repo["html_url"],
                    "detail": f"Active repository ({lang})",
                }
            )
            seen_names.add(repo["name"])

    return activity


def render_repo_showcase_html(
    public_repos: list[dict[str, Any]],
    sync_date: str,
) -> str:
    """Render the top 6 public repositories as a 2-column cyber-themed HTML table."""
    top_repos = public_repos[:6]
    total_repos = len(public_repos)
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in public_repos)

    if not top_repos:
        return (
            '<p align="center"><i>No public repositories available yet.</i></p>\n'
            f'<p align="center"><code>Last Synced: {sync_date} (PKT)</code></p>'
        )

    lines: list[str] = ['<table align="center" width="100%">']
    for idx in range(0, len(top_repos), 2):
        pair = top_repos[idx : idx + 2]
        lines.append("  <tr>")
        for repo in pair:
            name = html.escape(repo["name"])
            url = html.escape(repo["html_url"], quote=True)
            lang = repo.get("language") or "Code"
            badge_html = render_adaptive_language_badge(lang)
            stars = int(repo.get("stargazers_count", 0))
            forks = int(repo.get("forks_count", 0))
            updated = parse_iso_to_pkt_date(repo.get("pushed_at") or repo.get("updated_at"))
            desc_raw = truncate_text(repo.get("description") or "", 115) or "Active public repository."
            desc = html.escape(desc_raw)

            lines.extend(
                [
                    '    <td width="50%" valign="top">',
                    f'      <a href="{url}"><b>{name}</b></a><br/>',
                    f'      {badge_html} '
                    f'<code>★ {stars}</code> · <code>⑂ {forks}</code> · <code>{updated}</code><br/><br/>',
                    f"      <i>{desc}</i>",
                    "    </td>",
                ]
            )
        if len(pair) == 1:
            lines.append('    <td width="50%" valign="top"></td>')
        lines.append("  </tr>")
    lines.append("</table>")
    lines.append("")
    lines.append(
        '<p align="center">'
        f"<code>{total_repos} Public Repos</code> · "
        f"<code>★ {total_stars} Total Stars</code> · "
        f"<code>Synced {sync_date} (PKT)</code>"
        "</p>"
    )
    return "\n".join(lines)


def render_recent_activity_md(activity: list[dict[str, str]]) -> str:
    """Render recent public activity items as a Markdown table."""
    if not activity:
        return "_No recent public GitHub activity in the current 90-day window._"

    lines = [
        "| Date (PKT) | Activity | Repository |",
        "|---|---|---|",
    ]
    for item in activity:
        date_cell = escape_md_cell(item["date"])
        activity_cell = escape_md_cell(f"**{item['action']}** · {item['detail']}")
        repo_name = escape_md_cell(item["repo_name"])
        repo_url = item["repo_url"]
        lines.append(f"| `{date_cell}` | {activity_cell} | [**{repo_name}**]({repo_url}) |")
    return "\n".join(lines)


def build_portfolio_payload(
    user_data: dict[str, Any],
    public_repos: list[dict[str, Any]],
    activity: list[dict[str, str]],
    sync_date: str,
) -> dict[str, Any]:
    """Assemble structured JSON payload for the interactive GitHub Pages portfolio."""
    languages: dict[str, int] = {}
    total_stars = 0
    total_forks = 0
    formatted_repos: list[dict[str, Any]] = []

    for repo in public_repos:
        lang = repo.get("language") or "Other"
        languages[lang] = languages.get(lang, 0) + 1
        stars = int(repo.get("stargazers_count", 0))
        forks = int(repo.get("forks_count", 0))
        total_stars += stars
        total_forks += forks

        formatted_repos.append(
            {
                "name": repo.get("name", ""),
                "full_name": repo.get("full_name", ""),
                "html_url": repo.get("html_url", ""),
                "description": repo.get("description") or "Active public repository.",
                "language": repo.get("language") or "Other",
                "stargazers_count": stars,
                "forks_count": forks,
                "topics": repo.get("topics") or [],
                "homepage": repo.get("homepage") or "",
                "created_at": repo.get("created_at") or "",
                "updated_at": repo.get("updated_at") or "",
                "pushed_at": repo.get("pushed_at") or "",
            }
        )

    sorted_languages = dict(
        sorted(languages.items(), key=lambda kv: (-kv[1], kv[0].lower()))
    )

    return {
        "generated_date": sync_date,
        "profile": {
            "login": user_data.get("login", USERNAME),
            "name": user_data.get("name") or "Ahmer Khan Niazi",
            "avatar_url": user_data.get("avatar_url") or "",
            "html_url": user_data.get("html_url") or f"https://github.com/{USERNAME}",
            "public_repos": int(user_data.get("public_repos", len(public_repos))),
            "followers": int(user_data.get("followers", 0)),
            "following": int(user_data.get("following", 0)),
            "bio": user_data.get("bio") or "",
            "location": user_data.get("location") or "Karachi, Pakistan",
        },
        "stats": {
            "total_public_repos": len(public_repos),
            "total_stars": total_stars,
            "total_forks": total_forks,
            "languages": sorted_languages,
        },
        "repos": formatted_repos,
        "recent_activity": activity,
    }


def replace_marker_block(content: str, start_marker: str, end_marker: str, body: str) -> str:
    """Replace content between HTML comment markers, preserving surrounding formatting."""
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        flags=re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"Markers not found in README.md: {start_marker} ... {end_marker}")
    replacement = f"{start_marker}\n{body}\n{end_marker}"
    return pattern.sub(lambda _: replacement, content, count=1)


def main() -> int:
    sync_date = datetime.now(PKT_TZ).strftime("%Y-%m-%d")

    try:
        user_data = fetch_json(f"{API_BASE}/users/{USERNAME}")
        raw_repos = fetch_json(
            f"{API_BASE}/users/{USERNAME}/repos?type=owner&sort=updated&per_page=100"
        )
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Error fetching GitHub profile/repos: {exc}", file=sys.stderr)
        return 1

    try:
        raw_events = fetch_json(f"{API_BASE}/users/{USERNAME}/events/public?per_page=50")
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Warning: failed to fetch public events ({exc}); using repo backfill.", file=sys.stderr)
        raw_events = []

    public_repos = filter_public_repos(raw_repos, USERNAME)
    activity = build_recent_activity(raw_events, public_repos, limit=6)

    # Export JSON for GitHub Pages portfolio
    PORTFOLIO_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = build_portfolio_payload(user_data, public_repos, activity, sync_date)
    PORTFOLIO_JSON_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Update README.md marker sections
    if not README_PATH.exists():
        print(f"Error: {README_PATH} does not exist.", file=sys.stderr)
        return 1

    readme_text = README_PATH.read_text(encoding="utf-8")
    showcase_html = render_repo_showcase_html(public_repos, sync_date)
    activity_md = render_recent_activity_md(activity)

    updated_readme = replace_marker_block(
        readme_text,
        "<!-- REPO_SHOWCASE_START -->",
        "<!-- REPO_SHOWCASE_END -->",
        showcase_html,
    )
    updated_readme = replace_marker_block(
        updated_readme,
        "<!-- RECENT_ACTIVITY_START -->",
        "<!-- RECENT_ACTIVITY_END -->",
        activity_md,
    )

    README_PATH.write_text(updated_readme, encoding="utf-8")
    print(
        f"Synced {len(public_repos)} public repos and {len(activity)} activity entries "
        f"for {USERNAME} ({sync_date} PKT)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
