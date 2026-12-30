#!/usr/bin/env python3
"""
Safety checks for the weekly radar workflow (stdlib only). Exit code != 0 means: do not commit site files.

  python3 site_guard.py brief   # before build: briefs/latest.json parses and has usable news items
  python3 site_guard.py built   # after build: homepage carries this week's news, pt code and beacon survived
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BRIEF = ROOT / "briefs" / "latest.json"
DATA = ROOT / "data" / "games.json"
MIN_ITEMS = 3  # homepage shows a lead story + up to 6 more; fewer than 3 means the radar mostly failed


def fail(msg: str) -> None:
    print(f"[site_guard] FAIL: {msg}")
    sys.exit(1)


def load_brief() -> dict:
    if not BRIEF.exists():
        fail(f"{BRIEF} missing")
    try:
        brief = json.loads(BRIEF.read_text(encoding="utf-8"))
    except Exception as exc:  # broken JSON would make build_site.py silently fall back to old news
        fail(f"{BRIEF} is not valid JSON: {exc}")
    if not isinstance(brief, dict):
        fail("brief is not a JSON object")
    return brief


def check_brief() -> None:
    brief = load_brief()
    week = brief.get("week") or ""
    if not re.fullmatch(r"\d{4}-W\d{2}", week):
        fail(f"bad week label: {week!r}")
    items = brief.get("items")
    if not isinstance(items, list) or len(items) < MIN_ITEMS:
        fail(f"brief has {0 if not isinstance(items, list) else len(items)} items (need >= {MIN_ITEMS})")
    for i, it in enumerate(items[:7]):
        if not isinstance(it, dict):
            fail(f"item {i} is not an object")
        if not (it.get("title") or "").strip():
            fail(f"item {i} has no title")
        if not (it.get("link") or "").startswith("https://"):
            fail(f"item {i} link is not https: {it.get('link')!r}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", it.get("published") or ""):
            fail(f"item {i} has no ISO publish date: {it.get('published')!r}")
        if "�" in (it.get("title", "") + it.get("summary", "")):
            fail(f"item {i} has broken characters (U+FFFD)")
    print(f"[site_guard] brief OK: {week}, {len(items)} items")


def check_pages(index: str) -> None:
    """Game Finder, our games and every store link on the homepage must match data/games.json."""
    data = json.loads(DATA.read_text(encoding="utf-8"))
    for name in ("game-finder.html", "our-games.html"):
        if not (ROOT / name).exists() or f'href="{name}"' not in index:
            fail(f"{name} is missing or not linked from the homepage")
    finder = (ROOT / "game-finder.html").read_text(encoding="utf-8")
    for g in data["games"]:
        if f'"slug": "{g["slug"]}"' not in finder:
            fail(f"game-finder.html does not know {g['slug']}")
    own = (ROOT / "our-games.html").read_text(encoding="utf-8")
    if "/5 PP score" in own or '"reviewRating"' in own:
        fail("our-games.html carries a score; our own games are never rated")
    check_shutdowns(index)
    for link in sorted(set(re.findall(r'href="/(go/[a-z0-9-]+\.html)"', index))):
        if not (ROOT / link).exists():
            fail(f"homepage links to {link}, which was not built")


def check_shutdowns(index: str) -> None:
    """The shutdown page must exist, be linked and carry every row with its last day and source."""
    name = "shutting-down-2027.html"
    if not (ROOT / name).exists() or f'href="{name}"' not in index:
        fail(f"{name} is missing or not linked from the homepage")
    page = html.unescape((ROOT / name).read_text(encoding="utf-8"))
    for other in ("sitemap.xml", "llms.txt"):
        if f"/{name}" not in (ROOT / other).read_text(encoding="utf-8"):
            fail(f"{other} does not list {name}")
    for x in json.loads((ROOT / "data" / "shutdowns.json").read_text(encoding="utf-8"))["games"]:
        if not x["sources"]:
            fail(f"{name}: {x['name']} has no source")
        for part in (x["name"], f'datetime="{x["last_day"]}"', *(u for _, u in x["sources"])):
            if part not in page:
                fail(f"{name}: {x['name']} is missing {part}")


def check_built() -> None:
    brief = load_brief()
    site = json.loads(DATA.read_text(encoding="utf-8"))["site"]
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    feed = (ROOT / "feed.xml").read_text(encoding="utf-8")
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")

    week = brief["week"]
    if f"PlayPocket Radar ({week})" not in index:
        fail(f"index.html does not show the {week} radar (build fell back to old news?)")
    lead = brief["items"][0]["title"]
    for name, text in (("index.html", index), ("feed.xml", feed), ("llms.txt", llms)):
        if lead not in html.unescape(text):
            fail(f"{name} is missing this week's lead story")
    pt = (site.get("cabinet_pt") or "").strip()
    if not pt.isdigit() or f"pt={pt}" not in index:
        fail("App Store campaign code (pt) missing from index.html")
    token = (site.get("analytics_cf_token") or "").strip()
    if token and token not in index:
        fail("Cloudflare Web Analytics beacon missing from index.html")
    if not feed.lstrip().startswith("<?xml") or "</rss>" not in feed:
        fail("feed.xml looks truncated")
    check_pages(index)
    print(f"[site_guard] build OK: {week} news on homepage, feed, llms.txt; pt and beacon present")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "brief":
        check_brief()
    elif mode == "built":
        check_built()
    else:
        sys.exit(__doc__)
