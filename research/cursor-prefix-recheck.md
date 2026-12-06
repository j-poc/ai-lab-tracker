# Does the renamed Cursor still name its branches `cursor/`?

The dashed xAI line (`agent_prs_cursor` in `tracker.py`) counts pull requests whose branch starts with `cursor/`. Cursor was renamed Grok Build on 30 Nov 2026. If the product starts to use another prefix, the line falls and looks like a real drop.

## Status on 5 Dec 2026: baseline only

The change planned for 7 Dec has not happened yet, so the recheck is **not done**. Run it on or after 10 Dec 2026:

```bash
python3 research/cursor_prefix_check.py
```

## What the sources say (read 5 Dec 2026)

- [Announcement](https://grok.com/news/cursor-is-now-grok-build): from 7 Dec, use `@Build` in place of `@Cursor` in Slack, GitHub, Linear, Jira and other apps. Command-line and API automations keep working.
- [Cloud agent](https://docs.grok.com/build/agents-window/cloud-agent): on GitHub, `@cursor` becomes `@build` on 7 Dec.
- [Cloud agent API](https://docs.grok.com/build/agents-window/cloud-agent/api/endpoints): a new auto-generated branch is still `cursor/...`.

The pages announce no change of branch prefix.

## Baseline, GitHub pull requests per day (UTC)

| Day | cursor/ | build/ | grok/ | grok-build/ | Cursor app PRs | app share on cursor/ |
|---|---|---|---|---|---|---|
| Tue 24 Nov | 13,246 | 1,755 | 173 | 1 | 620 | 85.3% |
| Wed 25 Nov | 13,755 | 1,937 | 199 | 0 | 919 | 90.2% |
| Thu 26 Nov | 13,786 | 1,714 | 165 | 0 | 1,207 | 94.6% |
| Fri 27 Nov | 12,719 | 1,631 | 184 | 0 | 1,332 | 95.0% |
| Sat 28 Nov | 12,259 | 1,718 | 168 | 0 | 1,236 | 94.1% |
| Sun 29 Nov | 12,452 | 1,503 | 151 | 0 | 1,350 | 89.3% |
| Mon 30 Nov | 13,524 | 1,507 | 260 | 0 | 886 | 87.8% |
| Tue 01 Dec | 15,168 | 1,869 | 151 | 3 | 902 | 90.6% |
| Wed 02 Dec | 14,339 | 1,541 | 136 | 0 | 1,143 | 92.6% |
| Thu 03 Dec | 13,421 | 1,722 | 147 | 0 | 1,286 | 95.1% |
| Fri 04 Dec | 13,395 | 1,603 | 136 | 0 | 1,418 | 94.7% |

Medians: `cursor/` 13,421, `build/` 1,714, `grok/` 165. Cursor app share on `cursor/` over all 11 days: 92.3%.

## How to read the next run

Look closer if, on days from 7 Dec:

- `cursor/` is below 11,000 on a weekday (the lowest baseline day was 12,259), or
- the app share on `cursor/` is below 80% (the lowest baseline day was 85.3%), or
- the app opened no pull requests, or
- `build/`, `grok/` or `grok-build/` rises clearly above its baseline.

A new app name in the first output line (for example `build` in place of `cursor`) is part of the rename, not a branch change. The script looks the name up from the bot's fixed account ID (206951365), because on GitHub `@cursor` becomes `@build` with no reinstall.

These are prompts to look, not proof. Before calling it a prefix change, open some of the new pull requests and read their branch names.

## Limits

- The Cursor app opens only about 1 in 10 `cursor/` pull requests (1,343 of 13,395 on 4 Dec). The rest are opened under users' own accounts, so the app share does not cover them. The daily `cursor/` count does.
- `build/` is a common branch name that people also use by hand, so a move to `build/` could not be counted cleanly.
- GitHub search counts move a little between reads.
