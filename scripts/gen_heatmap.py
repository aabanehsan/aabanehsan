"""Generate assets/heatmap.svg, a terminal-style contribution heatmap.

Run:  GITHUB_TOKEN=... python scripts/gen_heatmap.py            (fetches from GitHub)
      python scripts/gen_heatmap.py --from-json days.json       (offline, for testing)

days.json is a list of {"date": "YYYY-MM-DD", "count": N}.
Uses only the standard library. The token needs no special scopes; the
workflow's built-in GITHUB_TOKEN is enough for public contributions.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets" / "heatmap.svg"
USER = "aabanehsan"

BG, PANEL, BORDER = "#0d1117", "#161b22", "#30363d"
FG, DIM, GREEN = "#c9d1d9", "#8b949e", "#39d353"
# empty cell, then four green steps
LEVELS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

CELL, GAP = 11, 3
STEP = CELL + GAP
LEFT, TOP = 56, 96
QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch_days(token: str, start: date, end: date) -> list[dict]:
    body = json.dumps({
        "query": QUERY,
        "variables": {
            "login": USER,
            "from": f"{start.isoformat()}T00:00:00Z",
            "to": f"{end.isoformat()}T23:59:59Z",
        },
    }).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "gen-heatmap"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        raise RuntimeError(f"GraphQL error: {data['errors'][0].get('message')}")
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [
        {"date": d["date"], "count": d["contributionCount"]}
        for w in weeks for d in w["contributionDays"]
    ]


def level(count: int, peak: int) -> int:
    """Map a day's count to 0..4. Scaled to the busiest day so one big day does not wash out the rest."""
    if count <= 0:
        return 0
    if peak <= 4:
        return min(count, 4)
    ratio = count / peak
    return 1 if ratio <= 0.25 else 2 if ratio <= 0.5 else 3 if ratio <= 0.75 else 4


def current_streak(counts: dict[date, int], today: date) -> int:
    """Consecutive active days ending today (or yesterday if today has none yet)."""
    day = today if counts.get(today, 0) > 0 else today - timedelta(days=1)
    n = 0
    while counts.get(day, 0) > 0:
        n += 1
        day -= timedelta(days=1)
    return n


def longest_streak(counts: dict[date, int]) -> int:
    best = run = 0
    prev = None
    for d in sorted(counts):
        if counts[d] > 0:
            run = run + 1 if prev and (d - prev).days == 1 else 1
            best = max(best, run)
        else:
            run = 0
        prev = d
    return best


def render(days: list[dict], today: date) -> str:
    counts = {date.fromisoformat(d["date"]): int(d["count"]) for d in days}
    counts = {d: c for d, c in counts.items() if d <= today}
    if not counts:
        raise ValueError("no contribution days to draw")
    # Grid starts on the Sunday on or before the first day so columns are weeks.
    first = min(counts)
    grid_start = first - timedelta(days=(first.weekday() + 1) % 7)
    weeks = ((today - grid_start).days // 7) + 1
    peak = max(counts.values())
    total = sum(counts.values())
    active = sum(1 for c in counts.values() if c > 0)

    width = LEFT + weeks * STEP + 34
    height = TOP + 7 * STEP + 78

    cells, months = [], []
    last_month = None
    for w in range(weeks):
        for r in range(7):
            d = grid_start + timedelta(days=w * 7 + r)
            if d > today or d not in counts:
                continue
            c = counts[d]
            x, y = LEFT + w * STEP, TOP + r * STEP
            tip = f"{c} contribution{'s' if c != 1 else ''} on {d.isoformat()}"
            cells.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{LEVELS[level(c, peak)]}"><title>{escape(tip)}</title></rect>'
            )
        col_first = grid_start + timedelta(days=w * 7)
        if col_first.month != last_month and col_first.day <= 7:
            months.append(f'<text x="{LEFT + w * STEP}" y="{TOP - 10}" class="t dim" font-size="11">{col_first.strftime("%b")}</text>')
        last_month = col_first.month
    labels = "".join(
        f'<text x="{LEFT - 10}" y="{TOP + r * STEP + 9}" text-anchor="end" class="t dim" font-size="10">{name}</text>'
        for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri"))
    )
    legend_x = width - 34 - 5 * STEP - 70
    legend_y = TOP + 7 * STEP + 18
    legend = (
        f'<text x="{legend_x}" y="{legend_y + 9}" text-anchor="end" class="t dim" font-size="11">less</text>'
        + "".join(
            f'<rect x="{legend_x + 8 + i * STEP}" y="{legend_y}" width="{CELL}" height="{CELL}" rx="2" fill="{c}"/>'
            for i, c in enumerate(LEVELS)
        )
        + f'<text x="{legend_x + 14 + 5 * STEP}" y="{legend_y + 9}" class="t dim" font-size="11">more</text>'
    )
    summary = (
        f"{total} contributions, {active} active days, "
        f"current streak {current_streak(counts, today)}d, longest {longest_streak(counts)}d"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Contribution heatmap: {escape(summary)}">
  <title>Contribution heatmap</title>
  <style>
    .t {{ font-family: {FONT}; fill: {FG}; }}
    .dim {{ fill: {DIM}; }}
    .g {{ fill: {GREEN}; }}
  </style>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" fill="{BG}" stroke="{BORDER}"/>
  <path d="M12.5 0.5 H{width - 12.5} A12 12 0 0 1 {width - 0.5} 12.5 V36 H0.5 V12.5 A12 12 0 0 1 12.5 0.5 Z" fill="{PANEL}"/>
  <path d="M0.5 36 H{width - 0.5}" stroke="{BORDER}"/>
  <circle cx="22" cy="18" r="6" fill="#ff5f57"/><circle cx="42" cy="18" r="6" fill="#febc2e"/><circle cx="62" cy="18" r="6" fill="#28c840"/>
  <text x="{width / 2}" y="23" text-anchor="middle" class="t dim" font-size="13">aaban@github: ~ (git log)</text>
  <text x="34" y="66" class="t" font-size="14"><tspan class="g">aaban@github</tspan><tspan class="dim"> ~ $ </tspan>git log --since="1 year ago" --heatmap</text>
  {''.join(months)}
  {labels}
  {''.join(cells)}
  <text x="34" y="{TOP + 7 * STEP + 27}" class="t" font-size="12"><tspan class="g">{escape(summary.split(',')[0])}</tspan><tspan class="dim"> | {escape(', '.join(summary.split(', ')[1:]))}</tspan></text>
  {legend}
  <text x="34" y="{height - 14}" class="t dim" font-size="10">updated {today.isoformat()} by .github/workflows/update-profile-art.yml</text>
</svg>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--from-json", help="read days from a JSON file instead of calling GitHub")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()

    today = datetime.now(timezone.utc).date()
    if args.from_json:
        days = json.loads(Path(args.from_json).read_text())
        today = max(date.fromisoformat(d["date"]) for d in days)
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            print("GITHUB_TOKEN is not set", file=sys.stderr)
            return 2
        days = fetch_days(token, today - timedelta(days=364), today)
    Path(args.out).write_text(render(days, today), encoding="utf-8")
    print("wrote", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
