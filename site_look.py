"""
The look of playpockethq.com: neon dot ground, glass tabs, framed covers, and the two homepage toys
(shuffle and the first Game Finder question). build_site.py puts LOOK_CSS after its base styles and
LOOK_JS at the end of every page.

Desktop and phone are two layouts on purpose:
  desktop  a fan of three framed covers beside the promise, three small ones under it
  phone    one swipe row of big framed covers in the first screen, folded checks further down
"""

LOOK_CSS = r"""
    /* ---------- Ground: neon dots that light up under the pointer ---------- */
    html { background: var(--bg); }
    body { background: none; }
    body::before, body::after, .frame::before { content: ""; position: fixed; left: 0; right: 0; top: 0; height: 100vh; height: 100lvh; pointer-events: none; }
    body::before { z-index: -3; background:
      radial-gradient(58vw 52vh at 88% -8%, rgba(30,215,96,.26), transparent 70%),
      radial-gradient(46vw 46vh at -8% 38%, rgba(30,215,96,.13), transparent 70%),
      radial-gradient(60vw 40vh at 62% 112%, rgba(30,215,96,.15), transparent 70%); }
    body::after { z-index: -2; background-image: radial-gradient(rgba(30,215,96,.42) 1.15px, transparent 1.7px); background-size: 26px 26px; background-position: 13px 13px; }
    .frame::before { z-index: -1; background-image: radial-gradient(rgba(120,255,170,1) 1.5px, rgba(30,215,96,.35) 2.2px, transparent 3.6px); background-size: 26px 26px; background-position: 13px 13px;
      -webkit-mask-image: radial-gradient(250px circle at var(--mx, 78%) var(--my, 22%), #000, transparent); mask-image: radial-gradient(250px circle at var(--mx, 78%) var(--my, 22%), #000, transparent); }
    .frame { max-width: 1240px; background: linear-gradient(180deg, rgba(8,10,9,.30), rgba(8,10,9,.52)); border-color: rgba(30,215,96,.14); }

    /* ---------- Header and glass tabs ---------- */
    html { scroll-padding-top: 140px; }
    .masthead { background: rgba(8,10,9,.88); backdrop-filter: blur(16px) saturate(1.3); -webkit-backdrop-filter: blur(16px) saturate(1.3); border-bottom-color: rgba(30,215,96,.18); }
    .mast-right a { border-radius: 10px; }
    .nav { gap: 8px; padding: 0 var(--pad) 14px; border-top: 0; }
    .nav a, .nav a:last-child { position: relative; flex: 1 1 auto; padding: 12px 12px; border: 1px solid rgba(120,255,170,.20); border-radius: 12px; color: var(--fg); font-weight: 600; letter-spacing: .06em;
      background: linear-gradient(180deg, rgba(255,255,255,.11), rgba(255,255,255,.03) 46%, rgba(30,215,96,.09));
      box-shadow: inset 0 1px 0 rgba(255,255,255,.16), inset 0 -12px 20px -16px rgba(30,215,96,.7);
      transition: border-color .15s, box-shadow .15s, background .15s, transform .15s; }
    .nav a:hover, .nav a.on { background: linear-gradient(180deg, rgba(255,255,255,.15), rgba(30,215,96,.10) 46%, rgba(30,215,96,.24)); border-color: var(--accent); }
    .nav a:hover { transform: translateY(-1px); box-shadow: inset 0 1px 0 rgba(255,255,255,.24), 0 0 20px rgba(30,215,96,.30); }
    .nav a.on { box-shadow: inset 0 1px 0 rgba(255,255,255,.22), 0 0 16px rgba(30,215,96,.26); }
    .nav a.hot { border-color: rgba(30,215,96,.62); }

    /* ---------- Buttons ---------- */
    .btn { border-radius: 12px; border-color: rgba(120,255,170,.24); background: linear-gradient(180deg, rgba(255,255,255,.09), rgba(255,255,255,.02)); box-shadow: inset 0 1px 0 rgba(255,255,255,.12); }
    .btn:hover { border-color: var(--accent); box-shadow: inset 0 1px 0 rgba(255,255,255,.18), 0 0 20px rgba(30,215,96,.22); }
    .btn.primary, .cta-btn { background: linear-gradient(180deg, #45F08A, var(--accent) 48%, #17B850); border-color: #45F08A; box-shadow: inset 0 1px 0 rgba(255,255,255,.55), 0 8px 30px -8px rgba(30,215,96,.7); }
    .btn.primary:hover, .cta-btn:hover { background: linear-gradient(180deg, #8BFFBA, #35E677); border-color: #8BFFBA; }
    .cta-btn { border-radius: 12px; margin: auto 24px 24px; }
    .st { border-radius: 10px; background: linear-gradient(180deg, rgba(30,215,96,.20), rgba(30,215,96,.09)); color: #7CF7AC; border-color: rgba(30,215,96,.46); box-shadow: inset 0 1px 0 rgba(255,255,255,.12); }
    .st:hover { background: var(--accent); border-color: var(--accent); color: var(--accent-ink); box-shadow: 0 0 20px rgba(30,215,96,.4); }
    .stores.big .st, .split > .stores .st, .gf-card .st { background: linear-gradient(180deg, #45F08A, var(--accent) 48%, #17B850); border-color: #45F08A; color: var(--accent-ink); box-shadow: inset 0 1px 0 rgba(255,255,255,.5); }
    .stores.big .st:hover, .split > .stores .st:hover, .gf-card .st:hover { background: linear-gradient(180deg, #8BFFBA, #35E677); }
    .mini-link, .search-input { border-radius: 10px; }
    .chip { background: rgba(8,10,9,.6); }

    /* ---------- Hero, desktop: promise on the left, a fan of covers on the right ---------- */
    .hero { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr); border-bottom: 1px solid var(--line); }
    .hero-copy { padding: 48px 12px 40px var(--pad); display: flex; flex-direction: column; justify-content: center; gap: 26px; }
    .hero h1 { font-size: clamp(38px, 5vw, 72px); font-weight: 900; letter-spacing: -.045em; line-height: .93; text-transform: uppercase; margin-top: 18px; }
    .year { display: inline-block; background: linear-gradient(180deg, #45F08A, var(--accent)); color: var(--accent-ink); padding: 0 .14em; margin-top: .08em; border-radius: .08em; box-shadow: 0 0 46px rgba(30,215,96,.5); }
    .hero-sub { font-size: clamp(16px, 1.5vw, 19px); color: var(--soft); max-width: 500px; line-height: 1.5; }
    .hero-sub b { color: var(--fg); font-weight: 600; }
    .hero .btn { padding: 17px 20px; font-size: 13px; }
    .trust { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
    .trust div { padding: 13px 12px; border: 1px solid rgba(120,255,170,.16); border-radius: 14px; background: rgba(13,17,15,.72); }
    .trust b { display: block; font-size: 25px; font-weight: 900; letter-spacing: -.03em; line-height: 1; }
    .trust b.acc { color: var(--accent); }
    .trust span { display: block; margin-top: 7px; font-size: 12px; line-height: 1.3; color: var(--soft); }

    .deck { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 26px 0; align-content: center; padding: 40px 40px 34px 30px; }
    .cover-card { position: relative; border-radius: 20px; padding: 9px; border: 1px solid rgba(120,255,170,.30);
      background: linear-gradient(165deg, rgba(255,255,255,.15), rgba(16,24,20,.94) 26%, rgba(9,13,11,.97) 72%, rgba(30,215,96,.22)), #0B100D;
      box-shadow: inset 0 1px 0 rgba(255,255,255,.22), 0 24px 50px -18px rgba(0,0,0,.95), 0 0 34px -10px rgba(30,215,96,.45);
      transition: transform .28s cubic-bezier(.2,.8,.2,1), border-color .2s, box-shadow .2s; }
    .cover-card:hover, .cover-card:focus-within { border-color: var(--accent); z-index: 5; box-shadow: inset 0 1px 0 rgba(255,255,255,.3), 0 30px 60px -18px rgba(0,0,0,.95), 0 0 50px -4px rgba(30,215,96,.6); }
    .cover-game { display: block; text-decoration: none; }
    .cover-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 3px 5px 9px; font-family: var(--mono); font-size: 11px; letter-spacing: .04em; color: var(--soft); }
    .cover-top b { color: var(--fg); font-weight: 600; white-space: nowrap; }
    .cover-top b i { font-style: normal; color: var(--accent); }
    .cover-top .g { font-weight: 600; color: #7CF7AC; }
    .cover-top .g.watch, .cover-top .g.trap { color: var(--warn); }
    .cover-top .new { background: var(--accent); color: var(--accent-ink); font-weight: 600; padding: 2px 7px; border-radius: 6px; }
    .cover-pic { position: relative; display: block; border-radius: 13px; overflow: hidden; background: #000; box-shadow: 0 0 0 1px rgba(255,255,255,.10); }
    .cover-pic img { width: 100%; height: auto; aspect-ratio: 464/640; object-fit: cover; object-position: 50% 30%; }
    .cover-pic::after { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, rgba(255,255,255,.10), transparent 22%, transparent 52%, rgba(4,7,5,.93)); }
    .cover-name { position: absolute; z-index: 1; left: 12px; right: 12px; bottom: 11px; font-size: 19px; font-weight: 900; letter-spacing: -.02em; line-height: 1.06; text-shadow: 0 2px 12px rgba(0,0,0,.9); }
    .cover-tag { display: block; margin-top: 9px; padding: 7px 8px; text-align: center; font-family: var(--mono); font-size: 11px; font-weight: 600; line-height: 1.3; color: #7CF7AC; border: 1px solid rgba(30,215,96,.36); background: rgba(30,215,96,.09); border-radius: 10px; }
    .cover-card .stores { margin-top: 8px; flex-wrap: nowrap; }
    .cover-card .st { padding: 9px 4px; font-size: 10px; letter-spacing: 0; min-width: 0; }

    @media (min-width: 981px) {
      .cover-card:nth-child(1) { order: 2; z-index: 3; margin: 0 -9px; }
      .cover-card:nth-child(2) { order: 1; transform: rotate(-5deg) translate(-7px, 14px); align-self: center; }
      .cover-card:nth-child(3) { order: 3; transform: rotate(5deg) translate(7px, 14px); align-self: center; }
      .cover-card:nth-child(1):hover { transform: translateY(-8px); }
      .cover-card:nth-child(2):hover, .cover-card:nth-child(2):focus-within { transform: rotate(-1deg) translate(-2px, 2px) scale(1.04); }
      .cover-card:nth-child(3):hover, .cover-card:nth-child(3):focus-within { transform: rotate(1deg) translate(2px, 2px) scale(1.04); }
      .cover-card:nth-child(2) .cover-name, .cover-card:nth-child(3) .cover-name { font-size: 16px; }
      .cover-card:nth-child(3) .cover-name { left: 16px; }
      .cover-card:nth-child(3) .cover-top { padding-left: 14px; }
      .cover-card:nth-child(2) .stores, .cover-card:nth-child(3) .stores { flex-direction: column; gap: 5px; }
      .cover-card:nth-child(1) .cover-name { font-size: 23px; }
      /* the three newest, small */
      .cover-card:nth-child(n+4) { order: 4; margin: 0 5px; padding: 8px; border-radius: 14px; }
      .cover-card:nth-child(n+4):hover { transform: translateY(-4px); }
      .cover-card:nth-child(n+4) .cover-game { display: grid; grid-template-columns: 58px minmax(0, 1fr); grid-template-rows: auto auto; column-gap: 11px; align-items: center; }
      .cover-card:nth-child(n+4) .cover-pic { grid-row: 1 / 3; grid-column: 1; overflow: visible; background: none; box-shadow: none; position: static; }
      .cover-card:nth-child(n+4) .cover-pic img { aspect-ratio: 1/1; border-radius: 10px; }
      .cover-card:nth-child(n+4) .cover-pic::after { display: none; }
      .cover-card:nth-child(n+4) .cover-top { grid-column: 2; grid-row: 1; padding: 0; justify-content: flex-start; align-self: end; font-size: 10.5px; }
      .cover-card:nth-child(n+4) .cover-name { position: static; display: none; }
      .cover-card:nth-child(n+4) .cover-tag { grid-column: 2; grid-row: 2; margin: 4px 0 0; padding: 0; border: 0; background: none; text-align: left; align-self: start; font-family: var(--sans); font-size: 13.5px; font-weight: 700; color: var(--fg); line-height: 1.2; }
      .cover-card:nth-child(n+4) .cover-tag .p, .cover-card:nth-child(n+4) .stores { display: none; }
    }
    .cover-tag .n { display: none; }
    @media (min-width: 981px) { .cover-card:nth-child(n+4) .cover-tag .n { display: inline; } }
    .deck-end { display: none; }

    /* ---------- Two ways to pick: shuffle, or the first Game Finder question ---------- */
    .pick { display: grid; grid-template-columns: 1.15fr 1fr; gap: 16px; padding: 22px var(--pad); border-bottom: 1px solid var(--line); }
    .panel { border: 1px solid rgba(120,255,170,.22); border-radius: 22px; padding: 24px; background: linear-gradient(160deg, rgba(255,255,255,.08), rgba(13,18,15,.92) 30%, rgba(10,14,12,.94) 70%, rgba(30,215,96,.13)), #0B100D; box-shadow: inset 0 1px 0 rgba(255,255,255,.14), 0 24px 60px -34px rgba(30,215,96,.6); }
    .panel h2 { font-size: clamp(27px, 3.1vw, 40px); font-weight: 900; letter-spacing: -.04em; line-height: .98; text-transform: uppercase; margin-top: 12px; }
    .panel > p { color: var(--soft); font-size: 15px; line-height: 1.5; margin-top: 10px; }
    .shuffle { display: grid; grid-template-columns: 178px minmax(0, 1fr); column-gap: 24px; align-items: center; }
    .reel { grid-row: 1 / 4; position: relative; border-radius: 16px; overflow: hidden; border: 1px solid rgba(120,255,170,.36); background: #000; box-shadow: 0 0 34px -8px rgba(30,215,96,.55); }
    .reel img { width: 100%; height: auto; aspect-ratio: 464/660; object-fit: cover; }
    .reel::after { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, rgba(4,7,5,.7), transparent 26%, transparent 74%, rgba(4,7,5,.7)); }
    .reel.spin img { filter: blur(1.6px) brightness(1.1); transform: scale(1.06); }
    .reel.hit { animation: hit .7s ease-out; }
    @keyframes hit { 0% { box-shadow: 0 0 0 0 rgba(69,240,138,.95), 0 0 80px 10px rgba(30,215,96,.9); transform: scale(1.05); } 100% { box-shadow: 0 0 0 26px rgba(69,240,138,0), 0 0 34px -8px rgba(30,215,96,.55); transform: none; } }
    .shuffle-out { margin: 14px 0 16px; min-height: 134px; }
    .shuffle-out h3 { font-size: 23px; font-weight: 900; letter-spacing: -.03em; line-height: 1.05; }
    .shuffle-out h3 a { text-decoration: none; }
    .shuffle-out h3 a:hover { color: var(--accent); }
    .shuffle-out .line { margin-top: 7px; font-family: var(--mono); font-size: 12px; font-weight: 600; color: var(--accent); }
    .shuffle-out .but { margin-top: 9px; color: var(--soft); font-size: 14px; line-height: 1.45; }
    .shuffle-out .but b { color: #FF8A8D; font-weight: 700; }
    .shuffle .btn-row { align-items: center; }
    .seen { font-family: var(--mono); font-size: 11px; color: var(--muted); letter-spacing: .04em; }
    .ask { display: flex; flex-direction: column; }
    .ask-opts { display: grid; gap: 10px; margin-top: 18px; }
    .ask-opts a { display: flex; justify-content: space-between; align-items: center; gap: 12px; min-height: 58px; padding: 12px 18px; font-size: 16px; font-weight: 700; text-decoration: none; border-radius: 14px; border: 1px solid rgba(120,255,170,.22); background: linear-gradient(180deg, rgba(255,255,255,.10), rgba(255,255,255,.02) 50%, rgba(30,215,96,.08)); box-shadow: inset 0 1px 0 rgba(255,255,255,.14); transition: .15s; }
    .ask-opts a span { color: var(--accent); font-family: var(--mono); }
    .ask-opts a:hover { border-color: var(--accent); box-shadow: inset 0 1px 0 rgba(255,255,255,.2), 0 0 24px rgba(30,215,96,.28); transform: translateX(3px); }
    .ask-foot { margin-top: auto; padding-top: 16px; font-family: var(--mono); font-size: 11px; letter-spacing: .04em; color: var(--muted); }

    /* ---------- Sections ---------- */
    .sec-head { background: none; }
    .sec-head p { color: var(--soft); border-left-color: var(--accent); }
    .strip { background: rgba(13,17,15,.78); }
    .vid-grid { border-top: 0; padding: 0 var(--pad) 26px; gap: 16px; }
    .vid, .vid:last-child, .vid:nth-child(3n) { padding: 16px; border: 1px solid rgba(120,255,170,.18); border-radius: 20px; background: linear-gradient(170deg, rgba(255,255,255,.07), rgba(13,17,15,.92) 24%, rgba(10,14,12,.94)), #0B100D; }
    .vid video { max-width: none; max-height: 520px; border-radius: 14px; border-color: rgba(120,255,170,.26); }
    .vid h3 { font-size: 19px; font-weight: 900; letter-spacing: -.02em; }
    .cmp-wrap { margin: 0 var(--pad) 22px; border: 1px solid rgba(120,255,170,.18); border-radius: 18px; background: rgba(11,15,13,.93); }
    .cmp-fold > summary { display: none; }
    .game { grid-template-columns: 92px 1.05fr 1fr; margin: 0 var(--pad) 18px; border: 1px solid rgba(120,255,170,.18); border-radius: 22px; overflow: hidden; background: linear-gradient(165deg, rgba(255,255,255,.07), rgba(12,17,14,.95) 22%, rgba(9,13,11,.96)), #0B100D; transition: border-color .2s, box-shadow .2s; }
    .game:hover, .game:target { border-color: rgba(30,215,96,.6); box-shadow: 0 0 44px -14px rgba(30,215,96,.55); }
    .game .get.dup { display: none; }
    .game-idx { padding-left: 22px; }
    .media { border-color: rgba(120,255,170,.3); border-radius: 15px; box-shadow: 0 0 26px -10px rgba(30,215,96,.5); }
    .media.port { width: 200px; }
    .game-main.split { grid-template-columns: 200px 1fr; }
    .grade { border-radius: 7px; }
    .chk > summary { list-style: none; cursor: default; }
    .chk > summary::-webkit-details-marker { display: none; }
    .minus { border-radius: 0 12px 12px 0; }
    .vote { background: rgba(13,17,15,.8); }
    .hubs { gap: 16px; padding: 22px var(--pad); grid-template-columns: repeat(2, 1fr); }
    .hub-card, .hub-card:not(:last-child) { border: 1px solid rgba(120,255,170,.18); border-radius: 20px; background: linear-gradient(165deg, rgba(255,255,255,.08), rgba(12,17,14,.93) 34%, rgba(30,215,96,.10)), #0B100D; transition: .18s; }
    .hub-card:hover { border-color: var(--accent); box-shadow: 0 0 34px -10px rgba(30,215,96,.5); transform: translateY(-3px); background: linear-gradient(165deg, rgba(255,255,255,.10), rgba(12,17,14,.93) 34%, rgba(30,215,96,.18)), #0B100D; }
    .lead, .stream, .news-foot, .fp-grid, .grades, .pledges, .studio, .two, .channels, footer, .deep-body, .related, .crumb, .gf { background-color: rgba(9,12,10,.62); }
    .deep-body, .story, .two > div, .studio-main, .crumb { background-color: rgba(9,12,10,.72); }
    .hero-sub, .sec-head p, .gf-hint, .gf-note, .kicker { text-shadow: 0 0 4px #080A09, 0 0 9px #080A09, 0 0 14px #080A09; }
    .strip + .cmp-fold > .cmp-wrap { margin-top: 20px; }
    .strip + .fp-grid { padding-top: 18px; }
    .lead-box { border-radius: 18px; }
    .fp-grid, .grades, .pledges { border: 0; background: none; gap: 12px; padding: 0 var(--pad) 12px; }
    .fp-grid { padding-top: 6px; }
    .pledges { padding-bottom: 26px; }
    .fp, .gr, .pledge, .fp:last-child, .gr:last-child, .pledge:last-child { border: 1px solid rgba(120,255,170,.16); border-radius: 16px; background: linear-gradient(170deg, rgba(255,255,255,.07), rgba(12,16,14,.92) 40%), #0B100D; }
    .fp p, .gr p { color: var(--soft); }
    .studio-side .cta-btn { margin: 24px; }
    .cab-shots { max-width: 640px; gap: 14px; }
    .lead-box b { font-size: 46px; }
    .tag { border-radius: 6px; }
    .cab-shots img { border-color: rgba(120,255,170,.28); border-radius: 14px; }
    .faq-item { border-radius: 14px; border-color: rgba(120,255,170,.16); }
    .news-letter .channel-link { grid-column: 1 / -1; padding: 30px var(--pad); border: 0; font-family: var(--sans); font-size: clamp(22px, 2.6vw, 32px); font-weight: 900; letter-spacing: -.03em; line-height: 1.05; text-transform: none; background: linear-gradient(100deg, rgba(30,215,96,.20), rgba(30,215,96,.04)); gap: 24px; }
    .news-letter .channel-link small { font-size: 14px; font-weight: 400; letter-spacing: 0; margin-top: 8px; color: var(--soft); line-height: 1.4; }
    .news-letter .channel-link > span:last-child { flex: none; padding: 15px 20px; border-radius: 12px; font-family: var(--mono); font-size: 12px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; background: linear-gradient(180deg, #45F08A, var(--accent) 48%, #17B850); color: var(--accent-ink); box-shadow: 0 8px 30px -8px rgba(30,215,96,.7); }
    .news-letter .channel-link:hover { background: linear-gradient(100deg, rgba(30,215,96,.32), rgba(30,215,96,.08)); color: var(--fg); }
    .news-letter .channel-link:hover small { color: var(--soft); }
    .gf { border-top-color: rgba(30,215,96,.2); }

    .show-more { display: none; }

    /* Cards rise in as they arrive (added by script only below the first screen) */
    .rv { opacity: .25; transform: translateY(22px); }
    .rv.in { opacity: 1; transform: none; transition: opacity .5s, transform .5s cubic-bezier(.2,.8,.2,1); }

    @media (max-width: 980px) {
      .hero { display: flex; flex-direction: column; }
      .hero-copy { display: contents; }
      .hero-copy > .say { padding: 26px var(--pad) 0; }
      .hero-sub { order: 1; padding: 12px var(--pad) 0; max-width: 640px; }
      .deck { order: 2; }
      .hero-copy > .btn-row { order: 3; padding: 6px var(--pad) 16px; }
      .trust { order: 4; margin: 0 var(--pad) 22px; }
      /* one swipe row */
      .deck { display: flex; gap: 14px; padding: 20px var(--pad) 20px; overflow-x: auto; scroll-snap-type: x mandatory; scroll-padding-left: var(--pad); scrollbar-width: none; -webkit-overflow-scrolling: touch; }
      .deck::-webkit-scrollbar { display: none; }
      .cover-card { flex: 0 0 auto; width: 236px; scroll-snap-align: start; }
      .deck-end { flex: 0 0 auto; width: 170px; scroll-snap-align: end; display: flex; flex-direction: column; justify-content: center; gap: 12px; padding: 20px; text-decoration: none; border: 1px dashed rgba(120,255,170,.45); border-radius: 20px; background: rgba(30,215,96,.07); font-size: 22px; font-weight: 900; line-height: 1.05; letter-spacing: -.02em; }
      .deck-end span { font-family: var(--mono); font-size: 12px; font-weight: 600; letter-spacing: .02em; color: var(--accent); }
      .pick { grid-template-columns: 1fr; }
      .game { grid-template-columns: 72px 1fr; }
      .hubs { grid-template-columns: repeat(2, 1fr); }
    }

    /* ---------- Phone ---------- */
    @media (max-width: 640px) {
      html { scroll-padding-top: 74px; }
      body::after, .frame::before { background-size: 22px 22px; background-position: 11px 11px; }
      body::after { background-image: radial-gradient(rgba(30,215,96,.46) 1px, transparent 1.6px); }
      .frame::before { -webkit-mask-image: linear-gradient(115deg, transparent 18%, #000 44%, #000 52%, transparent 78%); mask-image: linear-gradient(115deg, transparent 18%, #000 44%, #000 52%, transparent 78%); opacity: .3; animation: breathe 6s ease-in-out infinite; }
      .frame { border: 0; background: linear-gradient(180deg, rgba(8,10,9,.12), rgba(8,10,9,.40)); }
      /* the logo row scrolls away, the tabs stay */
      .masthead { top: -56px; background: rgba(8,10,9,.95); }
      .mast-top { padding: 10px var(--pad); height: 56px; }
      .nav { padding: 2px var(--pad) 10px; scroll-padding: 0 var(--pad); }
      .nav a, .nav a:last-child { flex: 0 0 auto; padding: 0 14px; min-height: 44px; display: inline-flex; align-items: center; font-size: 12px; letter-spacing: .02em; }
      .hero .btn { min-height: 54px; }
      .hero h1 { font-size: min(11vw, 50px); margin-top: 10px; line-height: .94; }
      .hero-copy > .say { padding-top: 16px; }
      .hero-sub { font-size: 15.5px; line-height: 1.42; padding-top: 10px; }
      .deck { padding-top: 16px; padding-bottom: 16px; }
      .cover-card { width: 62vw; max-width: 262px; }
      .cover-pic img { aspect-ratio: 1/.94; }
      .cover-name { font-size: 21px; }
      .cover-tag { font-size: 12px; }
      .cover-card .st { min-height: 44px; font-size: 12px; letter-spacing: .02em; }
      .is-ios .cover-card .st, .is-android .cover-card .st, .is-ios .vid-games .st, .is-android .vid-games .st { min-height: 44px; }
      .hero-copy > .btn-row { flex-wrap: nowrap; gap: 10px; }
      .hero-copy > .btn-row .btn { flex: 1 1 0; justify-content: center; padding: 12px 8px; font-size: 13px; letter-spacing: 0; gap: 8px; white-space: nowrap; }
      .trust { gap: 8px; }
      .trust div { padding: 11px 8px; border-radius: 12px; text-align: center; }
      .trust b { font-size: 21px; }
      .trust span { font-size: 11px; margin-top: 5px; line-height: 1.22; }
      .pick { padding: 14px var(--pad); gap: 14px; }
      .panel { padding: 18px; border-radius: 20px; }
      .panel h2 { font-size: 31px; }
      .shuffle { grid-template-columns: 124px minmax(0, 1fr); column-gap: 16px; row-gap: 0; }
      .shuffle > .head { grid-column: 1 / -1; margin-bottom: 14px; }
      .reel { grid-row: 2; }
      .shuffle-out { margin: 0; min-height: 176px; align-self: start; }
      .shuffle-out h3 { font-size: 21px; }
      .shuffle > .btn-row { grid-column: 1 / -1; margin-top: 14px; }
      .shuffle > .btn-row .btn { flex: 1 1 100%; justify-content: center; min-height: 54px; font-size: 14px; }
      .ask-opts a { min-height: 56px; }
      .sec-head h1, .sec-head h2 { font-size: 40px; }
      .sec-head p { font-size: 15px; }
      .vid-grid { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; gap: 14px; scroll-padding-left: var(--pad); scrollbar-width: none; }
      .vid-grid::-webkit-scrollbar { display: none; }
      .vid, .vid:last-child, .vid:nth-child(3n) { flex: 0 0 82vw; display: flex; flex-direction: column; scroll-snap-align: start; padding: 14px; gap: 14px; }
      .vid video { max-height: none; aspect-ratio: 4 / 5; }
      .vid-games li { grid-template-columns: minmax(0, 1fr) auto; }
      .vid-games .both .st { min-height: 44px; }
      .cmp-fold > summary { display: flex; justify-content: space-between; align-items: center; min-height: 54px; margin: 0 var(--pad) 14px; padding: 0 18px; border: 1px solid rgba(120,255,170,.24); border-radius: 14px; background: linear-gradient(180deg, rgba(255,255,255,.09), rgba(30,215,96,.07)); font-weight: 700; font-size: 15px; list-style: none; cursor: pointer; }
      .strip + .cmp-fold > summary { margin-top: 14px; }
      .cmp-fold > summary::-webkit-details-marker { display: none; }
      .cmp-fold > summary::after, .chk > summary::after { content: "+"; font-family: var(--mono); font-size: 20px; color: var(--accent); line-height: 1; }
      .cmp-fold[open] > summary::after, .chk[open] > summary::after { content: "–"; }
      .filters { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; }
      .filters::-webkit-scrollbar { display: none; }
      .filters .chip { flex: none; min-height: 44px; font-size: 12px; letter-spacing: .02em; }
      #radarFilters { flex-wrap: wrap; overflow: visible; }
      #radarFilters .chip { min-height: 42px; }
      .search-input { min-height: 46px; font-size: 16px; }
      .game { grid-template-columns: 1fr; margin-bottom: 14px; }
      .game-idx { display: none; }
      .game-main { padding: 16px; }
      .game-main.split { grid-template-columns: 132px minmax(0, 1fr); column-gap: 16px; row-gap: 12px; }
      .media.port { width: 132px; }
      .split > .media { width: 132px; }
      .split > p { align-self: start; font-size: 14px; line-height: 1.5; }
      .split > .stores .st { min-height: 50px; font-size: 13px; letter-spacing: .02em; }
      .mini-link { display: inline-flex; align-items: center; min-height: 44px; }
      .game-side { display: flex; flex-direction: column; }
      .game-side .minus { order: -1; margin: 14px 16px; }
      .chk > summary { cursor: pointer; min-height: 52px; align-items: center; padding: 0 16px; border-top: 1px solid var(--line); border-bottom: 0; color: var(--fg); font-size: 12px; letter-spacing: .03em; }
      .chk > summary > span:nth-child(2) { display: none; }
      #radar.cut .game:nth-of-type(n+6) { display: none; }
      .show-more { display: flex; justify-content: center; align-items: center; width: calc(100% - 2 * var(--pad)); min-height: 56px; margin: 0 var(--pad) 18px; }
      .spec { padding: 12px 16px; border-bottom: 0; border-top: 1px solid var(--line); grid-template-columns: 96px minmax(0, 1fr); }
      .hubs { grid-template-columns: 1fr; }
      .story p { display: none; }
      .story-body { padding: 14px 16px; }
      .fp-grid, .grades { grid-template-columns: 1fr; gap: 8px; }
      .fp { display: grid; grid-template-columns: 26px 104px minmax(0, 1fr); gap: 8px; align-items: center; padding: 12px 14px; }
      .fp h4 { font-size: 15px; }
      .gr { padding: 12px 14px; align-items: center; gap: 14px; }
      .gr .grade { width: 64px; text-align: center; padding: 6px 0; }
      .pledges { grid-template-columns: 1fr 1fr; gap: 8px; }
      .pledge { padding: 14px; }
      .fp, .gr, .pledge { border-right: 1px solid rgba(120,255,170,.16) !important; }
      .news-letter .channel-link { flex-direction: column; align-items: stretch; }
      .news-letter .channel-link > span:last-child { text-align: center; }
      .cta-btn { margin: 4px 0; }
    }
    @keyframes breathe { 0%, 100% { opacity: .10; } 50% { opacity: .5; } }
    @media (prefers-reduced-motion: reduce) {
      .frame::before, .reel.hit { animation: none; }
      .cover-card, .nav a, .hub-card, .rv, .rv.in { transition: none; }
      .rv { opacity: 1; transform: none; }
    }
"""

LOOK_JS = r"""
<script>
(function () {
  var doc = document.documentElement, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var phone = matchMedia('(max-width: 640px)').matches;

  // Dots light up around the pointer
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var raf = 0, x = 0, y = 0;
    addEventListener('pointermove', function (e) {
      x = e.clientX; y = e.clientY;
      if (!raf) raf = requestAnimationFrame(function () { raf = 0; doc.style.setProperty('--mx', x + 'px'); doc.style.setProperty('--my', y + 'px'); });
    }, { passive: true });
  }

  // Phone: fold the long tables, unless this is a single review
  if (phone && !document.querySelector('.deep-body')) document.querySelectorAll('details.chk, details.cmp-fold').forEach(function (d) { d.open = false; });

  // Phone: five games first, the rest on tap (a filter, a search or a direct link opens them all)
  var radar = document.getElementById('radar'), more = document.getElementById('showMore');
  if (phone && radar && more) {
    var open = function () { radar.classList.remove('cut'); more.remove(); };
    var jump = function () { if (/^#g-/.test(location.hash) && radar.classList.contains('cut')) { open(); var el = document.querySelector(location.hash); if (el) el.scrollIntoView(); } };
    radar.classList.add('cut'); more.addEventListener('click', open); jump(); addEventListener('hashchange', jump);
    var f = document.getElementById('radarFilters'); if (f) { f.addEventListener('click', function (e) { if (e.target.closest('.chip')) open(); }); f.addEventListener('input', open); }
  } else if (more) more.remove();

  // Links to one game (videos, back issues) land on its card even after fonts and pictures move the page
  if (location.hash.length > 1) {
    var moved = false, land = function () { var el = document.getElementById(location.hash.slice(1)); if (el && !moved) { el.classList.remove('rv'); el.scrollIntoView({ behavior: 'instant', block: 'start' }); } };
    ['wheel', 'touchstart', 'keydown'].forEach(function (k) { addEventListener(k, function () { moved = true; }, { passive: true, once: true }); });
    addEventListener('load', function () { land(); setTimeout(land, 350); setTimeout(land, 1200); });
  }

  // Tabs: mark the section on screen, keep the marked tab in view
  var nav = document.querySelector('.nav');
  function show(a) { if (a && nav.scrollWidth > nav.clientWidth) nav.scrollTo({ left: a.offsetLeft - (nav.clientWidth - a.offsetWidth) / 2, behavior: calm ? 'auto' : 'smooth' }); }
  if (nav) {
    show(nav.querySelector('a.on'));
    var spots = [].map.call(nav.querySelectorAll('a[href^="#"]'), function (a) { return { a: a, s: document.querySelector(a.getAttribute('href')) }; }).filter(function (o) { return o.s; });
    if (spots.length && 'IntersectionObserver' in window) {
      var so = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          var o = spots.filter(function (k) { return k.s === e.target; })[0];
          o.a.classList.toggle('on', e.isIntersecting);
          if (e.isIntersecting) show(o.a);
        });
      }, { rootMargin: '-45% 0px -50% 0px' });
      spots.forEach(function (o) { so.observe(o.s); });
    }
  }

  // Cards rise in below the first screen
  if (!calm && 'IntersectionObserver' in window) {
    var ro = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); ro.unobserve(e.target); } }); }, { rootMargin: '0px 0px 80px 0px' });
    document.querySelectorAll('.game, .vid, .hub-card, .panel').forEach(function (el) {
      if (el.getBoundingClientRect().top > innerHeight * 1.1) { el.classList.add('rv'); ro.observe(el); }
    });
  }

  // Shuffle: every game once before any repeats
  var box = document.getElementById('shuffle');
  if (box) {
    var list = JSON.parse(document.getElementById('shuffleData').textContent), bag = [], seen = {}, busy = false;
    var reel = box.querySelector('.reel'), img = reel.querySelector('img'), out = box.querySelector('.shuffle-out'), btn = box.querySelector('button'), note = box.querySelector('.seen');
    var warm = false;
    function preload() { if (!warm) { warm = true; list.forEach(function (g) { new Image().src = g.t; }); } }
    btn.addEventListener('pointerenter', preload); btn.addEventListener('focus', preload);
    if ('IntersectionObserver' in window) { var po = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { preload(); po.disconnect(); } }); po.observe(box); }
    function draw(g) {
      out.innerHTML = '';
      var h = document.createElement('h3'), a = document.createElement('a'); a.href = 'games/' + g.s + '.html'; a.textContent = g.n; h.appendChild(a); out.appendChild(h);
      var l = document.createElement('div'); l.className = 'line'; l.textContent = g.r + '/5 · ' + g.p; out.appendChild(l);
      var b = document.createElement('p'); b.className = 'but'; var s = document.createElement('b'); s.textContent = 'The catch: '; b.appendChild(s); b.appendChild(document.createTextNode(g.m)); out.appendChild(b);
    }
    btn.addEventListener('click', function () {
      if (busy) return; busy = true; preload();
      if (!bag.length) { bag = list.slice(); for (var i = bag.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = bag[i]; bag[i] = bag[j]; bag[j] = t; } }
      var pick = bag.pop(), n = calm ? 0 : 13, k = Math.floor(Math.random() * list.length);
      reel.classList.remove('hit'); if (n) reel.classList.add('spin');
      (function step(i) {
        if (i >= n) {
          reel.classList.remove('spin'); img.src = pick.c; img.alt = pick.n; draw(pick); void reel.offsetWidth; reel.classList.add('hit');
          seen[pick.s] = 1; var c = Object.keys(seen).length;
          note.textContent = c < list.length ? c + ' of ' + list.length + ' seen' : 'That was all ' + list.length + '. New games join every week.';
          btn.firstChild.textContent = 'Another one '; busy = false; return;
        }
        k = (k + 1) % list.length; img.src = list[k].t; setTimeout(step, 48 + i * i * 1.5, i + 1);
      })(0);
    });
  }
})();
</script>
"""
