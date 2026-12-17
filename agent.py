#!/usr/bin/env python3
"""
PlayPocket Weekly Mobile Game Discovery Agent (Zero-Budget, ToS-Compliant)
- Reads official RSS feeds (MobileGamer.biz, PocketGamer.biz)
- Extracts candidate mobile game news, soft-launches, ports & deals from the last 7 days
- Verifies US App Store price, rating, review count & URL via Apple iTunes Search API
- Scores candidates against PlayPocket's Fair-Play rubric
- Outputs briefs/YYYY-WW.md and briefs/latest.json (then build_site.py compiles static HTML/SEO/RSS)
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
    ("Pocket Tactics", "https://www.pockettactics.com/mainrss.xml"),
]

USER_AGENT = "PlayPocketRadarAgent/2.0 (+https://playpockethq.com)"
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
    "shut down", "shutting down", "offline permanently", "sunset", "end of service", "delisted",
]
SHUTDOWN_SIGNALS = ["shut down", "shutting down", "offline permanently", "sunset", "end of service", "delisted"]
STOP_WORDS = {"the", "a", "an", "and", "of", "for", "to", "in", "on", "with", "how", "why", "what",
              "report", "review", "news", "update", "interview", "hot", "five", "ceo", "studio", "studios",
              "games", "game", "mobile", "ai", "uk", "us", "eu", "app", "store", "apple", "google", "play"}


def norm(text: str) -> str:
    text = html.unescape(text or "").lower().replace("’", "'")
    text = re.sub(r"[^a-z0-9' ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def name_in_title(app_name: str, title: str) -> bool:
    """True only if the app's base name literally appears in the headline (stops false matches)."""
    base = norm(re.split(r"\s[:\-–—|]\s|:", app_name or "")[0])
    if len(base) < 3 or base in STOP_WORDS:
        return False
    return f" {base} " in f" {norm(title)} "


def fetch_text(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def clean_html(text: str) -> str:
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def trim_summary(text: str, limit: int = 260) -> str:
    """Cut an RSS description without leaving a broken word: last full sentence, else last word + ellipsis."""
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    head = text[:limit]
    ends = [m.end() for m in re.finditer(r"[.!?][\"'”’)]?(?=\s)", head)]
    if ends and ends[-1] >= 80:
        return head[:ends[-1]].strip()
    return head.rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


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


def extract_game_queries(title: str) -> list[str]:
    """Candidate game names: quoted names, then Title Case phrases, then text before a launch verb."""
    out: list[str] = []
    out += [q.strip() for q in re.findall(r"['\"‘’“”]([^'\"‘’“”]{3,45})['\"‘’“”]", title)]
    for m in re.findall(r"((?:[A-Z][\w!'&.-]*|[0-9]+)(?:\s+(?:[A-Z][\w!'&.-]*|[0-9]+|of|the|and|x)){0,4})", title):
        words = [w for w in m.split() if w.lower() not in STOP_WORDS]
        if words and len(" ".join(words)) >= 4:
            out.append(m.strip())
    legacy = extract_game_query(title)
    if legacy:
        out.append(legacy)
    seen, uniq = set(), []
    for q in out:
        q = re.sub(r"'s$", "", q).strip()
        if q.lower() not in seen and q.lower() not in STOP_WORDS:
            seen.add(q.lower())
            uniq.append(q)
    return uniq[:3]


def extract_game_query(title: str) -> str:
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
            # whole-word match: "port" must not hit "report"/"support", "ios" not "studios"
            pos_hits = [k for k in POSITIVE_SIGNALS if re.search(rf"\b{re.escape(k)}\b", combined)]
            red_hits = [k for k in RED_FLAG_SIGNALS if re.search(rf"\b{re.escape(k)}\b", combined)]
            title_l = title.lower()
            launch_in_title = any(re.search(rf"\b{re.escape(k)}\b", title_l) for k in
                                  ("soft launch", "soft-launch", "launches", "launched", "out now", "arrives", "available now",
                                   "coming to", "port", "pre-registration", "pre-order", "apple arcade", "release date", "releases"))

            corp_only = {"layoffs", "earnings", "financial", "acquisition", "funding", "vc", "exec", "hires", "conference"}
            if any(r in corp_only for r in red_hits) and not any(
                p in pos_hits for p in ("soft launch", "soft-launch", "launches", "out now", "port", "apple arcade")
            ):
                continue

            items.append({
                "source": source_name,
                "title": title,
                "link": link,
                "summary": trim_summary(desc),
                "published": pub.strftime("%Y-%m-%d") if pub else "unknown",
                "pos_hits": pos_hits,
                "red_hits": red_hits,
                "launch_in_title": launch_in_title,
                "candidate_queries": extract_game_queries(title),
            })

    return items


def lookup_itunes_us(query: str, title: str = "") -> dict | None:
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
        if title and not name_in_title(app.get("trackName", ""), title):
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
    score = 30
    app = item.get("ios_store")
    pos = item["pos_hits"]
    red = item["red_hits"]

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
        score += 5

    if any(k in pos for k in ("offline", "premium", "apple arcade", "indie")):
        score += 15
    if any(k in red for k in ("gacha", "pay-to-win", "web3", "nft", "crypto", "energy timer")):
        score -= 25

    if any(k in pos for k in ("soft launch", "soft-launch", "launches", "out now", "port", "pre-order")):
        score += 20

    launch = item.get("launch_in_title", False)
    if app and app.get("price_usd", 0) > 0:
        score += 10  # premium = no pay-to-win by default, PlayPocket fit
    shutdown = any(k in red for k in SHUTDOWN_SIGNALS)
    if shutdown:
        score -= 40
    score = max(0, min(100, score))
    bucket = "BEST_LIST_CANDIDATE" if (app and launch and not shutdown and app["rating"] >= 4.3 and app["rating_count"] >= 20) else "NEWS_OR_SOFTLAUNCH"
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

    seen_queries: dict[tuple[str, str], dict | None] = {}
    for item in items:
        item["ios_store"] = None
        for q in item["candidate_queries"]:
            key = (q.lower(), item["title"])
            if key not in seen_queries:
                seen_queries[key] = lookup_itunes_us(q, item["title"])
                time.sleep(1.0)
            if seen_queries[key]:
                item["ios_store"] = seen_queries[key]
                break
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
