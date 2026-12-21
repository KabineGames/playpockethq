#!/usr/bin/env python3
"""
PlayPocket Static Site & SEO/GEO Builder (Zero-Dependency Python Stdlib)
Reads data/games.json (+ optional briefs/latest.json) and generates:
  - index.html (with pre-rendered fresh weekly news, Quick Comparison Table, live Radar filter)
  - games/<slug>.html (individual SEO review pages with VideoGame+MobileApplication+Review+FAQPage+BreadcrumbList JSON-LD)
  - offline-games.html (SEO Pillar Hub: Best Offline Mobile Games 2026)
  - no-pay-to-win.html (SEO Pillar Hub: Best No Pay-to-Win Mobile Games 2026)
  - game-finder.html (5 questions -> 3 games from data/games.json, see game_finder.py)
  - our-games.html (games made by our own studio, never scored)
  - 404.html (Branded fallback page)
  - sitemap.xml (All pages auto-indexed with fresh lastmod)
  - feed.xml (Valid RSS 2.0 feed for syndication & Flipboard/Feedly)
  - llms.txt (Structured markdown index for AI search engines)

Everything editorial is one row in data/games.json, then run: python build_site.py
  - new video:    put the clip in media/reels/<file>.mp4, run make_og.py once for its poster, then add
                  a row to "videos" (order does not matter, the newest "published" leads). "games" takes slugs from "games", or an inline
                  {slug, name, cost, ios_url, android_url} for a game without a review page.
                  Leave youtube/tiktok empty until the post is live; the card then says "Out <date>".
  - new own game: add a row to "own_games". Only released games: a store link is required.
  - new review:   add it to "games" (then run make_og.py once). The newest "issue" leads the homepage.
"""

from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "games.json"
BRIEF_JSON = ROOT / "briefs" / "latest.json"

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

LOGO_SVG = (
    '<svg viewBox="0 0 386 450" aria-hidden="true">'
    '<path fill="#F2F4F3" fill-rule="evenodd" '
    'd="M30 0h258c54 0 98 44 98 98v72c0 54-44 98-98 98H150c-16.6 0-30 13.4-30 30v122c0 16.6-13.4 30-30 30H30c-16.6 0-30-13.4-30-30V30C0 13.4 13.4 0 30 0zm172 57v154l133-77-133-77z"/>'
    "</svg>"
)

FAVICON_URI = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 386 450'%3E"
    "%3Cpath fill='%2322D66A' fill-rule='evenodd' d='M30 0h258c54 0 98 44 98 98v72c0 54-44 98-98 98H150c-16.6 0-30 13.4-30 30v122c0 16.6-13.4 30-30 30H30c-16.6 0-30-13.4-30-30V30C0 13.4 13.4 0 30 0zm172 57v154l133-77-133-77z'/%3E"
    "%3C/svg%3E"
)

COMMON_CSS = r"""
    :root {
      --bg: #080A09;
      --surface: #0D110F;
      --surface-2: #111814;
      --line: #1E2622;
      --line-strong: #324039;
      --fg: #F2F4F3;
      --muted: #8E9C94;
      --soft: #B8C4BE;
      --accent: #1ED760;
      --accent-ink: #050806;
      --warn: #F5C542;
      --minus: #E5484D;
      --sans: "Inter", "Helvetica Neue", Helvetica, Arial, sans-serif;
      --mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, monospace;
      --pad: 28px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; scroll-padding-top: 108px; }
    html, body { background: var(--bg); color: var(--fg); font-family: var(--sans); -webkit-font-smoothing: antialiased; line-height: 1.45; }
    body { background-image: radial-gradient(rgba(255,255,255,.055) 1px, transparent 1px); background-size: 28px 28px; }
    a { color: inherit; }
    img, video { display: block; max-width: 100%; }
    .mono { font-family: var(--mono); text-transform: uppercase; letter-spacing: .08em; }
    .frame { max-width: 1180px; margin: 0 auto; border-left: 1px solid var(--line); border-right: 1px solid var(--line); background: rgba(8,10,9,.84); min-height: 100vh; }
    :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

    /* Ticker */
    .ticker { display: flex; align-items: center; border-bottom: 1px solid var(--line); background: var(--accent); color: var(--accent-ink); font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; overflow: hidden; height: 32px; }
    .ticker-label { flex: none; padding: 0 14px; height: 100%; display: flex; align-items: center; gap: 8px; background: var(--accent-ink); color: var(--accent); }
    .ticker-label i { width: 7px; height: 7px; border-radius: 50%; background: var(--accent); animation: blink 1.6s infinite; }
    @keyframes blink { 50% { opacity: .25; } }
    .ticker-track { display: flex; gap: 48px; white-space: nowrap; padding-left: 24px; animation: tick 48s linear infinite; }
    .ticker:hover .ticker-track { animation-play-state: paused; }
    .ticker-track a { text-decoration: none; }
    .ticker-track a::before { content: "▲ "; }
    @keyframes tick { to { transform: translateX(-50%); } }

    /* Masthead */
    .masthead { position: sticky; top: 0; z-index: 20; background: rgba(8,10,9,.95); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); border-bottom: 1px solid var(--line); }
    .mast-top { display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; padding: 14px var(--pad); }
    .brand { display: inline-flex; align-items: center; gap: 12px; text-decoration: none; }
    .brand svg { width: 24px; height: 28px; }
    .brand-name { font-family: var(--mono); font-weight: 600; font-size: 13px; letter-spacing: .1em; }
    .brand-name b { color: var(--accent); font-weight: 600; }
    .mast-mid, .mast-right { font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
    .mast-right { text-align: right; }
    .mast-right a { color: var(--fg); text-decoration: none; border: 1px solid var(--line-strong); padding: 7px 12px; display: inline-block; transition: .15s; }
    .mast-right a:hover { background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }
    .nav { display: flex; border-top: 1px solid var(--line); overflow-x: auto; scrollbar-width: none; }
    .nav::-webkit-scrollbar { display: none; }
    .nav a { flex: 1 0 auto; text-align: center; padding: 14px 16px; font-family: var(--mono); font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); text-decoration: none; border-right: 1px solid var(--line); transition: .12s; white-space: nowrap; }
    .nav a:last-child { border-right: none; }
    .nav a span { color: var(--accent); margin-right: 6px; }
    .nav a:hover, .nav a.on { color: var(--fg); background: var(--surface-2); }

    /* Shared Layout */
    .strip { display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 12px var(--pad); border-bottom: 1px solid var(--line); border-top: 1px solid var(--line); background: var(--surface); font-family: var(--mono); font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }
    .strip b { color: var(--fg); font-weight: 600; }
    .strip .acc { color: var(--accent); font-weight: 600; }
    .sec-head { background: radial-gradient(ellipse 60% 120% at 0% 0%, rgba(30,215,96,.08), transparent 70%); padding: 44px var(--pad) 28px; display: grid; grid-template-columns: 1fr auto; align-items: end; gap: 24px; }
    .sec-head h1, .sec-head h2 { font-size: clamp(30px, 4.4vw, 52px); font-weight: 900; letter-spacing: -.04em; line-height: .95; text-transform: uppercase; }
    .sec-head p { max-width: 400px; color: var(--muted); font-size: 14px; line-height: 1.6; border-left: 2px solid var(--line-strong); padding-left: 16px; }
    .kicker { font-family: var(--mono); font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: var(--accent); display: flex; gap: 10px; align-items: center; }
    .kicker::before { content: ""; width: 8px; height: 8px; background: var(--accent); border-radius: 50%; flex: none; }
    .btn-row { display: flex; flex-wrap: wrap; gap: 10px; }
    .btn { display: inline-flex; align-items: center; gap: 12px; padding: 14px 18px; font-family: var(--mono); font-size: 12px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; text-decoration: none; border: 1px solid var(--line-strong); transition: .15s; cursor: pointer; background: none; color: var(--fg); }
    .btn:hover { border-color: var(--fg); }
    .btn.primary { background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }
    .btn.primary:hover { background: var(--fg); border-color: var(--fg); }
    .tag { font-family: var(--mono); font-size: 10px; letter-spacing: .08em; text-transform: uppercase; padding: 3px 7px; border: 1px solid var(--line-strong); color: var(--soft); }
    .tag.g { color: var(--accent); border-color: rgba(30,215,96,.4); }
    .tag.y { color: var(--warn); border-color: rgba(245,197,66,.4); }

    /* Hero */
    .hero { display: grid; grid-template-columns: 1fr 1fr; border-bottom: 1px solid var(--line); }
    .hero-copy { padding: 52px var(--pad) 42px; border-right: 1px solid var(--line); display: flex; flex-direction: column; justify-content: space-between; gap: 32px; position: relative; overflow: hidden; }
    .hero-copy::after { content: ""; position: absolute; width: 520px; height: 520px; right: -260px; top: -220px; background: radial-gradient(circle, rgba(30,215,96,.14), transparent 65%); pointer-events: none; }
    .hero h1 { font-size: clamp(38px, 5vw, 64px); font-weight: 900; letter-spacing: -.045em; line-height: .92; text-transform: uppercase; margin-top: 16px; }
    .year { display: inline-block; background: var(--accent); color: var(--accent-ink); padding: 0 .14em; margin-top: .08em; box-shadow: 0 0 40px rgba(30,215,96,.35); }
    .hero-sub { font-size: clamp(16px, 1.65vw, 20px); color: var(--soft); max-width: 470px; line-height: 1.48; }
    .hero-sub b { color: var(--fg); font-weight: 600; }
    .cover { padding: 24px 28px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; align-content: center; background: var(--surface); }
    .cover-card { border: 1px solid var(--line-strong); border-radius: 14px; padding: 8px; background: #0B0F0D; display: flex; flex-direction: column; gap: 8px; transition: border-color .2s; }
    .cover-card:hover { border-color: var(--accent); }
    .cover-game { display: flex; flex-direction: column; gap: 8px; text-decoration: none; flex: 1; }
    .cover-game img { border-radius: 8px; aspect-ratio: 1/1; object-fit: cover; object-position: 50% 30%; width: 100%; height: auto; }
    .cover-info { display: flex; flex-direction: column; gap: 4px; min-width: 0; padding: 0 2px; }
    .cover-info b { font-size: 13.5px; font-weight: 700; line-height: 1.22; }
    .cover-info small { font-family: var(--mono); font-size: 10px; letter-spacing: .04em; text-transform: uppercase; color: var(--muted); line-height: 1.4; }
    .cover-info small i { font-style: normal; color: var(--accent); font-weight: 600; }
    .cover-all { grid-column: 1 / -1; text-align: center; padding: 13px; border: 1px solid var(--line-strong); font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; text-decoration: none; }
    .cover-all:hover { border-color: var(--accent); color: var(--accent); }

    /* Store buttons: both by default, phones only see their own store when a game is on both */
    .stores { display: flex; gap: 6px; flex-wrap: wrap; }
    .st { flex: 1 1 auto; display: inline-flex; align-items: center; justify-content: center; gap: 6px; padding: 9px 8px; background: var(--accent); color: var(--accent-ink); border: 1px solid var(--accent); font-family: var(--mono); font-size: 10.5px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; text-decoration: none; white-space: nowrap; transition: .15s; }
    .st:hover { background: var(--fg); border-color: var(--fg); }
    .is-ios .stores.both .st-android, .is-android .stores.both .st-ios { display: none; }
    .stores.big .st { flex: 0 1 auto; padding: 14px 18px; font-size: 12px; letter-spacing: .08em; }
    .stats { display: grid; grid-template-columns: repeat(4, 1fr); border-bottom: 1px solid var(--line); }
    .stat { padding: 20px var(--pad); border-right: 1px solid var(--line); }
    .stat:last-child { border-right: none; }
    .stat b { display: block; font-size: 30px; font-weight: 800; letter-spacing: -.03em; }
    .stat span { font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
    .stat b.acc { color: var(--accent); }

    /* Filters & Toolbar */
    .filters { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; padding: 0 var(--pad) 22px; }
    .chip { font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; padding: 8px 14px; border: 1px solid var(--line-strong); border-radius: 99px; background: none; color: var(--muted); cursor: pointer; transition: .12s; text-decoration: none; display: inline-flex; align-items: center; }
    .chip:hover { color: var(--fg); border-color: var(--fg); }
    .chip.on { background: var(--fg); color: var(--accent-ink); border-color: var(--fg); }
    .search-input { margin-left: auto; background: var(--surface); border: 1px solid var(--line-strong); color: var(--fg); font-family: var(--mono); font-size: 11px; padding: 9px 14px; min-width: 220px; outline: none; }
    .search-input:focus { border-color: var(--accent); }

    /* Comparison Table (Featured Snippet & AI Extractor Gold) */
    .cmp-wrap { overflow-x: auto; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); background: var(--surface); }
    .cmp-table { width: 100%; border-collapse: collapse; font-size: 13px; text-align: left; }
    .cmp-table th { font-family: var(--mono); font-size: 10px; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); padding: 13px 16px; border-bottom: 1px solid var(--line); background: rgba(8,10,9,.6); white-space: nowrap; }
    .cmp-table td { padding: 13px 16px; border-bottom: 1px solid var(--line); vertical-align: middle; }
    .cmp-table tr:last-child td { border-bottom: none; }
    .cmp-table tbody tr:hover { background: var(--surface-2); }
    .cmp-table a.glink { font-weight: 700; text-decoration: none; border-bottom: 1px solid var(--line-strong); }
    .cmp-table a.glink:hover { color: var(--accent); border-color: var(--accent); }

    /* News */
    .news-grid { display: grid; grid-template-columns: 1fr; border-top: 1px solid var(--line); }
    .lead { border-bottom: 1px solid var(--line); padding: 34px var(--pad); display: grid; grid-template-columns: 1fr 250px; gap: 28px; align-items: center; background: linear-gradient(160deg, rgba(30,215,96,.09), transparent 55%); }
    .lead h3 { font-size: clamp(26px, 3.2vw, 40px); font-weight: 900; letter-spacing: -.035em; line-height: 1.02; text-transform: uppercase; }
    .lead p { color: var(--soft); font-size: 15px; line-height: 1.6; max-width: 560px; }
    .lead-text { display: flex; flex-direction: column; gap: 14px; }
    .lead-box { border: 1px solid rgba(30,215,96,.45); background: rgba(30,215,96,.06); padding: 22px; display: flex; flex-direction: column; gap: 6px; }
    .lead-box b { font-size: 60px; font-weight: 900; letter-spacing: -.05em; color: var(--accent); line-height: .9; }
    .lead-box span { font-family: var(--mono); font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: var(--soft); }
    .stream { list-style: none; display: grid; grid-template-columns: 1fr 1fr; }
    .stream .story:nth-child(odd) { border-right: 1px solid var(--line); }
    .story { display: grid; grid-template-columns: 74px 1fr; border-bottom: 1px solid var(--line); transition: background .12s; }
    .story:hover { background: var(--surface-2); }
    .story time { font-family: var(--mono); font-size: 11px; letter-spacing: .06em; color: var(--accent); padding: 18px 0 18px var(--pad); border-right: 1px solid var(--line); line-height: 1.3; }
    .story time small { display: block; color: var(--muted); font-size: 10px; }
    .story-body { padding: 16px 20px; display: flex; flex-direction: column; gap: 7px; }
    .story h4 { font-size: 16px; font-weight: 700; letter-spacing: -.01em; line-height: 1.28; }
    .story p { font-size: 13px; color: var(--muted); line-height: 1.55; }
    .meta-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
    .src { font-family: var(--mono); font-size: 10px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); text-decoration: none; margin-left: auto; }
    .src:hover { color: var(--accent); }
    .news-foot { padding: 14px var(--pad); font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); border-bottom: 1px solid var(--line); }
    .story[hidden], .lead[hidden], .game[hidden] { display: none; }

    /* Radar Game Card */
    .game { display: grid; grid-template-columns: 92px 1fr 1fr; border-top: 1px solid var(--line); }
    .game-idx { font-family: var(--mono); font-size: 13px; font-weight: 600; color: var(--accent); padding: 28px 0 0 var(--pad); border-right: 1px solid var(--line); }
    .game-idx b { display: block; font-family: var(--sans); font-size: 42px; font-weight: 900; letter-spacing: -.05em; color: var(--fg); line-height: 1; margin-top: 6px; }
    .game-main { padding: 28px; border-right: 1px solid var(--line); display: flex; flex-direction: column; gap: 16px; align-self: start; }
    .game-main h3 { font-size: clamp(26px, 3vw, 38px); font-weight: 900; letter-spacing: -.035em; line-height: 1; text-transform: uppercase; }
    .game-main h3 a { text-decoration: none; }
    .game-main h3 a:hover { color: var(--accent); }
    .game-dev { font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); margin-top: -8px; }
    .game-main > p { color: var(--soft); font-size: 14.5px; line-height: 1.6; }
    .media { border: 1px solid var(--line-strong); border-radius: 12px; overflow: hidden; background: #000; position: relative; }
    .media video, .media img { width: 100%; height: 100%; object-fit: cover; }
    .media.port { aspect-ratio: 464/660; width: 170px; }
    .media-label { position: absolute; left: 10px; top: 10px; font-family: var(--mono); font-size: 10px; letter-spacing: .1em; text-transform: uppercase; background: rgba(8,10,9,.78); padding: 4px 8px; border-radius: 4px; color: var(--soft); }
    .verdict { display: flex; align-items: baseline; gap: 12px; flex-wrap: wrap; }
    .score { font-size: 44px; font-weight: 900; letter-spacing: -.04em; line-height: 1; }
    .score small { font-size: 15px; color: var(--muted); font-weight: 600; letter-spacing: 0; }
    .grade { font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: .1em; padding: 6px 10px; text-transform: uppercase; display: inline-block; }
    .grade.clean { background: var(--accent); color: var(--accent-ink); }
    .grade.watch { background: var(--warn); color: var(--accent-ink); }
    .grade.fair { background: #2A6B45; color: var(--fg); }
    .grade.trap { background: var(--minus); color: var(--fg); }
    .game-side { display: flex; flex-direction: column; align-self: start; }
    .game-main.split { display: grid; grid-template-columns: 170px 1fr; grid-template-areas: "h h" "d d" "m p" "m v" "m s" "m a"; column-gap: 24px; row-gap: 14px; align-content: start; }
    .split > h3 { grid-area: h; } .split > .game-dev { grid-area: d; } .split > .media { grid-area: m; }
    .split > p { grid-area: p; align-self: end; } .split > .verdict { grid-area: v; align-self: start; }
    .split > .stores { grid-area: s; } .split > .stores .st { flex: 0 1 auto; padding: 12px 16px; font-size: 11px; }
    .split > .card-actions { grid-area: a; display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
    .mini-link { font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; padding: 7px 12px; border: 1px solid var(--line-strong); text-decoration: none; color: var(--fg); background: none; cursor: pointer; transition: .12s; }
    .mini-link:hover { border-color: var(--accent); color: var(--accent); }
    .spec-title { padding: 14px 24px; font-family: var(--mono); font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); border-bottom: 1px solid var(--line); display: flex; justify-content: space-between; }
    .spec { display: grid; grid-template-columns: 1fr auto; gap: 14px; padding: 12px 24px; border-bottom: 1px solid var(--line); font-family: var(--mono); font-size: 12px; align-items: center; }
    .spec span:first-child { color: var(--muted); text-transform: uppercase; letter-spacing: .06em; font-size: 11px; }
    .spec span:last-child { text-align: right; font-weight: 500; }
    .ok { color: var(--accent); } .mid { color: var(--warn); } .bad { color: var(--minus); }
    .ok::before { content: "● "; } .mid::before { content: "◐ "; } .bad::before { content: "○ "; }
    .minus { margin: 18px 24px; padding: 14px 16px; border-left: 3px solid var(--minus); background: rgba(229,72,77,.06); font-size: 13.5px; line-height: 1.55; color: var(--soft); }
    .minus b { display: block; font-family: var(--mono); font-size: 11px; letter-spacing: .1em; color: var(--minus); margin-bottom: 4px; }
    .get { display: grid; grid-template-columns: 1fr 1fr; border-top: 1px solid var(--line); }
    .get a { padding: 16px 20px; font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; text-decoration: none; display: flex; justify-content: space-between; transition: .12s; }
    .get a:first-child { border-right: 1px solid var(--line); }
    .get a:hover { background: var(--accent); color: var(--accent-ink); }

    /* Pillar Hubs Banner */
    .hubs { display: grid; grid-template-columns: repeat(3, 1fr); border-top: 1px solid var(--line); }
    .hub-card { padding: 30px var(--pad); text-decoration: none; display: flex; flex-direction: column; gap: 10px; background: var(--surface); transition: background .15s; }
    .hub-card:not(:last-child) { border-right: 1px solid var(--line); }
    .hub-card:hover { background: var(--surface-2); }
    .hub-card h3 { font-size: 24px; font-weight: 900; letter-spacing: -.03em; text-transform: uppercase; }
    .hub-card p { font-size: 13.5px; color: var(--muted); line-height: 1.55; }
    .hub-card .go { font-family: var(--mono); font-size: 11px; color: var(--accent); letter-spacing: .08em; text-transform: uppercase; margin-top: 6px; }

    /* Vote */
    .vote { display: grid; grid-template-columns: 1fr auto; gap: 24px; align-items: center; padding: 34px var(--pad); border-top: 1px solid var(--line); background: var(--surface); }
    .vote h3 { font-size: clamp(26px, 3.4vw, 44px); font-weight: 900; letter-spacing: -.04em; text-transform: uppercase; line-height: 1; }
    .vote h3 em { font-style: normal; background: var(--accent); color: var(--accent-ink); padding: 0 .14em; }
    .vote-opts { display: flex; gap: 8px; flex-wrap: wrap; }
    .vote-opts button { font-family: var(--sans); font-weight: 700; font-size: 14px; padding: 12px 16px; border-radius: 99px; border: 1px solid var(--line-strong); background: #0B0F0D; color: var(--fg); cursor: pointer; transition: .12s; }
    .vote-opts button span { font-family: var(--mono); color: var(--accent); margin-right: 8px; font-weight: 500; }
    .vote-opts button:hover { border-color: var(--accent); }
    .vote-opts button.on { background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }
    .vote-opts button.on span { color: var(--accent-ink); }
    .vote-msg { grid-column: 1 / -1; font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); min-height: 16px; }
    .vote-msg a { color: var(--accent); }

    /* Fair-Play Index */
    .fp-grid { display: grid; grid-template-columns: repeat(5, 1fr); border-top: 1px solid var(--line); }
    .fp { padding: 24px 20px; border-right: 1px solid var(--line); display: flex; flex-direction: column; gap: 10px; }
    .fp:last-child { border-right: none; }
    .fp i { font-style: normal; font-family: var(--mono); font-size: 11px; color: var(--accent); letter-spacing: .08em; }
    .fp h4 { font-size: 17px; font-weight: 800; text-transform: uppercase; letter-spacing: -.01em; }
    .fp p { font-size: 13px; color: var(--muted); line-height: 1.55; }
    .grades { display: grid; grid-template-columns: repeat(4, 1fr); border-top: 1px solid var(--line); }
    .gr { padding: 18px 20px; border-right: 1px solid var(--line); display: flex; gap: 12px; align-items: flex-start; }
    .gr:last-child { border-right: none; }
    .gr .grade { flex: none; }
    .gr p { font-size: 12.5px; color: var(--muted); line-height: 1.5; }
    .pledges { display: grid; grid-template-columns: repeat(4, 1fr); border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
    .pledge { padding: 20px; border-right: 1px solid var(--line); font-size: 14px; font-weight: 700; line-height: 1.35; }
    .pledge:last-child { border-right: none; }
    .pledge span { display: block; font-family: var(--mono); font-size: 11px; font-weight: 500; color: var(--accent); letter-spacing: .1em; margin-bottom: 8px; }

    /* Studio */
    .studio { display: grid; grid-template-columns: 1.5fr 1fr; border-top: 1px solid var(--line); }
    .studio-main { padding: 36px var(--pad); border-right: 1px solid var(--line); display: flex; flex-direction: column; gap: 14px; }
    .studio-main h2, .studio-main h3 { font-size: clamp(30px, 3.6vw, 46px); font-weight: 900; letter-spacing: -.04em; line-height: .98; text-transform: uppercase; }
    .studio-main p { color: var(--soft); font-size: 15px; max-width: 520px; line-height: 1.6; }
    .cab-shots { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; max-width: 520px; margin: 6px 0; }
    .cab-shots img { width: 100%; border-radius: 10px; border: 1px solid var(--line-strong); height: auto; }
    .feat { display: flex; flex-wrap: wrap; gap: 6px; }
    .studio-side { display: flex; flex-direction: column; }
    .cta-btn { display: flex; justify-content: space-between; align-items: center; padding: 20px 24px; background: var(--accent); color: var(--accent-ink); text-decoration: none; font-family: var(--mono); font-size: 12px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; transition: .15s; margin-top: auto; }
    .cta-btn:hover { background: var(--fg); }
    .studio-main .cta-btn { display: none; }
    .lab { display: grid; grid-template-columns: auto 1fr auto; gap: 18px; align-items: center; padding: 20px var(--pad); border-top: 1px solid var(--line); background: repeating-linear-gradient(-45deg, transparent 0 12px, rgba(255,255,255,.018) 12px 24px); }
    .lab b { font-size: 20px; font-weight: 900; letter-spacing: -.02em; text-transform: uppercase; }
    .lab p { font-size: 13.5px; color: var(--muted); }

    /* Archive + Devs + FAQ */
    .two { display: grid; grid-template-columns: 1fr 1fr; border-top: 1px solid var(--line); }
    .two > div { padding: 32px var(--pad); }
    .two > div:first-child { border-right: 1px solid var(--line); }
    .two h3 { font-size: 26px; font-weight: 900; letter-spacing: -.03em; text-transform: uppercase; margin: 10px 0 14px; line-height: 1; }
    .issue { display: grid; grid-template-columns: auto 1fr auto; gap: 16px; align-items: center; padding: 14px 0; border-top: 1px solid var(--line); text-decoration: none; }
    .issue:last-child { border-bottom: 1px solid var(--line); }
    .issue .n { font-family: var(--mono); font-size: 12px; color: var(--accent); }
    .issue b { font-size: 15px; font-weight: 700; }
    .issue small { display: block; font-family: var(--mono); font-size: 11px; color: var(--muted); letter-spacing: .06em; text-transform: uppercase; margin-top: 2px; }
    .issue.soon { opacity: .55; }
    .gloss { display: grid; grid-template-columns: 120px 1fr; margin-top: 12px; }
    .gloss dt, .gloss dd { padding: 10px 0; border-top: 1px solid var(--line); font-size: 13.5px; }
    .gloss dt { font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--accent); padding-top: 12px; }
    .gloss dd { color: var(--muted); }
    .devs p { color: var(--soft); font-size: 14.5px; line-height: 1.6; margin-bottom: 14px; }
    .devs ul { list-style: none; margin-bottom: 20px; }
    .devs li { font-size: 13.5px; color: var(--muted); padding: 8px 0 8px 22px; border-top: 1px solid var(--line); position: relative; }
    .devs li::before { content: "→"; position: absolute; left: 0; color: var(--accent); }

    /* Subpage Review & FAQ */
    .crumb { padding: 14px var(--pad); border-bottom: 1px solid var(--line); font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); display: flex; gap: 8px; flex-wrap: wrap; }
    .crumb a { text-decoration: none; color: var(--soft); }
    .crumb a:hover { color: var(--accent); }
    .deep-body { padding: 30px var(--pad); border-top: 1px solid var(--line); display: grid; grid-template-columns: 1.3fr 1fr; gap: 36px; }
    .deep-body h2 { font-size: 22px; font-weight: 900; text-transform: uppercase; letter-spacing: -.02em; margin-bottom: 12px; }
    .deep-body p { color: var(--soft); font-size: 15px; line-height: 1.68; }
    .deep-body ul { margin: 10px 0 0 18px; color: var(--soft); font-size: 15px; line-height: 1.68; }
    .deep-body li + li { margin-top: 6px; }
    .faq-list { display: flex; flex-direction: column; gap: 12px; }
    .faq-item { border: 1px solid var(--line); background: var(--surface); padding: 16px 18px; }
    .faq-item h3 { font-size: 15px; font-weight: 700; margin-bottom: 6px; color: var(--fg); }
    .faq-item p { font-size: 13.5px; color: var(--muted); line-height: 1.55; }
    .related { display: grid; grid-template-columns: repeat(2, 1fr); border-top: 1px solid var(--line); }
    .related a { padding: 22px var(--pad); text-decoration: none; border-right: 1px solid var(--line); display: flex; justify-content: space-between; align-items: center; }
    .related a:nth-child(2n) { border-right: none; }
    .related a:nth-child(n+3) { border-top: 1px solid var(--line); }
    .related a:hover { background: var(--surface-2); }

    /* Channels & Footer */
    .channels { display: grid; grid-template-columns: repeat(4, 1fr); border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
    /* Latest videos */
    .vid-grid { display: grid; grid-template-columns: 1fr; border-top: 1px solid var(--line); }
    .vid { padding: 22px var(--pad); border-bottom: 1px solid var(--line); display: flex; flex-direction: column; gap: 12px; align-items: flex-start; }
    .vid video { display: block; width: 100%; max-width: 260px; max-height: 460px; aspect-ratio: 9 / 16; object-fit: cover; background: var(--surface); border: 1px solid var(--line-strong); }
    .vid-text { display: flex; flex-direction: column; gap: 10px; min-width: 0; width: 100%; }
    .vid h3 { font-size: 16px; font-weight: 700; letter-spacing: -.01em; line-height: 1.28; }
    .vid-games { list-style: none; display: flex; flex-direction: column; }
    .vid-games li { display: grid; grid-template-columns: 1fr auto; gap: 6px 12px; align-items: center; padding: 10px 0; border-top: 1px solid var(--line); }
    .vid-games b { display: block; font-size: 14px; font-weight: 700; line-height: 1.25; }
    .vid-games b a { text-decoration: none; border-bottom: 1px solid var(--line-strong); }
    .vid-games b a:hover { color: var(--accent); border-color: var(--accent); }
    .vid-games small { display: block; margin-top: 3px; color: var(--muted); font-size: 12px; line-height: 1.4; }
    .vid-games .stores { flex-direction: column; }
    .vid-links { font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
    .vid-links a { color: var(--soft); text-decoration: none; border-bottom: 1px solid var(--line-strong); }
    .vid-links a:hover { color: var(--accent); border-color: var(--accent); }
    @media (min-width: 760px) {
      .vid-grid { grid-template-columns: repeat(3, 1fr); }
      .vid { border-right: 1px solid var(--line); }
      .vid:nth-child(3n), .vid:last-child { border-right: none; }
    }
    .channel-link { display: flex; justify-content: space-between; align-items: center; padding: 20px var(--pad); border-right: 1px solid var(--line); text-decoration: none; font-family: var(--mono); font-size: 12px; letter-spacing: .08em; text-transform: uppercase; transition: .12s; }
    .channel-link:last-child { border-right: none; }
    .channel-link small { color: var(--muted); font-size: 11px; display: block; margin-top: 3px; }
    .channel-link:hover { background: var(--fg); color: var(--accent-ink); }
    .channel-link:hover small { color: #3a4540; }
    footer { padding: 22px var(--pad); display: grid; grid-template-columns: 1fr auto; gap: 14px; font-family: var(--mono); font-size: 11px; color: var(--muted); letter-spacing: .06em; text-transform: uppercase; line-height: 1.6; }
    footer p { max-width: 640px; }
    .foot-links { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; }
    .foot-links a { text-decoration: none; border-bottom: 1px solid var(--line-strong); }
    .foot-links a:hover { color: var(--accent); border-color: var(--accent); }

    @media (max-width: 980px) {
      .hero, .news-grid, .studio, .two, .hubs, .deep-body, .related { grid-template-columns: 1fr; }
      .hero-copy, .studio-main, .two > div:first-child, .hub-card:not(:last-child), .related a { border-right: none; border-bottom: 1px solid var(--line); }
      .related a:nth-child(n+3) { border-top: none; }
      .game { grid-template-columns: 72px 1fr; }
      .game-main { border-right: none; }
      .game-side { grid-column: 1 / -1; border-top: 1px solid var(--line); }
      .fp-grid, .grades, .pledges, .channels { grid-template-columns: repeat(2, 1fr); }
      .fp, .gr, .pledge, .channel-link { border-bottom: 1px solid var(--line); }
      .fp:nth-child(2n), .gr:nth-child(2n), .pledge:nth-child(2n), .channel-link:nth-child(2n) { border-right: none; }
      .fp:last-child { grid-column: 1 / -1; }
    }
    @media (max-width: 640px) {
      :root { --pad: 18px; }
      .mast-top { grid-template-columns: 1fr auto; }
      .mast-mid { display: none; }
      /* Phone hero: headline, two shortcuts, then the newest games as rows with their store button */
      .hero { display: flex; flex-direction: column; }
      .hero-copy { display: contents; }
      .hero-copy::after { display: none; }
      .hero-copy > div:first-child { padding: 18px var(--pad) 0; }
      .hero-copy > .btn-row { order: 1; padding: 14px var(--pad); flex-wrap: nowrap; gap: 8px; }
      .hero-copy > .btn-row .btn { flex: 1 1 0; justify-content: space-between; padding: 12px; font-size: 11px; letter-spacing: .04em; gap: 6px; white-space: nowrap; }
      .cover { order: 2; }
      .hero-sub { order: 3; padding: 18px var(--pad) 22px; font-size: 15px; max-width: none; border-top: 1px solid var(--line); }
      .hero h1 { font-size: min(6.85vw, 38px); margin-top: 8px; line-height: 1.04; }
      .hero .wide { display: none; }
      .cover { padding: 0; gap: 0; grid-template-columns: minmax(0, 1fr); border-top: 1px solid var(--line); }
      .cover-card { flex-direction: row; align-items: center; gap: 10px; border: 0; border-bottom: 1px solid var(--line); border-radius: 0; padding: 9px var(--pad); background: none; }
      .cover-game { flex-direction: row; align-items: center; gap: 12px; min-width: 0; }
      .cover-game img { width: 56px; height: 62px; aspect-ratio: auto; flex: none; }
      .cover-info { padding: 0; }
      .cover-info b { font-size: 15px; }
      .cover-card .stores { flex: none; flex-direction: column; }
      .cover-card .st, .vid-games .st { min-height: 44px; padding: 0 12px; }
      .cover-card .both .st, .vid-games .both .st { min-height: 32px; }
      .is-ios .cover-card .stores .st, .is-android .cover-card .stores .st, .is-ios .vid-games .stores .st, .is-android .vid-games .stores .st { min-height: 44px; }
      .cover-all { border: 0; padding: 16px; color: var(--accent); }
      .vid { display: grid; grid-template-columns: 108px minmax(0, 1fr); gap: 16px; align-items: start; padding: 18px var(--pad); }
      .vid-games li { grid-template-columns: minmax(0, 1fr); }
      .vid-games .stores { flex-direction: row; }
      .stores.big .st { flex: 1 1 0; min-height: 48px; }
      .game-main.split { grid-template-areas: "h h" "d d" "m p" "m v" "s s" "a a"; }
      .studio-main .cta-btn { display: flex; margin: 4px 0; }
      .studio-side .cta-btn { display: none; }
      .split > .stores .st { flex: 1 1 0; min-height: 46px; }
      .game-side .get.dup { display: none; }
      .cmp-table { min-width: 860px; }
      .cmp-table td, .cmp-table th { padding: 11px 12px; }
      .stats { grid-template-columns: repeat(2, 1fr); }
      .stat { border-bottom: 1px solid var(--line); }
      .stat:nth-child(2n) { border-right: none; }
      .sec-head { grid-template-columns: 1fr; padding-top: 34px; }
      .lead { grid-template-columns: 1fr; }
      .lead-box { display: none; }
      .search-input { margin-left: 0; width: 100%; }
      .game-main.split { grid-template-columns: 120px 1fr; column-gap: 16px; }
      .split > .media { width: 120px; }
      .stream { grid-template-columns: 1fr; }
      .stream .story:nth-child(odd) { border-right: none; }
      .story { grid-template-columns: 62px 1fr; }
      .story time { padding-left: 14px; }
      .game { grid-template-columns: 1fr; }
      .game-idx { border-right: none; border-bottom: 1px solid var(--line); padding: 14px var(--pad); display: flex; align-items: baseline; gap: 12px; }
      .game-idx b { font-size: 28px; margin: 0; }
      .game-main { padding: 22px var(--pad); }
      .spec { padding: 12px var(--pad); }
      .spec-title { padding: 14px var(--pad); }
      .minus { margin: 16px var(--pad); }
      .fp-grid, .grades, .pledges, .channels { grid-template-columns: 1fr; }
      .fp, .gr, .pledge, .channel-link { border-right: none !important; }
      .vote, .lab, footer { grid-template-columns: 1fr; }
    }
    @media (prefers-reduced-motion: reduce) {
      .ticker-track { animation: none; }
      .cover-card, .cover-card:hover { transition: none; }
      html { scroll-behavior: auto; }
    }
"""


def esc(val: str) -> str:
    return html.escape(str(val or ""), quote=True)


def date_parts(iso: str) -> tuple[str, str, str, str]:
    if not iso or iso == "unknown" or len(iso) < 10:
        return ("NEW", "--", "2026", "This week")
    parts = iso.split("-")
    mon = MONTHS[max(0, min(11, int(parts[1]) - 1))]
    return (mon, parts[2], parts[0], f"{mon} {parts[2]}")


def pretty_date(iso: str) -> str:
    """'2026-12-17' -> 'Dec 17, 2026' (human-readable, for visible 'Updated' lines)."""
    y, m, d = iso.split("-")
    return f"{MONTHS[int(m) - 1].capitalize()} {int(d)}, {y}"


def game_updated(g: dict) -> str:
    """Last real content/score change for a game; falls back to the test date (never the build date)."""
    return g.get("updated_date") or g["tested_date"]


def updated_stamp(iso: str) -> str:
    return f'Updated <time datetime="{esc(iso)}">{esc(pretty_date(iso))}</time>'


def newest_first(games: list[dict]) -> list[dict]:
    """Newest issue leads; inside an issue the higher PP Score leads (ties keep data order)."""
    return sorted(sorted(games, key=lambda g: -float(g["score"])), key=lambda g: g["issue"], reverse=True)


def newest_issue(games: list[dict]) -> list[dict]:
    ordered = newest_first(games)
    return [g for g in ordered if g["issue"] == ordered[0]["issue"]]


def short_price(g: dict) -> str:
    """Payment label for tight rows. The amount stays for games that cost money to finish."""
    label = g["price_label"]
    return label if label.startswith(("Paid", "Trial")) else label.split(" · ")[0]


def render_stores(slug: str, name: str, ios: bool, android: bool, extra_cls: str = "") -> str:
    """Store buttons through /go/ (that pageview is how store taps are counted)."""
    out = []
    if ios:
        out.append(f'<a class="st st-ios" href="{GO_PREFIX}go/{esc(slug)}-ios.html" target="_blank" rel="noopener" aria-label="Get {esc(name)} on App Store">App Store ↗</a>')
    if android:
        out.append(f'<a class="st st-android" href="{GO_PREFIX}go/{esc(slug)}-android.html" target="_blank" rel="noopener" aria-label="Get {esc(name)} on Google Play">Google Play ↗</a>')
    cls = " ".join(c for c in ("stores", "both" if len(out) == 2 else "", extra_cls) if c)
    return f'<div class="{cls}">{"".join(out)}</div>'


def video_games(v: dict, games: list[dict]) -> list[dict]:
    """Games shown in a video: a slug points at a review, a dict is a game without a review page."""
    by_slug = {g["slug"]: g for g in games}
    out = []
    for ref in v.get("games", []):
        if isinstance(ref, dict):
            out.append({**ref, "reviewed": False})
        else:
            g = by_slug[ref]  # a typo here should stop the build
            out.append({"slug": ref, "name": g["name"], "cost": g["price_label"], "ios_url": g["ios_url"], "android_url": g["android_url"], "reviewed": True})
    return out


def latest_videos(data: dict, limit: int = 6) -> list[dict]:
    return sorted(data.get("videos", []), key=lambda v: dt.datetime.fromisoformat(v["published"]), reverse=True)[:limit]


def render_video(v: dict, games: list[dict], site: dict) -> str:
    src, poster = f"media/reels/{v['file']}.mp4", f"media/reels/posters/{v['file']}.jpg"
    for path in (src, poster):
        if not (ROOT / path).exists():
            raise SystemExit(f"videos: {path} is missing (make_og.py draws a missing poster from the clip)")
    direct = [(n, v.get(k)) for n, k in (("YouTube", "youtube"), ("TikTok", "tiktok"), ("Instagram", "instagram")) if v.get(k)]
    if direct:
        lead, links = "Watch on", direct
    else:
        # No post links yet. "Out Dec 22" is true before and after the date, so the card cannot go stale.
        day = pretty_date(v["published"][:10]).split(",")[0]
        lead, links = f"Out {day} on", [("YouTube", site["youtube"]), ("TikTok", site["tiktok"]), ("Instagram", site["instagram"])]
    links_html = " · ".join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{n}</a>' for n, u in links)
    rows = []
    for g in video_games(v, games):
        name = f'<a href="games/{esc(g["slug"])}.html">{esc(g["name"])}</a>' if g["reviewed"] else esc(g["name"])
        note = "" if g["reviewed"] else " · not scored yet"
        rows.append(
            f'              <li><div><b>{name}</b><small>{esc(g["cost"])}{note}</small></div>'
            f'{render_stores(g["slug"], g["name"], bool(g.get("ios_url")), bool(g.get("android_url")))}</li>'
        )
    games_html = f"""
            <ul class="vid-games" aria-label="Games in this video">
{chr(10).join(rows)}
            </ul>""" if rows else ""
    return f"""        <article class="vid">
          <video controls muted preload="none" poster="{esc(poster)}" aria-label="{esc(v['title'])}"><source src="{esc(src)}" type="video/mp4"></video>
          <div class="vid-text">
            <h3>{esc(v['title'])}</h3>
            <div class="vid-links">{lead} {links_html}</div>{games_html}
          </div>
        </article>"""


def video_schema(v: dict, games: list[dict], site: dict) -> dict:
    names = ", ".join(g["name"] for g in video_games(v, games))
    out = {
        "@type": "VideoObject",
        "name": v["title"],
        "description": f"{v['title']}: {names}." if names else f"{v['title']}. A short video by PlayPocket.",
        "thumbnailUrl": f"{site['domain']}/media/reels/posters/{v['file']}.jpg",
        "contentUrl": f"{site['domain']}/media/reels/{v['file']}.mp4",
        "uploadDate": v["published"],
        "publisher": {"@id": f"{site['domain']}/#organization"},
    }
    same = [v[k] for k in ("youtube", "tiktok", "instagram") if v.get(k)]
    if same:
        out["sameAs"] = same
    return out


def own_store_url(o: dict, site: dict, store: str) -> str:
    return (o.get(f"{store}_url") or "").replace("{pt}", site["cabinet_pt"])


def load_news(fallback_news: list[dict]) -> tuple[list[dict], str]:
    if BRIEF_JSON.exists():
        try:
            brief = json.loads(BRIEF_JSON.read_text(encoding="utf-8"))
            raw = brief.get("items") or []
            if raw:
                out = []
                for it in raw[:7]:
                    hits = " ".join(it.get("pos_hits") or []).lower() + " " + (it.get("title") or "").lower()
                    if "apple arcade" in hits:
                        cat, label, cls = "arcade", "Apple Arcade", ""
                    elif any(k in hits for k in ("soft launch", "soft-launch", "pre-order", "pre-registration", "coming to")):
                        cat, label, cls = "soon", "Coming soon", "y"
                    elif it.get("launch_in_title") and it.get("ios_store"):
                        cat, label, cls = "launch", "Out now", "g"
                    else:
                        # business/industry story: no game launch in the headline or no store match
                        cat, label, cls = "news", "Industry news", ""
                    ios = it.get("ios_store")
                    badge = (
                        f"iOS: {ios['formatted_price']} · {ios['rating']}★"
                        if ios and ios.get("rating")
                        else (f"iOS: {ios['formatted_price']}" if ios else f"Radar {it.get('score', 50)}/100")
                    )
                    out.append({
                        "title": it["title"],
                        "summary": it.get("summary") or "Reported via our weekly mobile game radar.",
                        "source": it.get("source", "Radar"),
                        "link": it.get("link", "https://playpockethq.com/#news"),
                        "published": it.get("published", "unknown"),
                        "cat": cat,
                        "cat_label": label,
                        "cat_cls": cls,
                        "badge": badge,
                        "box_num": str(it.get("score", 70)),
                        "box_label": "Radar score",
                        "box_sub": brief.get("week", "Weekly"),
                    })
                return out, f"Auto-synced by PlayPocket Radar ({brief.get('week', 'Live')}) · News is reported, tested picks live in the Radar ↑"
        except Exception:
            pass
    return fallback_news, "News is reported, not tested · Tested picks live in the Radar ↑"


GO_PREFIX = "/"
HOME_OG = "media/og/home.jpg"  # made by make_og.py


def build_go_page(site: dict, g: dict, store: str) -> str:
    """Outbound store redirect: counted as a pageview (/go/<slug>-<store>.html) by Cloudflare Web Analytics."""
    url = g["ios_url"] if store == "ios" else g["android_url"]
    label = "App Store" if store == "ios" else "Google Play"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="robots" content="noindex, nofollow" />
  <title>Opening {esc(g['name'])} on {label} · PlayPocket</title>
  <meta http-equiv="refresh" content="2;url={esc(url)}" />
{analytics_snippet(site)}
  <style>body{{background:#070b09;color:#e8f5ec;font:16px system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;margin:0}}a{{color:#3ddc84}}</style>
</head>
<body>
  <p>Opening <b>{esc(g['name'])}</b> on {label}… <a href="{esc(url)}" rel="noopener">Tap here if nothing happens</a>.</p>
  <script>setTimeout(function(){{location.replace({json.dumps(url)});}},450);</script>
</body>
</html>
"""


def analytics_snippet(site: dict) -> str:
    token = (site.get("analytics_cf_token") or "").strip()
    if not token:
        return "  <!-- Optional free privacy-first analytics: paste Cloudflare Web Analytics token in data/games.json -->"
    return (
        f'  <script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
        f'data-cf-beacon=\'{{"token": "{esc(token)}"}}\'></script>'
    )


def render_head(site: dict, title: str, desc: str, canonical: str, ld_json: dict, prefix: str = "", og_path: str = "media/og-vol01.jpg") -> str:
    og_img = f"{site['domain']}/{og_path}"
    og_w, og_h = ("1200", "630") if og_path.startswith("media/og/") else ("1080", "1350")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
  <link rel="canonical" href="{esc(canonical)}" />
  <meta name="theme-color" content="#080A09" />

  <meta property="og:site_name" content="PlayPocket" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:image" content="{esc(og_img)}" />
  <meta property="og:image:width" content="{og_w}" />
  <meta property="og:image:height" content="{og_h}" />
  <meta property="og:image:alt" content="{esc(title)}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(desc)}" />
  <meta name="twitter:image" content="{esc(og_img)}" />

  <link rel="alternate" type="application/rss+xml" title="PlayPocket RSS Feed" href="{site['domain']}/feed.xml" />
  <link rel="alternate" type="text/plain" title="PlayPocket LLMs Index" href="{site['domain']}/llms.txt" />
  <link rel="icon" href="{FAVICON_URI}" />

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=Inter:wght@400;600;700;900&display=swap" rel="stylesheet">

  <script type="application/ld+json">
{json.dumps(ld_json, ensure_ascii=False, indent=2)}
  </script>
{analytics_snippet(site)}
  <script>/* show the store that matches the phone */(function(u,c){{if(/iPhone|iPod|iPad/.test(u))c.add('is-ios');else if(/Android/.test(u))c.add('is-android');}})(navigator.userAgent,document.documentElement.classList);</script>
  <style>{COMMON_CSS}  </style>
</head>"""


def render_masthead(site: dict, prefix: str = "", active: str = "") -> str:
    # On the homepage these are anchors; everywhere else they must lead back to it.
    base = "" if active == "home" else (prefix or "./")
    home = base or "#top"
    news_href, radar_href, fp_href = f"{base}#news", f"{base}#radar", f"{base}#fairplay"
    return f"""  <header class="masthead">
    <div class="mast-top">
      <a class="brand" href="{home}" aria-label="PlayPocket home">
        {LOGO_SVG}
        <span class="brand-name">PLAYPOCKET <b>//</b> HQ</span>
      </a>
      <div class="mast-mid">Best offline &amp; fair-play mobile games</div>
      <div class="mast-right"><a href="{esc(site['instagram'])}" target="_blank" rel="noopener">Follow ↗</a></div>
    </div>
    <nav class="nav" aria-label="Sections">
      <a href="{radar_href}"><span>01</span>Radar</a>
      <a href="{prefix}game-finder.html" class="{'on' if active == 'finder' else ''}"><span>02</span>Finder</a>
      <a href="{prefix}offline-games.html" class="{'on' if active == 'offline' else ''}"><span>03</span>Offline</a>
      <a href="{prefix}no-pay-to-win.html" class="{'on' if active == 'nop2w' else ''}"><span>04</span>No P2W</a>
      <a href="{news_href}"><span>05</span>News</a>
      <a href="{fp_href}"><span>06</span>Fair-Play</a>
      <a href="{prefix}our-games.html" class="{'on' if active == 'own' else ''}"><span>07</span>Our Games</a>
    </nav>
  </header>"""


def render_footer(site: dict, prefix: str = "") -> str:
    return f"""    <div class="strip"><span><b>Newsletter</b> // PlayPocket Weekly</span><span>One email every Friday</span></div>
    <nav class="channels" aria-label="Newsletter">
      <a class="channel-link" href="https://playpocketweekly.beehiiv.com/subscribe?utm_source=playpockethq&amp;utm_medium=site&amp;utm_campaign=footer" target="_blank" rel="noopener"><span>Get 3 games that actually work offline<small>Tested in airplane mode, honest minus included. No spam, unsubscribe anytime.</small></span><span>Subscribe ↗</span></a>
    </nav>
    <div class="strip"><span><b>Channels</b> // @playpockethq</span><span>New hand-tested picks every week</span></div>
    <nav class="channels" aria-label="Social channels">
      <a class="channel-link" href="{esc(site['instagram'])}" target="_blank" rel="noopener"><span>Instagram<small>Carousels &amp; Reels</small></span><span>↗</span></a>
      <a class="channel-link" href="{esc(site['youtube'])}" target="_blank" rel="noopener"><span>YouTube<small>Shorts &amp; gameplay</small></span><span>↗</span></a>
      <a class="channel-link" href="{esc(site['tiktok'])}" target="_blank" rel="noopener"><span>TikTok<small>Short radar</small></span><span>↗</span></a>
      <a class="channel-link" href="{prefix}feed.xml"><span>RSS Feed<small>Auto-updates</small></span><span>↗</span></a>
    </nav>
  </main>

  <footer>
    <p>© 2026 PlayPocket HQ · Independent mobile game news &amp; curation by an indie studio. Game names, art and footage belong to their owners and appear for review purposes. Prices are US store prices at time of writing and may differ in your region.</p>
    <div class="foot-links">
      <a href="{prefix}game-finder.html">Game Finder</a>
      <a href="{prefix}offline-games.html">Offline Games</a>
      <a href="{prefix}no-pay-to-win.html">No P2W</a>
      <a href="{prefix}how-we-test.html">How We Test</a>
      <a href="{prefix}our-games.html">Our Games</a>
      <a href="{prefix}llms.txt">llms.txt</a>
      <a href="{prefix}sitemap.xml">sitemap.xml</a>
      <a href="{prefix}feed.xml">RSS</a>
    </div>
  </footer>
</div>"""


def render_game_card(g: dict, site: dict, prefix: str = "", link_to_review: bool = True) -> str:
    media_src = f"{prefix}{g['media_src']}"
    if g["media_type"] == "video":
        poster = f"{prefix}{g['poster_src']}"
        media_html = (
            f'<video src="{esc(media_src)}" poster="{esc(poster)}" muted loop playsinline '
            f'preload="none" aria-label="{esc(g["alt"])}"></video>'
        )
    else:
        media_html = (
            f'<img src="{esc(media_src)}" alt="{esc(g["alt"])}" width="464" height="660" '
            f'loading="lazy" decoding="async" />'
        )

    review_href = f"{prefix}games/{g['slug']}.html"
    review_full = f"{site['domain']}/games/{g['slug']}.html"
    title_html = f'<a href="{review_href}">{esc(g["name"])}</a>' if link_to_review else esc(g["name"])
    review_btn = f'<a class="mini-link" href="{review_href}">Full Fair-Play review &amp; FAQ →</a>' if link_to_review else ""
    tags_str = " ".join(g["tags"])
    # Review pages carry the big store buttons in their header instead.
    stores = render_stores(g["slug"], g["name"], True, True) if link_to_review else ""

    return f"""      <article class="game" id="g-{esc(g['slug'])}" data-tags="{esc(tags_str)}" data-name="{esc(g['name'].lower())} {esc(g['genre'].lower())}">
        <div class="game-idx">No.<b>{esc(g['number'])}</b></div>
        <div class="game-main split">
          <h3>{title_html}</h3>
          <div class="game-dev">{esc(g['dev'])} · {esc(g['genre'])}</div>
          <div class="media port"><span class="media-label">Our capture</span>
            {media_html}
          </div>
          <p>{esc(g['summary'])}</p>
          <div class="verdict"><span class="score">{esc(g['score'])}<small>/5 PP score</small></span><span class="grade {esc(g['grade_class'])}">{esc(g['grade'])}</span></div>
          {stores}
          <div class="card-actions">
            {review_btn}
            <button type="button" class="mini-link share-btn" data-title="{esc(g['name'])} — PlayPocket Fair-Play Check" data-url="{esc(review_full)}">Share pick ↗</button>
          </div>
        </div>
        <aside class="game-side">
          <div class="spec-title"><span>Fair-Play check</span><span>{esc(g['fairplay_score'])}</span></div>
          <div class="spec"><span>Price</span><span class="{esc(g['price_status'])}">{esc(g['price_label'])}</span></div>
          <div class="spec"><span>Ads</span><span class="{esc(g['ads_status'])}">{esc(g['ads_label'])}</span></div>
          <div class="spec"><span>Energy / timers</span><span class="{esc(g['timers_status'])}">{esc(g['timers_label'])}</span></div>
          <div class="spec"><span>Offline</span><span class="{esc(g['offline_status'])}">{esc(g['offline_label'])}</span></div>
          <div class="spec"><span>Pay-to-win risk</span><span class="{esc(g['p2w_status'])}">{esc(g['p2w_label'])}</span></div>
          <div class="minus"><b>HONEST MINUS</b>{esc(g['honest_minus'])}</div>
          <div class="get{' dup' if stores else ''}">
            <a href="{GO_PREFIX}go/{esc(g['slug'])}-ios.html" target="_blank" rel="noopener" aria-label="Get {esc(g['name'])} on App Store">App Store <span>↗</span></a>
            <a href="{GO_PREFIX}go/{esc(g['slug'])}-android.html" target="_blank" rel="noopener" aria-label="Get {esc(g['name'])} on Google Play">Google Play <span>↗</span></a>
          </div>
        </aside>
      </article>"""


def render_comparison_table(games: list[dict], prefix: str = "") -> str:
    rows = []
    for g in games:
        rows.append(
            f'          <tr>'
            f'<td><a class="glink" href="{prefix}games/{g["slug"]}.html">{esc(g["name"])}</a></td>'
            f'<td>{esc(g["genre"])}</td>'
            f'<td><span class="{esc(g["price_status"])}">{esc(g["price_label"])}</span></td>'
            f'<td><span class="{esc(g["offline_status"])}">{esc(g["offline_label"])}</span></td>'
            f'<td><span class="{esc(g["ads_status"])}">{esc(g["ads_label"])}</span></td>'
            f'<td><strong>{esc(g["score"])}/5</strong></td>'
            f'<td><span class="grade {esc(g["grade_class"])}">{esc(g["grade"])}</span></td>'
            f'</tr>'
        )
    return (
        '      <div class="cmp-wrap" aria-label="Quick Fair-Play comparison">\n'
        '        <table class="cmp-table">\n'
        '          <thead><tr><th>Game</th><th>Genre</th><th>Real Cost</th><th>Offline</th><th>Forced Ads</th><th>PP Score</th><th>Fair-Play</th></tr></thead>\n'
        '          <tbody>\n' + "\n".join(rows) + '\n          </tbody>\n'
        '        </table>\n'
        '      </div>'
    )


def videogame_schema(g: dict, site: dict) -> dict:
    return {
        "@type": ["VideoGame", "MobileApplication"],
        "@id": f"{site['domain']}/games/{g['slug']}.html#game",
        "name": g["name"],
        "url": f"{site['domain']}/games/{g['slug']}.html",
        "operatingSystem": ", ".join(g["platforms"]),
        "applicationCategory": "GameApplication",
        "genre": g["genre"],
        "sameAs": [g["ios_url"], g["android_url"]],
        "image": f"{site['domain']}/{g['cover_src']}",
        "offers": {
            "@type": "Offer",
            "price": g["price_usd"],
            "priceCurrency": "USD",
        },
        "review": {
            "@type": "Review",
            "author": {
                "@type": "Organization",
                "@id": f"{site['domain']}/#organization",
                "name": site["name"],
                "url": f"{site['domain']}/",
            },
            "datePublished": g["tested_date"],
            "dateModified": game_updated(g),
            "reviewRating": {
                "@type": "Rating",
                "ratingValue": g["score"],
                "bestRating": "5",
                "worstRating": "1",
            },
            "reviewBody": g["summary"],
        },
    }


SHARED_JS = r"""
<script>
  // Duplicate ticker seamlessly
  (function () {
    var t = document.getElementById('tickerTrack');
    if (t && !t.dataset.duped) { t.innerHTML += t.innerHTML; t.dataset.duped = '1'; }
  })();

  // News filter chips
  (function () {
    var chips = document.querySelectorAll('#news .chip');
    var items = document.querySelectorAll('#news [data-cat]');
    chips.forEach(function (c) {
      c.addEventListener('click', function () {
        chips.forEach(function (x) { x.classList.remove('on'); });
        c.classList.add('on');
        var f = c.dataset.f;
        items.forEach(function (it) { it.hidden = !(f === 'all' || it.dataset.cat === f); });
      });
    });
  })();

  // Interactive Radar Database filter & instant search
  (function () {
    var rChips = document.querySelectorAll('#radarFilters .chip');
    var search = document.getElementById('radarSearch');
    var cards = document.querySelectorAll('#radar .game');
    if (!cards.length) return;
    var activeTag = 'all';
    function run() {
      var q = search ? search.value.trim().toLowerCase() : '';
      cards.forEach(function (el) {
        var tags = (el.dataset.tags || '').split(' ');
        var name = el.dataset.name || '';
        var tagOk = (activeTag === 'all' || tags.indexOf(activeTag) !== -1);
        var qOk = (!q || name.indexOf(q) !== -1 || tags.join(' ').indexOf(q) !== -1);
        el.hidden = !(tagOk && qOk);
      });
    }
    rChips.forEach(function (c) {
      c.addEventListener('click', function () {
        rChips.forEach(function (x) { x.classList.remove('on'); });
        c.classList.add('on');
        activeTag = c.dataset.rf;
        run();
      });
    });
    if (search) search.addEventListener('input', run);
  })();

  // Mobile-native share buttons
  (function () {
    document.querySelectorAll('.share-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var url = btn.dataset.url || window.location.href;
        var title = btn.dataset.title || document.title;
        if (navigator.share) {
          navigator.share({ title: title, url: url }).catch(function () {});
        } else if (navigator.clipboard) {
          navigator.clipboard.writeText(url).then(function () {
            var old = btn.textContent;
            btn.textContent = 'Link copied ✓';
            setTimeout(function () { btn.textContent = old; }, 1600);
          });
        }
      });
    });
  })();

  // Play clips only while on screen
  (function () {
    var vids = document.querySelectorAll('.media video');
    if (!vids.length) return;
    if (!('IntersectionObserver' in window)) { vids.forEach(function (v) { v.play().catch(function(){}); }); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) e.target.play().catch(function(){}); else e.target.pause();
      });
    }, { threshold: 0.35 });
    vids.forEach(function (v) { io.observe(v); });
  })();

  // "Which one first?" pick
  (function () {
    var btns = document.querySelectorAll('.vote-opts button');
    var msg = document.getElementById('voteMsg');
    if (!btns.length || !msg) return;
    function show(btn) {
      btns.forEach(function (b) { b.classList.toggle('on', b === btn); });
      function link(store, label) { return '<a href="/go/' + btn.dataset.v + '-' + store + '.html" target="_blank" rel="noopener">' + label + ' ↗</a>'; }
      msg.innerHTML = 'You picked ' + btn.dataset.name + ' · ' + link('ios', 'App Store') + ' · ' + link('android', 'Google Play');
    }
    var saved = null;
    try { saved = localStorage.getItem('pp_pick'); } catch (e) {}
    btns.forEach(function (b) {
      if (saved && b.dataset.v === saved) show(b);
      b.addEventListener('click', function () {
        show(b);
        try { localStorage.setItem('pp_pick', b.dataset.v); } catch (e) {}
      });
    });
  })();
</script>
"""


def render_own_game(o: dict, site: dict, tag: str = "h2", heading_id: str = "") -> str:
    """One of our own games. Always labeled as ours, never carries a PP Score or Fair-Play grade."""
    shots = "\n".join(
        f'            <img src="{esc(src)}" alt="{esc(alt)}" width="360" height="640" loading="lazy" decoding="async" />'
        for src, alt in o["images"]
    )
    feats = "".join(f'<span class="tag{" g" if i == 0 else ""}">{esc(x)}</span>' for i, x in enumerate(o["tags"]))
    btns = "\n".join(
        f'          <a class="cta-btn" href="{esc(own_store_url(o, site, store))}" target="_blank" rel="noopener"><span>Download on {label}</span><span>↗</span></a>'
        for store, label in (("ios", "App Store"), ("android", "Google Play")) if o.get(f"{store}_url")
    )
    stores = " &amp; ".join(label for store, label in (("ios", "App Store"), ("android", "Google Play")) if o.get(f"{store}_url"))
    hid = f' id="{heading_id}"' if heading_id else ""
    return f"""      <div class="studio">
        <div class="studio-main">
          <div class="kicker">Ad · Our own studio's release</div>
          <{tag}{hid}>{esc(o['name']).replace(': ', ':<br>', 1)}</{tag}>
          <p>{esc(o['text'])}</p>
{btns}
          <div class="cab-shots">
{shots}
          </div>
          <div class="feat">{feats}</div>
        </div>
        <div class="studio-side">
          <div class="spec"><span>Platform</span><span>{esc(', '.join(o['platforms']))} · {stores}</span></div>
          <div class="spec"><span>Genre</span><span>{esc(o['genre'])}</span></div>
          <div class="spec"><span>Price</span><span>{esc(o['price'])}</span></div>
          <div class="spec"><span>Made by</span><span>The PlayPocket team</span></div>
          <div class="spec"><span>Rated by us?</span><span class="mid">Never — conflict of interest</span></div>
{btns}
        </div>
      </div>"""


def build_our_games_page(data: dict) -> str:
    site, own = data["site"], data["own_games"]
    for o in own:
        if not (o.get("ios_url") or o.get("android_url")):
            raise SystemExit(f"own_games: {o['name']} has no store link. Only released games go on this page.")
    canonical = f"{site['domain']}/our-games.html"
    title = "Our Games: Mobile Games Made by the PlayPocket Team"
    names = ", ".join(o["name"] for o in own)
    desc = f"Games made by us, the studio behind PlayPocket: {names}. Labeled as our own, never scored or reviewed by us."
    ld_json = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "PlayPocket", "item": f"{site['domain']}/"},
                    {"@type": "ListItem", "position": 2, "name": "Our Games", "item": canonical},
                ],
            },
            {
                "@type": "CollectionPage",
                "@id": f"{canonical}#webpage",
                "url": canonical,
                "name": title,
                "description": desc,
                "dateModified": max(o["updated"] for o in own),
                "isPartOf": {"@id": f"{site['domain']}/#website"},
            },
            *[
                {
                    # No review and no rating on purpose: we do not score our own games.
                    "@type": "VideoGame",
                    "@id": f"{canonical}#{o['slug']}",
                    "name": o["name"],
                    "description": o["text"],
                    "genre": o["genre"],
                    "operatingSystem": ", ".join(o["platforms"]),
                    "gamePlatform": o["platforms"],
                    "datePublished": o["released"],
                    "image": [f"{site['domain']}/{src}" for src, _ in o["images"]],
                    "sameAs": [u.split("?")[0] for u in (own_store_url(o, site, "ios"), own_store_url(o, site, "android")) if u],
                    "author": {"@type": "Organization", "@id": f"{site['domain']}/#organization", "name": site["name"], "url": f"{site['domain']}/"},
                }
                for o in own
            ],
        ],
    }
    head = render_head(site, title, desc, canonical, ld_json, og_path=HOME_OG if (ROOT / HOME_OG).exists() else "media/og-vol01.jpg")
    blocks = "\n".join(f'    <section id="{esc(o["slug"])}">\n{render_own_game(o, site)}\n    </section>' for o in own)
    return f"""{head}
<body>
<div class="frame">
{render_masthead(site, active="own")}
  <main>
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="./">Home</a> <span>/</span> <span>Our Games</span>
    </nav>
    <div class="sec-head">
      <h1>Games<br>made by us</h1>
      <p>We make games too. These are ours, so this page is an ad and not a review: no PP Score, no Fair-Play grade. <a href="how-we-test.html" style="color:var(--accent)">Why we never score our own games</a></p>
    </div>
{blocks}
    <div class="strip"><span><b>Looking for a review?</b> // Games by other studios, scored by us</span><a href="./#radar" style="text-decoration:none;color:var(--accent)">Radar picks →</a></div>
{render_footer(site)}
{SHARED_JS}
</body>
</html>
"""


def related_games(g: dict, games: list[dict], n: int = 4) -> list[dict]:
    """Closest games by shared tags, so review pages link to each other instead of all to the same two."""
    tags = set(g["tags"])
    others = [x for x in newest_first(games) if x["slug"] != g["slug"]]
    return sorted(others, key=lambda x: (-len(tags & set(x["tags"])), -float(x["score"])))[:n]


def game_description(g: dict) -> str:
    """Meta description: score, what it costs and the honest minus, kept near 160 characters."""
    price, minus = short_price(g), g["honest_minus"]
    first = minus[: minus.find(". ") + 1] or minus
    options = (
        f"{g['name']} review: {g['score']}/5 PP Score on iOS & Android. {price}. Honest minus: {minus}",
        f"{g['name']} review: {g['score']}/5 PP Score on iOS & Android. {price}. Honest minus: {first}",
        f"{g['name']} review: {g['score']}/5 PP Score. {price}. {first}",
    )
    return next((o for o in options if len(o) <= 160), options[-1])


def build_homepage(data: dict, news: list[dict], news_foot: str, today_iso: str) -> str:
    site = data["site"]
    games = newest_first(data["games"])
    fresh = newest_issue(games)
    issue_vol, issue_date = fresh[0]["issue"], pretty_date(max(g["tested_date"] for g in fresh))
    videos = latest_videos(data)

    ld_json = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{site['domain']}/#organization",
                "name": site["name"],
                "url": f"{site['domain']}/",
                "description": "Independent mobile game curation and news publication testing iOS and Android games for offline play, ad load, energy timers and pay-to-win mechanics.",
                "sameAs": [site["instagram"], site["youtube"], site["tiktok"]],
            },
            {
                "@type": "WebSite",
                "@id": f"{site['domain']}/#website",
                "name": site["name"],
                "url": f"{site['domain']}/",
                "publisher": {"@id": f"{site['domain']}/#organization"},
                "inLanguage": "en-US",
            },
            {
                "@type": "CollectionPage",
                "@id": f"{site['domain']}/#webpage",
                "url": f"{site['domain']}/",
                "name": "PlayPocket — Best Offline & No Pay-to-Win Mobile Games (2026)",
                "datePublished": min(g["tested_date"] for g in games),
                "dateModified": today_iso,
                "isPartOf": {"@id": f"{site['domain']}/#website"},
                "mainEntity": {"@id": f"{site['domain']}/#radar"},
            },
            {
                "@type": "ItemList",
                "@id": f"{site['domain']}/#radar",
                "name": f"PlayPocket Radar {issue_vol} — Hand-Tested Mobile Games ({site['hero_year']})",
                "numberOfItems": len(games),
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": idx,
                        "url": f"{site['domain']}/games/{g['slug']}.html",
                        "item": videogame_schema(g, site),
                    }
                    for idx, g in enumerate(games, 1)
                ],
            },
            *[video_schema(v, games, site) for v in videos],
        ],
    }

    head = render_head(
        site,
        title="PlayPocket — Best Offline & No Pay-to-Win Mobile Games (2026) · News & Fair-Play Reviews",
        desc="Hand-tested offline and no pay-to-win mobile games for iOS & Android in 2026, plus weekly mobile game news and free deals. Every game gets a 5-point Fair-Play check.",
        canonical=f"{site['domain']}/",
        ld_json=ld_json,
        og_path=HOME_OG if (ROOT / HOME_OG).exists() else "media/og-vol01.jpg",
    )

    ticker_links = [f'<a href="#radar">Radar {esc(issue_vol)} — {len(games)} mobile games we played, scored honestly</a>']
    ticker_links += [f'<a href="#news">{esc(n["title"])}</a>' for n in news[:4]]

    cover_cards = []
    for i, g in enumerate(fresh[:6]):
        thumb = f"media/thumb/{g['slug']}.webp"  # made by make_og.py
        srcset = f' srcset="{thumb} 232w, {esc(g["cover_src"])} 464w" sizes="(max-width: 640px) 56px, 170px"' if (ROOT / thumb).exists() else ""
        loading = 'loading="eager" fetchpriority="high"' if i < 3 else 'loading="lazy" decoding="async"'
        cover_cards.append(
            f'        <div class="cover-card">\n'
            f'          <a class="cover-game" href="games/{esc(g["slug"])}.html">\n'
            f'            <img src="{esc(g["cover_src"])}"{srcset} alt="{esc(g["alt"])}" width="464" height="660" {loading} />\n'
            f'            <span class="cover-info"><b>{esc(g["name"])}</b><small><i>{esc(g["score"])}/5</i> · {esc(short_price(g))}</small></span>\n'
            f'          </a>\n'
            f'          {render_stores(g["slug"], g["name"], True, True)}\n'
            f'        </div>'
        )

    lead = news[0]
    ld_mon, ld_day, ld_yr, ld_short = date_parts(lead["published"])
    stream_items = []
    for n in news[1:7]:
        mon, day, yr, _ = date_parts(n["published"])
        stream_items.append(
            f'          <li class="story" data-cat="{esc(n["cat"])}">\n'
            f'            <time>{esc(mon)}<br>{esc(day)}<small>{esc(yr)}</small></time>\n'
            f'            <div class="story-body">\n'
            f'              <h4>{esc(n["title"])}</h4>\n'
            f'              <p>{esc(n["summary"])}</p>\n'
            f'              <div class="meta-row"><span class="tag {esc(n["cat_cls"])}">{esc(n["cat_label"])}</span><span class="tag">{esc(n["badge"])}</span><a class="src" href="{esc(n["link"])}" target="_blank" rel="noopener">{esc(n["source"])} ↗</a></div>\n'
            f'            </div>\n'
            f'          </li>'
        )

    radar_cards = "\n".join(render_game_card(g, site, prefix="", link_to_review=True) for g in games)
    vote_btns = "\n".join(
        f'          <button type="button" data-v="{esc(g["slug"])}" data-name="{esc(g["name"])}"><span>{esc(g["number"])}</span>{esc(g["name"])}</button>'
        for g in games[:3]
    )
    offline_count = sum(1 for g in games if "offline" in g["tags"])
    nop2w_count = sum(1 for g in games if "no-p2w" in g["tags"])

    issue_rows = []
    for vol in sorted({g["issue"] for g in games}, reverse=True):
        batch = [g for g in games if g["issue"] == vol]
        issue_rows.append(
            f'        <a class="issue" href="#g-{esc(batch[0]["slug"])}"><span class="n">{esc(vol.replace(" ", "").upper())}</span>'
            f'<div><b>{len(batch)} mobile games we played</b><small>{esc(pretty_date(max(g["tested_date"] for g in batch)))} · {esc(" · ".join(g["name"] for g in batch))}</small></div><span>→</span></a>'
        )
    own = data["own_games"][0]  # newest own game leads the studio block; the full list is on our-games.html

    return f"""{head}
<body>
<div class="frame">
  <div class="ticker" aria-label="Latest headlines">
    <div class="ticker-label"><i></i>LIVE</div>
    <div style="overflow:hidden;flex:1">
      <div class="ticker-track" id="tickerTrack">
        {"".join(ticker_links)}
      </div>
    </div>
  </div>

{render_masthead(site, active="home")}

  <main id="top">
    <section class="hero">
      <div class="hero-copy">
        <div>
          <div class="kicker"><span>Radar {esc(issue_vol)} · {esc(issue_date)}<span class="wide"> · iOS &amp; Android</span></span></div>
          <h1>{esc(site['hero_title'])} <span class="year">[ {esc(site['hero_year'])} ]</span></h1>
        </div>
        <p class="hero-sub">Hand-tested offline and indie mobile games, scored honestly. <b>Every game is checked for real price, ads, timers and offline play.</b></p>
        <div class="btn-row">
          <a class="btn primary" href="game-finder.html">Game Finder <span>→</span></a>
          <a class="btn" href="#videos">From our videos <span>↓</span></a>
        </div>
      </div>
      <div class="cover" aria-label="Featured games">
{chr(10).join(cover_cards)}
        <a class="cover-all" href="#radar">All {len(games)} games we played ↓</a>
      </div>
    </section>

    <section id="videos" aria-labelledby="videos-h">
      <div class="sec-head">
        <h2 id="videos-h">Latest<br>videos</h2>
        <p>Short, honest looks at what mobile games really cost. Every game in the clip is linked to its store.</p>
      </div>
      <div class="vid-grid">
{chr(10).join(render_video(v, games, site) for v in videos)}
      </div>
    </section>

    <div class="stats">
      <div class="stat"><b>{len(games):02d}</b><span>Games tested &amp; indexed</span></div>
      <div class="stat"><b class="acc">00</b><span>Paid scores. Ever.</span></div>
      <div class="stat"><b>05</b><span>Fair-Play checks per game</span></div>
      <div class="stat"><b>100%</b><span>Own games labeled</span></div>
    </div>

    <section id="radar" aria-labelledby="radar-h">
      <div class="strip"><span><b>Radar</b> // {esc(issue_vol)} · Fair-Play Mobile Game Database</span><span class="acc">We play before we post</span></div>
      <div class="sec-head">
        <h2 id="radar-h">Tested<br>Radar Picks</h2>
        <p>Compare real unlock prices, offline support and ad load at a glance, or open any game's dedicated Fair-Play review page.</p>
      </div>

{render_comparison_table(games)}

      <div class="filters" id="radarFilters" style="padding-top:20px" role="group" aria-label="Filter tested games">
        <button class="chip on" data-rf="all">All ({len(games)})</button>
        <button class="chip" data-rf="offline">Offline ({offline_count})</button>
        <button class="chip" data-rf="no-p2w">No Pay-to-Win ({nop2w_count})</button>
        <button class="chip" data-rf="no-ads">Zero Ads</button>
        <button class="chip" data-rf="free">Free</button>
        <input class="search-input" id="radarSearch" type="search" placeholder="Search tested games..." aria-label="Search tested games" />
      </div>

{radar_cards}

      <div class="vote">
        <h3>Which one <em>first?</em></h3>
        <div class="vote-opts" role="group" aria-label="Pick a game">
{vote_btns}
        </div>
        <div class="vote-msg" id="voteMsg" aria-live="polite">Tap your pick to get its store links.</div>
      </div>

      <div class="hubs" aria-label="Browse curated hubs">
        <a class="hub-card" href="game-finder.html">
          <div class="kicker">Game Finder · 5 questions</div>
          <h3>Not sure what to play?</h3>
          <p>Answer five quick questions and get up to three games we played, each with its price label, honest minus and store link.</p>
          <span class="go">Find my game →</span>
        </a>
        <a class="hub-card" href="offline-games.html">
          <div class="kicker">Curated Hub · Airplane Mode Verified</div>
          <h3>Best Offline Mobile Games ({esc(site['hero_year'])})</h3>
          <p>Every iOS and Android game we have personally tested in airplane mode—playable on flights, commutes and dead zones.</p>
          <span class="go">Explore {offline_count} offline picks →</span>
        </a>
        <a class="hub-card" href="no-pay-to-win.html">
          <div class="kicker">Curated Hub · Clean 5/5 Standard</div>
          <h3>No Pay-to-Win Mobile Games ({esc(site['hero_year'])})</h3>
          <p>Zero energy timers, zero wallet walls, zero forced ads between rounds. Pay once or play free with honest terms.</p>
          <span class="go">Explore {nop2w_count} clean picks →</span>
        </a>
      </div>
    </section>

    <section id="news" aria-labelledby="news-h">
      <div class="sec-head">
        <h2 id="news-h">Pocket<br>News</h2>
        <p>Weekly mobile game releases, PC-to-mobile ports, Apple Arcade drops and free deals. Pre-rendered statically every week with original source links.</p>
      </div>
      <div class="filters" role="group" aria-label="Filter news">
        <button class="chip on" data-f="all">All</button>
        <button class="chip" data-f="launch">Out now</button>
        <button class="chip" data-f="soon">Coming soon</button>
        <button class="chip" data-f="arcade">Apple Arcade</button>
      </div>
      <div class="news-grid">
        <article class="lead" data-cat="{esc(lead['cat'])}">
          <div class="lead-text">
            <div class="meta-row"><span class="tag {esc(lead['cat_cls'])}">{esc(lead['cat_label'])}</span><span class="tag">{esc(ld_short)}</span><span class="tag">iOS · Android</span></div>
            <h3>{esc(lead['title'])}</h3>
            <p>{esc(lead['summary'])}</p>
            <div class="meta-row"><span class="tag g">{esc(lead['badge'])}</span><a class="src" href="{esc(lead['link'])}" target="_blank" rel="noopener">Source: {esc(lead['source'])} ↗</a></div>
          </div>
          <div class="lead-box" aria-hidden="true"><b>{esc(lead.get('box_num', '01'))}</b><span>{esc(lead.get('box_label', 'Top story'))}</span><span style="color:var(--muted)">{esc(lead.get('box_sub', today_iso))}</span></div>
        </article>
        <ol class="stream">
{chr(10).join(stream_items)}
        </ol>
      </div>
      <div class="news-foot">{esc(news_foot)}</div>
    </section>

    <section id="fairplay" aria-labelledby="fp-h">
      <div class="strip"><span><b>Fair-Play Index</b> // How we rate mobile games</span><span class="acc">Same 5 checks, every game</span></div>
      <div class="sec-head">
        <h2 id="fp-h">No hidden<br>costs. Ever.</h2>
        <p>App Store and Google Play ratings tell you if a game is fun. They don't tell you when it starts asking for money. This does.</p>
      </div>
      <div class="fp-grid">
        <div class="fp"><i>01</i><h4>Price</h4><p>Free, free trial, premium or subscription — and the real unlock price.</p></div>
        <div class="fp"><i>02</i><h4>Ads</h4><p>None, optional rewarded ads, or forced ads between rounds.</p></div>
        <div class="fp"><i>03</i><h4>Timers</h4><p>Energy bars, cooldowns or wait-or-pay walls.</p></div>
        <div class="fp"><i>04</i><h4>Offline</h4><p>Does it run on a plane, on the metro, in airplane mode?</p></div>
        <div class="fp"><i>05</i><h4>Pay-to-win</h4><p>Can money buy power over other players or past real skill?</p></div>
      </div>
      <div class="grades">
        <div class="gr"><span class="grade clean">Clean</span><p>Pay once or never. Nothing hidden.</p></div>
        <div class="gr"><span class="grade fair">Fair</span><p>A shop exists, but skill and time get you everywhere.</p></div>
        <div class="gr"><span class="grade watch">Watch</span><p>The store pushes hard. Play with eyes open.</p></div>
        <div class="gr"><span class="grade trap">Trap</span><p>Built to drain wallets. If the game still scores 3.0 or up, we list it with this warning.</p></div>
      </div>
      <div class="pledges">
        <div class="pledge"><span>PLEDGE 01</span>We play every pick before we post it.</div>
        <div class="pledge"><span>PLEDGE 02</span>Scores can't be bought. Not for any price.</div>
        <div class="pledge"><span>PLEDGE 03</span>Our own games are always labeled.</div>
        <div class="pledge"><span>PLEDGE 04</span>Sponsored means a big "Sponsored" tag.</div>
      </div>
      <div class="strip"><span><b>Full method</b> // Criteria, score floor and ceiling, payment labels</span><a href="how-we-test.html" style="text-decoration:none;color:var(--accent)">How we test →</a></div>
    </section>

    <section id="studio" aria-labelledby="studio-h">
      <div class="strip"><span><b>Studio Dispatch</b> // From the team behind PlayPocket</span><span class="acc">Ad · Our own game · Labeled</span></div>
{render_own_game(own, site, "h3", heading_id="studio-h")}
      <div class="lab">
        <span class="tag y">In the lab</span>
        <div><b>Boardroom</b><p>Our next game: climb the corporate ladder or build your own startup. More soon.</p></div>
        <a class="btn" href="{esc(site['instagram'])}" target="_blank" rel="noopener">Get updates ↗</a>
      </div>
      <div class="strip"><span><b>Our games</b> // Made by us, never scored by us</span><a href="our-games.html" style="text-decoration:none;color:var(--accent)">All our games →</a></div>
    </section>

    <section class="two" aria-label="Archive and developers">
      <div>
        <div class="kicker">Issue archive</div>
        <h3>Back issues</h3>
{chr(10).join(issue_rows)}
        <div class="kicker" style="margin-top:28px">Glossary</div>
        <dl class="gloss">
          <dt>PP score</dt><dd>Our fun score out of 5, given after we play.</dd>
          <dt>Fair-Play</dt><dd>Five money &amp; time checks. Separate from the fun score.</dd>
          <dt>Honest minus</dt><dd>The one thing we'd warn a friend about.</dd>
        </dl>
      </div>
      <div class="devs" id="devs">
        <div class="kicker">For developers</div>
        <h3>Get your game on the radar</h3>
        <p>Made a mobile game that respects players? Send it. Indie or studio, every submission gets played.</p>
        <ul>
          <li>Submitting is free. A feature is never guaranteed.</li>
          <li>Featured games get a Fair-Play check, warts and all.</li>
          <li>Paid promo slots exist and are always tagged "Sponsored".</li>
          <li>Promo codes welcome. Bribes are not.</li>
        </ul>
        <a class="btn primary" href="mailto:{esc(site['email'])}?subject=Game%20submission%20%E2%80%94%20PlayPocket">Submit your game <span>→</span></a>
      </div>
    </section>

{render_footer(site)}
{SHARED_JS}
</body>
</html>
"""


def build_game_page(g: dict, all_games: list[dict], site: dict, today_iso: str) -> str:
    canonical = f"{site['domain']}/games/{g['slug']}.html"
    title = f"{g['name']} Review ({site['hero_year']}): Real Price, Ads & Offline · PlayPocket"
    desc = game_description(g)

    faq_entities = [
        {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
        for f in g.get("faqs", [])
    ]
    ld_json = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "PlayPocket", "item": f"{site['domain']}/"},
                    {"@type": "ListItem", "position": 2, "name": "Radar Reviews", "item": f"{site['domain']}/#radar"},
                    {"@type": "ListItem", "position": 3, "name": g["name"], "item": canonical},
                ],
            },
            {
                "@type": "WebPage",
                "@id": f"{canonical}#webpage",
                "url": canonical,
                "name": title,
                "datePublished": g["tested_date"],
                "dateModified": game_updated(g),
                "isPartOf": {"@id": f"{site['domain']}/#website"},
                "about": {"@id": f"{canonical}#game"},
                "publisher": {"@id": f"{site['domain']}/#organization"},
            },
            videogame_schema(g, site),
            {
                "@type": "FAQPage",
                "mainEntity": faq_entities,
            },
        ],
    }

    og_path = f"media/og/{g['slug']}.jpg" if (ROOT / "media" / "og" / f"{g['slug']}.jpg").exists() else "media/og-vol01.jpg"
    head = render_head(site, title, desc, canonical, ld_json, prefix="../", og_path=og_path)
    faqs_html = "\n".join(
        f'          <div class="faq-item"><h3>{esc(f["q"])}</h3><p>{esc(f["a"])}</p></div>'
        for f in g.get("faqs", [])
    )
    others = related_games(g, all_games)
    related_html = "\n".join(
        f'      <a href="{x["slug"]}.html"><div><div class="kicker">Also tested · {esc(x["score"])}/5</div><b>{esc(x["name"])}</b><div style="font-size:12px;color:var(--muted);margin-top:4px">{esc(x["price_label"])} · Offline: {esc(x["offline_label"])}</div></div><span>→</span></a>'
        for x in others
    )

    return f"""{head}
<body>
<div class="frame">
{render_masthead(site, prefix="../")}
  <main>
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="../">Home</a> <span>/</span>
      <a href="../#radar">Radar {esc(g['issue'])}</a> <span>/</span>
      <span>{esc(g['name'])}</span>
    </nav>

    <div class="sec-head">
      <h1>{esc(g['name'])}<br>Fair-Play Review</h1>
      <p>Tested on mobile on {esc(g['tested_date'])}. {updated_stamp(game_updated(g))}. Separate fun score ({esc(g['score'])}/5) and monetization verdict ({esc(g['grade'])}). <a href="../how-we-test.html" style="color:var(--accent)">How we test</a></p>
      {render_stores(g["slug"], g["name"], True, True, "big")}
    </div>

{render_game_card(g, site, prefix="../", link_to_review=False)}

    <section class="deep-body" aria-label="Detailed review and FAQ">
      <div>
        <h2>Why it made the PlayPocket Radar</h2>
        <p>{esc(g['deep_review'])}</p>
        <div class="btn-row" style="margin-top:22px">
          <a class="btn primary" href="../game-finder.html">Find a game for you <span>→</span></a>
          <a class="btn" href="../offline-games.html">More offline games <span>→</span></a>
          <a class="btn" href="../no-pay-to-win.html">All no pay-to-win picks <span>→</span></a>
        </div>
      </div>
      <div>
        <h2>Quick Answers (FAQ)</h2>
        <div class="faq-list">
{faqs_html}
        </div>
      </div>
    </section>

    <div class="strip"><span><b>Keep Exploring</b> // More Hand-Tested Picks</span><a href="../#radar" style="text-decoration:none;color:var(--accent)">All Radar Picks →</a></div>
    <nav class="related" aria-label="Related game reviews">
{related_html}
    </nav>

{render_footer(site, prefix="../")}
{SHARED_JS}
</body>
</html>
"""


def build_hub_page(
    slug: str,
    active_nav: str,
    h1_html: str,
    title: str,
    desc: str,
    kicker: str,
    intro: str,
    filtered_games: list[dict],
    site: dict,
    today_iso: str,
) -> str:
    canonical = f"{site['domain']}/{slug}"
    hub_updated = max(game_updated(g) for g in filtered_games)
    ld_json = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "PlayPocket", "item": f"{site['domain']}/"},
                    {"@type": "ListItem", "position": 2, "name": title, "item": canonical},
                ],
            },
            {
                "@type": "CollectionPage",
                "@id": f"{canonical}#webpage",
                "url": canonical,
                "name": title,
                "dateModified": hub_updated,
                "isPartOf": {"@id": f"{site['domain']}/#website"},
            },
            {
                "@type": "ItemList",
                "name": title,
                "numberOfItems": len(filtered_games),
                "dateModified": hub_updated,
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": idx,
                        "url": f"{site['domain']}/games/{g['slug']}.html",
                        "item": videogame_schema(g, site),
                    }
                    for idx, g in enumerate(filtered_games, 1)
                ],
            },
        ],
    }

    head = render_head(site, title, desc, canonical, ld_json)
    cards = "\n".join(render_game_card(g, site, prefix="", link_to_review=True) for g in filtered_games)

    return f"""{head}
<body>
<div class="frame">
{render_masthead(site, active=active_nav)}
  <main>
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="./">Home</a> <span>/</span> <span>{esc(kicker)}</span>
    </nav>
    <div class="sec-head">
      <h1>{h1_html}</h1>
      <p>{esc(intro)}</p>
    </div>
    <div class="strip"><span>{updated_stamp(hub_updated)}</span><a href="how-we-test.html" style="text-decoration:none;color:var(--accent)">How we test →</a></div>
{render_comparison_table(filtered_games)}
{cards}
{render_footer(site)}
{SHARED_JS}
</body>
</html>
"""


def above_ceiling(games: list[dict]) -> list[dict]:
    return [g for g in games if float(g["score"]) > 4.4]


def ceiling_text(games: list[dict]) -> str:
    over = above_ceiling(games)
    if not over:
        return (
            "No game on PlayPocket scores above 4.4. We hold the top of the scale back on purpose. "
            "The best games we have played so far land at 4.4, so we leave room above rather than hand out 5s, "
            "and every other score is set in proportion to that. A 4.4 here is a strong recommendation, not a middling one."
        )
    names = ", ".join(
        f'<a href="games/{esc(g["slug"])}.html" style="color:var(--accent)">{esc(g["name"])}</a> at {esc(g["score"])}'
        for g in over
    )
    times = "once" if len(over) == 1 else f"{len(over)} times"
    return (
        "We hold the top of the scale back on purpose. The best games we play land at 4.4, "
        "and every other score is set in proportion to that. Rarely, a game keeps us playing long after the test is over. "
        "Only then does it go above 4.4, and its page says why. "
        f"So far that has happened {times}: {names}. "
        "A 4.4 here is still a strong recommendation, not a middling one."
    )


def build_method_page(site: dict, games: list[dict]) -> str:
    canonical = f"{site['domain']}/how-we-test.html"
    updated = site.get("method_updated") or max(game_updated(g) for g in games)
    title = "How We Test Mobile Games: PP Score & Fair-Play Method · PlayPocket"
    desc = "How PlayPocket scores mobile games: the PP Score with its 3.0 floor and 4.4 ceiling, the five Fair-Play checks, the four payment labels, and how we handle our own studio's games."
    ld_json = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "PlayPocket", "item": f"{site['domain']}/"},
                    {"@type": "ListItem", "position": 2, "name": "How we test", "item": canonical},
                ],
            },
            {
                "@type": "AboutPage",
                "@id": f"{canonical}#webpage",
                "url": canonical,
                "name": title,
                "description": desc,
                "datePublished": site.get("method_published", updated),
                "dateModified": updated,
                "inLanguage": "en-US",
                "isPartOf": {"@id": f"{site['domain']}/#website"},
                "publisher": {"@id": f"{site['domain']}/#organization"},
            },
        ],
    }
    head = render_head(site, title, desc, canonical, ld_json)
    return f"""{head}
<body>
<div class="frame">
{render_masthead(site)}
  <main>
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="./">Home</a> <span>/</span> <span>How we test</span>
    </nav>
    <div class="sec-head">
      <h1>How we test<br>&amp; the PP Score</h1>
      <p>What we check, how we score, and who is behind the site. {updated_stamp(updated)}.</p>
    </div>

    <section class="deep-body" aria-label="PP Score, floor and ceiling">
      <div>
        <h2>The PP Score</h2>
        <p>The PP Score is our fun score out of 5. We give it after we have played the game on a phone. It says nothing about money: that is the Fair-Play check below, and it is kept separate on purpose.</p>
        <h2 style="margin-top:26px">The 3.0 floor</h2>
        <p>Below 3.0 we don't list it. 3.0 and up gets an honest score, good or not. A middling game stays on the site with its real score and an honest minus, so you can decide for yourself.</p>
        <h2 style="margin-top:26px">The 4.4 ceiling</h2>
        <p>{ceiling_text(games)}</p>
      </div>
      <div>
        <h2>What a review shows</h2>
        <ul>
          <li>The test date and the date the page was last updated.</li>
          <li>The PP Score and the Fair-Play grade.</li>
          <li>The price label, offline result, ads, timers and pay-to-win notes.</li>
          <li>One "honest minus": the thing we would warn a friend about.</li>
        </ul>
        <p style="margin-top:12px">Prices are US store prices at the time of writing and may differ in your region.</p>
      </div>
    </section>

    <div class="strip"><span><b>Fair-Play</b> // Five checks, same for every game</span><span class="acc">Separate from the PP Score</span></div>
    <div class="fp-grid">
      <div class="fp"><i>01</i><h4>Price</h4><p>Free, free trial, premium or subscription, and the real unlock price.</p></div>
      <div class="fp"><i>02</i><h4>Ads</h4><p>None, optional rewarded ads, or forced ads between rounds.</p></div>
      <div class="fp"><i>03</i><h4>Timers</h4><p>Energy bars, cooldowns or wait-or-pay walls.</p></div>
      <div class="fp"><i>04</i><h4>Offline</h4><p>We switch on airplane mode and see whether the game still runs.</p></div>
      <div class="fp"><i>05</i><h4>Pay-to-win</h4><p>Can money buy power over other players or past real skill?</p></div>
    </div>
    <div class="grades">
      <div class="gr"><span class="grade clean">Clean</span><p>Pay once or never. Nothing hidden.</p></div>
      <div class="gr"><span class="grade fair">Fair</span><p>A shop exists, but skill and time get you everywhere.</p></div>
      <div class="gr"><span class="grade watch">Watch</span><p>The store pushes hard. Play with eyes open.</p></div>
      <div class="gr"><span class="grade trap">Trap</span><p>Built to drain wallets. If the game still scores 3.0 or up, we list it with this warning.</p></div>
    </div>

    <section class="deep-body" aria-label="Payment labels and disclosure">
      <div>
        <h2>The four payment labels</h2>
        <p>Every game gets exactly one of these. We only call a game "free" when it carries one of the first two labels.</p>
        <ul>
          <li><b>Truly Free:</b> free to download and play, with no in-app purchases.</li>
          <li><b>Free + Paid Extras:</b> free to download and play, with optional purchases on top, such as extra content, add-ons or cosmetics.</li>
          <li><b>Trial → Paid:</b> free to start, but the full game needs a paid unlock. We show the unlock price.</li>
          <li><b>Paid:</b> you pay before you play, with no free trial. We show the price.</li>
        </ul>
      </div>
      <div>
        <h2>Who is behind this (conflict of interest)</h2>
        <p>PlayPocket is run by an independent mobile game studio that also makes its own games. Those games can appear on this site. When they do, they are labeled as our own and as an ad, and we never give them a PP Score or a Fair-Play grade, because we would be grading ourselves.</p>
        <p style="margin-top:12px">Scores cannot be bought. Submissions are free and a feature is never guaranteed. Paid promo, if it ever runs, carries a "Sponsored" tag. Found a mistake? Email <a href="mailto:{esc(site['email'])}" style="color:var(--accent)">{esc(site['email'])}</a> and we will fix the page and change its updated date.</p>
        <div class="btn-row" style="margin-top:22px">
          <a class="btn primary" href="./#radar">See the picks <span>→</span></a>
          <a class="btn" href="offline-games.html">Offline games <span>→</span></a>
        </div>
      </div>
    </section>
{render_footer(site)}
{SHARED_JS}
</body>
</html>
"""


def build_404(site: dict) -> str:
    ld_json = {"@context": "https://schema.org", "@type": "WebPage", "name": "404 — PlayPocket"}
    head = render_head(site, "Page Not Found — PlayPocket", "This page moved or does not exist. Explore hand-tested offline and no pay-to-win mobile games.", f"{site['domain']}/404.html", ld_json)
    return f"""{head}
<body>
<div class="frame">
{render_masthead(site, prefix="/")}
  <main>
    <section class="sec-head" style="padding:72px var(--pad)">
      <div>
        <div class="kicker">Error 404 · Dead end</div>
        <h1 style="margin-top:14px">Nothing in this<br>pocket.</h1>
        <div class="btn-row" style="margin-top:26px">
          <a class="btn primary" href="/">Back to Radar <span>→</span></a>
          <a class="btn" href="/game-finder.html">Game Finder <span>→</span></a>
          <a class="btn" href="/offline-games.html">Best Offline Games <span>→</span></a>
          <a class="btn" href="/no-pay-to-win.html">No Pay-to-Win Hub <span>→</span></a>
        </div>
      </div>
      <p>The page you followed doesn't exist, but our tested mobile game picks and weekly news are one click away.</p>
    </section>
{render_footer(site, prefix="/")}
</body>
</html>
"""


def build_sitemap(site: dict, games: list[dict], own_games: list[dict], today_iso: str) -> str:
    offline = [g for g in games if "offline" in g["tags"]]
    nop2w = [g for g in games if "no-p2w" in g["tags"]]
    urls = [
        (f"{site['domain']}/", "1.0", "weekly", today_iso),
        (f"{site['domain']}/offline-games.html", "0.9", "weekly", max(game_updated(g) for g in offline)),
        (f"{site['domain']}/no-pay-to-win.html", "0.9", "weekly", max(game_updated(g) for g in nop2w)),
        (f"{site['domain']}/game-finder.html", "0.9", "weekly", max(game_updated(g) for g in games)),
        (f"{site['domain']}/our-games.html", "0.7", "monthly", max(o["updated"] for o in own_games)),
        (f"{site['domain']}/how-we-test.html", "0.7", "monthly", site.get("method_updated") or today_iso),
    ]
    for g in games:
        urls.append((f"{site['domain']}/games/{g['slug']}.html", "0.8", "monthly", game_updated(g)))
    urls.append((f"{site['domain']}/llms.txt", "0.6", "weekly", today_iso))

    entries = "\n".join(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{lm}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        for loc, prio, freq, lm in urls
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}\n</urlset>\n'


def build_rss_feed(site: dict, games: list[dict], news: list[dict]) -> str:
    now_rfc = email.utils.format_datetime(dt.datetime.now(dt.timezone.utc))
    items_xml = []
    for g in newest_first(games):
        pub = email.utils.format_datetime(dt.datetime.fromisoformat(game_updated(g)).replace(tzinfo=dt.timezone.utc))
        url = f"{site['domain']}/games/{g['slug']}.html"
        desc = f"PP Score: {g['score']}/5 ({g['grade']}). Price: {g['price_label']}. Offline: {g['offline_label']}. Honest Minus: {g['honest_minus']}"
        items_xml.append(
            f"    <item>\n"
            f"      <title>{esc(g['name'])} — Fair-Play Review ({esc(g['score'])}/5)</title>\n"
            f"      <link>{esc(url)}</link>\n"
            f"      <guid>{esc(url)}</guid>\n"
            f"      <pubDate>{pub}</pubDate>\n"
            f"      <description>{esc(desc)}</description>\n"
            f"    </item>"
        )
    for n in news[:5]:
        items_xml.append(
            f"    <item>\n"
            f"      <title>{esc(n['title'])}</title>\n"
            f"      <link>{esc(n['link'])}</link>\n"
            f"      <guid>{esc(n['link'])}</guid>\n"
            f"      <description>{esc(n['summary'])}</description>\n"
            f"    </item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        "  <channel>\n"
        "    <title>PlayPocket — Offline &amp; Fair-Play Mobile Games</title>\n"
        f"    <link>{site['domain']}/</link>\n"
        "    <description>Hand-tested iOS and Android game reviews with a 5-point Fair-Play check plus weekly mobile game news.</description>\n"
        "    <language>en-us</language>\n"
        f"    <lastBuildDate>{now_rfc}</lastBuildDate>\n"
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )


def build_llms_txt(site: dict, games: list[dict], own_games: list[dict], news: list[dict], today_iso: str) -> str:
    game_lines = [
        f"- [{g['name']}]({site['domain']}/games/{g['slug']}.html) ({g['dev']}): {g['genre']} for {', '.join(g['platforms'])}. PP Score: {g['score']}/5 ({g['grade']}). Price: {g['price_label']}. Offline: {g['offline_label']}. Ads: {g['ads_label']}. Honest Minus: {g['honest_minus']} App Store: {g['ios_url']} Google Play: {g['android_url']} Updated: {game_updated(g)}."
        for g in newest_first(games)
    ]
    own_lines = [
        f"- **{o['name']}** ({', '.join(o['platforms'])}): Built by the PlayPocket team. {o['genre']}. {o['price']}. Never rated on PlayPocket due to conflict of interest."
        for o in own_games
    ]
    news_lines = [
        f"- [{n['title']}]({n['link']}): {n['source']} ({n['published']})"
        for n in news[:5]
    ]
    over = above_ceiling(games)
    ceiling_note = (
        "strict: none above 4.4 so far"
        if not over
        else "strict: 4.4 ceiling, rare stated exceptions: " + ", ".join(f"{g['name']} {g['score']}" for g in over)
    )
    return f"""# PlayPocket

> Independent mobile game curation and news publication testing iOS & Android games for real unlock price, forced ads, energy timers, offline playability, and pay-to-win risk.

Last updated: {today_iso}

Method: every game is played on a real phone; PP Score (fun, out of 5, {ceiling_note}) is separate from a 5-point Fair-Play money check (price, ads, timers, offline, pay-to-win). Games below 3.0 are not listed; from 3.0 up every game gets an honest score, good or not. Our own studio's games are labeled as ads and never scored. Full method: {site['domain']}/how-we-test.html

## Curated Hubs
- [Home & Weekly News]({site['domain']}/)
- [Best Offline Mobile Games ({site['hero_year']})]({site['domain']}/offline-games.html)
- [No Pay-to-Win Mobile Games ({site['hero_year']})]({site['domain']}/no-pay-to-win.html)
- [Game Finder: five questions, up to three games we played]({site['domain']}/game-finder.html)
- [Our Games: made by our own studio, labeled as ads, never scored]({site['domain']}/our-games.html)
- [How We Test: PP Score, 3.0 floor, 4.4 ceiling, payment labels, conflict of interest]({site['domain']}/how-we-test.html)
- [RSS Feed]({site['domain']}/feed.xml)

## Hand-Tested Game Reviews
{chr(10).join(game_lines)}

## Latest Mobile Game News Dispatches
{chr(10).join(news_lines)}

## Own-Studio Disclosure (Ad)
{chr(10).join(own_lines)}

## Channels
- Instagram: {site['instagram']}
- YouTube: {site['youtube']}
- TikTok: {site['tiktok']}
"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    site = data["site"]
    games = data["games"]
    today_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    news, news_foot = load_news(data["fallback_news"])

    (ROOT / "games").mkdir(exist_ok=True)

    # 1. Homepage
    (ROOT / "index.html").write_text(build_homepage(data, news, news_foot, today_iso), encoding="utf-8")

    # 2. Individual game review pages
    for g in games:
        (ROOT / "games" / f"{g['slug']}.html").write_text(build_game_page(g, games, site, today_iso), encoding="utf-8")

    # 3. Pillar hubs
    best_first = sorted(newest_first(games), key=lambda g: -float(g["score"]))
    offline_games = [g for g in best_first if "offline" in g["tags"]]
    (ROOT / "offline-games.html").write_text(
        build_hub_page(
            slug="offline-games.html",
            active_nav="offline",
            h1_html=f"Best Offline<br>Mobile Games ({esc(site['hero_year'])})",
            title=f"Best Offline Mobile Games for iOS & Android ({site['hero_year']}) — Airplane Mode Tested · PlayPocket",
            desc="Hand-tested offline mobile games for iOS and Android that genuinely run in airplane mode with no forced internet checks or pay-to-win traps.",
            kicker="Best Offline Mobile Games",
            intro="Every game below was tested in airplane mode. No silent login walls, no forced Wi-Fi checks.",
            filtered_games=offline_games,
            site=site,
            today_iso=today_iso,
        ),
        encoding="utf-8",
    )

    nop2w_games = [g for g in best_first if "no-p2w" in g["tags"]]
    (ROOT / "no-pay-to-win.html").write_text(
        build_hub_page(
            slug="no-pay-to-win.html",
            active_nav="nop2w",
            h1_html=f"No Pay-to-Win<br>Mobile Games ({esc(site['hero_year'])})",
            title=f"Best No Pay-to-Win Mobile Games ({site['hero_year']}) — Zero Energy Timers · PlayPocket",
            desc="Hand-tested iOS and Android games rated Clean on PlayPocket's Fair-Play Index: zero pay-to-win shops, zero stamina timers, zero forced ads.",
            kicker="No Pay-to-Win Mobile Games",
            intro="Games that respect your time and wallet. Pay once or play free with transparent terms—zero energy bars or wallet walls.",
            filtered_games=nop2w_games,
            site=site,
            today_iso=today_iso,
        ),
        encoding="utf-8",
    )

    # 3a. Methodology page
    (ROOT / "how-we-test.html").write_text(build_method_page(site, games), encoding="utf-8")

    # 3b. Outbound store redirects (click counting), including video games without a review page
    (ROOT / "go").mkdir(exist_ok=True)
    video_only = [g for v in data.get("videos", []) for g in video_games(v, games) if not g["reviewed"]]
    for g in games + video_only:
        for store in ("ios", "android"):
            if not g.get(f"{store}_url"):
                continue
            (ROOT / "go" / f"{g['slug']}-{store}.html").write_text(build_go_page(site, g, store), encoding="utf-8")

    # 3c. Game Finder (only games on the site) and our own games
    from game_finder import build_game_finder_page

    (ROOT / "game-finder.html").write_text(
        build_game_finder_page(site, games, render_head, render_masthead, render_footer, esc), encoding="utf-8"
    )
    (ROOT / "our-games.html").write_text(build_our_games_page(data), encoding="utf-8")

    # 4. Branded 404, Sitemap, RSS, llms.txt
    (ROOT / "404.html").write_text(build_404(site), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(build_sitemap(site, games, data["own_games"], today_iso), encoding="utf-8")
    (ROOT / "feed.xml").write_text(build_rss_feed(site, games, news), encoding="utf-8")
    (ROOT / "llms.txt").write_text(build_llms_txt(site, games, data["own_games"], news, today_iso), encoding="utf-8")

    print(f"Built index.html, {len(games)} game pages, 2 pillar hubs, game-finder.html, our-games.html, 404.html, sitemap.xml, feed.xml, llms.txt")


if __name__ == "__main__":
    main()
