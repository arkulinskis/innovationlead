/* px-kit.js: Innovation Lead's drawing engines (the parts Python is too slow or clumsy for). window.PX:
     PX.today()                the browser's local date, YYYY-MM-DD (streaks and due dates follow the member's day)
     PX.fmtDate(iso, style)    'short' (6 Nov 2026), 'long' (6 November 2026), 'month', 'time'
     PX.weekday(day)           'M', 'T', ...
     PX.verifyUrl(code)        the public verification address of a credential
     PX.seal(size, label)      the verification stamp (SVG string): the Innovation Lead mark
     PX.ring(pct, size, label) a progress ring (SVG string)
     PX.confetti()             a short burst of paper squares (skipped under reduced motion)
     PX.cert(c)                the 1000x707 certificate; c = {holder, credential, code, issued, status, demo, modules, track}
     PX.fitCert(wrap)          scale a certificate to its wrapper; returns a cleanup function
     PX.fig(name, opts)        a line diagram (SVG string) for a module or program (FIGS below). Colours come from CSS
                               variables, so it themes itself.
     PX.wall(el, lang)         the landing hero: an IT shopping list of sticky notes sorts into a Now / Next / Later roadmap
   Python reaches these through client_code/px.py and the Certificate / Seal / Ring / Hero / StrategyWall components. */
(function () {
  'use strict';
  var PX = window.PX = window.PX || {};
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function reduced() { return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }

  PX.today = function () {
    var d = new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  };
  PX.fmtDate = function (iso, style) {
    if (!iso) return '';
    var d = iso.length <= 10 ? new Date(iso + 'T12:00:00') : new Date(iso);
    if (isNaN(d.getTime())) return '';
    if (style === 'time') return d.toLocaleString(undefined, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
    var opts = style === 'long' ? { day: 'numeric', month: 'long', year: 'numeric' }
      : style === 'month' ? { month: 'long', year: 'numeric' } : { day: 'numeric', month: 'short', year: 'numeric' };
    return d.toLocaleDateString(document.documentElement.dataset.class === 'fr' ? 'fr-CA' : undefined, opts);
  };
  PX.weekday = function (day) { return 'SMTWTFS'[new Date(day + 'T12:00:00').getDay()]; };
  PX.verifyUrl = function (code) { return location.origin + location.pathname + '#verify/' + encodeURIComponent(code); };

  /* ---------------------------------------------------------------- the stamp */
  PX.seal = function (size, label) {
    var s = size || 120, id = 'sl' + Math.random().toString(36).slice(2, 7);
    var hex = function (r) {
      var p = [];
      for (var i = 0; i < 6; i++) { var a = Math.PI / 6 + i * Math.PI / 3; p.push((50 + r * Math.cos(a)).toFixed(2) + ',' + (50 + r * Math.sin(a)).toFixed(2)); }
      return p.join(' ');
    };
    return '<svg class="px-seal" width="' + s + '" height="' + s + '" viewBox="0 0 100 100" role="img" aria-label="Innovation Lead verification stamp">' +
      '<defs><path id="' + id + '" d="M50 50m-33 0a33 33 0 1 1 66 0a33 33 0 1 1-66 0"/></defs>' +
      '<polygon points="' + hex(48) + '" fill="var(--seal-bg, #26241f)"/>' +
      '<polygon points="' + hex(43.5) + '" fill="none" stroke="var(--seal-ink, #fff)" stroke-width=".9" opacity=".75"/>' +
      '<text font-family="JetBrains Mono, ui-monospace, monospace" font-weight="700" font-size="6.4" letter-spacing="1.2" fill="var(--seal-ink, #fff)"><textPath href="#' + id + '" startOffset="0">' +
      esc(label || 'INNOVATION LEAD · VERIFIED · WIN · SHAPE ·') + '</textPath></text>' +
      '<g fill="var(--seal-ink, #fff)"><rect x="35" y="37" width="9" height="26" rx="1.6"/><rect x="46" y="44" width="9" height="19" rx="1.6" opacity=".8"/>' +
      '<rect x="57" y="51" width="9" height="12" rx="1.6" opacity=".6"/></g>' +
      '<rect x="55" y="33" width="12" height="12" rx="1.2" transform="rotate(6 61 39)" fill="var(--seal-accent, #f2b705)" stroke="var(--seal-bg, #26241f)" stroke-width="1.4"/></svg>';
  };

  PX.ring = function (pct, size, label) {
    var s = size || 64, r = s / 2 - 5, c = 2 * Math.PI * r, p = Math.max(0, Math.min(100, pct || 0));
    return '<span class="px-ring" style="width:' + s + 'px;height:' + s + 'px" role="img" aria-label="' + p + '% complete"><svg width="' + s + '" height="' + s + '" aria-hidden="true">' +
      '<circle cx="' + s / 2 + '" cy="' + s / 2 + '" r="' + r + '" fill="none" stroke="var(--c-surface-2)" stroke-width="5"/>' +
      '<circle cx="' + s / 2 + '" cy="' + s / 2 + '" r="' + r + '" fill="none" stroke="var(--c-brand)" stroke-width="5" stroke-linecap="round" stroke-dasharray="' + (c * p / 100).toFixed(1) + ' ' + c.toFixed(1) + '" transform="rotate(-90 ' + s / 2 + ' ' + s / 2 + ')"/></svg>' +
      '<b aria-hidden="true">' + esc(label != null && label !== '' ? label : p + '%') + '</b></span>';
  };

  PX.confetti = function () {
    if (reduced()) return;
    var box = document.createElement('div'); box.className = 'px-confetti'; box.setAttribute('aria-hidden', 'true');
    var cols = ['#0b6e6e', '#3fc1b5', '#0d2326', '#b8741a', '#e8a54b'];
    for (var i = 0; i < 64; i++) {
      var p = document.createElement('i');
      p.style.left = Math.random() * 100 + 'vw';
      p.style.background = cols[i % cols.length];
      p.style.animationDuration = (1.6 + Math.random() * 1.6) + 's';
      p.style.animationDelay = (Math.random() * .35) + 's';
      p.style.transform = 'rotate(' + Math.random() * 180 + 'deg)';
      box.appendChild(p);
    }
    document.body.appendChild(box);
    setTimeout(function () { box.remove(); }, 3800);
  };

  /* ---------------------------------------------------------------- diagrams */
  /* A diagram spec: nodes [id, x, y, w, label, kind] on a 400x225 grid, edges [from, to, dashed?].
     kind: '' (plain box), 'b' (brand: the good move), 'a' (accent: the risk, the gate, the signature), 'g' (ghost: context/data) */
  /* Generic diagrams. Every module and program has its own, written next to its content (FIGS in
     server_code/content_*.py) and built into window.BD_FIGS by tools/build_figs.py; those are merged in below. */
  var FIGS = {
    director: { cap: 'Win it, shape it, hand it over, then learn from it', n: [
      ['r', 10, 30, 110, 'RFP lands', 'g'], ['b', 145, 30, 110, 'bid or not', 'a'], ['d', 280, 30, 110, 'discovery', ''],
      ['c', 280, 140, 110, 'business case', 'b'], ['p', 145, 140, 110, 'PoC and SOW', ''], ['h', 10, 140, 110, 'handoff', 'b']],
      e: [['r', 'b'], ['b', 'd'], ['d', 'c'], ['c', 'p'], ['p', 'h'], ['h', 'r', 1]] },
    judgement: { cap: 'Four plausible answers, one practitioner call', n: [
      ['c', 10, 100, 100, 'the situation', 'g'], ['g', 150, 40, 110, 'sound call', 'b'], ['x', 150, 160, 110, 'the trap', 'a'],
      ['w', 290, 100, 100, 'the why', '']],
      e: [['c', 'g'], ['c', 'x'], ['g', 'w'], ['x', 'w']] },
    influence: { cap: 'One engagement, timed rounds, one verdict', n: [
      ['s', 10, 30, 110, 'RFP and bid', 'b'], ['t', 145, 30, 110, 'workshop', ''], ['r', 280, 30, 110, 'CFO and CTO', 'a'],
      ['e', 280, 140, 110, 'PoC scope', ''], ['v', 145, 140, 110, 'steering', 'b'], ['d', 10, 140, 110, 'debrief', 'g']],
      e: [['s', 't'], ['t', 'r'], ['r', 'e'], ['e', 'v'], ['v', 'd']] },
    casefile: { cap: 'What happened, the decision behind it, the lesson', n: [
      ['h', 10, 100, 100, 'what happened', 'a'], ['g', 150, 40, 110, 'the decision', ''], ['c', 150, 160, 110, 'the cost', 'g'],
      ['l', 290, 100, 100, 'the lesson', 'b']],
      e: [['h', 'g'], ['h', 'c'], ['g', 'l'], ['c', 'l', 1]] },
    library: { cap: 'Primary sources, checked, sorted by program', n: [
      ['b', 10, 40, 90, 'books', 'g'], ['p', 10, 110, 90, 'research', 'g'], ['t', 10, 180, 90, 'laws', 'g'],
      ['l', 160, 110, 90, 'library', 'b'], ['m', 300, 110, 90, 'modules', 'a']],
      e: [['b', 'l'], ['p', 'l'], ['t', 'l'], ['l', 'm']] },
    studio: { cap: 'A document an executive can decide from', n: [
      ['t', 10, 20, 110, 'the decision', 'b'], ['s', 10, 100, 110, 'the numbers', ''], ['o', 10, 180, 110, 'the risks', ''],
      ['a', 150, 100, 100, 'one ask', 'a'], ['i', 285, 60, 105, 'a yes', 'b'], ['f', 285, 140, 105, 'next step', 'g']],
      e: [['t', 'a'], ['s', 'a'], ['o', 'a'], ['a', 'i'], ['i', 'f']] },
    riskplan: { cap: 'From an IT shopping list to a phased roadmap', n: [
      ['r', 10, 100, 100, 'wish list', 'g'], ['d', 150, 30, 110, 'now', 'b'], ['l', 150, 100, 110, 'next', ''],
      ['a', 150, 170, 110, 'later', 'g'], ['s', 295, 100, 95, 'value', 'a']],
      e: [['r', 'd'], ['r', 'l'], ['r', 'a'], ['a', 's', 1], ['d', 's']] },
    funnel: { cap: 'Play with the numbers before a client does', n: [
      ['t', 10, 30, 110, 'assumptions', 'g'], ['d', 145, 30, 110, 'model', ''], ['o', 280, 30, 110, 'sensitivity', 'a'],
      ['m', 280, 140, 110, 'decision', 'b'], ['c', 145, 140, 110, 'the story', ''], ['a', 10, 140, 110, 'the client', 'g']],
      e: [['t', 'd'], ['d', 'o'], ['o', 'm'], ['m', 'c'], ['c', 'a']] },
  };
  if (window.BD_FIGS) { for (var fk in window.BD_FIGS) { if (Object.prototype.hasOwnProperty.call(window.BD_FIGS, fk)) FIGS[fk] = window.BD_FIGS[fk]; } }
  function renderFig(spec, opts) {
    opts = opts || {};
    var H = 26, byId = {}, out = '';
    spec.n.forEach(function (n) { byId[n[0]] = n; });
    var mid = function (n) { return [n[1] + n[3] / 2, n[2] + H / 2]; };
    var aid = 'ar' + Math.random().toString(36).slice(2, 7);
    out += '<defs><marker id="' + aid + '" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 8 4 0 8z" fill="var(--fig-line)"/></marker></defs>';
    spec.e.forEach(function (e) {
      var a = byId[e[0]], b = byId[e[1]];
      if (!a || !b) return;
      var p = mid(a), q = mid(b), x1, y1, x2, y2;
      if (Math.abs(q[0] - p[0]) > Math.abs(q[1] - p[1]) * 1.2) {
        x1 = p[0] < q[0] ? a[1] + a[3] : a[1]; y1 = p[1]; x2 = p[0] < q[0] ? b[1] : b[1] + b[3]; y2 = q[1];
      } else {
        x1 = p[0]; y1 = p[1] < q[1] ? a[2] + H : a[2]; x2 = q[0]; y2 = p[1] < q[1] ? b[2] : b[2] + H;
      }
      var cx = (x1 + x2) / 2;
      var d = Math.abs(y2 - y1) < 2 || Math.abs(x2 - x1) < 2 ? 'M' + x1 + ' ' + y1 + 'L' + x2 + ' ' + y2
        : (Math.abs(x2 - x1) > Math.abs(y2 - y1) ? 'M' + x1 + ' ' + y1 + 'C' + cx + ' ' + y1 + ' ' + cx + ' ' + y2 + ' ' + x2 + ' ' + y2
          : 'M' + x1 + ' ' + y1 + 'C' + x1 + ' ' + (y1 + y2) / 2 + ' ' + x2 + ' ' + (y1 + y2) / 2 + ' ' + x2 + ' ' + y2);
      out += '<path class="fe" d="' + d + '" fill="none" stroke="var(--fig-line)" stroke-width="1.3"' + (e[2] ? ' stroke-dasharray="4 3"' : '') + ' marker-end="url(#' + aid + ')"/>';
    });
    spec.n.forEach(function (n) {
      var k = n[5] || '';
      out += '<g class="fn' + (k ? ' k-' + k : '') + '"><rect x="' + n[1] + '" y="' + n[2] + '" width="' + n[3] + '" height="' + H + '" rx="5"/>' +
        '<text x="' + (n[1] + n[3] / 2) + '" y="' + (n[2] + 17) + '" text-anchor="middle">' + esc(n[4]) + '</text></g>';
    });
    var title = opts.title || spec.cap;
    return '<svg class="px-fig" viewBox="0 0 400 225" role="img" aria-label="' + esc(title) + '">' + out + '</svg>';
  }
  PX.fig = function (name, opts) { return renderFig(FIGS[name] || FIGS.director, opts); };
  PX.figCaption = function (name) { return (FIGS[name] || FIGS.director).cap; };

  /* ---------------------------------------------------------------- the landing hero: the live deal board */
  /* Eight fictional deals move stage by stage across a pipeline (Prospect, Meeting, Proposal, Signed). The ones that
     close get a brass "Signed" stamp and the quarter's total counts up. Each card links to the module that teaches
     the move that won it. Moves are FLIP transitions (transform only); reduced motion places every card at once. */
  function kmoney(v) {
    if (!v) return '$0';
    return v >= 1000000 ? '$' + (v / 1000000).toFixed(2).replace(/0+$/, '').replace(/\.$/, '') + 'M' : '$' + Math.round(v / 1000) + 'k';
  }
  PX.kmoney = kmoney;
  /* ---------------------------------------------------------------- the strategy wall (landing hero) */
  // An IT shopping list of sticky notes sorts itself into a Now / Next / Later roadmap; two wishes get parked.
  // note = [en, fr, lane (1 now, 2 next, 3 later, 0 parked), module, 3-year value in k$, tag en, tag fr]
  var WALL_LANES = { en: ['Wish list', 'Now', 'Next', 'Later'], fr: ["Liste d'achats TI", 'Maintenant', 'Ensuite', 'Plus tard'] };
  var WALL_NOTES = [
    ['Claims dashboards', 'Tableaux de bord des réclamations', 1, 'data-bi', 400, 'quick win', 'gain rapide'],
    ['Agents for everything', 'Des agents partout', 0, 'ai-agents', 0, 'hype: parked', 'mode : en attente'],
    ['Clean the claims data', 'Nettoyer les données', 1, 'data-ready', 0, 'enabler', 'prérequis'],
    ['Triage claims with AI', 'Trier les réclamations par IA', 2, 'ai-usecase', 1800, 'after the data', 'après les données'],
    ['A brand new CRM', 'Un tout nouveau CRM', 0, 'value-roadmap', 0, 'no owner: parked', 'sans porteur : en attente'],
    ['Data governance', 'Gouvernance des données', 1, 'data-gov', 0, 'enabler', 'prérequis'],
    ['Strangle the policy app', "Étrangler l'app des polices", 2, 'mod-patterns', 900, 'phase it', 'par étapes'],
    ['Retire the mainframe', 'Retirer le mainframe', 3, 'mod-7r', 2100, 'big bet', 'gros pari']
  ];
  function wallMoney(k, lang) {
    if (lang === 'fr') return k >= 1000 ? (k / 1000).toFixed(1).replace('.', ',') + ' M$' : k + ' k$';
    return k >= 1000 ? '$' + (k / 1000).toFixed(1) + 'M' : '$' + k + 'k';
  }
  PX.wall = function (el, lang) {
    if (!el) return function () {};
    lang = lang === 'fr' ? 'fr' : 'en';
    var fr = lang === 'fr', L = WALL_LANES[lang];
    var lanes = L.map(function (s, i) {
      return '<div class="wl-lane" data-i="' + i + '"><div class="wl-lh"><span>' + esc(s) + '</span><b class="wl-n">0</b></div><div class="wl-cards"></div></div>';
    }).join('');
    el.innerHTML =
      '<div class="wl">' +
      '<div class="wl-top" aria-live="polite"><span class="wl-q">' + (fr ? 'Assureur fictif · feuille de route' : 'Fictional insurer · roadmap') + '</span>' +
      '<span class="wl-total"><b>' + wallMoney(0, lang) + '</b> ' + (fr ? 'de valeur sur 3 ans' : '3-year value') + '</span></div>' +
      '<div class="wl-board">' + lanes + '</div>' +
      '<p class="wl-cap">' + (fr ? 'Touchez une note pour voir le module qui enseigne cette décision.' :
        'Tap a note to open the module that teaches the call.') + '</p></div>';
    var laneEls = el.querySelectorAll('.wl-cards'), counts = el.querySelectorAll('.wl-n'),
      total = el.querySelector('.wl-total b'), root = el.querySelector('.wl');
    var cards = WALL_NOTES.map(function (d, i) {
      var a = document.createElement('a');
      a.className = 'wl-note';
      a.href = '#module/' + (fr ? 'fr-' : '') + d[3];
      var label = fr ? d[1] : d[0], tag = fr ? d[6] : d[5];
      a.setAttribute('aria-label', label + ': ' + tag + (fr ? '. Ouvrir le module.' : '. Open the module.'));
      a.innerHTML = '<span class="in" style="--tilt:' + [-1.4, 1.1, -.6, 1.6, -1.2, .7, -1.7, .9][i] + 'deg"><span class="t">' + esc(label) +
        '</span><span class="tag" aria-hidden="true">' + esc(tag) + '</span></span>';
      a._lane = 0;
      laneEls[0].appendChild(a);
      return a;
    });
    function recount() {
      var n = [0, 0, 0, 0], sum = 0;
      cards.forEach(function (c, i) { n[c._lane] += 1; if (c._lane > 0) sum += WALL_NOTES[i][4]; });
      for (var k = 0; k < 4; k++) counts[k].textContent = String(n[k]);
      total.textContent = wallMoney(sum, lang);
    }
    function place(i, animate) {
      var c = cards[i], to = WALL_NOTES[i][2];
      var first = c.getBoundingClientRect();
      if (to === 0) { c.classList.add('parked'); laneEls[0].appendChild(c); }
      else { c._lane = to; laneEls[to].appendChild(c); }
      c.classList.add('sorted');
      recount();
      if (!animate) return;
      var last = c.getBoundingClientRect();
      c.style.transition = 'none';
      c.style.transform = 'translate(' + (first.left - last.left) + 'px,' + (first.top - last.top) + 'px)';
      void c.offsetWidth;
      c.style.transition = '';
      c.style.transform = '';
    }
    var timers = [];
    recount();
    if (reduced()) {
      root.classList.add('calm');
      for (var j = 0; j < cards.length; j++) place(j, false);
      root.classList.add('done');
    } else {
      var order = [2, 5, 0, 1, 3, 6, 4, 7], t = 700;
      order.forEach(function (idx) { timers.push(setTimeout(function () { place(idx, true); }, t)); t += 380; });
      timers.push(setTimeout(function () { root.classList.add('done'); }, t + 200));
    }
    return function () { timers.forEach(clearTimeout); };
  };

  /* ---------------------------------------------------------------- the certificate */
  PX.cert = function (c) {
    var arch = c.track === 'fellow' || c.track === 'fr-fellow', fr = c.lang === 'fr' || String(c.track || '').indexOf('fr-') === 0;
    var issued = c.issued ? new Date(c.issued).toLocaleDateString(fr ? 'fr-CA' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : '';
    var mods = c.modules || [];
    var grid = '';
    for (var y = 40; y < 707; y += 40) grid += '<line x1="0" y1="' + y + '" x2="1000" y2="' + y + '"/>';
    return '<div class="px-cert' + (arch ? ' arch' : '') + '" data-cert>' +
      '<svg class="grid" viewBox="0 0 1000 707" aria-hidden="true"><g>' + grid + '</g></svg>' +
      '<div class="frame"></div>' +
      (c.demo ? '<div class="sample">' + (fr ? 'EXEMPLE' : 'SAMPLE RECORD') + '</div>' : '') +
      '<div class="inner">' +
      '<div class="top"><div class="mark">' + PX.seal(64) + '</div><div><div class="inst">INNOVATION LEAD</div><div class="sub">' +
      (arch ? (fr ? 'FELLOWSHIP' : 'FELLOWSHIP') : (fr ? 'CERTIFICAT DE PROGRAMME' : 'PROGRAM CERTIFICATE')) + (fr ? ' · CLASSE FRANÇAISE' : ' · ENGLISH CLASS') + '</div></div>' +
      '<div class="docno">DOC. ' + esc(c.code) + '</div></div>' +
      '<div class="certify">' + (fr ? 'Nous attestons que' : 'This certifies that') + '</div>' +
      '<div class="holder">' + esc(c.holder) + '</div>' +
      '<div class="has">' + (arch ? (fr ? 'détient le certificat Le rôle et la firme et quatre autres certificats de la classe, et est reconnu·e' :
        'holds The Role and the Firm certificate and four other certificates of the class, and is recognised as') :
        (fr ? 'a terminé chaque module, exercice et défi du programme et réussi son examen final pour le' :
        'completed every module, drill and challenge of the program and passed its final examination for the')) + '</div>' +
      '<div class="cred">' + esc(c.credential) + '</div>' +
      (mods.length ? '<div class="mods">' + mods.map(function (m, i) { return '<span><b>' + String(i + 1).padStart(2, '0') + '</b> ' + esc(m) + '</span>'; }).join('') + '</div>' : '') +
      '<div class="bottom"><div class="cell"><span>' + (fr ? 'DÉLIVRÉ' : 'ISSUED') + '</span><b>' + esc(issued) + '</b></div>' +
      '<div class="cell"><span>' + (fr ? 'NUMÉRO' : 'CREDENTIAL ID') + '</span><b>' + esc(c.code) + '</b></div>' +
      '<div class="cell"><span>' + (fr ? 'VÉRIFIER' : 'VERIFY') + '</span><b>' + (fr ? 'Registre Innovation Lead, #verify' : 'Innovation Lead register, #verify') + '</b></div>' +
      '<div class="stampbox">' + PX.seal(110) + '</div></div>' +
      '</div>' + (c.status === 'revoked' ? '<div class="stamp">' + (fr ? 'RÉVOQUÉ' : 'REVOKED') + '</div>' : '') + '</div>';
  };
  PX.fitCert = function (wrap) {
    function fit() {
      var cert = wrap.querySelector('[data-cert]');
      if (!cert) return;
      var w = wrap.clientWidth || 1000, s = Math.min(1, w / 1000);
      cert.style.transform = 'scale(' + s + ')';
      wrap.style.height = Math.ceil(707 * s) + 'px';
    }
    fit();
    var ro = window.ResizeObserver ? new ResizeObserver(fit) : null;
    if (ro) ro.observe(wrap);
    window.addEventListener('resize', fit);
    setTimeout(fit, 60);
    return function () { window.removeEventListener('resize', fit); if (ro) ro.disconnect(); };
  };
  /* ---------------------------------------------------------------- the Watch section: YouTube loads only after a press */
  if (!window.__ytFilm) {
    window.__ytFilm = true;
    document.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-yt-film]') : null;
      if (!b) return;
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + b.getAttribute('data-yt-film') + '?autoplay=1&rel=0&playsinline=1';
      f.title = b.getAttribute('data-yt-title') || 'Video';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      f.referrerPolicy = 'strict-origin-when-cross-origin';
      b.parentNode.replaceChild(f, b);
    });
  }
})();
