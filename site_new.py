#!/usr/bin/env python3
"""
The 30 Dec 2026 look for the homepage, the review pages and the video pages ("phone + honest label").
build_site.py calls this; styles are in look_new.css, behaviour in look_new.js (both inlined at build time).
Every number and label comes from data/games.json. The hubs, the method page, the Game Finder page and
our-games.html still use the earlier look in build_site.py / site_look.py.
"""
from __future__ import annotations

import json
from pathlib import Path

import build_site as B
from game_finder import catalog

ROOT = Path(__file__).resolve().parent
esc = B.esc

SV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
ICON = {
    "price": SV + '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.2"/></svg>',
    "ads": SV + '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9.5l5 2.5-5 2.5z"/></svg>',
    "timers": SV + '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "offline": SV + '<path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg>',
    "p2w": SV + '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/></svg>',
}


def clip(label: str) -> str:
    """First clause of a Fair-Play label, for the small pills."""
    out = label.split(" · ")[0].split(" (")[0].strip()
    return out.split(",")[0] if len(out) > 22 and "," in out else out


def money_word(g: dict, full: bool) -> str:
    # Same wording as before: beside a score a "watch" grade reads "Pushy shop", on the full card "Watch out".
    return g["grade"] if full or g["grade_class"] != "watch" else "Pushy shop"


def js_games(games: list[dict], prefix: str) -> list[dict]:
    flags = {c["slug"]: c for c in catalog(games)}
    out = []
    for g in B.newest_first(games):
        c = flags[g["slug"]]
        thumb = f"media/thumb/{g['slug']}.webp"
        out.append({
            "slug": g["slug"], "name": g["name"], "dev": g["dev"], "genre": g["genre"] + (" · plays sideways" if g.get("landscape") else ""), "score": g["score"],
            "timers": g["timers_label"], "p2w": g["p2w_label"], "fair": g["fairplay_score"],
            "grade": g["grade"], "gc": g["grade_class"], "price": g["price_label"], "ads": g["ads_label"], "off": g["offline_label"],
            "minus": g["honest_minus"], "detail": g["summary"], "tags": g["tags"],
            "img": prefix + g["cover_src"], "thumb": prefix + thumb if (ROOT / thumb).exists() else "",
            "sp": [g["price_status"], B.short_price(g)], "sa": [g["ads_status"], "Ads: " + clip(g["ads_label"])],
            "so": [g["offline_status"], "Offline: " + clip(g["offline_label"])],
            "offline": c["offline"], "adsNone": c["adsNone"], "adsOk": c["adsOk"], "pay": c["pay"], "oneTime": c["oneTime"],
        })
    return out


def js_own(o: dict, site: dict, prefix: str) -> dict:
    return {"own": True, "slug": o["slug"], "name": o["name"], "dev": "The PlayPocket team", "genre": o["genre"],
            "img": prefix + "media/cabinet_cover.jpg", "detail": o["text"], "price": o["price"], "facts": o["tags"][1:],
            "ios": B.own_store_url(o, site, "ios"), "android": B.own_store_url(o, site, "android")}


def data_script(data: dict, prefix: str) -> str:
    games = json.dumps(js_games(data["games"], prefix), ensure_ascii=False).replace("</", "<\\/")
    own = json.dumps(js_own(data["own_games"][0], data["site"], prefix), ensure_ascii=False).replace("</", "<\\/")
    js = (ROOT / "look_new.js").read_text(encoding="utf-8")
    return f'<script>window.PP_BASE={json.dumps(prefix)};window.PP_GAMES={games};window.PP_OWN={own};</script>\n<script>\n{js}\n</script>'


def head(site, title, desc, canonical, ld_json, prefix="", og_path="media/og-vol01.jpg", preload="") -> str:
    """The shared head (title, description, Open Graph, JSON-LD, analytics) with the new stylesheet swapped in."""
    return swap_css(B.render_head(site, title, desc, canonical, ld_json, prefix=prefix, og_path=og_path), preload)


def swap_css(h: str, preload: str = "") -> str:
    old = f"<style>{B.COMMON_CSS}{B.LOOK_CSS}  </style>"
    if old not in h:
        raise SystemExit("site_new: the shared <style> block moved; update the swap")
    css = (ROOT / "look_new.css").read_text(encoding="utf-8")
    pre = f'  <link rel="preload" as="image" href="{esc(preload)}" fetchpriority="high">\n' if preload else ""
    return h.replace(old, f"{pre}  <style>\n{css}  </style>").replace("Inter:wght@400;600;700;900", "Inter:wght@400;600;700;800;900")


def masthead(prefix: str, n_games: int, active: str = "") -> str:
    home = prefix or "./"
    def tab(key, href, text):
        return f'<a class="tab{" on" if active == key else ""}" href="{href}">{text}</a>'
    return f"""<a class="skip" href="#main">Skip to the games</a>
<header class="mast"><div class="wrap">
  <div class="mast-top"><a class="brand" href="{home}" aria-label="PlayPocket home">{B.LOGO_SVG}<span>PLAYPOCKET <b>//</b> HQ</span></a></div>
  <nav class="tabs" aria-label="Sections">{tab("video", f"{home}#videos", "From a video")}{tab("games", f"{home}#radar", f"All {n_games}")}{tab("offline", f"{home}#offline", "Offline")}{tab("finder", f"{home}#finder", "Find my game")}</nav>
</div></header>"""


def footer(site: dict, prefix: str = "") -> str:
    return f"""<footer><div class="wrap">{B.LOGO_SVG}
  <p><b style="color:var(--fg)">PlayPocket Weekly, one email every Friday.</b> Get 3 games that actually work offline. Real price and honest minus included. No spam, unsubscribe anytime.</p>
  <nav class="flinks" aria-label="Newsletter and channels">
    <a href="https://playpocketweekly.beehiiv.com/subscribe?utm_source=playpockethq&amp;utm_medium=site&amp;utm_campaign=footer" target="_blank" rel="noopener">Subscribe ↗</a>
    <a href="{esc(site['instagram'])}" target="_blank" rel="noopener">Instagram · Carousels &amp; Reels</a>
    <a href="{esc(site['youtube'])}" target="_blank" rel="noopener">YouTube · Shorts &amp; gameplay</a>
    <a href="{esc(site['tiktok'])}" target="_blank" rel="noopener">TikTok · Short radar</a>
    <a href="{prefix}feed.xml">RSS Feed</a>
  </nav>
  <nav class="flinks" aria-label="Site">
    <a href="{prefix}game-finder.html">Game Finder</a><a href="{prefix}offline-games.html">Offline Games</a><a href="{prefix}no-pay-to-win.html">No P2W</a>
    <a href="{prefix}how-we-test.html">How We Test</a><a href="{prefix}our-games.html">Our Games</a><a href="{prefix}llms.txt">llms.txt</a><a href="{prefix}sitemap.xml">sitemap.xml</a>
  </nav>
  <p class="last">Best offline &amp; fair-play mobile games. Played on our phones. No paid scores.</p>
  <p class="legal">© 2026 PlayPocket HQ · Independent mobile game news &amp; curation by an indie studio. Game names, art and footage belong to their owners and appear for review purposes. Prices are US store prices at time of writing and may differ in your region.</p>
</div></footer>
<dialog id="sheet" aria-labelledby="sheetTitle"><div class="sheet"><button type="button" class="x" aria-label="Close">×</button><div id="sheetBody"></div></div></dialog>"""


# ---------- pieces (the same markup look_new.js draws after a tap) ----------
def phone(g: dict, prefix: str, cls: str = "", eager: bool = False, small: bool = False) -> str:
    src = g["cover_src"]
    thumb = f"media/thumb/{g['slug']}.webp"
    if small and (ROOT / thumb).exists():
        src = thumb
    load = 'fetchpriority="high" decoding="sync"' if eager else 'loading="lazy" decoding="async"'
    return f'<span class="phone{" " + cls if cls else ""}"><img src="{prefix}{esc(src)}" alt="{esc(g["alt"])}" width="480" height="960" {load}></span>'


def money(g: dict, full: bool = False) -> str:
    return f'<span class="grade {esc(g["grade_class"])}">Money: {esc(money_word(g, full))}</span>'


def fact(status: str, icon: str, label: str, text: str, more: str = "") -> str:
    return f'<li class="{esc(status)}">{ICON[icon]}<div><u>{label}</u><p>{esc(text)}</p>{more}</div></li>'


def label(g: dict, h: str = "h3", kick: str = "", short: bool = False, bare: bool = False, page: bool = False) -> str:
    kick_html = f'<div class="kick">{kick}</div>' if kick else ""
    dev = "" if short and not page else f'<div class="gdev">{esc(g["dev"])} · {esc(g["genre"])}</div>'
    price = B.short_price(g) if short else g["price_label"]
    ads = clip(g["ads_label"]) if short else g["ads_label"]
    off = clip(g["offline_label"]) if short else g["offline_label"]
    return (f'<div class="label{" bare" if bare else ""}">{kick_html}<{h} class="gname">{esc(g["name"])}</{h}>{dev}'
            f'<div class="scoreline"><span class="score">{esc(g["score"])}<small>/5{"" if short and not page else " PP score"}</small></span></div>'
            f'<ul class="facts">{fact(g["price_status"], "price", "PRICE", price, money(g, page or not short))}{fact(g["ads_status"], "ads", "ADS", ads)}'
            f'{fact(g["offline_status"], "offline", "OFFLINE", off)}</ul></div>')


def stores(g: dict, line: bool = False, extra: str = "") -> str:
    """Filled button for the App Store, text link for Google Play; look_new.js swaps them on Android."""
    cols = "" if extra else ' style="grid-template-columns:1fr"'
    cls = "btn2 line" if line else "btn"
    name = esc(g["name"])
    return (f'<div class="cta"{cols}><a class="{cls}" href="/go/{esc(g["slug"])}-ios.html" target="_blank" rel="noopener" aria-label="Get {name} on App Store">Get it on App Store ↗</a>{extra}</div>'
            f'<p class="alt"><a href="/go/{esc(g["slug"])}-android.html" target="_blank" rel="noopener" aria-label="Get {name} on Google Play">Google Play ↗</a>')


def minus(g: dict) -> str:
    return f'<p class="minus"><b>HONEST MINUS</b>{esc(g["honest_minus"])}</p>'


def say(g: dict) -> str:
    return f'{g["name"]}, {g["score"]} out of 5. {B.short_price(g)}, ads: {clip(g["ads_label"])}, offline: {clip(g["offline_label"])}. Open details'


def tile(g: dict, prefix: str) -> str:
    return (f'<a href="{prefix}games/{esc(g["slug"])}.html" class="tile open" id="g-{esc(g["slug"])}" data-slug="{esc(g["slug"])}" aria-label="{esc(say(g))}">{phone(g, prefix, "m")}'
            f'<h3>{esc(g["name"])}</h3><div class="meta"><span class="score s3">{esc(g["score"])}<small>/5</small></span></div>'
            f'<p class="price">{esc(B.short_price(g))}</p>{money(g)}</a>')


def own_tile(o: dict, prefix: str) -> str:
    return (f'<a href="{prefix}our-games.html" class="tile open" data-slug="{esc(o["slug"])}" aria-label="{esc(o["name"])}, our own game, not scored. Open details">'
            f'<span class="phone m"><img src="{prefix}media/cabinet_cover.jpg" alt="{esc(o["images"][0][1])}" width="608" height="1088" loading="lazy" decoding="async"></span>'
            f'<h3>{esc(o["name"])}</h3><div class="meta"><span class="ownlab">Our own game</span></div><p class="price">{esc(o["price"])}</p></a>')


def row(g: dict, prefix: str, sheet: bool = True, gid: bool = True) -> str:
    ident = f' id="g-{esc(g["slug"])}"' if gid else ""
    cls = "row open" if sheet else "row"
    return (f'<a href="{prefix}games/{esc(g["slug"])}.html" class="{cls}"{ident} data-slug="{esc(g["slug"])}" aria-label="{esc(say(g))}">{phone(g, prefix, "s", small=True)}'
            f'<div><h3>{esc(g["name"])}</h3><p class="price">{esc(B.short_price(g))}<br>{money(g)}</p>'
            f'<div class="pills"><span class="pill {esc(g["ads_status"])}">Ads: {esc(clip(g["ads_label"]))}</span><span class="pill {esc(g["offline_status"])}">Offline: {esc(clip(g["offline_label"]))}</span></div></div>'
            f'<div class="r"><span class="score s2">{esc(g["score"])}<small>/5</small></span><span class="arr" aria-hidden="true">→</span></div></a>')


def vrow(g: dict, prefix: str) -> str:
    name = f'<a href="{prefix}games/{esc(g["slug"])}.html">{esc(g["name"])}</a>' if g["reviewed"] else esc(g["name"])
    note = "" if g["reviewed"] else " · not scored yet"
    return (f'<div class="vrow"><div><b>{name}</b><span>{esc(g["cost"])}{note}</span></div>'
            f'<a class="get" data-store="{esc(g["slug"])}" data-name="{esc(g["name"])}" href="/go/{esc(g["slug"])}-ios.html" target="_blank" rel="noopener" aria-label="Get {esc(g["name"])} on App Store">Get ↗</a></div>')


def video_links(v: dict, site: dict) -> str:
    direct = [(n, v.get(k)) for n, k in (("YouTube", "youtube"), ("TikTok", "tiktok"), ("Instagram", "instagram")) if v.get(k)]
    if direct:
        lead, links = "Watch on", direct
    else:
        day = B.pretty_date(v["published"][:10]).split(",")[0]
        lead, links = f"Out {day} on", [("YouTube", site["youtube"]), ("TikTok", site["tiktok"]), ("Instagram", site["instagram"])]
    return lead + " " + " · ".join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{n}</a>' for n, u in links)


def video_path(v: dict) -> str:
    return f"videos/{v['file']}.html"


def cmp_table(games: list[dict], prefix: str) -> str:
    rows = "".join(
        f'<tr><th scope="row"><a href="{prefix}games/{esc(g["slug"])}.html">{esc(g["name"])}</a></th><td>{esc(g["dev"])} · {esc(g["genre"])}{" · Plays sideways" if g.get("landscape") else ""}</td>'
        f'<td class="{esc(g["price_status"])}">{esc(g["price_label"])}</td><td class="{esc(g["offline_status"])}">{esc(g["offline_label"])}</td>'
        f'<td class="{esc(g["ads_status"])}">{esc(g["ads_label"])}</td><td class="{esc(g["timers_status"])}">{esc(g["timers_label"])}</td><td class="{esc(g["p2w_status"])}">{esc(g["p2w_label"])}</td><td><b>{esc(g["score"])}/5</b></td><td class="grade {esc(g["grade_class"])}">{esc(g["grade"])} · {esc(g["fairplay_score"])}</td></tr>'
        for g in games)
    return ('<div class="scrollx" aria-label="Quick Fair-Play comparison"><table class="tbl cmp"><thead><tr><th>Game</th><th>Maker · Genre</th><th>Real Cost</th><th>Offline</th>'
            f'<th>Forced Ads</th><th>Energy / timers</th><th>Pay-to-win risk</th><th>PP Score</th><th>Fair-Play</th></tr></thead><tbody>{rows}</tbody></table></div>')


# ---------- homepage ----------
def build_homepage(data: dict, news: list[dict], news_foot: str, today_iso: str, ld_json: dict) -> str:
    site, games = data["site"], B.newest_first(data["games"])
    n = len(games)
    fresh = B.newest_issue(games)
    issue_vol, issue_date = fresh[0]["issue"], B.pretty_date(max(g["tested_date"] for g in fresh))
    videos = B.latest_videos(data)
    own = data["own_games"][0]
    first = games[0]
    offline_count = sum(1 for g in games if "offline" in g["tags"])
    nop2w_count = sum(1 for g in games if "no-p2w" in g["tags"])

    hd = head(site, B.HOME_TITLE,
              "Hand-tested offline and no pay-to-win mobile games for iOS & Android in 2026, plus weekly mobile game news. Every game gets a 5-point Fair-Play check.",
              f"{site['domain']}/", ld_json, og_path=B.HOME_OG if (ROOT / B.HOME_OG).exists() else "media/og-vol01.jpg", preload=first["cover_src"])

    fan = "".join(
        f'<button type="button" class="fp {pos}" data-i="{i}" aria-label="Show {esc(g["name"])}">{phone(g, "", eager=(i == 0))}</button>'
        for i, (g, pos) in enumerate(zip(games[:3], ("front", "right", "left"))))
    pick_btn = '<button type="button" class="btn2" id="pick" aria-label="Pick another game for me">Pick one ↻</button>'

    v0 = videos[0]
    v0_games = B.video_games(v0, games)
    older = "".join(
        f'<details class="fold"><summary>{esc(v["title"])}</summary>{"".join(vrow(g, "") for g in B.video_games(v, games))}'
        f'<p class="sub" style="padding:12px 0">{video_links(v, site)} · <a class="more" href="{video_path(v)}">Open the clip page →</a></p></details>'
        for v in videos[1:])

    shelf = games[1:] + games[:1]  # the first screen already shows the newest one
    mids = (f'<div class="featwrap">{tile(shelf[0], "")}<div class="featlab">{label(shelf[0], bare=True)}<p class="minus" style="margin-top:16px"><b>HONEST MINUS</b>{esc(shelf[0]["honest_minus"])}</p></div></div>'
            f'{tile(shelf[1], "")}{own_tile(own, "")}')
    rows = "".join(f'<div role="listitem">{row(g, "")}</div>' for g in shelf[2:])

    def nitem(x: dict) -> str:
        mon, day, yr, short = B.date_parts(x["published"])
        badge = B.news_badge(x)
        return (f'<a class="nitem" data-cat="{esc(x["cat"])}" href="{esc(x["link"])}" target="_blank" rel="noopener"><time>{esc(short)}</time>'
                f'<div><b>{esc(x["title"])}</b><p>{esc(x["summary"])}</p><span>{esc(x["cat_label"])}{" · " + badge if badge else ""} · Source: {esc(x["source"])} ↗</span></div></a>')
    news_top = "".join(nitem(x) for x in news[:3])
    news_more = "".join(nitem(x) for x in news[3:7])
    news_fold = f'<details class="fold"><summary>{len(news[3:7])} more stories this week</summary><div class="news">{news_more}</div></details>' if news_more else ""

    issue_rows = []
    for vol in sorted({g["issue"] for g in games}, reverse=True):
        batch = [g for g in games if g["issue"] == vol]
        issue_rows.append(
            f'<a class="nitem" href="#g-{esc(batch[0]["slug"])}"><time>{esc(vol.replace(" ", "").upper())}</time><div><b>{len(batch)} games, scored and checked</b>'
            f'<span>{esc(B.pretty_date(max(g["tested_date"] for g in batch)))} · {esc(" · ".join(g["name"] for g in batch))}</span></div></a>')

    return f"""{hd}
<body>
{masthead("", n)}
<main id="main" class="wrap"><span id="top"></span>
<section class="top" aria-label="Newest review">
  <div class="top-h"><div class="kick">iPhone &amp; Android · updated {esc(issue_date)}</div>
    <h1>{esc(site['hero_title'])} <i>[ {esc(site['hero_year'])} ]</i></h1>
    <p class="hero-sub">We play a game before we score it. You get <b>the real price, the ads, offline or not, and the one bad thing.</b></p></div>
  <div class="fan" id="fan">{fan}</div>
  <div class="top-lab" id="heroLab" aria-live="polite">{label(first, h="h2", kick="Newest review", short=True)}</div>
  <div class="top-foot"><div id="heroFoot">{minus(first)}{stores(first, extra=pick_btn)}<a href="games/{esc(first['slug'])}.html">Full review →</a></p></div>
    <p class="bag" id="bagLeft">"Pick one" deals a new game from all {n}.</p></div>
</section>

<section class="sec" id="videos" aria-labelledby="vh">
  <div class="sec-head"><h2 id="vh">Saw it in <span class="g">a video?</span></h2><p class="lead">Every game from these clips, with its real price and a direct link to your store.</p></div>
  <div class="card vband">
    <a class="phone" href="{video_path(v0)}" aria-label="Open the page for the clip {esc(v0['title'])}"><img src="media/reels/posters/{esc(v0['file'])}.jpg" alt="Clip cover: {esc(v0['title'])}" width="405" height="720" loading="lazy" decoding="async"></a>
    <div><div class="kick">Latest clip · {esc(B.pretty_date(v0['published'][:10]).split(',')[0])}</div><h3 class="vt">{esc(v0['title'])}</h3>
      <p class="sub">{video_links(v0, site)}</p><a class="more" href="{video_path(v0)}">Open the clip page →</a></div>
    <div class="vrows">{"".join(vrow(g, "") for g in v0_games)}</div>
  </div>
  <div class="folds">{older}</div>
</section>

<section class="sec" id="radar" aria-labelledby="gh"><span id="offline"></span>
  <div class="sec-head"><h2 id="gh">All {n} <span class="g">at a glance</span></h2>
    <p class="lead">Radar {esc(issue_vol)} · {n} games, price and ads checked. We play before we post. Green is good, yellow means look first, red is a warning. Tap a game for the full answer and its store link.</p></div>
  <div class="shelf-bar"><div class="chips" id="chips" role="group" aria-label="Filter the games"></div><button type="button" class="btn2" id="pick2">Pick one for me ↻</button></div>
  <p class="sub count" id="count" aria-live="polite">{n} of {n} games, plus one of our own (never scored).</p>
  <div class="mids" id="mids">{mids}</div>
  <div class="rows" id="rows" role="list">{rows}</div>
  <details class="fold" style="margin-top:24px"><summary>What they really cost: compare all {n} side by side</summary>
    <p>Price, ads, waiting times, offline play and pay to win, checked the same way for every game. Tap a name for the full review.</p>
    {cmp_table(games, "")}</details>
  <div class="news hubs" aria-label="Browse curated hubs">
    <a class="nitem" href="offline-games.html"><time>No internet needed</time><div><b>Best Offline Mobile Games ({esc(site['hero_year'])})</b><p>iOS and Android games that play without internet, with a clear note on what still needs it. Good for flights, commutes and dead zones.</p><span>Explore {offline_count} offline picks →</span></div></a>
    <a class="nitem" href="no-pay-to-win.html"><time>Skill beats money</time><div><b>No Pay-to-Win Mobile Games ({esc(site['hero_year'])})</b><p>No energy timers, no wallet walls. Pay once or play free with honest terms, with the ads line shown for every game.</p><span>Explore {nop2w_count} clean picks →</span></div></a>
  </div>
</section>

<section class="sec" id="finder" aria-labelledby="fh">
  <div class="sec-head"><h2 id="fh">Can't decide? <span class="g">Five taps.</span></h2><p class="lead">Game Finder · 5 quick questions, then up to three games that fit. Only games we played. No sign up.</p></div>
  <div class="card finder"><div id="gf"><div class="kick">Question 1 of 5</div><h3 class="fq">How long do you usually play?</h3>
    <div class="opts" style="margin-top:16px"><a class="opt" href="game-finder.html?a=1">A few minutes at a time</a><a class="opt" href="game-finder.html?a=2">Half an hour or more</a><a class="opt" href="game-finder.html?a=3">It depends</a></div></div>
    <div class="fside" id="gfSide" aria-hidden="true"></div></div>
  <a class="more" href="game-finder.html">Open Game Finder on its own page →</a>
</section>

<section class="sec" id="fairplay" aria-labelledby="ph">
  <div class="sec-head"><h2 id="ph">No hidden costs. <span class="g">Ever.</span></h2>
    <p class="lead">Fair-Play Index: how we rate mobile games. App Store and Google Play ratings tell you if a game is fun. They don't tell you when it starts asking for money. This does. Same 5 checks, every game.</p></div>
  <ul class="checks">
    <li class="check">{ICON['price']}<b>Price</b></li><li class="check">{ICON['ads']}<b>Ads</b></li><li class="check">{ICON['timers']}<b>Timers</b></li><li class="check">{ICON['offline']}<b>Offline</b></li><li class="check">{ICON['p2w']}<b>Pay-to-win</b></li>
  </ul>
  <ul class="pledges">
    <li><u>PLEDGE 01</u>We play every pick before we post it.</li><li><u>PLEDGE 02</u>Scores can't be bought. Not for any price.</li>
    <li><u>PLEDGE 03</u>Our own games are always labeled.</li><li><u>PLEDGE 04</u>Sponsored means a big "Sponsored" tag.</li>
  </ul>
  <details class="fold"><summary>What each check and each grade means</summary>
    <dl class="gloss">
      <dt>01 Price</dt><dd>Free, free trial, premium or subscription, and what the full game really costs.</dd>
      <dt>02 Ads</dt><dd>None, optional rewarded ads, or forced ads between rounds.</dd>
      <dt>03 Timers</dt><dd>Energy bars, cooldowns or wait-or-pay walls.</dd>
      <dt>04 Offline</dt><dd>Does it run on a plane, on the metro, in airplane mode?</dd>
      <dt>05 Pay-to-win</dt><dd>Can money buy power over other players or past real skill?</dd>
      <dt class="grade clean">Clean</dt><dd>Pay once or never. Nothing hidden.</dd>
      <dt class="grade fair">Fair</dt><dd>A shop exists, but skill and time get you everywhere.</dd>
      <dt class="grade watch">Watch out</dt><dd>The store pushes hard. Play with eyes open.</dd>
      <dt class="grade trap">Trap</dt><dd>Built to drain wallets. If the game still scores 3.0 or up, we list it with this warning.</dd>
    </dl></details>
  <p class="sub stats"><a href="#radar"><b>{n}</b> games we played</a> · <a href="offline-games.html"><b>{offline_count}</b> work offline</a> · <a href="no-pay-to-win.html"><b>{nop2w_count}</b> not pay to win</a> · <a href="how-we-test.html"><b>0</b> paid scores, ever</a></p>
  <a class="more" href="how-we-test.html">Full method: criteria, score floor and ceiling, payment labels →</a>
</section>

<section class="sec" id="news" aria-labelledby="nh">
  <div class="sec-head"><h2 id="nh">Pocket <span class="g">news</span></h2><p class="lead">New releases, price changes and the stories behind the games on your phone. Every story links to its original source.</p></div>
  <div class="news">{news_top}</div>
  {news_fold}
  <a class="more" href="shutting-down-2027.html">Games shutting down in 2027: last day and refunds →</a>
  <p class="sub" style="margin-top:12px">{esc(news_foot)}</p>
</section>

<section class="sec" id="more" aria-label="Archive, glossary and developers">
  <details class="fold"><summary>Back issues</summary><div class="news">{"".join(issue_rows)}</div></details>
  <details class="fold"><summary>Glossary</summary><dl class="gloss">
    <dt>PP score</dt><dd>Our fun score out of 5, given after we play.</dd>
    <dt>Fair-Play</dt><dd>Five money &amp; time checks. Separate from the fun score.</dd>
    <dt>Honest minus</dt><dd>The one thing we'd warn a friend about.</dd></dl></details>
  <details class="fold" id="devs"><summary>For developers: get your game on the radar</summary>
    <p>Made a mobile game that respects players? Send it. Indie or studio, every submission gets played.</p>
    <p>Submitting is free. A feature is never guaranteed. Featured games get a Fair-Play check, warts and all. Paid promo slots exist and are always tagged "Sponsored". Promo codes welcome. Bribes are not.</p>
    <p><a class="more" href="mailto:{esc(site['email'])}?subject=Game%20submission%20%E2%80%94%20PlayPocket">Submit your game →</a></p></details>
  <details class="fold" id="studio"><summary>Studio Dispatch: our own game, labeled</summary>
    <p>Ad · Our own studio's release. <b>{esc(own['name'])}</b>: {esc(own['text'])} {esc(', '.join(own['platforms']))} · {esc(own['genre'])} · {esc(own['price'])} · {esc(' · '.join(own['tags']))} · Made by the PlayPocket team. Rated by us? Never. It's our own game.</p>
    <p><a class="more" href="{esc(B.own_store_url(own, site, 'ios'))}" target="_blank" rel="noopener">Download on App Store ↗</a> &nbsp; <a class="more" href="{esc(B.own_store_url(own, site, 'android'))}" target="_blank" rel="noopener">Download on Google Play ↗</a> &nbsp; <a class="more" href="our-games.html">All our games →</a></p></details>
</section>
</main>
{footer(site)}
{data_script(data, "")}
</body>
</html>
"""


# ---------- review page ----------
def build_game_page(g: dict, data: dict, today_iso: str, ld_json: dict) -> str:
    site, games = data["site"], data["games"]
    canonical = f"{site['domain']}/games/{g['slug']}.html"
    og_path = f"media/og/{g['slug']}.jpg" if (ROOT / "media" / "og" / f"{g['slug']}.jpg").exists() else "media/og-vol01.jpg"
    hd = head(site, B.game_title(g, site), B.game_description(g), canonical, ld_json, prefix="../", og_path=og_path, preload="../" + g["cover_src"])
    faqs = "\n".join(f'  <details class="fold"{" open" if i == 0 else ""}><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>' for i, f in enumerate(g.get("faqs", [])))
    faq_block = f'<section class="sec" aria-labelledby="qh"><h2 id="qh" style="margin-bottom:16px">Quick Answers <span class="g">(FAQ)</span></h2>\n{faqs}\n</section>' if faqs else ""
    deep = f'<h2 id="wh" style="margin-top:8px">Why it made <span class="g">the PlayPocket Radar</span></h2><p class="lead">{esc(g["deep_review"])}</p>' if g.get("deep_review") else ""
    related = "".join(f'<div role="listitem">{row(x, "../", gid=False)}</div>' for x in B.related_games(g, games))
    side = "Our capture · plays sideways" if g.get("landscape") else "Our capture"
    spec = lambda k, name: f'<tr><th scope="row">{name}</th><td class="{esc(g[k + "_status"])}">{esc(g[k + "_label"])}</td></tr>'
    return f"""{hd}
<body>
{masthead("../", len(games), "games")}
<main id="main" class="wrap">
<nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#radar">Radar {esc(g['issue'])}</a> / {esc(g['name'])}</nav>
<h1 style="margin:8px 0">{esc(g['name'])} <span class="g">Fair-Play Review</span></h1>
<p class="sub" style="margin-bottom:16px">Played on a phone on {esc(B.pretty_date(g['tested_date']))}. {B.updated_stamp(B.game_updated(g))}. Fun score {esc(g['score'])}/5, money check: {esc(g['grade'])}. <a href="../how-we-test.html" style="color:var(--acc);text-decoration:underline">How we test</a></p>
<section class="page-top" id="g-{esc(g['slug'])}" aria-label="{esc(g['name'])} at a glance">
  <div class="pt-phone">{phone(g, "../", eager=True)}<p class="sub cap">{side}</p></div>
  <div class="pt-mid">{label(g, h="h2", short=True, page=True)}
    <div class="top-foot">{minus(g)}<div data-stores="{esc(g['slug'])}" data-name="{esc(g['name'])}">{stores(g)}</p></div>
      <p class="alt"><button type="button" class="fback" data-share="{esc(canonical)}" data-title="{esc(g['name'])} — PlayPocket Fair-Play Check">Share ↗</button></p></div></div>
  <div class="card cost" aria-labelledby="ch"><h2 id="ch" style="font-size:26px;margin-bottom:12px">Price, ads, timers, <span class="g">offline</span></h2>
    <table class="tbl"><tbody>{spec("price", "Price")}{spec("ads", "Ads")}{spec("timers", "Energy / timers")}{spec("offline", "Offline")}{spec("p2w", "Pay-to-win risk")}</tbody></table>
    <p class="sub" style="margin-top:12px">{esc(g['fairplay_score'])}</p></div>
</section>

<section class="sec two">
  <div aria-labelledby="sh"><h2 id="sh" style="margin-top:8px">What you <span class="g">actually do</span></h2><p class="lead">{esc(g['summary'])}</p></div>
  <div>{deep}</div>
</section>
<p class="linkrow"><a class="btn2" href="../game-finder.html">Find a game for you →</a><a class="btn2" href="../offline-games.html">More offline games →</a><a class="btn2" href="../no-pay-to-win.html">All no pay-to-win picks →</a></p>

{faq_block}

<section class="sec" aria-labelledby="ah"><div class="sec-head"><h2 id="ah">Keep <span class="g">exploring</span></h2><p class="lead">More hand-tested picks. Same five checks.</p></div>
  <div class="rows" role="list">{related}</div>
  <a class="more" href="../#radar">All Radar Picks →</a>
</section>
</main>
{footer(site, "../")}
{data_script(data, "../")}
</body>
</html>
"""


# ---------- video page ----------
def build_video_page(v: dict, data: dict, today_iso: str) -> str:
    site, games = data["site"], data["games"]
    canonical = f"{site['domain']}/{video_path(v)}"
    vg = B.video_games(v, games)
    names = ", ".join(g["name"] for g in vg)
    title = f"{v['title']}: the {len(vg)} games and what they cost · PlayPocket"
    desc = f"{names}: what each one really costs, with a direct link to your store."[:300]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "PlayPocket", "item": f"{site['domain']}/"},
            {"@type": "ListItem", "position": 2, "name": "Videos", "item": f"{site['domain']}/#videos"},
            {"@type": "ListItem", "position": 3, "name": v["title"], "item": canonical}]},
        B.video_schema(v, games, site)]}
    hd = head(site, title, desc, canonical, ld, prefix="../")
    by_slug = {g["slug"]: g for g in games}
    cards = []
    for i, g in enumerate(vg, 1):
        if g["reviewed"]:
            full = by_slug[g["slug"]]
            note = f'<a href="../games/{esc(g["slug"])}.html" style="text-decoration:underline">{esc(full["score"])}/5 PP score · full review →</a>'
        else:
            note = "Not scored yet. We list the price, not a score."
        fake = {"slug": g["slug"], "name": g["name"]}
        cards.append(f'<article class="xrow"><span class="num" aria-hidden="true">0{i}</span><div><h3>{esc(g["name"])}</h3><p class="price">{esc(g["cost"])}</p><p class="ns">{note}</p></div>'
                     f'<div class="st" data-stores="{esc(g["slug"])}" data-name="{esc(g["name"])}" data-line>{stores(fake, line=True)}</p></div></article>')
    shown = {g["slug"] for g in vg}
    more = [g for g in B.top_games(games, len(games)) if g["slug"] not in shown][:4]
    day = B.pretty_date(v["published"][:10]).split(",")[0]
    return f"""{hd}
<body>
{masthead("../", len(games), "video")}
<main id="main" class="wrap">
<nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#videos">From a video</a> / {esc(v['title'])}</nav>
<div class="vhead">
  <div class="phone" style="aspect-ratio:9/16"><video controls playsinline preload="none" poster="../media/reels/posters/{esc(v['file'])}.jpg" aria-label="{esc(v['title'])}"><source src="../media/reels/{esc(v['file'])}.mp4" type="video/mp4"></video></div>
  <div><div class="kick">You watched this · {esc(day)}</div><h1 style="margin:8px 0;font-size:clamp(26px,7.4vw,54px)">The {len(vg)} games <i>from the clip</i></h1>
    <p class="sub">{esc(v['title'])}. Real prices, straight to your store. No sign up.</p><p class="sub" style="margin-top:8px">{video_links(v, site)}</p></div>
</div>
<div class="xrows" style="border-top:1px solid var(--line)">{"".join(cards)}</div>

<section class="sec" aria-labelledby="mh"><div class="sec-head"><h2 id="mh">Games we <span class="g">scored</span></h2><p class="lead">Played first, then checked for price, ads and offline. Tap for the answer.</p></div>
  <div class="rows" role="list">{"".join(f'<div role="listitem">{row(g, "../", gid=False)}</div>' for g in more)}</div>
  <a class="more" href="../#radar">All {len(games)} →</a>
</section>
<section class="sec"><div class="card" style="display:grid;gap:12px"><h2>Not sure what to play? <span class="g">Five taps.</span></h2><a class="btn" href="../#finder">Find my game →</a></div></section>
</main>
{footer(site, "../")}
{data_script(data, "../")}
</body>
</html>
"""


# ---------- the other six pages (hubs, method, our games, 404, Game Finder shell) ----------
def page(hd: str, data: dict, prefix: str, active: str, body: str) -> str:
    return f"""{swap_css(hd)}
<body>
{masthead(prefix, len(data["games"]), active)}
<main id="main" class="wrap">
{body}
</main>
{footer(data["site"], prefix)}
{data_script(data, prefix)}
</body>
</html>
"""


def hub_game(g: dict, site: dict, eager: bool = False) -> str:
    full = f"{site['domain']}/games/{g['slug']}.html"
    side = "Our capture · plays sideways" if g.get("landscape") else "Our capture"
    spec = lambda k, name: f'<tr><th scope="row">{name}</th><td class="{esc(g[k + "_status"])}">{esc(g[k + "_label"])}</td></tr>'
    if g["media_type"] == "video":  # a short clip plays muted while the card is on screen (look_new.js); the cover is its poster
        shot = (f'<span class="phone"><video src="{esc(g["media_src"])}" poster="{esc(g["poster_src"])}" muted loop playsinline preload="none" '
                f'width="480" height="960" aria-label="{esc(g["alt"])}"></video></span>')
    else:
        shot = phone(g, "", eager=eager)  # the first two cards are on screen at once, so they do not wait
    return f"""<article class="card hubgame" id="g-{esc(g['slug'])}">
  <div class="hg-phone">{shot}<p class="sub cap">{side}</p></div>
  <div class="hg-lab">{label(g, short=True, page=True, bare=True)}</div>
  <div class="hg-body"><p class="lead">{esc(g['summary'])}</p>{minus(g)}
    <div data-stores="{esc(g['slug'])}" data-name="{esc(g['name'])}">{stores(g)}</p></div>
    <p class="alt"><a href="games/{esc(g['slug'])}.html">Full review &amp; FAQ →</a><button type="button" class="fback" data-share="{esc(full)}" data-title="{esc(g['name'])} — PlayPocket Fair-Play Check">Share ↗</button></p></div>
  <div class="hg-side"><h3 class="kick" style="margin-bottom:8px">Price, ads, timers, offline</h3>
    <table class="tbl"><tbody>{spec("price", "Price")}{spec("ads", "Ads")}{spec("timers", "Energy / timers")}{spec("offline", "Offline")}{spec("p2w", "Pay-to-win risk")}</tbody></table>
    <p class="sub" style="margin-top:12px">{esc(g['fairplay_score'])}</p></div>
</article>"""


def build_hub_page(data: dict, hd: str, active: str, h1_html: str, kicker: str, intro: str, games: list[dict], updated: str) -> str:
    a, _, b = h1_html.partition("<br>")
    body = f"""<nav class="crumb" aria-label="Breadcrumb"><a href="./">Home</a> / {esc(kicker)}</nav>
<h1 style="margin:8px 0">{a} <span class="g">{b}</span></h1>
<p class="lead">{esc(intro)}</p>
<p class="sub" style="margin:12px 0">{B.updated_stamp(updated)} · <a href="how-we-test.html" style="color:var(--acc);text-decoration:underline">How we test →</a></p>
<details class="fold"><summary>Compare all {len(games)} side by side</summary>{cmp_table(games, "")}</details>
<section class="sec hubgames" aria-label="{esc(kicker)}">
{chr(10).join(hub_game(g, data["site"], i < 2) for i, g in enumerate(games))}
</section>
<section class="sec"><div class="card" style="display:grid;gap:12px"><h2>Not sure what to play? <span class="g">Five taps.</span></h2><a class="btn" href="game-finder.html">Find my game →</a></div></section>"""
    return page(hd, data, "", active, body)


def build_method_page(data: dict, hd: str, updated: str, ceiling_html: str) -> str:
    site = data["site"]
    body = f"""<nav class="crumb" aria-label="Breadcrumb"><a href="./">Home</a> / How we test</nav>
<h1 style="margin:8px 0">How we test <span class="g">&amp; the PP Score</span></h1>
<p class="lead">What we check, how we score, and who is behind the site. {B.updated_stamp(updated)}.</p>

<section class="sec two" aria-label="PP Score, floor and ceiling">
  <div class="prose">
    <h2>The PP <span class="g">Score</span></h2>
    <p>The PP Score is our fun score out of 5. We give it after we have played the game on a phone. It says nothing about money: that is the Fair-Play check below, and it is kept separate on purpose.</p>
    <h2>The 3.0 <span class="g">floor</span></h2>
    <p>Below 3.0 we don't list it. 3.0 and up gets an honest score, good or not. A middling game stays on the site with its real score and an honest minus, so you can decide for yourself.</p>
    <h2>The 4.4 <span class="g">ceiling</span></h2>
    <p>{ceiling_html}</p>
  </div>
  <div class="card prose">
    <h2 style="font-size:26px">What a review <span class="g">shows</span></h2>
    <ul>
      <li>The test date and the date the page was last updated.</li>
      <li>The PP Score and the Fair-Play grade.</li>
      <li>The price label, offline result, ads, timers and pay-to-win notes.</li>
      <li>One "honest minus": the thing we would warn a friend about.</li>
    </ul>
    <p>Prices are US store prices at the time of writing and may differ in your region.</p>
  </div>
</section>

<section class="sec" aria-labelledby="fph">
  <div class="sec-head"><h2 id="fph">Fair-Play: <span class="g">five checks</span></h2><p class="lead">Five checks, same for every game. Separate from the PP Score.</p></div>
  <ul class="checks">
    <li class="check">{ICON['price']}<b>Price</b></li><li class="check">{ICON['ads']}<b>Ads</b></li><li class="check">{ICON['timers']}<b>Timers</b></li><li class="check">{ICON['offline']}<b>Offline</b></li><li class="check">{ICON['p2w']}<b>Pay-to-win</b></li>
  </ul>
  <dl class="gloss" style="margin-top:16px">
    <dt>01 Price</dt><dd>Free, free trial, premium or subscription, and the real unlock price.</dd>
    <dt>02 Ads</dt><dd>None, optional rewarded ads, or forced ads between rounds.</dd>
    <dt>03 Timers</dt><dd>Energy bars, cooldowns or wait-or-pay walls.</dd>
    <dt>04 Offline</dt><dd>Yes means it plays without internet. If that is only the developer's word, the label says so. If nobody says, it reads Unclear.</dd>
    <dt>05 Pay-to-win</dt><dd>Can money buy power over other players or past real skill?</dd>
    <dt class="grade clean">Clean</dt><dd>Pay once or never. Nothing hidden.</dd>
    <dt class="grade fair">Fair</dt><dd>A shop exists, but skill and time get you everywhere.</dd>
    <dt class="grade watch">Watch out</dt><dd>The store pushes hard. Play with eyes open.</dd>
    <dt class="grade trap">Trap</dt><dd>Built to drain wallets. If the game still scores 3.0 or up, we list it with this warning.</dd>
  </dl>
</section>

<section class="sec two" aria-label="Payment labels and disclosure">
  <div class="card prose">
    <h2 style="font-size:26px">The four payment <span class="g">labels</span></h2>
    <p>Every game gets exactly one of these. We only call a game "free" when it carries one of the first two labels.</p>
    <ul>
      <li><b>Truly Free:</b> free to download and play, with no in-app purchases.</li>
      <li><b>Free + Paid Extras:</b> free to download and play, with optional purchases on top, such as extra content, add-ons or cosmetics.</li>
      <li><b>Trial → Paid:</b> free to start, but the full game needs a paid unlock. We show the unlock price.</li>
      <li><b>Paid:</b> you pay before you play, with no free trial. We show the price.</li>
    </ul>
  </div>
  <div class="prose">
    <h2>Who is behind this <span class="g">(conflict of interest)</span></h2>
    __WHO__
    <p class="linkrow"><a class="btn2 line" href="./#radar">See the picks →</a><a class="btn2" href="offline-games.html">Offline games →</a></p>
  </div>
</section>"""
    return page(hd, data, "", "", body)


SHUT_CSS = r"""
/* Shutdown table: a table from 1100px up, one card per game below that. */
.shut{width:100%;border-collapse:separate;border-spacing:0;table-layout:fixed;border:1px solid var(--line);border-radius:22px;background:var(--surf);overflow:hidden}
.shut th,.shut td{text-align:left;vertical-align:top;padding:16px 12px;border-top:1px solid var(--line);overflow-wrap:anywhere}
.shut thead th{border-top:0;font:600 12px/1.3 var(--mono);letter-spacing:.5px;text-transform:uppercase;color:var(--muted);padding:12px}
.shut tr>:first-child{padding-left:20px}.shut tr>:last-child{padding-right:20px}
.shut .c1{width:15%}.shut .c2{width:14%}.shut .c3{width:17%}.shut .c4{width:18%}.shut .c5{width:20%}.shut .c6{width:16%}
.shut tbody th{font:900 18px/1.1 var(--sans);letter-spacing:-.02em;text-transform:uppercase;color:var(--fg)}
.shut tbody th small{display:block;font:400 12px/1.35 var(--mono);letter-spacing:0;text-transform:none;color:var(--muted);margin-top:6px}
.shut b{display:block;font:700 15px/1.3 var(--sans);color:var(--fg)}
.shut .ok b{color:var(--acc)}.shut .mid b{color:var(--warn)}.shut .bad b{color:#ff9a9e}
.shut p{font:400 13.5px/1.45 var(--sans);color:var(--soft);margin-top:4px}
.shut time{display:block;font:900 20px/1.1 var(--sans);letter-spacing:-.03em;color:var(--fg);white-space:nowrap}
.shut .src a{display:flex;align-items:center;min-height:44px;color:var(--acc);font:600 13px/1.35 var(--mono);text-decoration:underline;text-underline-offset:3px}
@media (max-width:1099px){
 .shut{display:block;border:0;background:none;border-radius:0;overflow:visible}
 .shut thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
 .shut tbody{display:grid;gap:16px}
 .shut tbody tr{display:block;border:1px solid var(--line);border-radius:22px;background:var(--surf);padding:16px}
 .shut tbody th,.shut tbody td{display:block;border-top:0;padding:0!important}
 .shut tbody th{font-size:22px}
 .shut tbody td{display:grid;grid-template-columns:96px minmax(0,1fr);gap:12px;border-top:1px solid var(--line);margin-top:12px;padding-top:12px!important}
 .shut tbody td::before{content:attr(data-k);font:600 12px/1.35 var(--mono);letter-spacing:.3px;text-transform:uppercase;color:var(--muted);padding-top:2px}
}
@media (min-width:700px) and (max-width:1099px){.shut tbody{grid-template-columns:1fr 1fr}}
"""


def build_shutdown_page(data: dict, hd: str, shut: dict, checked: str) -> str:
    def cell(k: str, v: list) -> str:
        return f'<td role="cell" class="{esc(v[0])}" data-k="{k}"><div><b>{esc(v[1])}</b><p>{esc(v[2])}</p></div></td>'

    rows = []
    for x in shut["games"]:
        mon, day, yr, _ = B.date_parts(x["last_day"])
        note = f'<p>{esc(x["last_note"])}</p>' if x["last_note"] else ""
        more = f'<p>{esc(x["source_note"])}</p>' if x.get("source_note") else ""
        links = "".join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(n)} ↗</a>' for n, u in x["sources"])
        rows.append(f"""<tr role="row" id="{esc(x['slug'])}"><th role="rowheader" scope="row">{esc(x['name'])}<small>{esc(x['maker'])}</small></th>
<td role="cell" data-k="Last day"><div><time datetime="{esc(x['last_day'])}">{mon.title()} {int(day)}, {yr}</time>{note}</div></td>
{cell("Get it now?", x["get"])}{cell("Works after", x["after"])}{cell("Money back", x["money"])}
<td role="cell" class="src" data-k="Source"><div><b>{esc(x['source_kind'])}</b>{more}{links}</div></td></tr>""")
    offline = [g for g in B.newest_first(data["games"]) if g["offline_label"] == "Yes"]  # only a plain Yes, no "per developer"
    names = ", ".join(f'<a href="games/{esc(g["slug"])}.html">{esc(g["name"])}</a>' for g in offline if g["slug"] != "ball-x-pit")  # its offline claim is not verified
    body = f"""<nav class="crumb" aria-label="Breadcrumb"><a href="./">Home</a> / Shutting down in 2027</nav>
<h1 style="margin:8px 0">Mobile games shutting down <span class="g">in 2027</span></h1>
<p class="lead">Last day, refunds, and what still works after. {len(rows)} games so far, soonest first. If a source doesn't say, the box says "Not confirmed".</p>
<p class="sub" style="margin:12px 0 24px">Sources read on <time datetime="{esc(shut['checked'])}">{checked}</time>. Dates can change, so open the source before you spend or delete anything.</p>
<table class="shut" role="table" aria-label="Mobile games shutting down in 2027">
<thead role="rowgroup"><tr role="row"><th role="columnheader" scope="col" class="c1">Game</th><th role="columnheader" scope="col" class="c2">Last day</th><th role="columnheader" scope="col" class="c3">Can you still get it</th><th role="columnheader" scope="col" class="c4">Works after</th><th role="columnheader" scope="col" class="c5">Money back</th><th role="columnheader" scope="col" class="c6">Source</th></tr></thead>
<tbody role="rowgroup">
{chr(10).join(rows)}
</tbody></table>
<section class="sec two" aria-label="Before the last day">
  <div class="prose">
    <h2>Before the <span class="g">last day</span></h2>
    <ul>
      <li><b>Minion Rush:</b> keep it installed. Once it is off your phone, there is no way to download it again. Gameloft suggests spending leftover currency before the online part ends.</li>
      <li><b>Pokémon UNITE:</b> update the game and don't delete it if you have unused paid gems. The Japanese notice says claims start inside the app, on version 1.25.1.2 or newer on phones. Want your records? Download the library data before the end.</li>
      <li><b>Rainbow Six Mobile:</b> if your purchase counts, ask for the refund by January 31, 2027.</li>
    </ul>
  </div>
  <div class="card prose">
    <h2 style="font-size:26px">Games that don't need <span class="g">a server</span></h2>
    <p>You can play these alone in airplane mode, so a server closing doesn't stop you: {names}.</p>
    <p>Did we miss a game or get a date wrong? Email <a href="mailto:{esc(data['site']['email'])}?subject=Game%20shutting%20down">{esc(data['site']['email'])}</a>.</p>
  </div>
</section>"""
    return page(hd, data, "", "", body).replace("</style>", SHUT_CSS + "</style>", 1)


def build_own_page(data: dict, hd: str) -> str:
    site = data["site"]
    blocks = []
    for o in data["own_games"]:
        shots = "".join(
            f'<span class="phone"><img src="{esc("media/cabinet_cover.jpg" if src == "media/cabinet_1.jpg" else src)}" alt="{esc(alt)}" width="360" height="640" loading="lazy" decoding="async"></span>'
            for src, alt in o["images"])
        links = [(lab, B.own_store_url(o, site, st)) for st, lab in (("ios", "App Store"), ("android", "Google Play")) if o.get(f"{st}_url")]
        btns = "".join(f'<a class="{"btn" if i == 0 else "btn2 line"}" href="{esc(u)}" target="_blank" rel="noopener">Download on {lab} ↗</a>' for i, (lab, u) in enumerate(links))
        row = lambda k, v: f'<tr><th scope="row">{k}</th><td>{v}</td></tr>'
        blocks.append(f"""<section class="sec own" id="{esc(o['slug'])}">
  <div class="shots">{shots}</div>
  <div class="own-main"><div class="label">
    <div class="kick">Ad · Our own studio's release</div>
    <h2 class="gname">{esc(o['name'])}</h2>
    <div class="scoreline"><span class="ownlab">Our own game</span></div>
    <p class="lead">{esc(o['text'])}</p>
    <div class="pills" style="margin-top:12px">{"".join(f'<span class="pill ok">{esc(t)}</span>' for t in o['tags'])}</div></div>
    <div class="owncta">{btns}</div>
  </div>
  <div class="card"><table class="tbl"><tbody>
    {row("Platform", esc(", ".join(o["platforms"])) + " · " + " &amp; ".join(lab for lab, _ in links))}{row("Genre", esc(o["genre"]))}{row("Price", esc(o["price"]))}{row("Made by", "The PlayPocket team")}
    <tr><th scope="row">Rated by us?</th><td class="mid">Never. It's our own game.</td></tr></tbody></table></div>
</section>""")
    body = f"""<nav class="crumb" aria-label="Breadcrumb"><a href="./">Home</a> / Our Games</nav>
<h1 style="margin:8px 0">Games <span class="g">made by us</span></h1>
<p class="lead">We make games too. These are ours, so this page is an ad and not a review: no PP Score, no Fair-Play grade. <a href="how-we-test.html" style="color:var(--acc);text-decoration:underline">Why we never score our own games</a></p>
{chr(10).join(blocks)}
<section class="sec"><div class="card" style="display:grid;gap:12px"><h2>Looking for <span class="g">a review?</span></h2><p class="lead" style="margin:0">Games by other studios, scored by us.</p><a class="btn" href="./#radar">Radar picks →</a></div></section>"""
    return page(hd, data, "", "", body).replace('window.PP_OWN=', 'window.PP_OWN=null&&')  # this page has no sheet for our own game


def build_404(data: dict, hd: str) -> str:
    body = """<section class="sec" style="padding:56px 0 24px">
  <div class="kick">Error 404 · Dead end</div>
  <h1 style="margin:12px 0">Nothing in this <span class="g">pocket.</span></h1>
  <p class="lead">The page you followed doesn't exist, but our tested mobile game picks and weekly news are one click away.</p>
  <p class="linkrow four"><a class="btn2 line" href="/">Back to Radar →</a><a class="btn2" href="/game-finder.html">Game Finder →</a><a class="btn2" href="/offline-games.html">Best Offline Games →</a><a class="btn2" href="/no-pay-to-win.html">No Pay-to-Win Hub →</a></p>
</section>"""
    return page(hd, data, "/", "", body)


# Game Finder keeps its own engine (game_finder.py); these give it the shared head, menu and footer.
FINDER_CSS = r"""
:root{--accent:var(--acc);--accent-ink:var(--ink);--line-strong:#3a4841}
.gf{padding:16px 0 24px!important;border-top:0}.gf-page .sec-head{padding:0!important}.gf-page .kicker{font:600 12px var(--mono);color:var(--acc);letter-spacing:1px;text-transform:uppercase}
.gf .verdict{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}.gf .score{font-size:40px}.gf .score small{font-size:13px}
.gf .stores{display:grid;gap:8px}.gf .stores.both{grid-template-columns:1fr 1fr}
.gf .st{display:grid;place-items:center;min-height:46px;padding:0 8px;border:1px solid var(--acc);border-radius:14px;color:var(--acc);font:600 12px var(--mono);letter-spacing:.5px;text-transform:uppercase;text-align:center}
.gf .btn-row{display:flex;flex-wrap:wrap;gap:8px}
.gf-share .btn{height:52px;padding:0 16px;border:1px solid var(--line);border-radius:14px;box-shadow:none;font-size:13px;letter-spacing:1px;display:inline-flex;align-items:center;gap:8px;width:auto}
.gf-share .btn.primary{border-color:var(--acc)}
.gf-card .minus{display:block}
.gf-card{padding:16px!important;border:1px solid var(--line)!important;border-radius:22px!important;background:var(--surf)!important}
.gf-pic{height:auto!important;padding:0!important;overflow:visible!important;background:none!important;box-shadow:none!important;border-radius:0!important}.gf-pic .phone{width:150px!important}
.gf-pay{border:0!important;padding:0!important}
.gf .gf-stores{display:grid;gap:0;justify-items:center}.gf .gf-stores .btn{width:100%}
.gf .gf-alt{display:inline-flex;align-items:center;min-height:44px;font:400 13px var(--mono);color:var(--soft);text-decoration:underline;text-underline-offset:3px}
.gf-card .mini{margin-top:0!important;text-align:center}.gf-opt{font-family:var(--sans)}
"""


def finder_parts(data: dict):
    def f_head(site, title, desc, canonical, ld_json):
        return head(site, title, desc, canonical, ld_json).replace("  </style>\n</head>", FINDER_CSS + "  </style>\n</head>")
    def f_mast(site, active=""):
        return masthead("", len(data["games"]), active)
    def f_foot(site):
        return "</main>\n" + footer(site) + "\n" + data_script(data, "")
    return f_head, f_mast, f_foot
