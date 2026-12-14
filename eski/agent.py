#!/usr/bin/env python3
"""
PlayPocket Weekly Mobile Game Discovery Agent (Zero-Budget, ToS-Compliant)
- Reads official RSS feeds (MobileGamer.biz, PocketGamer.biz)
- Extracts candidate mobile game news, soft-launches, ports & deals from the last 7 days
- Verifies US App Store price, rating, review count & URL via Apple iTunes Search API
- Scores candidates against PlayPocket's Fair-Play rubric
- Outputs briefs/YYYY-WW.md and briefs/latest.json
"""

from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

RSS_FEEDS = [
    ("MobileGamer.biz", "https://mobilegamer.biz/feed/"),
    ("PocketGamer.biz", "https://www.pocketgamer.biz/rss/"),
]

USER_AGENT = "PlayPocketRadarAgent/1.0 (+https://playpockethq.com)"
LOOKBACK_DAYS = 7
OUT_DIR = "briefs"

POSITIVE_SIGNALS = [
    "soft launch", "soft-launch", "launches", "out now", "arrives on",
    "coming to mobile", "ios", "android", "port", "offline", "free",
    "indie", "apple arcade", "pre-registration", "pre-order", "premium",
]
RED_FLAG_SIGNALS = [
    "gacha", "pay-to-win", "web3", "nft", "crypto", "blockchain",
    "energy timer", "layoffs", "earnings", "financial", "acquisition",
    "funding", "vc", "exec", "hires", "conference",
]


def fetch_text(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def clean_html(text: str) -> str:
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_pubdate(raw: str) -> dt.datetime | None:
    if not raw:
        return None
    try:
        parsed = email.utils.parsedate_to_datetime(raw)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc)
    except Exception:
        return None


def fetch_rss_items() -> list[dict]:
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=LOOKBACK_DAYS)
    items: list[dict] = []

    for source_name, feed_url in RSS_FEEDS:
        try:
            xml_text = fetch_text(feed_url)
            root = ET.fromstring(xml_text)
        except Exception as exc:
            print(f"[WARN] Could not fetch {source_name}: {exc}")
            continue

        for node in root.findall(".//item"):
            title = clean_html(node.findtext("title", ""))
            link = (node.findtext("link") or "").strip()
            desc = clean_html(node.findtext("description", ""))
            pub = parse_pubdate(node.findtext("pubDate", ""))
            if pub and pub < cutoff:
                continue

            combined = f"{title} {desc}".lower()
            pos_hits = [k for k in POSITIVE_SIGNALS if k in combined]
            red_hits = [k for k in RED_FLAG_SIGNALS if k in combined]

            # Skip pure corporate/finance/layoff news for player radar
            corp_only = {"layoffs", "earnings", "financial", "acquisition", "funding", "vc", "exec", "hires", "conference"}
            if any(r in corp_only for r in red_hits) and not any(
                p in pos_hits for p in ("soft launch", "soft-launch", "launches", "out now", "port", "apple arcade")
            ):
                continue

            items.append({
                "source": source_name,
                "title": title,
                "link": link,
                "summary": desc[:260],
                "published": pub.strftime("%Y-%m-%d") if pub else "unknown",
                "pos_hits": pos_hits,
                "red_hits": red_hits,
                "candidate_query": extract_game_query(title),
            })

    return items


def extract_game_query(title: str) -> str:
    """Heuristic extraction of likely game name from a news headline."""
    quoted = re.findall(r"['\"‘’“”]([^'\"‘’“”]{3,45})['\"‘’“”]", title)
    if quoted:
        return quoted[0].strip()

    cleaned = re.split(
        r"\s+(?:launches|lands|arrives|soft[- ]launches|is out|coming to|hits|enters|gets|opens|joins|announces)\b",
        title,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0]
    cleaned = re.sub(r"^(?:Review|News|Report|Update|Watch):\s*", "", cleaned, flags=re.IGNORECASE)
    words = cleaned.strip(" :-–—").split()
    return " ".join(words[:5]) if 1 <= len(words) <= 8 else ""


def lookup_itunes_us(query: str) -> dict | None:
    if not query or len(query) < 3:
        return None
    params = urllib.parse.urlencode({
        "term": query,
        "entity": "software",
        "country": "us",
        "limit": 3,
    })
    url = f"https://itunes.apple.com/search?{params}"
    try:
        data = json.loads(fetch_text(url, timeout=15))
    except Exception:
        return None

    for app in data.get("results", []):
        genres = [g.lower() for g in app.get("genres", [])]
        if "games" not in genres:
            continue
        return {
            "track_name": app.get("trackName"),
            "track_id": app.get("trackId"),
            "seller": app.get("sellerName"),
            "price_usd": app.get("price", 0.0),
            "formatted_price": app.get("formattedPrice", "Unknown"),
            "rating": round(float(app.get("averageUserRating") or 0.0), 2),
            "rating_count": int(app.get("userRatingCount") or 0),
            "release_date": (app.get("releaseDate") or "")[:10],
            "url": app.get("trackViewUrl"),
        }
    return None


def score_item(item: dict) -> tuple[int, str]:
    """PlayPocket 100-point triage score separating News/Soft-Launch vs Best-List picks."""
    score = 30
    app = item.get("ios_store")
    pos = item["pos_hits"]
    red = item["red_hits"]

    # 1. Store quality (up to +25)
    if app:
        rating = app["rating"]
        count = app["rating_count"]
        if rating >= 4.5 and count >= 50:
            score += 25
        elif rating >= 4.3 and count >= 20:
            score += 18
        elif rating >= 4.0:
            score += 10
        elif rating > 0 and rating < 4.0:
            score -= 15
    else:
        score += 5  # Unreleased / soft-launch news still has news value

    # 2. Fair-play & offline signals (up to +25)
    if any(k in pos for k in ("offline", "premium", "apple arcade", "indie")):
        score += 15
    if any(k in red for k in ("gacha", "pay-to-win", "web3", "nft", "crypto", "energy timer")):
        score -= 25

    # 3. Timeliness / launch momentum (up to +20)
    if any(k in pos for k in ("soft launch", "soft-launch", "launches", "out now", "port", "pre-order")):
        score += 20

    score = max(0, min(100, score))
    bucket = "BEST_LIST_CANDIDATE" if (app and app["rating"] >= 4.3 and app["rating_count"] >= 20) else "NEWS_OR_SOFTLAUNCH"
    return score, bucket


def render_markdown(items: list[dict], week_label: str) -> str:
    now_str = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    best = [x for x in items if x["bucket"] == "BEST_LIST_CANDIDATE"][:6]
    news = [x for x in items if x["bucket"] != "BEST_LIST_CANDIDATE"][:8]

    lines = [
        f"# PlayPocket Weekly Radar Brief — {week_label}",
        f"_Generated: {now_str} · Sources: Official RSS + Apple iTunes US Search API_",
        "",
        "## 1. Best-List Candidates (App Store Verified >= 4.3★)",
    ]

    if not best:
        lines.append("- No new >= 4.3★ iOS-verified candidates matched this week's RSS headlines.")
    for idx, x in enumerate(best, 1):
        app = x["ios_store"]
        lines.extend([
            f"### {idx}. {app['track_name']} — Score: {x['score']}/100",
            f"- **US App Store:** {app['formatted_price']} · {app['rating']}★ ({app['rating_count']} ratings) · Dev: {app['seller']}",
            f"- **iOS Link:** {app['url']}",
            f"- **Headline ({x['source']}, {x['published']}):** [{x['title']}]({x['link']})",
            "- **Manual Fair-Play Gate:** [ ] Verify Android/Google Play link · [ ] Test Airplane Mode (offline) · [ ] Check forced ads / energy timers · [ ] Write 1-line Honest Minus",
            "",
        ])

    lines.append("## 2. News, Ports & Soft-Launch Dispatches")
    if not news:
        lines.append("- No news dispatches found in the last 7 days.")
    for x in news:
        ios_note = ""
        if x.get("ios_store"):
            a = x["ios_store"]
            ios_note = f" | iOS: {a['formatted_price']}, {a['rating']}★ ({a['rating_count']})"
        lines.append(f"- **[{x['score']}/100]** [{x['title']}]({x['link']}) ({x['source']}, {x['published']}{ios_note})")

    lines.extend([
        "",
        "## 3. Mandatory 5-Minute Manual Checks (ToS-Compliant)",
        "- [ ] **Epic Games Store Mobile** (Thursday 16:00 UTC reset): Check weekly free mobile game manually (Epic ToS prohibits automated scraping).",
        "- [ ] **Reddit Custom Feed** (`r/AndroidGaming`, `r/iosapps`, `r/IndieDev`, `r/FreeGameFindings`): Check top weekly posts in browser/app (Reddit ended public RSS on Nov 13, 2026).",
        "- [ ] **AppRaven / MiniReview**: Spot 1 free-to-play or price-drop gem for the weekly Reel.",
        "",
        "## 4. Publishing Reminder (Zernio Dec 2026 & Disclosure Rules)",
        "- **YouTube Shorts:** Schedule via YouTube Studio / API (`English (United States)`).",
        "- **Instagram Reels & TikTok:** Upload manually in-app (no API scheduling; no Trial Reels yet).",
        "- **Own Game Rule:** If featuring *Cabinet* or *Boardroom*, include spoken + on-screen disclosure (`My studio made this game`) and turn on TikTok `Your brand`.",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    items = fetch_rss_items()

    seen_queries: dict[str, dict | None] = {}
    for item in items:
        q = item["candidate_query"]
        if q:
            if q not in seen_queries:
                seen_queries[q] = lookup_itunes_us(q)
                time.sleep(1.0)  # polite rate limiting
            item["ios_store"] = seen_queries[q]
        else:
            item["ios_store"] = None
        score, bucket = score_item(item)
        item["score"] = score
        item["bucket"] = bucket

    items.sort(key=lambda x: x["score"], reverse=True)

    today = dt.datetime.now(dt.timezone.utc)
    week_label = today.strftime("%Y-W%V")
    md_path = os.path.join(OUT_DIR, f"{week_label}.md")
    json_path = os.path.join(OUT_DIR, "latest.json")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(render_markdown(items, week_label))

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"week": week_label, "count": len(items), "items": items}, f, ensure_ascii=False, indent=2)

    print(f"Done: wrote {md_path} and {json_path} ({len(items)} items)")


if __name__ == "__main__":
    main()
