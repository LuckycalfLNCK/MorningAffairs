import json, re, html, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

import requests
import feedparser

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
OUT = ROOT / "docs/data.json"
SG = ZoneInfo("Asia/Singapore")
NOW = datetime.now(timezone.utc)
LOCAL_NOW = NOW.astimezone(SG)
START = LOCAL_NOW.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
START_UTC = START.astimezone(timezone.utc)
HEADERS = {"User-Agent": "GameScopePersonalDashboard/1.0 (RSS reader)"}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)

def clean(value):
    value = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(value)).strip()

def entry_date(entry):
    for key in ("published_parsed", "updated_parsed", "created_parsed"):
        parsed = entry.get(key)
        if parsed:
            try:
                return datetime.fromtimestamp(time.mktime(parsed), timezone.utc)
            except Exception:
                pass
    return None

def summary(value):
    text = clean(value)
    if not text:
        return "Open the source for the full announcement or discussion."
    bits = re.split(r"(?<=[.!?])\s+", text)
    result = " ".join(bits[:2])
    return result[:440] + ("…" if len(result) > 440 else "")

def score(title, section):
    text = title.lower()
    words = ["indie", "developer", "studio", "update", "patch", "demo", "funding",
             "layoff", "acquisition", "release", "steam", "godot", "unity",
             "unreal", "singapore", "election", "minister", "war", "sanction",
             "central bank", "nvidia", "dbs"]
    return sum(1 for word in words if word in text) + (2 if section in ("games", "world") else 0)

def fetch_feed(source):
    response = SESSION.get(source["url"], timeout=20)
    response.raise_for_status()
    parsed = feedparser.parse(response.content)
    rows = []
    for entry in parsed.entries[:CONFIG.get("max_items_per_feed", 35)]:
        dt = entry_date(entry)
        if dt and dt < START_UTC:
            continue
        title = clean(entry.get("title", "Untitled"))
        link = entry.get("link") or entry.get("id") or ""
        desc = clean(entry.get("summary") or entry.get("description") or "")
        if not title or not link:
            continue
        rows.append({
            "title": title, "url": link, "summary": summary(desc),
            "why": "Matched a source selected for your GameScope briefing. Read the original for full context.",
            "source": source["name"], "section": source["section"],
            "category": source["category"],
            "published": dt.isoformat() if dt else None,
            "published_ts": dt.timestamp() if dt else 0,
            "score": score(title, source["section"])
        })
    return rows

def fetch_bluesky():
    rows = []
    endpoint = "https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts"
    for term in CONFIG.get("bluesky_search_terms", []):
        try:
            response = SESSION.get(endpoint, params={"q": term, "limit": 25, "sort": "latest"}, timeout=20)
            response.raise_for_status()
            for post in response.json().get("posts", []):
                record = post.get("record", {})
                dt = datetime.fromisoformat(record.get("createdAt", "").replace("Z", "+00:00"))
                if dt < START_UTC:
                    continue
                author = post.get("author", {}).get("handle", "Bluesky")
                uri = post.get("uri", "")
                post_id = uri.rsplit("/", 1)[-1]
                text = clean(record.get("text", ""))
                rows.append({
                    "title": f"@{author}: {text[:110]}",
                    "url": f"https://bsky.app/profile/{author}/post/{post_id}",
                    "summary": summary(text),
                    "why": "Public developer-community post matching your game-development search terms.",
                    "source": f"Bluesky · @{author}", "section": "social",
                    "category": "Developer social", "published": dt.isoformat(),
                    "published_ts": dt.timestamp(), "score": score(text, "social") + 2
                })
        except Exception as exc:
            print("Bluesky search skipped:", term, str(exc)[:160])
    return rows

def fetch_quotes():
    quotes = []
    for symbol in CONFIG.get("tickers", []):
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}"
            response = SESSION.get(url, params={"range": "5d", "interval": "1d"}, timeout=15)
            response.raise_for_status()
            result = response.json()["chart"]["result"][0]
            closes = [x for x in result["indicators"]["quote"][0].get("close", []) if x is not None]
            if not closes:
                continue
            price = closes[-1]
            previous = closes[-2] if len(closes) > 1 else None
            quotes.append({
                "symbol": symbol, "price": round(price, 3),
                "change_pct": round((price / previous - 1) * 100, 2) if previous else None,
                "currency": result.get("meta", {}).get("currency", "")
            })
        except Exception as exc:
            print("Quote skipped:", symbol, str(exc)[:120])
    return quotes

def main():
    items = []
    for source in CONFIG["feeds"]:
        try:
            found = fetch_feed(source)
            items.extend(found)
            print("OK", source["name"], len(found))
        except Exception as exc:
            print("Feed skipped:", source["name"], str(exc)[:160])
    items.extend(fetch_bluesky())
    seen, unique = set(), []
    for item in sorted(items, key=lambda row: row.get("published_ts", 0), reverse=True):
        key = re.sub(r"[^a-z0-9]", "", item["title"].lower())[:100]
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    data = {
        "generated_at": LOCAL_NOW.isoformat(),
        "period": {
            "start": START.isoformat(), "end": LOCAL_NOW.isoformat(),
            "label": f"{START.strftime('%d %b')} – {LOCAL_NOW.strftime('%d %b %Y')} SGT"
        },
        "items": unique, "markets": fetch_quotes(),
        "notes": [
            "Feeds are best-effort and may omit unavailable or rate-limited sources.",
            "Summaries are extractive snippets, not generative AI summaries.",
            "Market prices may be delayed; verify with your broker."
        ]
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(unique)} items to {OUT}")

if __name__ == "__main__":
    main()
