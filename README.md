# MorningAffairs — your personal morning briefing

A free static dashboard and scheduled collector for game development, developer communities, Singapore and world news, and your market watchlist.

## Features
- Dark blue/slate theme with bright category, source, and user-list tags.
- Personal greeting, name, and rotating motivational line.
- Top-of-page quick summary assembled from priority headlines (no paid AI API).
- RSS/Atom source list, Bluesky search and followed Bluesky handles.
- Ticker cards with USD and SGD equivalents, daily/weekly percentage moves, and a one-month sparkline.
- Browser-saved preferences and settings for feeds, developers and tickers.
- Manual workflow dispatch and scheduled daily collection at 00:10 UTC (08:10 Singapore time).

## Run / deploy
This is a static GitHub Pages site. It requires no paid hosting or API key.
1. GitHub repository Settings → Pages → Deploy from branch → `main` → `/docs`.
2. Enable Actions. The workflow is `Build daily MorningAffairs digest`.
3. Scheduled collection is 00:10 UTC (08:10 SGT), best-effort, not guaranteed exact.
4. To collect immediately, open Actions → Build daily MorningAffairs digest → Run workflow.

## Settings and personalisation
- Name, greeting style, and quote style are saved in this browser's local storage.
- Add/remove RSS sources, developer identities and ticker symbols in Settings.
- **Export collector config** downloads a JSON configuration file. To make source/ticker/developer changes affect the scheduled collector, replace `config/sources.json` with the exported file in the repository, then run the workflow. This manual sync is necessary because GitHub Pages is static and cannot safely write to the repository.
- Bluesky developer handles are queried by public search. For YouTube, Mastodon, Reddit, or developer blogs, add their public RSS/Atom feed URL as a source. X/Twitter public search is not automatically collected.

## Market data
Yahoo Finance chart data is best-effort and may be delayed. USD/SGD conversion is also fetched from Yahoo Finance. The sparkline uses up to one month of daily closes. Market cards are informational, not trading-grade.

## Limitations
- RSS, Bluesky and Yahoo Finance public endpoints may change or rate-limit.
- The quick paragraph is a headline/snippet digest, not a generated analysis or fact-check.
- GitHub Actions schedules are best-effort; the dashboard may not be refreshed by precisely 08:45 SGT.
- Public GitHub Pages means collected data and source configuration are public. Do not add private information or secrets.
