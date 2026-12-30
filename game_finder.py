"""
Game Finder page. Built by build_site.py on every run, so a new game in data/games.json joins the pool by itself.

Five rule-based questions -> up to three games from data/games.json.
Only games with a PP Score on this site are suggested; every result links to its store pages.
Everything shown comes from games.json: PP Score, Fair-Play grade, payment label,
offline/ads results and the honest minus. The only editorial part is the small
tag -> mood / session map below, used for soft ranking, never as a fact on screen.
No cookies, no storage, no third-party scripts beyond the site's Cloudflare beacon.
"""
from __future__ import annotations

import json
from pathlib import Path

from site_look import LOOK_JS

# Soft ranking only. Tags come from games.json.
MOOD_TAGS = {
    "calm": ["cozy", "idle", "farming", "casual"],
    "action": ["arcade", "runner", "racing", "roguelite", "sports"],
    "plan": ["strategy", "roguelite", "farming"],
    "words": ["puzzle", "trivia", "daily"],
}
SHORT_TAGS = ["daily", "trivia", "puzzle", "runner", "arcade", "casual", "idle", "racing"]
LONG_TAGS = ["strategy", "farming", "sports"]


def payment_kind(price_label: str) -> str:
    if price_label.startswith("Truly Free"):
        return "truly-free"
    if price_label.startswith("Free + Paid Extras"):
        return "free-extras"
    if price_label.startswith("Trial"):
        return "trial"
    return "paid"  # "Paid": pay up front, no trial


def first_sentence(text: str) -> str:
    """One concrete detail per game, taken from our own summary in games.json."""
    text = " ".join(text.split())
    cut = text.find(". ")
    if cut != -1 and cut < 25:  # too thin on its own, e.g. "You only move."
        nxt = text.find(". ", cut + 2)
        cut = nxt if nxt != -1 else -1
    return text if cut == -1 else text[: cut + 1]


def catalog(games: list[dict]) -> list[dict]:
    out = []
    for g in games:
        try:
            score = float(g["score"])
        except (TypeError, ValueError):
            continue
        if score < 3.0:  # floor rule: below 3.0 is never on the site
            continue
        out.append(
            {
                "slug": g["slug"],
                "cover": g["cover_src"],
                "thumb": f"media/thumb/{g['slug']}.webp" if (Path(__file__).resolve().parent / "media" / "thumb" / f"{g['slug']}.webp").exists() else g["cover_src"],
                "name": g["name"],
                "genre": g["genre"] + (" · plays sideways" if g.get("landscape") else ""),
                "score": g["score"],
                "grade": g["grade"],
                "gradeClass": g["grade_class"],
                "price": g["price_label"],
                "pay": payment_kind(g["price_label"]),
                "oneTime": "one-time-buy" in g["tags"],
                "offline": g["offline_status"] == "ok",
                "offlineLabel": g["offline_label"],
                # "None" or "None · developer says no ads"; "None found in store listing" is weaker and does not count
                "adsNone": g["ads_status"] == "ok" and g["ads_label"].split(" · ")[0].strip().lower() == "none",
                "adsOk": g["ads_status"] == "ok",
                "adsLabel": g["ads_label"],
                "minus": g["honest_minus"],
                "detail": first_sentence(g["summary"]),
                "tags": g["tags"],
            }
        )
    return out


PAGE_CSS = r"""
    .gf { padding: 28px var(--pad) 36px; border-top: 1px solid var(--line); }
    .gf [tabindex="-1"]:focus { outline: none; }
    .gf-progress { display: flex; justify-content: space-between; align-items: center; font-family: var(--mono); font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); margin-bottom: 14px; }
    .gf-bar { height: 3px; background: var(--line); margin-bottom: 26px; }
    .gf-bar i { display: block; height: 100%; width: 0; background: var(--accent); transition: width .25s; }
    .gf-q { font-size: clamp(26px, 6.4vw, 40px); font-weight: 900; letter-spacing: -.03em; line-height: 1.02; margin-bottom: 8px; }
    .gf-hint { color: var(--muted); font-size: 14px; margin-bottom: 20px; }
    .gf-opts { display: grid; gap: 10px; max-width: 640px; }
    .gf-opt { display: flex; justify-content: space-between; align-items: center; gap: 14px; width: 100%; text-align: left; padding: 18px 20px; min-height: 64px; color: var(--fg); font-family: var(--sans); font-size: 17px; font-weight: 700; cursor: pointer; border: 1px solid rgba(120,255,170,.24); border-radius: 14px; background: linear-gradient(180deg, rgba(255,255,255,.11), rgba(255,255,255,.02) 50%, rgba(30,215,96,.09)), #0B100D; box-shadow: inset 0 1px 0 rgba(255,255,255,.15); transition: .15s; }
    .gf-opt span { font-family: var(--mono); font-size: 11px; color: var(--accent); letter-spacing: .1em; }
    .gf-opt:hover, .gf-opt:focus-visible { border-color: var(--accent); box-shadow: inset 0 1px 0 rgba(255,255,255,.2), 0 0 26px rgba(30,215,96,.3); transform: translateX(3px); }
    .gf-back { margin-top: 18px; background: none; border: 0; color: var(--muted); font-family: var(--mono); font-size: 11px; letter-spacing: .1em; text-transform: uppercase; cursor: pointer; padding: 10px 0; }
    .gf-back:hover { color: var(--fg); }
    .gf-res-head { display: flex; justify-content: space-between; align-items: end; gap: 16px; flex-wrap: wrap; margin-bottom: 18px; }
    .gf-res-head h2 { font-size: clamp(28px, 6vw, 44px); font-weight: 900; letter-spacing: -.04em; line-height: .98; text-transform: uppercase; }
    .gf-answers { font-family: var(--mono); font-size: 11px; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); line-height: 1.7; }
    .gf-list { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
    .gf-card { padding: 14px; border: 1px solid rgba(120,255,170,.24); border-radius: 20px; display: flex; flex-direction: column; gap: 12px; background: linear-gradient(165deg, rgba(255,255,255,.10), rgba(12,17,14,.95) 24%, rgba(9,13,11,.97) 76%, rgba(30,215,96,.14)), #0B100D; }
    .gf-pic { display: block; height: 262px; padding-top: 20px; border-radius: 13px; overflow: hidden; background: radial-gradient(80% 90% at 50% 100%, rgba(30,215,96,.42), transparent 72%), #0A100D; box-shadow: 0 0 0 1px rgba(120,255,170,.16); }
    .gf-pic .phone { width: 168px; margin: 0 auto; transition: transform .25s; }
    .gf-pic:hover .phone { transform: translateY(-8px); }

    /* The question on one side, every game we played on the other: the ones that do not fit go dark */
    .gf-stage { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 44px; align-items: start; }
    .gf-pool { border: 1px solid rgba(120,255,170,.22); border-radius: 22px; padding: 18px; background: linear-gradient(160deg, rgba(255,255,255,.08), rgba(13,18,15,.94) 30%, rgba(30,215,96,.12)), #0B100D; box-shadow: 0 24px 60px -34px rgba(30,215,96,.6); }
    .gf-left { display: flex; align-items: baseline; gap: 10px; font-size: 15px; font-weight: 600; color: var(--soft); margin-bottom: 14px; }
    .gf-left b { font-size: 34px; font-weight: 900; letter-spacing: -.04em; line-height: 1; color: var(--accent); }
    .gf-wall { display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; }
    .gf-wall span { position: relative; display: block; border-radius: 12px; overflow: hidden; border: 1px solid rgba(30,215,96,.75); padding: 3px; background: #060807; box-shadow: 0 0 16px -4px rgba(30,215,96,.65); transition: opacity .45s, filter .45s, border-color .45s, box-shadow .45s, transform .45s; }
    .gf-wall img { width: 100%; height: auto; aspect-ratio: 1/2; object-fit: cover; border-radius: 9px; }
    .gf-wall .out { opacity: .26; filter: grayscale(1); border-color: var(--line-strong); box-shadow: none; transform: scale(.93); }
    .gf-rank { font-family: var(--mono); font-size: 11px; letter-spacing: .1em; color: var(--accent); text-transform: uppercase; }
    .gf-rank.near { color: var(--warn); }
    .gf-card h3 { font-size: 24px; font-weight: 900; letter-spacing: -.02em; line-height: 1.05; }
    .gf-card h3 a { text-decoration: none; }
    .gf-card h3 a:hover { color: var(--accent); }
    .gf-genre { font-family: var(--mono); font-size: 11px; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
    .gf-pay { font-family: var(--mono); font-size: 12px; color: var(--soft); border: 1px solid rgba(120,255,170,.22); border-radius: 10px; padding: 9px 12px; }
    .gf-why { font-size: 14.5px; line-height: 1.55; color: var(--fg); }
    .gf-why b { color: var(--accent); font-family: var(--mono); font-size: 11px; letter-spacing: .1em; text-transform: uppercase; display: block; margin-bottom: 4px; }
    .gf-card .minus { margin: 0; }
    .gf-card .st { min-height: 46px; font-size: 11px; }
    .gf-card .mini { margin-top: auto; font-family: var(--mono); font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--accent); text-decoration: none; padding-top: 6px; }
    .gf-few { margin: 0 0 16px; padding: 12px 14px; border-left: 3px solid var(--warn); background: rgba(245,197,66,.06); color: var(--soft); font-size: 14px; }
    .gf-share { margin-top: 22px; }
    .gf-share .btn { cursor: pointer; font-family: var(--mono); background: none; color: var(--fg); }
    .gf-share .btn.primary { background: var(--accent); color: var(--accent-ink); }
    .gf-msg { min-height: 20px; margin-top: 10px; font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--accent); }
    .gf-note { margin-top: 26px; color: var(--muted); font-size: 13px; line-height: 1.6; max-width: 640px; }
    .gf-note a { color: var(--accent); }
    @media (max-width: 860px) {
      .gf-list { grid-template-columns: 1fr; }
      .gf-stage { grid-template-columns: 1fr; gap: 18px; }
      .gf-pool { padding: 14px; order: -1; }
    }
    @media (max-width: 640px) {
      .gf { padding: 18px var(--pad) 26px; }
      .gf-page .sec-head { padding: 18px var(--pad) 16px; gap: 10px; }
      .gf-page .sec-head h1 br { display: none; }
      .gf-progress { margin-bottom: 10px; }
      .gf-bar { margin-bottom: 18px; }
      .gf-hint { margin-bottom: 14px; }
      .gf-opt { padding: 14px 16px; min-height: 56px; font-size: 16px; }
      .gf-left { margin-bottom: 10px; font-size: 14px; }
      .gf-left b { font-size: 26px; }
      .gf-stage { gap: 14px; }
      .gf-pool { padding: 11px 12px; border-radius: 16px; }
      .gf-wall { grid-template-columns: repeat(12, 1fr); gap: 4px; }
      .gf-wall img { border-radius: 4px; }
      .gf-wall span { border-radius: 6px; padding: 2px; }
      .gf-share .btn { flex: 1 1 100%; justify-content: space-between; }
    }
"""

PAGE_JS = r"""
<script>
(function () {
  var GAMES = __CATALOG__;
  var MOOD_TAGS = __MOOD__;
  var SHORT = __SHORT__, LONG = __LONG__;
  var Q = [
    { key: 'time', q: 'How long do you usually play?', hint: 'One sitting, roughly.',
      opts: [['short', 'A few minutes at a time'], ['long', 'Half an hour or more'], ['any', 'It depends']] },
    { key: 'net', q: 'Will you have internet?', hint: 'Pick no and we only show games that play without a connection.',
      opts: [['off', 'No. Plane, metro, no signal'], ['on', 'Usually yes']] },
    { key: 'ads', q: 'How do you feel about ads?', hint: 'From the ads line in our Fair-Play check.',
      opts: [['none', 'No ads at all'], ['optional', 'Optional ads are fine'], ['any', "I don't mind"]] },
    { key: 'pay', q: 'And paying for games?', hint: 'Every game carries one payment label.',
      opts: [['free', 'Free only, no shop'], ['extras', 'Free with an optional shop'], ['once', "I'd pay once for a good one"], ['any', 'Anything goes']] },
    { key: 'mood', q: 'What are you in the mood for?', hint: 'Last one.',
      opts: [['calm', 'Something calm'], ['action', 'Quick action'], ['plan', 'Thinking and planning'], ['words', 'Words and quizzes']] }
  ];

  var app = document.getElementById('gf');
  var answers = [];

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function has(g, list) { for (var i = 0; i < list.length; i++) if (g.tags.indexOf(list[i]) > -1) return true; return false; }
  function val(i) { return Q[i].opts[answers[i]][0]; }

  function passes(g, a) {
    if (a.net === 'off' && !g.offline) return false;
    if (a.ads === 'none' && !g.adsNone) return false;
    if (a.ads === 'optional' && !g.adsOk) return false;
    if (a.pay === 'free' && g.pay !== 'truly-free') return false;
    if (a.pay === 'extras' && (g.pay === 'paid' || g.pay === 'trial')) return false;
    return true;
  }

  // What stands between this game and a full match. Offline is never loosened: without a signal it would not run.
  function misses(g, a) {
    var m = [];
    if (a.net === 'off' && !g.offline) return null;
    if ((a.ads === 'none' && !g.adsNone) || (a.ads === 'optional' && !g.adsOk)) m.push('ads (' + g.adsLabel + ')');
    if (a.pay === 'free' && g.pay !== 'truly-free') m.push('price (' + g.price + ')');
    if (a.pay === 'extras' && (g.pay === 'paid' || g.pay === 'trial')) m.push('price (' + g.price + ')');
    return m;
  }

  // Fewer than three full matches: add games that miss exactly one answer, and say which one on the card.
  function close(a, n) {
    var pool = GAMES.filter(function (g) { var m = misses(g, a); g._miss = m && m.length === 1 ? m[0] : ''; return !!g._miss; });
    pool.forEach(function (g) { g._s = parseFloat(g.score) + fit(g, a); });
    pool.sort(function (x, y) { return y._s - x._s || parseFloat(y.score) - parseFloat(x.score); });
    return pool.slice(0, n);
  }

  function fit(g, a) {
    return (has(g, MOOD_TAGS[a.mood]) ? 1 : 0) + (a.time === 'short' && has(g, SHORT) ? 0.4 : 0) + (a.time === 'long' && has(g, LONG) ? 0.4 : 0);
  }

  function rank(a) {
    var pool = GAMES.filter(function (g) { return passes(g, a); });
    pool.forEach(function (g) {
      var s = parseFloat(g.score) + fit(g, a), hard = [], soft = [];
      // Hard reasons: the filters this game passed.
      if (a.net === 'off') hard.push('plays offline');
      if (a.ads === 'none') hard.push('has no ads');
      else if (a.ads === 'optional') hard.push(g.adsNone ? 'has no ads' : 'only shows ads you ask for');
      if (a.pay === 'free') hard.push('is truly free');
      // Soft reasons: what sets this game apart for these answers.
      if (a.pay === 'once' && (g.pay === 'paid' || g.pay === 'trial')) { s += 0.3; soft.push(g.pay === 'paid' ? 'is paid up front, nothing to buy after' : 'has a free trial, then one unlock'); }
      else if (a.pay !== 'free' && a.pay !== 'any' && g.pay === 'truly-free') soft.push('is truly free');
      else if (a.pay === 'extras' && g.pay === 'free-extras') soft.push('is free with an optional shop');
      if (a.time === 'short' && has(g, SHORT)) { soft.push('suits short sessions'); }
      if (a.time === 'long' && has(g, LONG)) { soft.push('holds up over long sessions'); }
      if (has(g, MOOD_TAGS[a.mood])) { soft.push({ calm: 'fits a calm mood', action: 'gives you quick action', plan: 'rewards planning', words: 'is a word or quiz game' }[a.mood]); }
      g._s = s;
      g._hard = hard;
      g._why = (hard.length ? [hard[0]] : []).concat(soft).slice(0, 2);
      if (g._why.length < 2 && hard.length > 1) g._why.push(hard[1]);
    });
    pool.sort(function (x, y) { return y._s - x._s || parseFloat(y.score) - parseFloat(x.score); });
    var top = pool.slice(0, 3);
    // If every pick got the same reasons, swap the second one for the game's own payment model.
    var leads = top.map(function (g) { return g._why.join('|'); });
    if (top.length > 1 && leads.every(function (l) { return l === leads[0]; })) {
      top.forEach(function (g) {
        var own = g.pay === 'truly-free' ? 'is truly free' : g.pay === 'free-extras' ? 'is free with an optional shop' : g.pay === 'paid' ? 'is paid up front, nothing to buy after' : 'has a free trial, then one unlock';
        g._why = (g._hard.length ? [g._hard[0]] : g._why.slice(0, 1)).concat(own === g._why[0] ? [] : [own]);
      });
    }
    return top;
  }

  function sentence(g) {
    if (g._miss) return 'Misses one of your answers: ' + g._miss + '. ' + g.detail;
    var p = g._why;
    var lead = p.length ? 'It ' + p.join(' and ') + '.' : 'One of the higher PP Scores for your answers.';
    return lead + ' ' + g.detail;
  }

  function stores(g) {
    // One filled button for the visitor's own store, the other store as a text link (same as the homepage)
    var and = /Android/.test(navigator.userAgent), order = and ? [['android', 'Google Play'], ['ios', 'App Store']] : [['ios', 'App Store'], ['android', 'Google Play']];
    var box = el('div', 'gf-stores');
    order.forEach(function (s, i) {
      var l = el('a', i ? 'gf-alt' : 'btn', (i ? '' : 'Get it on ') + s[1] + ' ↗');
      l.href = '/go/' + g.slug + '-' + s[0] + '.html'; l.target = '_blank'; l.rel = 'noopener';
      l.setAttribute('aria-label', 'Get ' + g.name + ' on ' + s[1]);
      box.appendChild(l);
    });
    return box;
  }

  function code() { return answers.map(function (n) { return n + 1; }).join(''); }

  function parseCode(c) {
    if (!/^\d{5}$/.test(c || '')) return null;
    var out = [];
    for (var i = 0; i < 5; i++) { var n = +c[i] - 1; if (n < 0 || n >= Q[i].opts.length) return null; out.push(n); }
    return out;
  }

  // Every game, with the ones the answers so far rule out going dark
  var wasIn = null;
  function pool() {
    var a = {}, n = 0, box = el('div', 'gf-pool'), top = el('div', 'gf-left'), wall = el('div', 'gf-wall'), now = {};
    answers.forEach(function (x, i) { a[Q[i].key] = Q[i].opts[x][0]; });
    GAMES.forEach(function (g) {
      var ok = passes(g, a), s = el('span'), im = el('img');
      now[g.slug] = ok; if (ok) n++;
      im.src = g.thumb; im.alt = g.name; im.width = 240; im.height = 480; s.title = g.name; s.appendChild(im); wall.appendChild(s);
      var before = wasIn ? wasIn[g.slug] : true;
      if (!before) s.className = 'out';
      if (before !== ok) requestAnimationFrame(function () { requestAnimationFrame(function () { s.className = ok ? '' : 'out'; }); });
    });
    wasIn = now;
    top.appendChild(el('b', '', String(n)));
    top.appendChild(el('span', '', n === 0 ? 'fit everything. We will show the closest ones.' : answers.length ? 'of ' + GAMES.length + ' games still fit' : 'games in the pool. Answer and watch it shrink.'));
    box.appendChild(top); box.appendChild(wall);
    return box;
  }

  function showQuestion() {
    var i = answers.length;
    app.innerHTML = '';
    var prog = el('div', 'gf-progress');
    prog.appendChild(el('span', '', 'Question ' + (i + 1) + ' of ' + Q.length));
    prog.appendChild(el('span', '', 'No sign up · nothing stored'));
    app.appendChild(prog);
    var bar = el('div', 'gf-bar'), fill = el('i');
    fill.style.width = (i / Q.length * 100) + '%';
    bar.appendChild(fill); app.appendChild(bar);
    var stage = el('div', 'gf-stage'), side = el('div'); stage.appendChild(side); app.appendChild(stage);
    var h = el('h2', 'gf-q', Q[i].q); h.tabIndex = -1; side.appendChild(h);
    side.appendChild(el('p', 'gf-hint', Q[i].hint));
    var opts = el('div', 'gf-opts'); opts.setAttribute('role', 'group'); opts.setAttribute('aria-label', Q[i].q);
    Q[i].opts.forEach(function (o, n) {
      var b = el('button', 'gf-opt'); b.type = 'button';
      b.appendChild(document.createTextNode(o[1]));
      b.appendChild(el('span', '', '0' + (n + 1)));
      b.addEventListener('click', function () { answers.push(n); answers.length === Q.length ? finish() : showQuestion(); });
      opts.appendChild(b);
    });
    side.appendChild(opts);
    stage.appendChild(pool());
    if (i > 0) {
      var back = el('button', 'gf-back', '← Back'); back.type = 'button';
      back.addEventListener('click', function () { answers.pop(); showQuestion(); });
      side.appendChild(back);
    }
    h.focus({ preventScroll: true });
  }

  function finish() {
    var url = location.pathname + '?a=' + code();
    try { history.replaceState(null, '', url); } catch (e) {}
    showResults();
  }

  function summary() {
    return Q.map(function (q, i) { return q.opts[answers[i]][1]; }).join(' · ');
  }

  function showResults() {
    var a = {}; Q.forEach(function (q, i) { a[q.key] = val(i); });
    var picks = rank(a), full = picks.length;
    picks.forEach(function (g) { g._miss = ''; });
    if (full < 3) picks = picks.concat(close(a, 3 - full));
    app.innerHTML = '';
    var head = el('div', 'gf-res-head');
    var hl = el('div');
    hl.appendChild(el('div', 'kicker', 'Your Game Finder result'));
    var h = el('h2', '', picks.length === 1 ? 'Your game' : 'Your ' + picks.length + ' games'); h.style.marginTop = '12px'; h.tabIndex = -1;
    if (!picks.length) h.textContent = 'Nothing fits yet';
    hl.appendChild(h); head.appendChild(hl);
    head.appendChild(el('p', 'gf-answers', summary()));
    app.appendChild(head);

    if (full < 3) {
      app.appendChild(el('p', 'gf-few', full
        ? 'Only ' + full + ' of the games we have played ' + (full === 1 ? 'fits' : 'fit') + ' every answer.' + (picks.length > full ? ' The rest miss one answer, and the card says which.' : ' Loosen one answer to see more.')
        : picks.length ? 'None of the games we have played fits all five answers. These miss just one, and the card says which.'
        : 'None of the games we have played fits all five answers. Loosen the internet, ads or payment answer and try again.'));
    }
    if (picks.length) {
      var list = el('div', 'gf-list');
      picks.forEach(function (g, n) {
        var c = el('article', 'gf-card');
        var pl = el('a', 'gf-pic'), pi = el('img'), ph = el('span', 'phone'); pl.href = 'games/' + g.slug + '.html'; pi.src = g.cover; pi.alt = g.name; pi.width = 480; pi.height = 960; ph.appendChild(pi); pl.appendChild(ph); c.appendChild(pl);
        c.appendChild(el('div', 'gf-rank' + (g._miss ? ' near' : ''), g._miss ? 'Close match' : '#' + (n + 1) + ' for you'));
        var h3 = el('h3'), link = el('a', '', g.name); link.href = 'games/' + g.slug + '.html'; h3.appendChild(link); c.appendChild(h3);
        c.appendChild(el('div', 'gf-genre', g.genre));
        var v = el('div', 'verdict'), sc = el('span', 'score', g.score); sc.appendChild(el('small', '', '/5 PP score'));
        v.appendChild(sc); v.appendChild(el('span', 'grade ' + g.gradeClass, 'Money: ' + g.grade)); c.appendChild(v);
        c.appendChild(el('div', 'gf-pay', g.price));
        if (a.net === 'off') c.appendChild(el('div', 'gf-pay', 'Offline: ' + g.offlineLabel));
        var why = el('p', 'gf-why'); why.appendChild(el('b', '', g._miss ? 'What does not fit' : 'Why this one')); why.appendChild(document.createTextNode(sentence(g))); c.appendChild(why);
        var m = el('div', 'minus'); m.appendChild(el('b', '', 'Honest minus')); m.appendChild(document.createTextNode(g.minus)); c.appendChild(m);
        c.appendChild(stores(g));
        var more = el('a', 'mini', 'Full review →'); more.href = 'games/' + g.slug + '.html'; c.appendChild(more);
        list.appendChild(c);
      });
      app.appendChild(list);
    }

    var row = el('div', 'btn-row gf-share'), msg = el('div', 'gf-msg'); msg.setAttribute('aria-live', 'polite');
    function btn(label, primary, fn) { var b = el('button', 'btn' + (primary ? ' primary' : ''), label); b.type = 'button'; b.addEventListener('click', fn); row.appendChild(b); return b; }
    var shareUrl = location.origin + location.pathname + '?a=' + code();
    if (picks.length) {
      btn('Share result ↗', true, function () {
        var text = 'My Game Finder picks: ' + picks.map(function (g) { return g.name + ' ' + g.score; }).join(', ');
        if (navigator.share) { navigator.share({ title: 'PlayPocket Game Finder', text: text, url: shareUrl }).catch(function () {}); }
        else copy();
      });
      btn('Copy link', false, copy);
      btn('Download card (PNG)', false, function () { drawCard(picks); });
    }
    btn('Start over', false, function () { answers = []; wasIn = null; try { history.replaceState(null, '', location.pathname); } catch (e) {} showQuestion(); });
    function copy() {
      var done = function () { msg.textContent = 'Link copied'; };
      if (navigator.clipboard) navigator.clipboard.writeText(shareUrl).then(done, function () { msg.textContent = shareUrl; });
      else msg.textContent = shareUrl;
    }
    app.appendChild(row); app.appendChild(msg);
    h.focus({ preventScroll: true });
    app.scrollIntoView({ block: 'start' });
  }

  var LOGO = 'M30 0h258c54 0 98 44 98 98v72c0 54-44 98-98 98H150c-16.6 0-30 13.4-30 30v122c0 16.6-13.4 30-30 30H30c-16.6 0-30-13.4-30-30V30C0 13.4 13.4 0 30 0zm172 57v154l133-77-133-77z';

  function wrap(ctx, text, x, y, maxW, lh, maxLines) {
    var words = text.split(' '), line = '', lines = 0;
    for (var i = 0; i < words.length; i++) {
      var test = line ? line + ' ' + words[i] : words[i];
      if (ctx.measureText(test).width > maxW && line) {
        if (lines === maxLines - 1) { while (ctx.measureText(line + '…').width > maxW) line = line.slice(0, -1); ctx.fillText(line + '…', x, y); return y + lh; }
        ctx.fillText(line, x, y); y += lh; lines++; line = words[i];
      } else line = test;
    }
    ctx.fillText(line, x, y); return y + lh;
  }

  function drawCard(picks) {
    var W = 1080, H = 1350, cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d');
    var go = function () {
      ctx.fillStyle = '#080A09'; ctx.fillRect(0, 0, W, H);
      ctx.fillStyle = 'rgba(30,215,96,.30)';
      for (var gx = 14; gx < W; gx += 36) for (var gy = 14; gy < H; gy += 36) ctx.fillRect(gx, gy, 2, 2);
      var glow = ctx.createRadialGradient(0, 0, 0, 0, 0, 700);
      glow.addColorStop(0, 'rgba(30,215,96,.16)'); glow.addColorStop(1, 'rgba(30,215,96,0)');
      ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H);
      ctx.save(); ctx.translate(72, 64); ctx.scale(0.11, 0.11); ctx.fillStyle = '#1ED760'; ctx.fill(new Path2D(LOGO)); ctx.restore();
      ctx.fillStyle = '#F2F4F3'; ctx.font = '600 26px "IBM Plex Mono", monospace'; ctx.textBaseline = 'alphabetic';
      ctx.fillText('PLAYPOCKET // HQ', 132, 102);
      ctx.fillStyle = '#1ED760'; ctx.font = '600 24px "IBM Plex Mono", monospace';
      ctx.fillText('MY GAME FINDER RESULT', 72, 196);
      ctx.fillStyle = '#F2F4F3'; ctx.font = '900 76px Inter, Helvetica, Arial, sans-serif';
      ctx.fillText(picks.length === 1 ? 'My game' : 'My ' + picks.length + ' games', 72, 280);
      ctx.fillStyle = '#8E9C94'; ctx.font = '400 24px "IBM Plex Mono", monospace';
      wrap(ctx, summary().toUpperCase(), 72, 330, W - 144, 34, 2);
      var top = 420, rowH = 260;
      picks.forEach(function (g, n) {
        var y = top + n * rowH;
        ctx.fillStyle = '#0D110F'; ctx.fillRect(72, y, W - 144, rowH - 24);
        ctx.strokeStyle = '#324039'; ctx.lineWidth = 2; ctx.strokeRect(72, y, W - 144, rowH - 24);
        ctx.fillStyle = '#1ED760'; ctx.font = '600 22px "IBM Plex Mono", monospace';
        ctx.fillText('#' + (n + 1), 104, y + 52);
        var fs = 46; ctx.fillStyle = '#F2F4F3';
        do { ctx.font = '900 ' + fs + 'px Inter, Helvetica, Arial, sans-serif'; fs -= 2; } while (fs > 30 && ctx.measureText(g.name).width > 620);
        wrap(ctx, g.name, 104, y + 112, 620, 50, 1);
        ctx.fillStyle = '#B8C4BE'; ctx.font = '400 23px "IBM Plex Mono", monospace';
        wrap(ctx, g.price, 104, y + 162, 620, 30, 1);
        ctx.fillStyle = '#8E9C94'; ctx.font = '400 21px Inter, Helvetica, Arial, sans-serif';
        wrap(ctx, 'Minus: ' + g.minus, 104, y + 202, 620, 28, 1);
        ctx.textAlign = 'right';
        ctx.fillStyle = '#F2F4F3'; ctx.font = '900 92px Inter, Helvetica, Arial, sans-serif';
        ctx.fillText(g.score, W - 150, y + 130);
        ctx.fillStyle = '#8E9C94'; ctx.font = '600 26px Inter, Helvetica, Arial, sans-serif';
        ctx.fillText('/5', W - 110, y + 130);
        ctx.font = '600 20px "IBM Plex Mono", monospace';
        var label = g.grade.toUpperCase(), lw = ctx.measureText(label).width + 28;
        ctx.fillStyle = g.gradeClass === 'watch' ? '#F5C542' : g.gradeClass === 'trap' ? '#E5484D' : '#1ED760';
        ctx.fillRect(W - 104 - lw, y + 158, lw, 40);
        ctx.fillStyle = '#050806'; ctx.fillText(label, W - 118, y + 186);
        ctx.textAlign = 'left';
      });
      ctx.fillStyle = '#1E2622'; ctx.fillRect(72, H - 150, W - 144, 2);
      ctx.fillStyle = '#B8C4BE'; ctx.font = '400 24px Inter, Helvetica, Arial, sans-serif';
      ctx.fillText('Every game played and scored by us. PP Score out of 5.', 72, H - 100);
      ctx.fillStyle = '#1ED760'; ctx.font = '600 26px "IBM Plex Mono", monospace';
      ctx.fillText('PLAYPOCKETHQ.COM/GAME-FINDER', 72, H - 58);
      cv.toBlob(function (blob) {
        var a = document.createElement('a');
        a.href = URL.createObjectURL(blob); a.download = 'playpocket-game-finder.png';
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
      }, 'image/png');
    };
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(go);
  }
  window.ppDrawCard = drawCard;

  var start = parseCode(new URLSearchParams(location.search).get('a'));
  // The homepage asks the first question itself and links here with that one answer (?a=1)
  var first = /^[1-9]$/.test(new URLSearchParams(location.search).get('a') || '') ? +new URLSearchParams(location.search).get('a') - 1 : -1;
  if (start) { answers = start; showResults(); }
  else { if (first > -1 && first < Q[0].opts.length) answers = [first]; showQuestion(); }
})();
</script>
"""


def build_game_finder_page(site, games, render_head, render_masthead, render_footer, esc) -> str:
    canonical = f"{site['domain']}/game-finder.html"
    title = "Game Finder: 3 Mobile Games Picked for You · PlayPocket"
    desc = "Answer five quick questions and get up to three mobile games we played and scored ourselves, with the PP Score, payment label and honest minus."
    ld_json = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "@id": f"{canonical}#webpage",
        "url": canonical,
        "name": title,
        "description": desc,
        "inLanguage": "en-US",
        "isPartOf": {"@id": f"{site['domain']}/#website"},
    }
    head = render_head(site, title, desc, canonical, ld_json)
    head = head.replace("  </style>\n</head>", PAGE_CSS + "  </style>\n</head>")
    cat = catalog(games)
    js = (
        PAGE_JS.replace("__CATALOG__", json.dumps(cat, ensure_ascii=False).replace("</", "<\\/"))
        .replace("__MOOD__", json.dumps(MOOD_TAGS))
        .replace("__SHORT__", json.dumps(SHORT_TAGS))
        .replace("__LONG__", json.dumps(LONG_TAGS))
    )
    return f"""{head}
<body>
{render_masthead(site, active="finder")}
  <main id="main" class="wrap gf-page">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="./">Home</a> <span>/</span> <span>Game Finder</span>
    </nav>
    <div class="sec-head">
      <h1 style="margin:8px 0">Game <span class="g">Finder</span></h1>
      <p class="lead">Tell us how you play and we find you a game. Five quick questions, and we have played every game in here ourselves.</p>
    </div>
    <section class="gf" id="gf" aria-live="polite">
      <noscript><p class="gf-hint">The Game Finder needs JavaScript. You can still browse <a href="./#radar" style="color:var(--accent)">all tested games</a>.</p></noscript>
    </section>
    <section class="gf" style="padding-top:0;border-top:0">
      <p class="gf-note">We only suggest games we have played on a phone. Nothing below 3.0 makes the site, so a middling game can still show up here with its real score. Offline and ads answers come from the Fair-Play check on each review page. No sign up, no cookies, your answers live only in the link. <a href="how-we-test.html">How we test</a></p>
    </section>
{render_footer(site)}
{js}
</body>
</html>
"""
