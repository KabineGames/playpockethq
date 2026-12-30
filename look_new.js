(function () {
  'use strict';
  var G = window.PP_GAMES || [];
  var OWN = window.PP_OWN || null, BASE = window.PP_BASE || '';
  var ua = navigator.userAgent, isAnd = /Android/.test(ua);
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $(s, r) { return (r || document).querySelector(s); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function byslug(s) { if (OWN && s === OWN.slug) return OWN; for (var i = 0; i < G.length; i++) if (G[i].slug === s) return G[i]; return null; }
  function go(slug, os) { return '/go/' + slug + '-' + os + '.html'; }
  function review(g) { return BASE + 'games/' + g.slug + '.html'; }

  var SV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">';
  var ICON = {
    price: SV + '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.2"/></svg>',
    ads: SV + '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9.5l5 2.5-5 2.5z"/></svg>',
    offline: SV + '<path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg>'
  };

  // One filled green button: the visitor's own store. The other store is a text link.
  function stores(slug, name, extra, line) {
    var a = isAnd ? ['android', 'Google Play'] : ['ios', 'App Store'], b = isAnd ? ['ios', 'App Store'] : ['android', 'Google Play'];
    return ['<div class="cta"' + (extra ? '' : ' style="grid-template-columns:1fr"') + '><a class="' + (line ? 'btn2 line' : 'btn') + '" href="' + go(slug, a[0]) + '" target="_blank" rel="noopener" aria-label="Get ' + esc(name) + ' on ' + a[1] + '">Get it on ' + a[1] + ' ↗</a>' + (extra || '') + '</div>',
      '<a href="' + go(slug, b[0]) + '" target="_blank" rel="noopener" aria-label="Get ' + esc(name) + ' on ' + b[1] + '">' + b[1] + ' ↗</a>'];
  }
  function phone(g, cls, eager) {
    return '<span class="phone' + (cls ? ' ' + cls : '') + '"><img src="' + (cls === 's' && g.thumb ? g.thumb : g.img) + '" alt="' + (eager === 'alt' || eager === true ? esc(g.name) + ' gameplay on a phone' : '') + '" width="480" height="960"' + (eager === true ? ' fetchpriority="high"' : ' loading="lazy"') + ' decoding="async"></span>';
  }
  function scoreOf(g, size) {
    if (g.own) return '<span class="ownlab">Our own game</span>';
    return '<span class="score' + (size ? ' ' + size : '') + '">' + g.score + '<small>/5</small></span>';
  }
  function money(g, full) { return '<span class="grade ' + g.gc + '">Money: ' + esc(full || g.gc !== 'watch' ? g.grade : 'Pushy shop') + '</span>'; }
  function fact(c, icon, label, text, more) { return '<li class="' + c + '">' + ICON[icon] + '<div><u>' + label + '</u><p>' + esc(text) + '</p>' + (more || '') + '</div></li>'; }
  // The honest label: the same four lines at every size.
  function label(g, o) {
    o = o || {};
    var h = o.h || 'h3', head = (o.kick ? '<div class="kick">' + o.kick + '</div>' : '') +
      '<' + h + ' class="gname"' + (o.id ? ' id="' + o.id + '"' : '') + '>' + esc(g.name) + '</' + h + '>' +
      (o.short ? '' : '<div class="gdev">' + esc(g.dev + ' · ' + g.genre) + '</div>') + '<div class="scoreline">' + scoreOf(g) + '</div>';
    if (g.own) return '<div class="label' + (o.bare ? ' bare' : '') + '">' + head + '<ul class="facts">' + fact('mid', 'price', 'PRICE', g.price) + g.facts.map(function (f) { return '<li><span></span><div><p>' + esc(f) + '</p></div></li>'; }).join('') + '</ul></div>';
    return '<div class="label' + (o.bare ? ' bare' : '') + '">' + head + '<ul class="facts">' +
      fact(g.sp[0], 'price', 'PRICE', o.short ? g.sp[1] : g.price, money(g, !o.short)) + fact(g.sa[0], 'ads', 'ADS', o.short ? g.sa[1].replace('Ads: ', '') : g.ads) +
      fact(g.so[0], 'offline', 'OFFLINE', o.short ? g.so[1].replace('Offline: ', '') : g.off) + '</ul></div>';
  }
  function foot(g, o) {
    o = o || {};
    if (g.own) {
      var p1 = isAnd ? [g.android, 'Google Play'] : [g.ios, 'App Store'], p2 = isAnd ? [g.ios, 'App Store'] : [g.android, 'Google Play'];
      return '<p class="minus" style="border-color:var(--muted)"><b style="color:var(--muted)">RATED BY US?</b>Never. It\'s our own game, so it carries no score.</p>' +
        '<div class="cta" style="grid-template-columns:1fr"><a class="btn2 line" href="' + esc(p1[0]) + '" target="_blank" rel="noopener">Download on ' + p1[1] + ' ↗</a></div>' +
        '<p class="alt"><a href="' + esc(p2[0]) + '" target="_blank" rel="noopener">' + p2[1] + ' ↗</a><a href="' + BASE + 'our-games.html">All our games →</a></p>';
    }
    var s = stores(g.slug, g.name, o.extra);
    return '<p class="minus"><b>HONEST MINUS</b>' + esc(g.minus) + '</p>' + s[0] + '<p class="alt">' + s[1] + (o.noReview ? '' : '<a href="' + review(g) + '">Full review →</a>') + '</p>';
  }
  function say(g) { return g.own ? g.name + ', our own game, not scored. Open details' : g.name + ', ' + g.score + ' out of 5. ' + g.sp[1] + ', ' + g.sa[1] + ', ' + g.so[1] + '. Open details'; }
  function midHTML(g, extraCls) {
    return '<a href="' + (g.own ? BASE + 'our-games.html' : review(g)) + '" class="tile open' + (extraCls ? ' ' + extraCls : '') + '" id="g-' + g.slug + '" data-slug="' + g.slug + '" aria-haspopup="dialog" aria-label="' + esc(say(g)) + '">' + phone(g, 'm') +
      '<h3>' + esc(g.name) + '</h3><div class="meta">' + scoreOf(g, 's3') + '</div><p class="price">' + esc(g.own ? g.price : g.sp[1]) + '</p>' + (g.own ? '' : money(g)) + '</a>';
  }
  function rowHTML(g, why, id) {
    return '<a href="' + review(g) + '" class="row open"' + (id ? ' id="g-' + g.slug + '"' : '') + ' data-slug="' + g.slug + '" aria-haspopup="dialog" aria-label="' + esc(say(g)) + '">' + phone(g, 's') +
      '<div><h3>' + esc(g.name) + '</h3><p class="price">' + esc(g.sp[1]) + '<br>' + money(g) + '</p><div class="pills"><span class="pill ' + g.sa[0] + '">' + esc(g.sa[1]) + '</span><span class="pill ' + g.so[0] + '">' + esc(g.so[1]) + '</span></div>' + (why || '') + '</div>' +
      '<div class="r"><span class="score s2">' + g.score + '<small>/5</small></span><span class="arr" aria-hidden="true">→</span></div></a>';
  }

  // Details sheet
  var dlg = $('#sheet'), last = null;
  function openSheet(g, from) {
    last = from || null;
    $('#sheetBody').innerHTML = '<div class="sheet-grid">' + phone(g, '', 'alt') + label(g, { id: 'sheetTitle', h: 'h2', bare: true }) + '</div><p class="lead" style="margin:16px 0">' + esc(g.detail) + '</p>' + (g.own ? '' : '<p class="sub" style="margin-bottom:16px">Energy / timers: ' + esc(g.timers) + '<br>Pay-to-win risk: ' + esc(g.p2w) + '<br>' + esc(g.fair) + '</p>') + foot(g);
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    $('.x', dlg).focus();
  }
  if (dlg) {
    $('.x', dlg).addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('close', function () { if (last) last.focus(); });
    document.addEventListener('click', function (e) { var t = e.target.closest('.open'); if (t && !e.metaKey && !e.ctrlKey) { var g = byslug(t.getAttribute('data-slug')); if (g) { e.preventDefault(); openSheet(g, t); } } });
  }

  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var raf = 0, mx = 0, my = 0, root = document.documentElement;
    addEventListener('pointermove', function (e) { mx = e.clientX; my = e.clientY; if (!raf) raf = requestAnimationFrame(function () { raf = 0; root.style.setProperty('--mx', mx + 'px'); root.style.setProperty('--my', my + 'px'); }); }, { passive: true });
  }
  var io = (!calm && 'IntersectionObserver' in window) ? new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px 60px 0px' }) : null;
  function rise(root) { (root || document).querySelectorAll('.rise:not(.in)').forEach(function (el) { if (io && el.getBoundingClientRect().top > innerHeight) io.observe(el); else el.classList.add('in'); }); }

  // First screen: three phones, one label. "Pick one" deals every game once before any repeats.
  var fan = $('#fan'), lab = $('#heroLab'), ft = $('#heroFoot');
  if (fan) {
    var trio = [G[0], G[1], G[2]], front = 0, bag = [], picked = false, left = $('#bagLeft');
    var pos = function (i) { return i === front ? 'front' : i === (front + 1) % 3 ? 'right' : 'left'; };
    var paintFan = function () {
      fan.innerHTML = trio.map(function (g, i) { return '<button type="button" class="fp ' + pos(i) + '" data-i="' + i + '" aria-label="Show ' + esc(g.name) + '"' + (i === front ? ' aria-current="true"' : '') + '>' + phone(g, '', i === front ? true : false) + '</button>'; }).join('');
    };
    var paintLabel = function (anim) {
      var g = trio[front];
      lab.innerHTML = label(g, { h: 'h2', short: true, kick: picked ? 'Picked for you' : (g === G[0] ? 'Newest review' : g === G[1] ? 'New review' : 'Also tested') });
      ft.innerHTML = foot(g, { extra: '<button type="button" class="btn2" id="pick" aria-label="Pick another game for me">Pick one ↻</button>' });
      if (anim && !calm) [lab, ft].forEach(function (el) { el.classList.remove('swap'); void el.offsetWidth; el.classList.add('swap'); });
    };
    var deal = function () {
      if (!bag.length) { bag = G.filter(function (x) { return trio.indexOf(x) < 0; }); for (var i = bag.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = bag[i]; bag[i] = bag[j]; bag[j] = t; } }
      trio[front] = bag.pop(); picked = true; paintFan(); paintLabel(true);
      if (left) left.textContent = bag.length ? bag.length + ' more in the bag' : 'That was all ' + G.length + '. Next tap starts over.';
    };
    fan.addEventListener('click', function (e) {
      var b = e.target.closest('.fp'); if (!b) return;
      var i = +b.getAttribute('data-i');
      if (i === front) { openSheet(trio[front], b); return; }
      front = i; picked = false;
      fan.querySelectorAll('.fp').forEach(function (el, k) { el.className = 'fp ' + pos(k); if (k === front) el.setAttribute('aria-current', 'true'); else el.removeAttribute('aria-current'); });
      paintLabel(true);
    });
    ft.addEventListener('click', function (e) { if (e.target.closest('#pick')) { deal(); var p = $('#pick'); if (p) p.focus(); } });
    var p2 = $('#pick2'); if (p2) p2.addEventListener('click', function () { deal(); scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' }); });
    paintFan(); paintLabel(false);
  }

  // Shelf: two mid phones and our own game first, then rows
  var mids = $('#mids'), rows = $('#rows'), chips = $('#chips');
  var F = {
    all: ['All', function () { return true; }],
    offline: ['Offline', function (g) { return g.offline; }],
    noads: ['No forced ads', function (g) { return g.adsOk; }],
    free: ['Truly free', function (g) { return g.pay === 'truly-free'; }],
    once: ['Pay once', function (g) { return g.oneTime; }],
    nop2w: ['No pay-to-win', function (g) { return g.tags.indexOf('no-p2w') > -1; }]
  };
  function applyFilter(k) {
    if (!F[k]) k = 'all';
    var list = G.filter(F[k][1]);
    if (k === 'all') list = list.slice(1).concat(list[0]); // the first screen already shows the newest one
    var a = list[0], b = list[1], rest = list.slice(2);
    mids.innerHTML = (a ? '<div class="featwrap">' + midHTML(a) + '<div class="featlab">' + label(a, { bare: true }) + '<p class="minus" style="margin-top:16px"><b>HONEST MINUS</b>' + esc(a.minus) + '</p></div></div>' : '') +
      (b ? midHTML(b) : '') + (k === 'all' && OWN ? midHTML(OWN) : '');
    rows.innerHTML = rest.map(function (g) { return '<div class="rise" role="listitem">' + rowHTML(g, '', true) + '</div>'; }).join('');
    rows.style.display = rest.length ? '' : 'none';
    chips.querySelectorAll('.chip').forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-f') === k ? 'true' : 'false'); });
    $('#count').textContent = list.length + ' of ' + G.length + ' games' + (k === 'all' && OWN ? ', plus one of our own (never scored).' : '.');
    rise(rows);
  }
  if (mids && chips) {
    chips.innerHTML = Object.keys(F).map(function (k) { return '<button type="button" class="chip" data-f="' + k + '" aria-pressed="false"><span>' + F[k][0] + ' ' + G.filter(F[k][1]).length + '</span></button>'; }).join('');
    chips.addEventListener('click', function (e) { var c = e.target.closest('.chip'); if (c) applyFilter(c.getAttribute('data-f')); });
    var fromHash = function () { var h = location.hash.slice(1); if (F[h] && h !== 'all') { applyFilter(h); $('#radar').scrollIntoView(); return true; } return false; };
    if (!fromHash()) applyFilter('all');
    addEventListener('hashchange', fromHash);
  }

  // Game Finder: the live site's five questions and rules
  var gf = $('#gf'), side = $('#gfSide');
  if (gf) {
    var MOOD = { calm: ['cozy', 'idle', 'farming', 'casual'], action: ['arcade', 'runner', 'racing', 'roguelite', 'sports'], plan: ['strategy', 'roguelite', 'farming'], words: ['puzzle', 'trivia', 'daily'] };
    var SHORT = ['daily', 'trivia', 'puzzle', 'runner', 'arcade', 'casual', 'idle', 'racing'], LONG = ['strategy', 'farming', 'sports'];
    var Q = [
      ['time', 'How long do you usually play?', 'One sitting, roughly.', [['short', 'A few minutes at a time'], ['long', 'Half an hour or more'], ['any', 'It depends']]],
      ['net', 'Will you have internet?', 'Pick no and we only show games that play without a connection.', [['off', 'No. Plane, metro, no signal'], ['on', 'Usually yes']]],
      ['ads', 'How do you feel about ads?', 'From the ads line in our Fair-Play check.', [['none', 'No ads at all'], ['optional', 'Optional ads are fine'], ['any', "I don't mind"]]],
      ['pay', 'And paying for games?', 'Every game carries one payment label.', [['free', 'Free only, no shop'], ['extras', 'Free with an optional shop'], ['once', "I'd pay once for a good one"], ['any', 'Anything goes']]],
      ['mood', 'What are you in the mood for?', 'Last one.', [['calm', 'Something calm'], ['action', 'Quick action'], ['plan', 'Thinking and planning'], ['words', 'Words and quizzes']]]
    ];
    var A = {}, step = 0;
    var has = function (g, l) { return !!l && l.some(function (t) { return g.tags.indexOf(t) > -1; }); };
    var misses = function (g) {
      var m = [];
      if (A.net === 'off' && !g.offline) return null;
      if ((A.ads === 'none' && !g.adsNone) || (A.ads === 'optional' && !g.adsOk)) m.push('ads (' + g.ads + ')');
      if ((A.pay === 'free' && g.pay !== 'truly-free') || (A.pay === 'extras' && (g.pay === 'paid' || g.pay === 'trial'))) m.push('price (' + g.price + ')');
      return m;
    };
    var fit = function (g) { return (has(g, MOOD[A.mood]) ? 1 : 0) + (A.time === 'short' && has(g, SHORT) ? .4 : 0) + (A.time === 'long' && has(g, LONG) ? .4 : 0) + (A.pay === 'once' && g.oneTime ? .3 : 0); };
    var sorter = function (x, y) { return (parseFloat(y.score) + fit(y)) - (parseFloat(x.score) + fit(x)); };
    var whyOf = function (g) {
      var w = [];
      if (A.net === 'off') w.push('plays offline');
      if (A.ads === 'none') w.push('has no ads'); else if (A.ads === 'optional') w.push(g.adsNone ? 'has no ads' : 'only shows ads you ask for');
      if (g.pay === 'truly-free') w.push('is truly free');
      if (A.time === 'short' && has(g, SHORT)) w.push('suits short sessions');
      if (A.time === 'long' && has(g, LONG)) w.push('holds up over long sessions');
      if (has(g, MOOD[A.mood])) w.push({ calm: 'fits a calm mood', action: 'gives you quick action', plan: 'rewards planning', words: 'is a word or quiz game' }[A.mood]);
      return w.slice(0, 2);
    };
    var paintSide = function (full) {
      if (!side) return;
      var g = full[0];
      side.innerHTML = g ? phone(g, '', 'alt') + '<div><p class="sub">' + (step ? (step < Q.length ? 'Best match so far' : 'Your best match') : 'Highest score so far') + '</p><p style="font-weight:800">' + esc(g.name) + '</p></div>' : '<p class="sub">Nothing fits every answer yet.</p>';
    };
    var render = function (focus) {
      var full = G.filter(function (g) { var m = misses(g); return m && !m.length; }).sort(sorter);
      var dots = '<div class="steps" aria-hidden="true">' + Q.map(function (q, i) { return '<i' + (i < step ? ' class="on"' : '') + '></i>'; }).join('') + '</div>';
      if (step < Q.length) {
        var q = Q[step];
        gf.innerHTML = '<div class="kick">Question ' + (step + 1) + ' of ' + Q.length + '</div>' + dots + '<h3 class="fq" id="fq" tabindex="-1">' + q[1] + '</h3><p class="fhint">' + q[2] + '</p><div class="opts">' +
          q[3].map(function (o) { return '<button type="button" class="opt" data-v="' + o[0] + '">' + esc(o[1]) + '</button>'; }).join('') + '</div>' +
          (step ? '<button type="button" class="fback" data-back>← Back</button>' : '');
      } else {
        var top = full.slice(0, 3);
        var near = top.length < 3 ? G.filter(function (g) { var m = misses(g); return m && m.length === 1; }).sort(sorter).slice(0, 3 - top.length) : [];
        var html = top.map(function (g) { var w = whyOf(g); return '<div role="listitem">' + rowHTML(g, w.length ? '<p class="why">It ' + esc(w.join(' and ')) + '.</p>' : '') + '</div>'; }).join('') +
          near.map(function (g) { return '<div role="listitem">' + rowHTML(g, '<p class="why miss">Close. Misses your answer on ' + esc(misses(g)[0]) + '.</p>') + '</div>'; }).join('');
        gf.innerHTML = '<div class="kick">Your picks</div>' + dots + '<h3 class="fq" id="fq" tabindex="-1">' + (top.length ? (top.length === 1 ? 'One game fits' : top.length + ' games fit') : (near.length ? 'Nothing fits all five' : 'No match in our ' + G.length)) + '</h3>' +
          '<p class="fhint">' + (top.length ? 'Tap a game for its store link.' + (near.length ? ' The rest miss one answer; we say which.' : '') : near.length ? 'These miss exactly one of your answers; we say which.' : 'We only suggest games we played. Try loosening one answer.') + '</p>' +
          (html ? '<div class="rows" style="display:block;margin-top:0" role="list">' + html + '</div>' : '') + '<button type="button" class="fback" data-again>↻ Start over</button>';
      }
      paintSide(full);
      if (focus) { var h = $('#fq'); if (h) h.focus({ preventScroll: true }); }
    };
    gf.addEventListener('click', function (e) {
      var o = e.target.closest('.opt');
      if (o) { A[Q[step][0]] = o.getAttribute('data-v'); step++; render(true); return; }
      if (e.target.closest('[data-back]')) { step--; delete A[Q[step][0]]; render(true); }
      if (e.target.closest('[data-again]')) { step = 0; A = {}; render(true); }
    });
    render(false);
  }

  // Inner pages
  document.querySelectorAll('[data-rows]').forEach(function (el) {
    el.innerHTML = el.getAttribute('data-rows').split(',').map(function (s) { var g = byslug(s); return g ? '<div class="rise" role="listitem">' + rowHTML(g) + '</div>' : ''; }).join('');
  });
  // Play clips only while on screen (same rule the cards always had); never with "reduce motion" on
  (function () {
    var vids = document.querySelectorAll('.hg-phone video');
    if (!vids.length || calm || !('IntersectionObserver' in window)) return;
    var vio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) e.target.play().catch(function(){}); else e.target.pause();
      });
    }, { threshold: 0.35 });
    vids.forEach(function (v) { vio.observe(v); });
  })();
  document.querySelectorAll('[data-share]').forEach(function (b) {
    b.addEventListener('click', function () {
      var d = { title: b.getAttribute('data-title'), url: b.getAttribute('data-share') };
      if (navigator.share) navigator.share(d).catch(function () {});
      else if (navigator.clipboard) navigator.clipboard.writeText(d.url).then(function () { b.textContent = 'Link copied'; });
    });
  });
  document.querySelectorAll('[data-store]').forEach(function (a) {
    var has = (a.getAttribute('data-os') || 'ios android').split(' '), os = has.indexOf(isAnd ? 'android' : 'ios') > -1 ? (isAnd ? 'android' : 'ios') : has[0];
    a.href = go(a.getAttribute('data-store'), os);
    a.setAttribute('aria-label', 'Get ' + a.getAttribute('data-name') + ' on ' + (os === 'android' ? 'Google Play' : 'App Store'));
  });
  if (isAnd) document.querySelectorAll('[data-stores]').forEach(function (el) { var s = stores(el.getAttribute('data-stores'), el.getAttribute('data-name'), '', el.hasAttribute('data-line')); el.innerHTML = s[0] + '<p class="alt">' + s[1] + '</p>'; });
  document.querySelectorAll('[data-n]').forEach(function (el) { el.textContent = G.length; });
  rise();
})();
