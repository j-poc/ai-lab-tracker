#!/usr/bin/env python3
"""Did Cursor's agent stop naming branches cursor/ after the Grok Build rename?

Daily GitHub pull request counts, read with the `gh` CLI. Read only: it changes no file and no database.
Two signals:
  1. pull requests per day for the old prefix and for the likely new ones;
  2. of the pull requests opened by the Cursor GitHub app itself, the share whose branch still starts with cursor/.
     This one does not depend on how busy the day was.

Usage: python3 research/cursor_prefix_check.py [FIRST_DAY LAST_DAY]   (default: 24 Nov 2026 to yesterday, UTC)
"""
import json
import statistics
import subprocess
import sys
import time
from datetime import date, datetime, timedelta, timezone

PREFIXES = ("cursor/", "build/", "grok/", "grok-build/")
APP_ID = 206951365  # the Cursor bot account. The ID stays the same if GitHub shows a new name for the app.
BASELINE = (date(2026, 11, 24), date(2026, 12, 4))  # before the 7 Dec mention change
CHANGE = date(2026, 12, 7)


def gh(*args):
    try:
        out = subprocess.run(["gh", "api", *args], capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired:
        sys.exit("GitHub request timed out")
    if out.returncode:
        sys.exit(f"GitHub request failed: {out.stderr.strip()[:300]}")
    return out.stdout.strip()


def app_name():
    return gh(f"user/{APP_ID}", "-q", ".login").removesuffix("[bot]")


def counts(day, app):
    searches = {p: f"head:{p}" for p in PREFIXES}
    searches["app"] = f"author:app/{app}"
    searches["app cursor/"] = f"head:cursor/ author:app/{app}"
    body = " ".join(f's{i}: search(query: "is:pr {q} created:{day}", type: ISSUE, first: 1) {{ issueCount }}'
                    for i, q in enumerate(searches.values()))
    data = json.loads(gh("graphql", "-f", f"query={{ {body} }}"))["data"]
    return {name: data[f"s{i}"]["issueCount"] for i, name in enumerate(searches)}


def main():
    yesterday = datetime.now(timezone.utc).date() - timedelta(days=1)
    first, last = (map(date.fromisoformat, sys.argv[1:3]) if len(sys.argv) == 3 else (BASELINE[0], yesterday))
    rows, app_login = {}, app_name()
    print(f"Cursor GitHub app is now called: {app_login}\n")
    day = first
    while day <= last:
        rows[day] = counts(day, app_login)
        time.sleep(2)
        day += timedelta(days=1)

    print("| Day | " + " | ".join(PREFIXES) + " | Cursor app PRs | app share on cursor/ |")
    print("|---|" + "---|" * (len(PREFIXES) + 2))
    for d, r in rows.items():
        share = f"{r['app cursor/'] / r['app']:.1%}" if r["app"] else "no app PRs"
        print(f"| {d:%a %d %b} | " + " | ".join(f"{r[p]:,}" for p in PREFIXES) + f" | {r['app']:,} | {share} |")

    for name, keep in (("Before 7 Dec (baseline)", lambda d: BASELINE[0] <= d <= BASELINE[1]),
                       ("From 7 Dec", lambda d: d >= CHANGE)):
        sel = [r for d, r in rows.items() if keep(d)]
        if not sel:
            print(f"\n{name}: no day in the range read.")
            continue
        app = sum(r["app"] for r in sel)
        print(f"\n{name}: {len(sel)} days; median per day " +
              ", ".join(f"{p} {statistics.median(r[p] for r in sel):,.0f}" for p in PREFIXES) +
              f"; app share on cursor/ {sum(r['app cursor/'] for r in sel) / app:.1%}" if app else
              f"\n{name}: the Cursor app opened no pull requests.")


if __name__ == "__main__":
    main()
