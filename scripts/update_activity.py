#!/usr/bin/env python3
"""Render real GitHub activity from the authenticated API; never fabricate counts."""
from datetime import date, timedelta, timezone, datetime
from pathlib import Path
import html, json, os, re, urllib.request

QUERY = """query($login: String!) {
  user(login: $login) {
    login
    repositories(privacy: PUBLIC, ownerAffiliations: [OWNER]) { totalCount }
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}"""
ROOT = Path(__file__).resolve().parents[1]

def fetch(login, token):
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json",
        "User-Agent": "profile-readme-activity"
    })
    with urllib.request.urlopen(req, timeout=45) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError("GitHub GraphQL did not return complete user data: " + str(result.get("errors", [])))
    return result["data"]["user"]

def streaks(days, today):
    daily = {date.fromisoformat(d["date"]): int(d["contributionCount"]) for d in days}
    active = sorted(d for d, n in daily.items() if n > 0 and d <= today)
    longest, run, previous = 0, 0, None
    for d in active:
        run = run + 1 if previous and d == previous + timedelta(days=1) else 1
        longest = max(longest, run)
        previous = d
    cursor = today if daily.get(today, 0) > 0 else today - timedelta(days=1)
    current = 0
    while daily.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    return current, longest

def render(user, dark, today):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    current, longest = streaks(days, today)
    bg, fg, muted, divider, accent = (
        ("#211d1a", "#f2e8db", "#c3b2a3", "#4f443c", "#ed975f") if dark
        else ("#f7f2ec", "#302820", "#66584c", "#d6c8bb", "#a84c20")
    )
    metrics = [
        ("Visible contributions", cal["totalContributions"]),
        ("Public repositories", user["repositories"]["totalCount"]),
        ("Current streak (days)", current),
        ("Longest streak (days)", longest),
    ]
    elements = []
    for i, (label, value) in enumerate(metrics):
        x = 34 + (i % 2) * 460
        y = 112 + (i // 2) * 90
        if i == 1:
            elements.append(f'<path d="M460 83V222M34 163H886" stroke="{divider}"/>')
        elements.append(f'<text x="{x}" y="{y}" font-size="34" font-weight="700" fill="{accent}">{int(value):,}</text>')
        elements.append(f'<text x="{x}" y="{y+26}" font-size="18" fill="{fg}">{html.escape(label)}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="275" viewBox="0 0 920 275" role="img" aria-label="GitHub activity for {html.escape(user["login"])}">
    <rect width="920" height="275" rx="4" fill="{bg}"/>
    <g font-family="Arial, sans-serif">
    <text x="34" y="36" font-size="20" font-weight="700" fill="{fg}">GitHub activity</text>
    <text x="34" y="57" font-size="13" fill="{muted}">Past year · API-visible contributions · Updated {today.isoformat()} UTC</text>
    {"".join(elements)}
    <text x="34" y="256" font-size="13" fill="{muted}">Streaks calculated from calendar days with recorded contributions.</text>
    </g></svg>'''

def update_readme(login):
    path = ROOT / "README.md"
    block = """<!-- activity:start -->
<p><picture>
<source media="(prefers-color-scheme: dark)" srcset="assets/activity-dark.svg">
<img src="assets/activity-light.svg" width="100%" alt="GitHub activity statistics from the GitHub API">
</picture></p>

<p><picture>
<source media="(prefers-color-scheme: dark)" srcset="assets/snake-dark.svg">
<img src="assets/snake-light.svg" width="100%" alt="Animated snake across the actual GitHub contribution calendar">
</picture></p>

[Contribution activity](https://github.com/ACCOUNT_LOGIN)
<!-- activity:end -->"""
    block = block.replace("ACCOUNT_LOGIN", login)
    content = path.read_text()
    updated, count = re.subn(r"<!-- activity:start -->.*?<!-- activity:end -->", lambda _: block, content, flags=re.S)
    if count != 1:
        raise RuntimeError("Expected exactly one activity marker pair in README.")
    path.write_text(updated)

def main():
    user = fetch(os.environ["GITHUB_REPOSITORY_OWNER"], os.environ["GITHUB_TOKEN"])
    today = datetime.now(timezone.utc).date()
    for dark in (False, True):
        name = "activity-dark.svg" if dark else "activity-light.svg"
        (ROOT / "assets" / name).write_text(render(user, dark, today))
    if all((ROOT / "assets" / file).is_file() for file in ("snake-dark.svg", "snake-light.svg")):
        update_readme(user["login"])
    else:
        raise RuntimeError("Snake assets were not generated; leaving README unchanged.")

if __name__ == "__main__":
    main()
