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
HEADERS = {"User-Agent": "MorningAffairsPersonalDashboard/1.1 (RSS reader)"}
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
             "layoff", "acquisition", "release", "godot", "unity", "unreal",
             "singapore", "election", "minister", "war", "sanction",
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
        title = clean(entry.get("title", ""))
        link = entry.get("link") or entry.get("id") or ""
        desc = clean(entry.get("summary") or entry.get("description") or "")
        if not title or not link:
            continue
        rows.append({
            "title": title, "url": link, "summary": summary(desc),
            "why": "Selected from your MorningAffairs sources. Open the original for full context.",
            "source": source["name"], "section": source["section"],
            "category": source.get("category", source["name"]),
            "published": dt.isoformat() if dt else None,
            "published_ts": dt.timestamp() if dt else 0,
            "score": score(title, source["section"])
        })
    return rows

def fetch_bluesky():
    rows = []
    endpoint = "https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts"
    searches = [(term, False) for term in CONFIG.get("bluesky_search_terms", [])]
    searches += [(f'from:{handle.lstrip("@")}', True) for handle in CONFIG.get("bluesky_handles", [])]
    searches += [(f'from:{dev.get("handle","").lstrip("@")}', True)
                 for dev in CONFIG.get("developers", []) if dev.get("platform") == "Bluesky" and dev.get("handle")]
    for term, is_user in searches:
        try:
            response = SESSION.get(endpoint, params={"q": term, "limit": 25, "sort": "latest"}, timeout=20)
            response.raise_for_status()
            for post in response.json().get("posts", []):
                record = post.get("record", {})
                created = record.get("createdAt")
                if not created:
                    continue
                dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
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
                    "why": "Public developer post matching your search or followed developer.",
                    "source": f"Bluesky · @{author}", "section": "social",
                    "category": "Followed developer" if is_user else "Developer social",
                    "user_added": is_user,
                    "published": dt.isoformat(), "published_ts": dt.timestamp(),
                    "score": score(text, "social") + (4 if is_user else 2)
                })
        except Exception as exc:
            print("Bluesky search skipped:", term, str(exc)[:160])
    return rows

def yahoo_chart(symbol, range_value="1mo"):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}"
    response = SESSION.get(url, params={"range": range_value, "interval": "1d"}, timeout=18)
    response.raise_for_status()
    return response.json()["chart"]["result"][0]

def fetch_quotes():
    quotes = []
    try:
        fx_result = yahoo_chart("SGD=X", "5d")
        fx_closes = [x for x in fx_result["indicators"]["quote"][0].get("close", []) if x is not None]
        usd_sgd = fx_closes[-1] if fx_closes else None
    except Exception as exc:
        print("USD/SGD conversion unavailable:", str(exc)[:120])
        usd_sgd = None
    for symbol in CONFIG.get("tickers", []):
        try:
            result = yahoo_chart(symbol, "1mo")
            closes = [x for x in result["indicators"]["quote"][0].get("close", []) if x is not None]
            if not closes:
                continue
            price = closes[-1]
            previous = closes[-2] if len(closes) > 1 else None
            week_before = closes[-6] if len(closes) > 5 else (closes[0] if len(closes) > 1 else None)
            currency = result.get("meta", {}).get("currency", "")
            if currency == "SGD":
                price_sgd = price
                price_usd = price / usd_sgd if usd_sgd else None
            elif currency == "USD":
                price_usd = price
                price_sgd = price * usd_sgd if usd_sgd else None
            else:
                price_usd = price_sgd = None
            quotes.append({
                "symbol": symbol, "price": round(price, 4), "currency": currency,
                "price_usd": round(price_usd, 4) if price_usd is not None else None,
                "price_sgd": round(price_sgd, 4) if price_sgd is not None else None,
                "usd_sgd": round(usd_sgd, 5) if usd_sgd else None,
                "change_pct": round((price / previous - 1) * 100, 2) if previous else None,
                "week_change_pct": round((price / week_before - 1) * 100, 2) if week_before else None,
                "sparkline": [round(x, 4) for x in closes[-20:]]
            })
        except Exception as exc:
            print("Quote skipped:", symbol, str(exc)[:120])
    return quotes

def main():
    items = []
    for source in CONFIG.get("feeds", []):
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
        if key and key not in seen:
            seen.add(key)
            unique.append(item)
    top = sorted(unique, key=lambda row: row.get("score", 0), reverse=True)[:3]
    quick_parts = []
    for row in top:
        detail = row.get("summary", "")
        if detail.lower().startswith(row["title"].lower()[:45]):
            quick_parts.append(row["title"])
        else:
            quick_parts.append(f'{row["title"]} — {detail}')
    quick_summary = ("This morning: " + " ".join(quick_parts)) if quick_parts else "Your briefing is ready. Check back after the next collection for fresh headlines."
    data = {
        "generated_at": LOCAL_NOW.isoformat(),
        "period": {"start": START.isoformat(), "end": LOCAL_NOW.isoformat(),
                   "label": f"{START.strftime('%d %b')} – {LOCAL_NOW.strftime('%d %b %Y')} SGT"},
        "quick_summary": quick_summary,
        "items": unique, "markets": fetch_quotes(),
        "notes": ["Feeds are best-effort and may omit unavailable or rate-limited sources.",
                  "The quick summary is assembled from the highest-priority collected headlines, not paid generative AI.",
                  "Market prices and FX conversion may be delayed; verify with your broker."]
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(unique)} items to {OUT}")

if __name__ == "__main__":
    main()
