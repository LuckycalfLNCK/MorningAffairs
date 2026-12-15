# GameScope — free personal news & game-development dashboard

A static dashboard plus a Python collector. No paid API or AI key is required.

## What it collects
- Steam's public news feed and Game Developer RSS
- Google News RSS searches for indie game development, engines, geopolitics, DBS and NVIDIA
- CNA Singapore, World, Asia and Business RSS feeds
- Reddit RSS for r/gamedev and r/IndieGaming
- YouTube search RSS and Mastodon #gamedev RSS
- Public Bluesky search results (best-effort; API availability/rate limits can change)
- Best-effort Yahoo Finance chart quotes for NVDA and D05.SI

## Important limitations
- Version 1 uses extractive snippets, not generative AI summaries. This keeps it genuinely free and avoids API keys.
- X/Twitter is not included in automated collection: there is no dependable official free public search feed. Add links manually or use X's own lists/bookmarks.
- Reddit and social APIs can rate-limit or change. The collector skips a failed source rather than stopping the entire digest.
- The time window starts at midnight Singapore time on the previous calendar day and runs through collection time. It includes overnight/current-morning items as well as yesterday.
- Market prices are best-effort and may be delayed. They are not trading-grade data.
- A public GitHub Pages site means the collected digest is public. Do not add private information or secrets to the repository.

## Run locally (Windows)
1. Install Python 3.11+ if permitted on your workstation.
2. Extract the project folder.
3. Open Command Prompt in the folder and run:
   ```bat
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python scripts\collect.py
   py -m http.server 8000 --directory docs
   ```
4. Open http://localhost:8000

## Publish and automate for free
1. Create a **public** GitHub repository and upload the project contents.
2. In repository Settings → Pages, select **Deploy from a branch**, branch `main`, folder `/docs`.
3. In Actions, enable workflows. Run **Build daily GameScope digest** once manually to test.
4. The scheduled workflow runs at 00:10 UTC (08:10 Singapore time) and updates `docs/data.json`. GitHub's scheduler is best-effort, not an exact-time SLA. Check the dashboard's last-updated timestamp before relying on it.

## Personalising sources
Edit `config/sources.json`:
- Add RSS sources to `feeds` with `name`, `section`, `category`, and `url`.
- Add Bluesky search phrases to `bluesky_search_terms`.
- Add Bluesky handles to `bluesky_handles` (reserved for future per-profile collector support).
- Add ticker symbols to `tickers` (Yahoo Finance symbols, e.g. `NVDA`, `D05.SI`).

Sections supported: `games`, `social`, `world`, `finance`.
