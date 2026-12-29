#!/usr/bin/env python3
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import json
import os
import re
import urllib.request
import urllib.error
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]

COLORS = {
    "TypeScript": "#3178c6",
    "JavaScript": "#f1e05a",
    "Python": "#3572A5",
    "C++": "#f34b7d",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Dart": "#00b4ab",
    "Java": "#b07219",
    "Go": "#00add8",
    "Rust": "#dea584",
    "Shell": "#89e051",
    "Kotlin": "#a97bff",
    "Swift": "#f05138",
    "C": "#555555",
    "Other": "#907d6c"
}


def request(url, token=None, body=None):
    headers = {
        "User-Agent": "mdtalhadev1-profile",
        "Accept": "application/vnd.github+json"
    }

    if token:
        headers["Authorization"] = "Bearer " + token

    if body is not None:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(
        url, data=body, headers=headers
    )

    with urllib.request.urlopen(req, timeout=45) as response:
        return response.read(), response.headers


def rest(url, token):
    try:
        raw, headers = request(url, token)
    except urllib.error.HTTPError as error:
        if not token or error.code not in (401, 403, 404):
            raise
        raw, headers = request(url)

    return json.loads(raw), headers


def strict_rest(url, token):
    try:
        raw, _ = request(url, token)
        return json.loads(raw)
    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"Authenticated REST request failed: {error.code}"
        ) from None


def graphql(token, query, variables=None):
    try:
        body = json.dumps({
            "query": query,
            "variables": variables or {}
        }).encode()

        raw, _ = request(
            "https://api.github.com/graphql",
            token, body
        )

        result = json.loads(raw)

    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"GraphQL request failed: {error.code}"
        ) from None

    if result.get("errors") or not result.get("data"):
        raise RuntimeError(
            "GraphQL failed; verify token permissions."
        )

    return result["data"]


def public_repos(login, token):
    page = 1
    repos = []

    while True:
        url = (
            f"https://api.github.com/users/{login}/repos"
            f"?type=owner&per_page=100&page={page}"
        )
        data, _ = rest(url, token)
        repos.extend(r for r in data if not r["private"])

        if len(data) < 100:
            return repos

        page += 1


def owned_repos(login, token):
    repos = []
    page = 1

    while True:
        url = (
            "https://api.github.com/user/repos"
            f"?visibility=all&affiliation=owner"
            f"&per_page=100&page={page}"
        )

        data = strict_rest(url, token)

        if not isinstance(data, list):
            raise RuntimeError(
                "Unexpected repository response."
            )

        repos.extend(
            r for r in data
            if r["owner"]["login"].casefold()
            == login.casefold()
        )

        if len(data) < 100:
            return repos

        page += 1


def pagination_links(headers):
    return {
        rel: url
        for url, rel in re.findall(
            r'<([^>]+)>;\s*rel="([^"]+)"',
            headers.get("Link", "")
        )
    }


def repository_commit_count(
    repo, token, authenticated=True
):
    owner = urllib.parse.quote(
        repo["owner"]["login"], safe=""
    )
    name = urllib.parse.quote(repo["name"], safe="")

    endpoint = (
        f"https://api.github.com/repos/"
        f"{owner}/{name}/commits"
    )

    def fetch(per_page, page):
        url = (
            f"{endpoint}?per_page={per_page}&page={page}"
        )

        try:
            if authenticated:
                raw, headers = request(url, token)
                data = json.loads(raw)
            else:
                data, headers = rest(url, token)

        except urllib.error.HTTPError as error:
            if error.code == 409 and page == 1:
                try:
                    message = json.loads(
                        error.read()
                    ).get("message", "").casefold()
                except (ValueError, TypeError, AttributeError):
                    message = ""

                if "empty" in message:
                    return [], {}

            raise RuntimeError(
                f"Commit history unavailable: HTTP {error.code}"
            ) from None

        if not isinstance(data, list):
            raise RuntimeError(
                "Unexpected commit history response."
            )

        return data, pagination_links(headers)

    first, links = fetch(1, 1)

    if not links.get("next"):
        return len(first)

    last = links.get("last")

    if last:
        q = urllib.parse.parse_qs(
            urllib.parse.urlparse(last).query
        )

        try:
            pages = int(q["page"][0])
            page_size = int(
                q.get("per_page", ["1"])[0]
            )

            if pages > 1 and page_size == 1:
                return pages
        except (KeyError, ValueError, IndexError):
            pass

    count = 0
    page = 1

    while True:
        data, links = fetch(100, page)
        count += len(data)

        if not links.get("next"):
            return count

        if not data:
            raise RuntimeError(
                "Empty intermediate commit page."
            )

        page += 1


def repository_commit_total(
    repos, token, authenticated=True
):
    return sum(
        repository_commit_count(
            repo, token, authenticated
        )
        for repo in repos
    )


LIFETIME_QUERY = """
query($from: DateTime!, $to: DateTime!) {
  viewer {
    contributionsCollection(from: $from, to: $to) {
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
      }
    }
  }
}
"""

RECENT_QUERY = """
query {
  viewer {
    login
    createdAt
    contributionsCollection {
      contributionCalendar {
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

PUBLIC_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def yearly_ranges(created, now):
    for year in range(created.year, now.year + 1):
        start = max(
            created,
            datetime(year, 1, 1, tzinfo=timezone.utc)
        )
        end = min(
            now,
            datetime(
                year + 1, 1, 1,
                tzinfo=timezone.utc
            ) - timedelta(seconds=1)
        )

        if start <= end:
            yield {
                "from": start.isoformat(
                    timespec="seconds"
                ).replace("+00:00", "Z"),
                "to": end.isoformat(
                    timespec="seconds"
                ).replace("+00:00", "Z")
            }


def private_stats(login, token, now):
    viewer = graphql(token, RECENT_QUERY)["viewer"]

    if viewer["login"].casefold() != login.casefold():
        raise RuntimeError(
            "PROFILE_STATS_TOKEN must belong to owner."
        )

    created = datetime.fromisoformat(
        viewer["createdAt"].replace("Z", "+00:00")
    )

    calendar = viewer["contributionsCollection"][
        "contributionCalendar"
    ]

    days = [
        d
        for w in calendar["weeks"]
        for d in w["contributionDays"]
    ]

    if not days:
        raise RuntimeError(
            "Contribution calendar unavailable."
        )

    total = 0
    restricted = 0

    for bounds in yearly_ranges(created, now):
        c = graphql(
            token, LIFETIME_QUERY, bounds
        )["viewer"]["contributionsCollection"]

        total += c["contributionCalendar"][
            "totalContributions"
        ]
        restricted += c["restrictedContributionsCount"]

    repos = owned_repos(login, token)
    public = public_repos(login, token)

    if not {r["id"] for r in public}.issubset(
        {r["id"] for r in repos}
    ):
        raise RuntimeError(
            "Token repository access incomplete."
        )

    langs = Counter()

    for repo in repos:
        if not repo["fork"]:
            langs.update(
                strict_rest(
                    repo["languages_url"], token
                )
            )

    commits = repository_commit_total(
        repos, token, authenticated=True
    )

    print(
        f"Repositories: {len(repos)}, "
        f"Total repository commits: {commits}"
    )

    return repos, langs, days, total, commits, restricted


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dates = {}
        self.counts = {}
        self.tip = None
        self.parts = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)

        if tag == "td" and a.get("data-date") and a.get("id"):
            self.dates[a["id"]] = a["data-date"]

        if tag == "tool-tip" and a.get("for") in self.dates:
            self.tip = a["for"]
            self.parts = []

    def handle_data(self, data):
        if self.tip is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.tip is not None:
            match = re.search(
                r"(No|[\d,]+) contribution",
                "".join(self.parts)
            )

            if match:
                n = match.group(1)

                self.counts[self.dates[self.tip]] = (
                    0 if n == "No"
                    else int(n.replace(",", ""))
                )

            self.tip = None


def public_calendar(raw):
    parser = CalendarParser()
    parser.feed(raw)

    if (
        len(parser.dates) < 350
        or len(parser.counts) != len(parser.dates)
    ):
        raise RuntimeError(
            "Public contribution calendar incomplete."
        )

    days = [
        {"date": d, "contributionCount": n}
        for d, n in sorted(parser.counts.items())
    ]

    total = sum(
        d["contributionCount"] for d in days
    )

    return days, total


def contribution_data(login, token):
    if token:
        try:
            data = graphql(
                token, PUBLIC_QUERY, {"login": login}
            )

            cal = data["user"]["contributionsCollection"][
                "contributionCalendar"
            ]

            days = [
                d for w in cal["weeks"]
                for d in w["contributionDays"]
            ]

            return days, cal["totalContributions"]

        except (
            urllib.error.URLError,
            KeyError,
            TypeError,
            RuntimeError
        ):
            print("Using public contribution calendar.")

    raw, _ = request(
        f"https://github.com/users/{login}/contributions"
    )

    return public_calendar(raw.decode())


def streaks(days, today):
    by_date = {
        date.fromisoformat(d["date"]):
        d["contributionCount"]
        for d in days
    }

    longest = 0
    run = 0
    prev = None

    for day in sorted(by_date):
        if day <= today and by_date[day] > 0:
            run = (
                run + 1
                if prev == day - timedelta(days=1)
                else 1
            )
            longest = max(longest, run)
            prev = day

    cursor = (
        today if by_date.get(today, 0)
        else today - timedelta(days=1)
    )

    current = 0

    while by_date.get(cursor, 0):
        current += 1
        cursor -= timedelta(days=1)

    return current, longest


def render(
    login, repos, languages, days,
    total, commits, today, dark,
    private_mode=False, restricted=0
):
    if dark:
        bg = "#211d1a"
        fg = "#f4e9dc"
        muted = "#bfb0a1"
        line = "#473d34"
        accent = "#f3a36f"
        levels = [
            "#342b25", "#71452f", "#a8653c",
            "#d88750", "#ffc08c"
        ]
    else:
        bg = "#f7f0e8"
        fg = "#302820"
        muted = "#68574a"
        line = "#dfd1c4"
        accent = "#a64d20"
        levels = [
            "#e9ded3", "#e9bf9d", "#d88e58",
            "#b96a32", "#8c3f15"
        ]

    current, longest = streaks(days, today)

    private_count = sum(
        bool(r.get("private")) for r in repos
    )

    public_count = len(repos) - private_count

    metrics = [
        (
            "Contributions · all time"
            if private_mode
            else "Contributions · 1 yr",
            total
        ),
        (
            "Total repo commits"
            if private_mode
            else "Public repo commits",
            commits
        ),
        (
            "Total repositories"
            if private_mode
            else "Public repositories",
            len(repos)
        ),
        (
            "Total stars" if private_mode else "Public stars",
            sum(r["stargazers_count"] for r in repos)
        ),
        ("Current streak · 1 yr", current),
        ("Longest streak · 1 yr", longest)
    ]

    W = 887

    el = [
        f'<rect x=".5" y=".5" width="886" height="391" '
        f'rx="13" fill="{bg}" stroke="{line}"/>'
    ]

    def t(
        x, y, s, size=14, color=fg,
        weight=400, anchor="start"
    ):
        el.append(
            f'<text x="{x}" y="{y}" fill="{color}" '
            f'font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}">'
            f'{escape(str(s))}</text>'
        )

    heading = (
        "GitHub activity · Public + private"
        if private_mode
        else "GitHub activity · Public snapshot"
    )

    t(24, 31, heading, 19, fg, 650)
    t(
        863, 31,
        f"Updated {today.isoformat()} UTC",
        11, muted, 400, "end"
    )

    for i, (label, value) in enumerate(metrics):
        x = 24 + i * 141

        val = (
            "—" if value is None
            else f"{value:,}d" if i in (4, 5)
            else f"{value:,}"
        )

        t(x, 65, val, 25, accent, 650)
        t(x, 83, label, 11, fg, 500)

        if i == 2 and private_mode:
            t(
                x, 97,
                f"{public_count} public · {private_count} private",
                10, muted
            )

    el.append(
        f'<path d="M24 108H863" stroke="{line}"/>'
    )

    t(24, 126, "Repository languages", 14, fg, 650)

    language_scope = (
        "Public + private non-fork repos · code bytes"
        if private_mode
        else "Public non-fork repos · code bytes"
    )

    t(
        863, 126, language_scope,
        11, muted, 400, "end"
    )

    entries = languages.most_common()

    if len(entries) > 8:
        entries = entries[:7] + [
            ("Other", sum(v for _, v in entries[7:]))
        ]

    language_total = sum(v for _, v in entries)

    if language_total:
        x = 24

        for lang, val in entries:
            w = 839 * val / language_total
            color = COLORS.get(lang, "#a78bfa")

            el.append(
                f'<rect x="{x:.2f}" y="138" '
                f'width="{w:.2f}" height="8" '
                f'fill="{color}"/>'
            )

            x += w

        for i, (lang, val) in enumerate(entries):
            x = 24 + (i % 4) * 213
            y = 168 + (i // 4) * 21
            color = COLORS.get(lang, "#a78bfa")

            el.append(
                f'<circle cx="{x+4}" cy="{y-4}" '
                f'r="4" fill="{color}"/>'
            )

            t(
                x + 14, y,
                f"{lang}  {val/language_total:.1%}",
                12, fg
            )

    else:
        t(
            24, 166,
            "No detectable repository language data",
            12, muted
        )

    el.append(
        f'<path d="M24 204H863" stroke="{line}"/>'
    )

    t(24, 226, "Contribution calendar", 14, fg, 650)
    t(863, 226, "Past year", 11, muted, 400, "end")

    parsed = [
        (date.fromisoformat(d["date"]), d["contributionCount"])
        for d in days
    ]

    start = min(d for d, _ in parsed)

    start -= timedelta(
        days=(start.weekday() + 1) % 7
    )

    count_weeks = (
        (max(d for d, _ in parsed) - start).days // 7 + 1
    )

    step = 15
    x0 = 52
    y0 = 251

    positive = sorted(n for _, n in parsed if n > 0)

    cuts = [
        positive[
            min(
                len(positive) - 1,
                int(len(positive) * q)
            )
        ]
        for q in (.25, .5, .75)
    ] if positive else [0, 0, 0]

    month_seen = None

    for d, n in sorted(parsed):
        offset = (d - start).days
        col, row = divmod(offset, 7)
        x = x0 + col * step
        y = y0 + row * step

        if d.month != month_seen and d.day <= 7:
            t(x, y0 - 7, d.strftime("%b"), 10, muted)
            month_seen = d.month

        level = (
            0 if n == 0
            else 1 + sum(n > cut for cut in cuts)
        )

        el.append(
            f'<rect x="{x}" y="{y}" width="11" height="11" '
            f'rx="2" fill="{levels[level]}">'
            f'<title>{d}: {n} contributions</title></rect>'
        )

    for row, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        t(24, y0 + row * step + 9, label, 9, muted)

    if count_weeks > 1:
        distance = (count_weeks - 1) * step

        el.append(
            f'<rect x="{x0-2}" y="{y0-2}" '
            f'width="15" height="105" rx="4" '
            f'stroke="{accent}" stroke-opacity=".6" fill="none">'
            f'<animateTransform attributeName="transform" '
            f'type="translate" values="0 0;{distance} 0;0 0" '
            f'dur="18s" repeatCount="indefinite"/></rect>'
        )

    if private_mode:
        note = (
            "Repo commits: default branches, all authors · "
            "Some account contribution details restricted"
            if restricted
            else "Repo commits: default branches, all authors · "
            "Calendar: account contributions"
        )
    else:
        note = (
            "Public repo histories · "
            "Add owner token for combined totals"
        )

    t(24, 379, note, 10, muted)
    t(747, 379, "Less", 10, muted)

    for i, c in enumerate(levels):
        el.append(
            f'<rect x="{774+i*13}" y="370" '
            f'width="10" height="10" rx="2" fill="{c}"/>'
        )

    t(863, 379, "More", 10, muted, 400, "end")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{W}" height="392" viewBox="0 0 {W} 392" '
        f'role="img" aria-label="{escape(login)} GitHub activity">'
        f'<g font-family="Arial, sans-serif">'
        f'{"".join(el)}</g></svg>'
    )


def save(
    login, repos, langs, days,
    total, commits, today,
    private_mode=False, restricted=0
):
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)

    for dark in (False, True):
        path = assets / (
            "activity-dark.svg"
            if dark else "activity-light.svg"
        )

        svg = render(
            login, repos, langs, days,
            total, commits, today, dark,
            private_mode, restricted
        )

        path.write_text(svg, encoding="utf-8")


def main():
    login = os.environ.get(
        "GITHUB_REPOSITORY_OWNER", "mdtalhadev1"
    )

    owner_token = os.environ.get("PROFILE_STATS_TOKEN")

    if owner_token:
        now = datetime.now(timezone.utc)

        repos, langs, days, total, commits, restricted = (
            private_stats(login, owner_token, now)
        )

        save(
            login, repos, langs, days,
            total, commits, now.date(),
            private_mode=True,
            restricted=restricted
        )

        return

    existing = ROOT / "assets" / "activity-dark.svg"

    if existing.exists() and (
        "GitHub activity · Public + private"
        in existing.read_text()
    ):
        raise RuntimeError(
            "PROFILE_STATS_TOKEN missing; "
            "keeping previous private snapshot."
        )

    token = os.environ.get("GITHUB_TOKEN")

    repos = public_repos(login, token)
    langs = Counter()

    for repo in repos:
        if not repo["fork"]:
            data, _ = rest(
                repo["languages_url"], token
            )
            langs.update(data)

    days, total = contribution_data(login, token)
    today = datetime.now(timezone.utc).date()

    commits = repository_commit_total(
        repos, token, authenticated=False
    )

    save(
        login, repos, langs,
        days, total, commits, today
    )


if __name__ == "__main__":
    main()
