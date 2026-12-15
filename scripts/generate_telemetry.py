"""Self-hosted GitHub GraphQL Analytics, Heatmap & Streak SVG Generator (v3)."""

from __future__ import annotations

import html
import json
import os
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import OrderedDict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

GRAPHQL_URL = "https://api.github.com/graphql"
ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes { stargazerCount }
    }
  }
}
"""

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
FONT_SERIF = "'Palatino Linotype', Georgia, 'Times New Roman', serif"


@dataclass(frozen=True)
class Theme:
    name: str
    bg_card: str
    bg_inner: str
    border: str
    border_op: str
    hairline: str
    text_primary: str
    text_secondary: str
    text_muted: str
    gold: str
    teal: str
    cyan: str
    heat: tuple[str, str, str, str, str]


THEMES: dict[str, Theme] = {
    "dark": Theme(
        name="dark",
        bg_card="#0E1729",
        bg_inner="#132038",
        border="#94A3B8",
        border_op="0.22",
        hairline="#94A3B8",
        text_primary="#F8FAFC",
        text_secondary="#CBD5E1",
        text_muted="#7E92AE",
        gold="#EAB95D",
        teal="#2DD4BF",
        cyan="#38BDF8",
        heat=("#16233A", "#0E4429", "#006D32", "#26A641", "#39D353"),
    ),
    "light": Theme(
        name="light",
        bg_card="#FFFFFF",
        bg_inner="#F1F5FB",
        border="#94A3B8",
        border_op="0.35",
        hairline="#CBD5E1",
        text_primary="#0F172A",
        text_secondary="#334155",
        text_muted="#64748B",
        gold="#C5881E",
        teal="#0D9488",
        cyan="#0284C7",
        heat=("#EBEDF0", "#9BE9A8", "#40C463", "#30A14E", "#216E39"),
    ),
}


@dataclass(frozen=True)
class AnalyticsData:
    total_contributions: int
    commits: int
    pull_requests: int
    issues: int
    public_repos: int
    total_stars: int
    monthly: tuple[tuple[str, int], ...]
    heatmap_weeks: tuple[tuple[int, ...], ...]
    current_streak: int
    longest_streak: int


def fetch_user(username: str, token: str) -> dict[str, Any]:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"v3-analytics-generator/{username}",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if body.get("errors"):
        raise RuntimeError(f"GraphQL errors: {body['errors']}")
    return body["data"]["user"]


def compute_analytics(user: dict[str, Any]) -> AnalyticsData:
    contrib = user["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    weeks = cal.get("weeks") or []

    # Monthly aggregation (last 12 months)
    month_totals: OrderedDict[str, int] = OrderedDict()
    flat_days: list[int] = []
    heatmap: list[tuple[int, ...]] = []
    for week in weeks:
        w_days: list[int] = []
        for day in week.get("contributionDays") or []:
            c = int(day.get("contributionCount", 0))
            flat_days.append(c)
            w_days.append(c)
            d_str = str(day.get("date", ""))[:10]
            if len(d_str) == 10:
                ym = d_str[:7]
                month_totals[ym] = month_totals.get(ym, 0) + c
        if w_days:
            heatmap.append(tuple(w_days))

    month_items = list(month_totals.items())[-12:]
    monthly = tuple(
        (datetime.strptime(ym, "%Y-%m").strftime("%b"), cnt)
        for ym, cnt in month_items
    )

    # Compute streaks
    longest = 0
    run = 0
    for c in flat_days:
        if c > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    current = 0
    idx = len(flat_days) - 1
    if idx >= 0 and flat_days[idx] == 0:
        idx -= 1
    while idx >= 0 and flat_days[idx] > 0:
        current += 1
        idx -= 1

    repos = user["repositories"]
    nodes = repos.get("nodes") or []
    return AnalyticsData(
        total_contributions=int(cal.get("totalContributions", 0)),
        commits=int(contrib.get("totalCommitContributions", 0)),
        pull_requests=int(contrib.get("totalPullRequestContributions", 0)),
        issues=int(contrib.get("totalIssueContributions", 0)),
        public_repos=int(repos.get("totalCount", len(nodes))),
        total_stars=sum(int(n.get("stargazerCount", 0)) for n in nodes),
        monthly=monthly,
        heatmap_weeks=tuple(heatmap[-42:]),
        current_streak=current,
        longest_streak=longest,
    )


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def render_v3_telemetry(data: AnalyticsData, theme: Theme) -> str:
    w, h = 1200, 412

    # Top panel: Monthly vertical bar chart (cyan -> glowing gold on top 2 peak months)
    peak_m = max((c for _, c in data.monthly), default=1) or 1
    sorted_vals = sorted((c for _, c in data.monthly), reverse=True)
    gold_threshold = sorted_vals[1] if len(sorted_vals) > 1 and sorted_vals[1] > 0 else peak_m

    bars_svg: list[str] = []
    chart_x0 = 560
    base_y = 186
    max_bh = 112
    for i, (m_label, cnt) in enumerate(data.monthly):
        bx = chart_x0 + i * 50
        ratio = cnt / peak_m if peak_m > 0 else 0
        bh = max(6, round((ratio ** 0.72) * max_bh)) if cnt > 0 else 4
        by = base_y - bh
        fill = "url(#goldBar)" if cnt >= gold_threshold and cnt > 0 else "url(#cyanBar)"
        bars_svg.append(
            f'  <rect x="{bx}" y="{by}" width="22" height="{bh}" rx="4" fill="{fill}"/>\n'
            f'  <text x="{bx + 11}" y="{base_y + 18}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" fill="{theme.text_muted}">{_esc(m_label)}</text>'
        )
    bars_block = "\n".join(bars_svg)

    # Bottom-left panel: Real GitHub green contribution heatmap (42 weeks x 7 days)
    heat_parts: list[str] = []
    hx0, hy0 = 42, 272
    cell = 13
    step = 18
    for wi, week in enumerate(data.heatmap_weeks):
        for di, c in enumerate(week[:7]):
            if c <= 0:
                col = theme.heat[0]
            elif c <= 2:
                col = theme.heat[1]
            elif c <= 6:
                col = theme.heat[2]
            elif c <= 14:
                col = theme.heat[3]
            else:
                col = theme.heat[4]
            heat_parts.append(
                f'  <rect x="{hx0 + wi * step}" y="{hy0 + di * 16}" width="{cell}" height="{cell}" rx="3" fill="{col}"/>'
            )
    heat_block = "\n".join(heat_parts)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Analytics, Contribution Heatmap and Streak">
  <defs>
    <linearGradient id="cyanBar" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#1E3A5F"/>
    </linearGradient>
    <linearGradient id="goldBar" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FDE68A"/>
      <stop offset="100%" stop-color="#C5881E"/>
    </linearGradient>
    <radialGradient id="streakGlow" cx="80%" cy="85%" r="75%">
      <stop offset="0%" stop-color="#EAB95D" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{theme.bg_card}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- TOP CARD: Analytics & Monthly Bar Chart -->
  <rect x="0.75" y="0.75" width="{w-1.5}" height="222" rx="14" fill="{theme.bg_card}" stroke="{theme.border}" stroke-opacity="{theme.border_op}"/>

  <text x="32" y="64" font-family="{FONT_SANS}" font-size="44" font-weight="800" letter-spacing="-1" fill="{theme.text_primary}">{data.total_contributions:,}</text>
  <text x="32" y="88" font-family="{FONT_SANS}" font-size="13" fill="{theme.text_secondary}">Total Contributions (Last 12 Months)</text>
  <text x="32" y="108" font-family="{FONT_MONO}" font-size="11.5" fill="{theme.teal}">&#9679; Active Builder &#183; {data.total_stars} Stars Earned</text>

  <!-- 3 Mini Metric Tiles -->
  <rect x="32" y="128" width="142" height="72" rx="10" fill="{theme.bg_inner}" stroke="{theme.hairline}" stroke-opacity="0.18"/>
  <text x="48" y="160" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{theme.text_primary}">{data.public_repos}</text>
  <text x="48" y="182" font-family="{FONT_SANS}" font-size="11.5" fill="{theme.text_muted}">Repositories</text>

  <rect x="186" y="128" width="142" height="72" rx="10" fill="{theme.bg_inner}" stroke="{theme.hairline}" stroke-opacity="0.18"/>
  <text x="202" y="160" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{theme.gold}">{data.commits:,}</text>
  <text x="202" y="182" font-family="{FONT_SANS}" font-size="11.5" fill="{theme.text_muted}">Commits</text>

  <rect x="340" y="128" width="142" height="72" rx="10" fill="{theme.bg_inner}" stroke="{theme.hairline}" stroke-opacity="0.18"/>
  <text x="356" y="160" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{theme.cyan}">{data.pull_requests:,}</text>
  <text x="356" y="182" font-family="{FONT_SANS}" font-size="11.5" fill="{theme.text_muted}">Pull Requests</text>

  <!-- Monthly Chart Gridlines & Bars -->
  <line x1="548" y1="74" x2="1164" y2="74" stroke="{theme.hairline}" stroke-opacity="0.10" stroke-dasharray="3 4"/>
  <line x1="548" y1="130" x2="1164" y2="130" stroke="{theme.hairline}" stroke-opacity="0.10" stroke-dasharray="3 4"/>
  <line x1="548" y1="186" x2="1164" y2="186" stroke="{theme.hairline}" stroke-opacity="0.22"/>
  <text x="1164" y="42" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{theme.gold}">MONTHLY CADENCE &#183; PEAK {peak_m}</text>
{bars_block}

  <!-- BOTTOM-LEFT CARD: Real Contribution Heatmap -->
  <rect x="0.75" y="238" width="826" height="173" rx="14" fill="{theme.bg_card}" stroke="{theme.border}" stroke-opacity="{theme.border_op}"/>
  <text x="24" y="261" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{theme.text_secondary}">Contribution Heatmap (Last 42 Weeks)</text>
  <text x="802" y="261" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{theme.text_muted}">Less &#9632; &#9632; &#9632; &#9632; More</text>
{heat_block}

  <!-- BOTTOM-RIGHT CARD: Contribution Streak -->
  <rect x="844" y="238" width="355" height="173" rx="14" fill="{theme.bg_card}" stroke="{theme.gold}" stroke-opacity="0.42"/>
  <rect x="844" y="238" width="355" height="173" rx="14" fill="url(#streakGlow)"/>
  <path d="M 852 386 Q 960 350 1055 376 T 1192 332" fill="none" stroke="{theme.gold}" stroke-opacity="0.35" stroke-width="1.4"/>
  <path d="M 852 396 Q 975 368 1070 388 T 1192 350" fill="none" stroke="{theme.gold}" stroke-opacity="0.20" stroke-width="1.1"/>

  <text x="1021" y="276" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{theme.gold}">&#9733;  Contribution Streak</text>
  <text x="1021" y="330" text-anchor="middle" font-family="{FONT_SERIF}" font-size="44" font-weight="700" fill="{theme.text_primary}">{data.longest_streak} days</text>
  <text x="1021" y="358" text-anchor="middle" font-family="{FONT_SANS}" font-size="12.5" fill="{theme.text_secondary}">Longest Streak  &#183;  Current: {data.current_streak} days</text>
</svg>
"""


def main() -> int:
    username = os.environ.get("GITHUB_USERNAME", "dilmurodmuxsinjonov").strip()
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    if not token:
        print("Error: GITHUB_TOKEN or GH_TOKEN is required.", file=sys.stderr)
        return 1

    user = fetch_user(username, token)
    data = compute_analytics(user)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for tk, theme in THEMES.items():
        out = ASSETS_DIR / f"v3-telemetry-{tk}.svg"
        out.write_text(render_v3_telemetry(data, theme), encoding="utf-8", newline="\n")
        ET.parse(out)

    print(
        f"Generated v3 analytics SVGs for {username}: {data.total_contributions} contributions, "
        f"longest streak {data.longest_streak} days, current {data.current_streak} days."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
