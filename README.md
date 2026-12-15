# MorningAffairs

**A personal morning briefing for games, development, current affairs, and the markets.**

MorningAffairs is a free, browser-based news dashboard that brings together the stories and signals worth checking at the start of the day. It combines gaming and indie-development coverage with developer-community updates, Singapore and world news, and a compact view of selected market tickers.

The project is designed to be lightweight and easy to access: the dashboard is a static site hosted on GitHub Pages, while a scheduled GitHub Actions workflow gathers public-source updates and refreshes the daily digest.

## What it brings together

- **Games and indie development** — coverage across studios, developers, engines, platforms, and the wider games industry, with an emphasis on independent creators.
- **Developer communities** — public updates from sources such as Bluesky, Reddit, YouTube, Mastodon, and developer blogs where public feeds are available.
- **World and Singapore news** — a general current-affairs view alongside the gaming and development coverage.
- **Market watchlist** — selected ticker prices, daily and weekly movement, SGD equivalents where available, and recent price trends.
- **Daily briefing** — a quick headline-led summary to help surface the day's notable stories.
- **Personal dashboard** — configurable greeting and presentation preferences, source and ticker settings, and a daily check-in calendar.

## How it works

MorningAffairs collects public information from RSS and Atom feeds, Bluesky public search, and Yahoo Finance market data. A GitHub Actions workflow runs the collector and updates the dashboard's data file. GitHub Pages serves the resulting static site.

The dashboard stores personal display preferences in the browser. Market quotes and public feeds are best-effort and may be delayed, unavailable, or rate-limited by their providers.

## Technology

- HTML, CSS, and JavaScript for the dashboard.
- Python for scheduled data collection.
- RSS/Atom and public Bluesky endpoints for news and community updates.
- Yahoo Finance chart data for market information.
- GitHub Actions for automation and GitHub Pages for hosting.

## Project structure

```
docs/                  Dashboard interface and published data
  index.html
  style.css
  app.js
scripts/               Data collection
config/                Collector source configuration
.github/workflows/     Scheduled collection and deployment workflows
```

## Live dashboard

[Open MorningAffairs](https://luckycalflnck.github.io/MorningAffairs/)

## Notes

MorningAffairs is a personal information dashboard, not a news publisher or financial service. Headlines and summaries reflect the public sources collected by the project; they are not independently fact-checked. Market information is for general reference and is not intended for trading decisions.

The project is free to use as configured, but availability depends on the public services and GitHub Actions scheduling it relies on.
