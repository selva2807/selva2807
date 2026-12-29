#!/usr/bin/env python3
"""Draws the GitHub activity cards from public data via the GraphQL API.

Needs GITHUB_TOKEN. The username comes from GITHUB_REPOSITORY_OWNER (set by
GitHub Actions) or the first command-line argument.
"""
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

from theme import BLUE, BORDER, CARD, CYAN, INK, MONO, MUTED, svg, text

OUT = Path(__file__).resolve().parent.parent / "assets" / "generated"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes { name languages(first: 20) { edges { size node { name } } } }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch(login, token):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    # Fail loudly so the workflow keeps the previous cards instead of drawing empty ones.
    if payload.get("errors") or not payload.get("data", {}).get("user"):
        sys.exit(f"GitHub API error: {payload.get('errors') or 'user not found'}")
    return payload["data"]["user"]


def streaks(days):
    """Returns (current, longest). A quiet today does not break the current streak."""
    longest = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        longest = max(longest, run)
    tail = days[:-1] if days and not days[-1]["contributionCount"] else days
    current = 0
    for day in reversed(tail):
        if not day["contributionCount"]:
            break
        current += 1
    return current, longest


def card(w, h, title, label, body):
    frame = (
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{CARD}" stroke="{BORDER}"/>'
        + text(24, 36, title, 16, CYAN, 600)
    )
    return svg(w, h, label, frame + body)


def tiles(title, values):
    body = []
    for i, (value, name) in enumerate(values):
        x, y = 24 + (i % 2) * 190, 88 + (i // 2) * 66
        body.append(text(x, y, f"{value:,}", 30, INK, 700))
        body.append(text(x, y + 20, name, 13, MUTED))
    label = f"{title}: " + ", ".join(f"{v:,} {n}" for v, n in values)
    return card(400, 190, title, label, "".join(body))


def streak_card(current, longest, best):
    body = []
    columns = [(current, "Current streak"), (longest, "Longest streak"), (best, "Best day")]
    for i, (value, name) in enumerate(columns):
        x = 75 + i * 125
        body.append(f'<circle cx="{x}" cy="96" r="36" fill="none" stroke="{CYAN if i == 0 else BORDER}" stroke-width="4"/>')
        body.append(text(x, 106, str(value), 28, INK, 700, anchor="middle"))
        body.append(text(x, 154, name, 13, MUTED, anchor="middle"))
    body.append(text(200, 177, "streaks in days, best day in contributions", 11, MUTED, anchor="middle"))
    label = f"Streaks over the last 12 months: current {current} days, longest {longest} days, best day {best} contributions"
    return card(400, 190, "Contribution streak", label, "".join(body))


def languages_card(repos, login):
    sizes = {}
    for repo in repos:
        # The profile repository holds this generator, not project work.
        if repo["name"].lower() == login.lower():
            continue
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            sizes[name] = sizes.get(name, 0) + edge["size"]
    total = sum(sizes.values()) or 1
    ranked = sorted(sizes.items(), key=lambda item: -item[1])
    rows = ranked[:5]
    if len(ranked) > 5:
        rows.append(("Other", sum(size for _, size in ranked[5:])))
    biggest = max((size for _, size in rows), default=1)
    body = []
    for i, (name, size) in enumerate(rows):
        y = 66 + i * 28
        width = max(4, 190 * size / biggest)
        body.append(text(24, y + 5, name, 13, INK))
        body.append(f'<rect x="130" y="{y - 4}" width="190" height="9" rx="4.5" fill="#13213a"/>')
        body.append(f'<rect x="130" y="{y - 4}" width="{width:.1f}" height="9" rx="4.5" fill="{BLUE}"/>')
        body.append(text(376, y + 5, f"{100 * size / total:.1f}%", 13, MUTED, anchor="end"))
    if not rows:
        body.append(text(24, 70, "No public code yet", 13, MUTED))
    label = "Languages in public repositories by code size: " + ", ".join(
        f"{n} {100 * s / total:.1f}%" for n, s in rows
    )
    return card(400, 66 + max(len(rows), 1) * 28, "Languages in public repositories", label, "".join(body))


def activity_card(weeks):
    totals = [sum(d["contributionCount"] for d in week["contributionDays"]) for week in weeks]
    w, h = 840, 250
    left, right, top, base = 56, w - 24, 66, 210
    peak = max(max(totals), 1)
    step = (right - left) / max(len(totals) - 1, 1)
    points = [(left + i * step, base - (base - top) * v / peak) for i, v in enumerate(totals)]
    line = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    body = [
        f'<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient></defs>'
    ]
    for value in sorted({0, peak // 2, peak}):
        y = base - (base - top) * value / peak
        body.append(f'<path d="M{left} {y:.1f}H{right}" stroke="#172845"/>')
        body.append(text(left - 12, y + 5, str(value), 14, MUTED, anchor="end"))
    body.append(f'<path d="{line}L{right} {base}L{left} {base}Z" fill="url(#a)"/>')
    body.append(f'<path d="{line}" fill="none" stroke="{CYAN}" stroke-width="2" stroke-linejoin="round"/>')
    seen, last_x = None, -100
    for (x, _), week in zip(points, weeks):
        month = date.fromisoformat(week["contributionDays"][0]["date"]).strftime("%b")
        if month != seen:
            if seen is not None and x - last_x > 45 and x < right - 20:
                body.append(text(f"{x:.1f}", base + 26, month, 14, MUTED, anchor="middle"))
                last_x = x
            seen = month
    label = f"Weekly contributions over the last 12 months, peaking at {peak} in one week"
    return card(w, h, "Weekly contributions, last 12 months", label, "".join(body))


def calendar_card(weeks):
    """Still picture of the calendar. The workflow replaces it with the animated snake."""
    shades = ["#111a2e", "#0c4a6e", "#0369a1", "#0ea5e9", CYAN]
    peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=1) or 1
    body = []
    for x, week in enumerate(weeks):
        for day in week["contributionDays"]:
            count = day["contributionCount"]
            level = 0 if not count else min(4, 1 + int(3 * count / peak))
            row = date.fromisoformat(day["date"]).isoweekday() % 7
            body.append(f'<rect x="{12 + x * 15.4:.1f}" y="{12 + row * 15.4:.1f}" width="12" height="12" rx="3" fill="{shades[level]}"/>')
    return svg(840, 130, "Contribution calendar for the last 12 months", "".join(body))


def main():
    login = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GITHUB_REPOSITORY_OWNER")
    token = os.environ.get("GITHUB_TOKEN")
    if not login or not token:
        sys.exit("Set GITHUB_TOKEN and pass a username (or set GITHUB_REPOSITORY_OWNER).")
    user = fetch(login, token)
    collection = user["contributionsCollection"]
    calendar = collection["contributionCalendar"]
    weeks = calendar["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    current, longest = streaks(days)

    files = {
        "stats.svg": tiles("GitHub, last 12 months", [
            (calendar["totalContributions"], "contributions"),
            (collection["totalCommitContributions"], "commits"),
            (sum(1 for d in days if d["contributionCount"]), "active days"),
            (user["repositories"]["totalCount"], "public repositories"),
        ]),
        "streak.svg": streak_card(current, longest, max((d["contributionCount"] for d in days), default=0)),
        "languages.svg": languages_card(user["repositories"]["nodes"], login),
        "activity.svg": activity_card(weeks),
    }
    # Only draw the still calendar when there is no snake yet.
    if not (OUT / "snake.svg").exists():
        files["snake.svg"] = calendar_card(weeks)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8", newline="\n")
    print(f"Wrote {', '.join(files)}")


if __name__ == "__main__":
    main()
