/* px-labs.js: the six hands-on Innovation Lead labs (they run entirely in the browser; nothing is sent anywhere).
   PX.lab(el, id, onDone, lang)  mounts lab `id` ('roi' | 'rfp' | 'triage' | 'readiness' | 'sevenr' | 'stake') into el, in
                            lang 'en' (default) or 'fr' (Québec French), and returns a destroy function. onDone(score 0-100,
                            detailJson) is called once per mount, the first time the learner reaches the goal. Every lab has a
                            Reset button (handled here, in PX.lab) that brings back its start state; every start state fails.
   PX.labTest              pure functions for tests: roiFlows/roiNpv/roiIrr/roiPayback/roiModel/roiOk, rfpModel/rfpOk,
                            triModel/triOk, rdModel/rdOk, srModel/srOk, stModel/stOk, plus the data (ROI, RFP, TRI, RD, SR, ST,
                            each with start() and pass() state builders) and fmt(lang).
   Every company, person, deal and figure in these labs is made up for the exercise.
   Python wraps it in Components/LabStage; the extra styles live in il-labs.css. */
(function () {
  'use strict';
  var PX = window.PX = window.PX || {};
  var NB = ' ';
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
  var uid = 0;
  function id(p) { uid += 1; return 'lab-' + p + '-' + uid; }
  function rng(seed) {                 // mulberry32: a small seeded random generator, so results repeat
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  /* Formatting in the learner's language: EN "$1.2M", "$40,000", "16.3"; FR "1,2 M$", "40 000 $", "16,3". */
  function fmt(lang) {
    var fr = lang === 'fr';
    function dec(x, d) { d = d || 0; var s = (Math.round(x * Math.pow(10, d)) / Math.pow(10, d)).toFixed(d); return fr ? s.replace('.', ',') : s; }
    function num(n) {
      var r = Math.round(Math.abs(n)), s = String(r), out = '';
      while (s.length > 3) { out = (fr ? NB : ',') + s.slice(-3) + out; s = s.slice(0, -3); }
      return (n < 0 && r !== 0 ? '-' : '') + s + out;
    }
    function money(n) { var g = num(Math.abs(n)), neg = n < 0 && Math.round(Math.abs(n)) !== 0 ? '-' : ''; return fr ? neg + g + NB + '$' : neg + '$' + g; }
    function big(n) {
      var a = Math.abs(n), neg = n < 0 ? '-' : '', v, u;
      if (a >= 1e6) { v = dec(a / 1e6, 1).replace(/[.,]0$/, ''); u = 'M'; }
      else if (a >= 1e4) { v = String(Math.round(a / 1e3)); u = 'k'; }
      else return money(n);
      return fr ? neg + v + NB + u + '$' : neg + '$' + v + u;
    }
    function pct(x, d) { return dec(x * 100, d || 0) + (fr ? NB + '%' : '%'); }
    return { lang: fr ? 'fr' : 'en', fr: fr, t: function (en, frs) { return fr ? frs : en; }, dec: dec, num: num, money: money, big: big, pct: pct };
  }
  function tx(o, f) { return f.fr ? o.fr : o.en; }   // pick the language from an {en, fr} pair
  function slider(key, label, hint, min, max, step, value) {
    var i = id(key);
    return '<div class="lab-sl"><label for="' + i + '"><b>' + label + '</b>' + (hint ? '<small>' + hint + '</small>' : '') + '</label>' +
      '<div class="row"><input type="range" id="' + i + '" min="' + min + '" max="' + max + '" step="' + step + '" value="' + value + '" data-k="' + key + '"><output data-o="' + key + '" for="' + i + '"></output></div></div>';
  }
  function sel(key, label, opts, value, blank) {    // opts: [[value, text]]
    var i = id(key);
    return '<div class="il-field"><label for="' + i + '">' + label + '</label><select id="' + i + '" data-k="' + key + '">' +
      (blank ? '<option value=""' + (value ? '' : ' selected') + '>' + esc(blank) + '</option>' : '') +
      opts.map(function (o) { return '<option value="' + o[0] + '"' + (value === o[0] ? ' selected' : '') + '>' + esc(o[1]) + '</option>'; }).join('') + '</select></div>';
  }
  function seg(key, legend, opts, value) {
    var n = id(key);
    return '<fieldset class="lab-seg"><legend>' + legend + '</legend>' + opts.map(function (o) {
      return '<label><input type="radio" name="' + n + '" value="' + o[0] + '" data-k="' + key + '"' + (value === o[0] ? ' checked' : '') + '>' + esc(o[1]) + '</label>';
    }).join('') + '</fieldset>';
  }
  function tick(key, label, checked) {
    var i = id(key);
    return '<label class="lab-tog" for="' + i + '"><input type="checkbox" id="' + i + '" data-k="' + key + '"' + (checked ? ' checked' : '') + '><span><b>' + label + '</b></span></label>';
  }
  function wire(el, onInput) {
    function h(e) { if (e.target.getAttribute && e.target.getAttribute('data-k')) onInput(e); }
    el.addEventListener('input', h);
    el.addEventListener('change', h);
    return function () { el.removeEventListener('input', h); el.removeEventListener('change', h); };
  }
  function bars(rows) {                // rows: [[cls 'u'|'a'|'e', share 0..1, label]], drawn with the .pyr-row bars
    return rows.map(function (r) {
      return '<div class="pyr-row pyr-' + r[0] + '"><i style="transform:scaleX(' + clamp(r[1], 0.02, 1).toFixed(3) + ')"></i><span>' + esc(r[2]) + '</span></div>';
    }).join('');
  }
  function checks(list) {              // list: [[ok, text, detail?]]
    return list.map(function (c) { return '<li class="' + (c[0] ? 'ok' : '') + '"><b>' + esc(c[1]) + '</b>' + (c[2] ? '<span>' + esc(c[2]) + '</span>' : '') + '</li>'; }).join('');
  }
  function actions(f, withCheck) {
    return '<div class="ui-row il-actions">' + (withCheck ? '<button type="button" class="ui-btn primary" data-act="check">' + f.t('Check', 'Vérifier') + '</button>' : '') +
      '<button type="button" class="ui-btn ghost" data-act="reset">' + f.t('Reset', 'Recommencer') + '</button></div>';
  }
  function verdict(el, ok, text) { var v = el.querySelector('[data-r=verdict]'); v.className = 'lab-verdict' + (ok ? ' ok' : ''); v.textContent = text; }
  function checkScore(n) { return Math.max(60, 100 - 10 * (n - 1)); }
  function sameSet(a, b) { if (a.length !== b.length) return false; for (var i = 0; i < a.length; i++) if (b.indexOf(a[i]) < 0) return false; return true; }
  function copy(o) { var r = {}; for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) r[k] = Array.isArray(o[k]) ? o[k].slice() : o[k]; return r; }

  /* ================================================================ roi: NPV, IRR and payback
     Start (fails): one-time $900,000, run $180,000 a year, benefit $700,000 a year, year-1 ramp 40%, discount 10%, 5 years,
       no risk adjustment (NPV is positive, but benefits are not risk-adjusted and payback is 30.5 months).
     One passing setting: one-time $450,000 (phase 1), run $120,000, benefit $800,000, ramp 60%, discount 10%, 3 years, risk 20%
       (yearly flows -450k, +264k, +520k, +520k; NPV about $610k; IRR about 68%; payback 16.3 months). */
  var ROI = { hurdle: 10, maxBen: 800000, maxRamp: 60, minOne: 400000, minRun: 100000, minRisk: 20, maxPayback: 24, stress: 0.2,
              start: function () { return { one: 900000, run: 180000, ben: 700000, ramp: 40, rate: 10, years: 5, risk: 0 }; },
              pass: function () { return { one: 450000, run: 120000, ben: 800000, ramp: 60, rate: 10, years: 3, risk: 20 }; } };
  // Yearly cash flows, index 0 = today. Year 1 delivers only `ramp`% of the full benefit; benefits are cut by `risk`%.
  function roiFlows(p, benMul, costMul) {
    benMul = benMul == null ? 1 : benMul; costMul = costMul == null ? 1 : costMul;
    var cf = [-p.one * costMul];
    for (var y = 1; y <= p.years; y++) cf.push(p.ben * benMul * (1 - p.risk / 100) * (y === 1 ? p.ramp / 100 : 1) - p.run * costMul);
    return cf;
  }
  function roiNpv(cf, r) { var s = 0; for (var i = 0; i < cf.length; i++) s += cf[i] / Math.pow(1 + r, i); return s; }
  function roiIrr(cf) {               // bisection on NPV(rate) = 0 between -99% and 1,000%
    var lo = -0.99, hi = 10, flo = roiNpv(cf, lo), fhi = roiNpv(cf, hi);
    if (!isFinite(flo) || !isFinite(fhi) || flo * fhi > 0) return null;
    for (var k = 0; k < 200; k++) {
      var mid = (lo + hi) / 2, fm = roiNpv(cf, mid);
      if (fm === 0) return mid;
      if ((fm > 0) === (flo > 0)) { lo = mid; flo = fm; } else hi = mid;
    }
    return (lo + hi) / 2;
  }
  // Simple (undiscounted) payback in months; each year's flow is spread evenly over its 12 months, so the
  // crossing month is interpolated. null when the case never pays back within the horizon.
  function roiPayback(cf) {
    var cum = cf[0];
    if (cum >= 0) return 0;
    for (var y = 1; y < cf.length; y++) {
      var m = cf[y] / 12;
      if (m > 0 && cum + cf[y] >= 0) return (y - 1) * 12 + (-cum) / m;
      cum += cf[y];
    }
    return null;
  }
  function roiModel(p) {
    var r = p.rate / 100, cf = roiFlows(p), cum = [cf[0]], c = cf[0];
    for (var y = 1; y < cf.length; y++) for (var mo = 0; mo < 12; mo++) { c += cf[y] / 12; cum.push(c); }
    var p0 = copy(p); p0.risk = 0;
    return { cf: cf, cum: cum, npv: roiNpv(cf, r), irr: roiIrr(cf), payback: roiPayback(cf),
             npvBenLow: roiNpv(roiFlows(p, 1 - ROI.stress, 1), r), npvCostHigh: roiNpv(roiFlows(p, 1, 1 + ROI.stress), r),
             npvNoRisk: roiNpv(roiFlows(p0), r) };
  }
  function roiChecks(p, m) {
    return { rate: p.rate >= ROI.hurdle, ben: p.ben <= ROI.maxBen, ramp: p.ramp <= ROI.maxRamp, one: p.one >= ROI.minOne, run: p.run >= ROI.minRun,
             risk: p.risk >= ROI.minRisk, npv: m.npv > 0, payback: m.payback != null && m.payback < ROI.maxPayback };
  }
  function roiOk(p, m) { var c = roiChecks(p, m || roiModel(p)); for (var k in c) if (!c[k]) return false; return true; }
  function cashChart(cum, payback, f) {
    var W = 520, H = 220, L = 62, R = 12, T = 12, B = 30, n = cum.length;
    var lo = Math.min(0, Math.min.apply(null, cum)), hi = Math.max(0, Math.max.apply(null, cum)), span = (hi - lo) || 1;
    lo -= span * 0.06; hi += span * 0.06;
    function X(i) { return L + (W - L - R) * i / (n - 1); }
    function Y(v) { return T + (H - T - B) * (1 - (v - lo) / (hi - lo)); }
    var out = '';
    for (var g = 0; g <= 4; g++) {
      var v = lo + (hi - lo) * g / 4;
      out += '<line class="ch-grid" x1="' + L + '" y1="' + Y(v).toFixed(1) + '" x2="' + (W - R) + '" y2="' + Y(v).toFixed(1) + '"/>' +
        '<text class="ch-ax" x="' + (L - 6) + '" y="' + (Y(v) + 4).toFixed(1) + '" text-anchor="end">' + esc(f.big(v)) + '</text>';
    }
    for (var i = 0; i < n; i += 12) out += '<text class="ch-ax" x="' + X(i).toFixed(1) + '" y="' + (H - 10) + '" text-anchor="middle">' + i + '</text>';
    out += '<line class="ch-target" x1="' + L + '" y1="' + Y(0).toFixed(1) + '" x2="' + (W - R) + '" y2="' + Y(0).toFixed(1) + '"/>';
    out += '<path class="ch-line s1" d="' + cum.map(function (v, j) { return (j ? 'L' : 'M') + X(j).toFixed(1) + ' ' + Y(v).toFixed(1); }).join('') + '"/>';
    if (payback != null) {
      var bx = X(payback).toFixed(1);
      out += '<line class="ch-v" x1="' + bx + '" y1="' + T + '" x2="' + bx + '" y2="' + (H - B) + '"/><circle class="il-be" cx="' + bx + '" cy="' + Y(0).toFixed(1) + '" r="5"/>';
    }
    var aria = f.t('Cumulative cash by month from today', 'Trésorerie cumulée par mois depuis aujourd’hui') + (payback != null ?
      f.t(', breaking even at month ', ', seuil de rentabilité au mois ') + f.dec(payback, 1) : f.t(', never breaking even within the horizon', ', sans atteindre le seuil de rentabilité dans l’horizon'));
    return '<svg class="lab-chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(aria) + '">' + out + '</svg>' +
      '<div class="ch-legend"><span><i class="s1"></i>' + f.t('Cumulative cash', 'Trésorerie cumulée') + '</span><span><i class="ch-tgt"></i>' +
      f.t('Zero line', 'Ligne zéro') + '</span>' + (payback != null ? '<span><i class="il-be-key"></i>' + f.t('Break-even, month ', 'Seuil de rentabilité, mois ') + f.dec(payback, 1) + '</span>' : '') +
      '<span>' + f.t('x axis: months', 'axe x : mois') + '</span></div>';
  }
  function labRoi(el, done, f) {
    var st = ROI.start(), t = f.t;
    el.innerHTML = '<div class="lab lab-roi"><div class="lab-brief"><b>' + t('The setup:', 'La situation :') + '</b> ' +
      t('Ashgrove Insurance (made up) wants to automate claims intake: first notice of loss, document reading and routing. The process study supports up to <b>' + f.money(ROI.maxBen) +
        ' a year</b> of benefit at full run rate. Vendor quotes: <b>' + f.money(ROI.minOne) + '</b> one time for phase 1 (the top three claim types) up to ' + f.money(1000000) +
        ' for every line, and at least <b>' + f.money(ROI.minRun) + '</b> a year to run. Adoption delivers at most 60% of the benefit in year 1. The CFO discounts at <b>10%</b> and wants to see the case survive a haircut on benefits.',
        'Ashgrove Assurance (fictive) veut automatiser la réception des sinistres : déclaration initiale, lecture des documents et acheminement. L’étude de processus justifie jusqu’à <b>' + f.money(ROI.maxBen) +
        ' par année</b> de bénéfices en régime de croisière. Soumissions des fournisseurs : <b>' + f.money(ROI.minOne) + '</b> une fois pour la phase 1 (les trois principaux types de sinistres) jusqu’à ' + f.money(1000000) +
        ' pour toutes les branches, et au moins <b>' + f.money(ROI.minRun) + '</b> par année d’exploitation. L’adoption livre au plus 60 % des bénéfices la première année. La chef des finances actualise à <b>10 %</b> et veut voir le dossier résister à une décote des bénéfices.') +
      '</div><div class="lab-cols"><div class="lab-ctl">' +
      slider('one', t('One-time cost', 'Coût unique'), t('build, integration, change management', 'conception, intégration, gestion du changement'), 200000, 1200000, 25000, st.one) +
      slider('run', t('Run cost a year', 'Coût d’exploitation annuel'), t('licences, hosting, support', 'licences, hébergement, soutien'), 50000, 300000, 10000, st.run) +
      slider('ben', t('Benefit a year at full run rate', 'Bénéfice annuel en régime de croisière'), t('the process study supports up to ', 'l’étude de processus justifie jusqu’à ') + f.big(ROI.maxBen), 300000, 1200000, 25000, st.ben) +
      slider('ramp', t('Year-1 ramp-up', 'Montée en charge, année 1'), t('share of the full benefit reached in year 1 (60% at most)', 'part du bénéfice complet atteinte en année 1 (60 % au plus)'), 20, 100, 5, st.ramp) +
      slider('rate', t('Discount rate', 'Taux d’actualisation'), t('the CFO’s hurdle rate is 10%', 'le taux de rendement minimal exigé est de 10 %'), 4, 16, 1, st.rate) +
      slider('years', t('Horizon', 'Horizon'), t('years of benefits counted', 'années de bénéfices comptées'), 3, 5, 1, st.years) +
      slider('risk', t('Risk-adjust benefits', 'Ajustement des bénéfices au risque'), t('haircut on every benefit dollar', 'décote sur chaque dollar de bénéfice'), 0, 50, 5, st.risk) +
      '<p class="small muted">' + t('Goal: NPV above zero at the 10% hurdle with benefits risk-adjusted by at least 20%, payback under 24 months, and inputs the evidence supports.',
        'Objectif : une VAN positive au taux minimal de 10 % avec des bénéfices ajustés au risque d’au moins 20 %, un délai de récupération sous 24 mois et des données appuyées par les faits.') + '</p>' +
      actions(f, false) + '</div>' +
      '<div class="lab-out"><div class="lab-kpis four">' +
      '<div><span>' + t('NPV', 'VAN') + '</span><b data-r="npv"></b><small data-r="npvs"></small></div>' +
      '<div><span>' + t('IRR', 'TRI') + '</span><b data-r="irr"></b><small>' + t('rate where NPV = 0', 'taux où VAN = 0') + '</small></div>' +
      '<div><span>' + t('Payback', 'Récupération') + '</span><b data-r="pay"></b><small>' + t('goal: under 24 months', 'objectif : moins de 24 mois') + '</small></div>' +
      '<div><span>' + t('Year-1 cash', 'Flux, année 1') + '</span><b data-r="y1"></b><small data-r="y2"></small></div></div>' +
      '<div data-r="chart"></div><h3 class="small il-h">' + t('Sensitivity', 'Sensibilité') + '</h3><dl class="lab-dl" data-r="sens"></dl>' +
      '<ul class="lab-checks" data-r="checks"></ul><p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function months(m) { return m == null ? t('never', 'jamais') : f.dec(m, 1) + ' ' + t('mo', 'mois'); }
    function draw() {
      q('[data-o=one]').textContent = f.big(st.one);
      q('[data-o=run]').textContent = f.big(st.run);
      q('[data-o=ben]').textContent = f.big(st.ben);
      q('[data-o=ramp]').textContent = f.pct(st.ramp / 100);
      q('[data-o=rate]').textContent = f.pct(st.rate / 100);
      q('[data-o=years]').textContent = st.years + ' ' + t('yrs', 'ans');
      q('[data-o=risk]').textContent = f.pct(st.risk / 100);
      var m = roiModel(st), c = roiChecks(st, m);
      q('[data-r=npv]').textContent = f.big(m.npv);
      q('[data-r=npvs]').textContent = t('at ', 'à ') + f.pct(st.rate / 100) + t(' over ', ' sur ') + st.years + ' ' + t('years', 'ans');
      q('[data-r=irr]').textContent = m.irr == null ? t('n/a', 's.o.') : f.pct(m.irr, 1);
      q('[data-r=pay]').textContent = months(m.payback);
      q('[data-r=y1]').textContent = f.big(m.cf[1]);
      q('[data-r=y2]').textContent = t('then ', 'puis ') + f.big(m.cf[2]) + t(' a year', ' par année');
      q('[data-r=chart]').innerHTML = cashChart(m.cum, m.payback, f);
      q('[data-r=sens]').innerHTML =
        '<div><dt>' + t('NPV if benefits fall 20%', 'VAN si les bénéfices baissent de 20 %') + '</dt><dd>' + esc(f.big(m.npvBenLow)) + '</dd></div>' +
        '<div><dt>' + t('NPV if costs rise 20%', 'VAN si les coûts augmentent de 20 %') + '</dt><dd>' + esc(f.big(m.npvCostHigh)) + '</dd></div>' +
        '<div><dt>' + t('NPV with no risk adjustment', 'VAN sans ajustement au risque') + '</dt><dd>' + esc(f.big(m.npvNoRisk)) + '</dd></div>';
      q('[data-r=checks]').innerHTML = checks([
        [c.one && c.run && c.ben && c.ramp, t('Inputs the evidence supports', 'Des données appuyées par les faits'),
          t('one-time from ', 'coût unique dès ') + f.big(ROI.minOne) + t(', run from ', ', exploitation dès ') + f.big(ROI.minRun) + t(', benefit up to ', ', bénéfice jusqu’à ') + f.big(ROI.maxBen) + t(', ramp 60% at most', ', montée en charge de 60 % au plus')],
        [c.rate, t('Discounted at the CFO’s 10% hurdle or more', 'Actualisé au taux minimal de 10 % ou plus')],
        [c.risk, t('Benefits risk-adjusted by 20% or more', 'Bénéfices ajustés au risque de 20 % ou plus'), t('now ', 'actuellement ') + f.pct(st.risk / 100)],
        [c.npv, t('NPV above zero', 'VAN positive'), f.big(m.npv)],
        [c.payback, t('Payback under 24 months', 'Récupération en moins de 24 mois'), months(m.payback)]]);
      var ok = roiOk(st, m), v;
      if (ok) v = t('A case a CFO can sign: NPV ' + f.big(m.npv) + ' after a ' + st.risk + '% haircut, payback in ' + months(m.payback) + '. Notice what did it: a smaller first phase and a lower run cost, not a bigger benefit claim. Bring the sensitivity strip to the meeting: it answers "what if you are wrong?" before it is asked.',
        'Un dossier qu’une chef des finances peut signer : VAN de ' + f.big(m.npv) + ' après une décote de ' + st.risk + ' %, récupération en ' + months(m.payback) + '. Remarquez ce qui a fonctionné : une première phase plus petite et un coût d’exploitation plus bas, pas une promesse de bénéfices plus grosse. Apportez la bande de sensibilité à la réunion : elle répond à « et si vous vous trompez? » avant qu’on vous le demande.');
      else if (!c.rate) v = t('The discount rate is the CFO’s call, not yours. Lowering it below the 10% hurdle flatters the NPV and will be the first thing finance corrects.',
        'Le taux d’actualisation relève des finances, pas de vous. Le baisser sous 10 % embellit la VAN, et ce sera la première correction des finances.');
      else if (!c.ben || !c.ramp) v = t('A benefit above what the process study supports, or a ramp-up faster than adoption allows, is a number you cannot defend line by line. Work the cost side instead.',
        'Un bénéfice supérieur à ce que justifie l’étude, ou une montée en charge plus rapide que l’adoption le permet, est un chiffre indéfendable ligne par ligne. Travaillez plutôt les coûts.');
      else if (!c.one || !c.run) v = t('No vendor quoted that low. A case built on an imaginary price falls apart at the first procurement call.',
        'Aucun fournisseur n’a soumissionné aussi bas. Un dossier bâti sur un prix imaginaire s’effondre au premier appel de l’approvisionnement.');
      else if (!c.risk) v = t('The NPV looks fine, but only because every benefit dollar is counted at face value. A CFO applies a haircut anyway; do it yourself (20% or more) and show the case still holds.',
        'La VAN semble bonne, mais seulement parce que chaque dollar de bénéfice compte à sa pleine valeur. Les finances appliqueront une décote de toute façon : faites-le vous-même (20 % ou plus) et montrez que le dossier tient.');
      else if (!c.npv) v = t('Risk-adjusted, the case destroys value at 10%. Shrink the first phase (lower one-time cost) and the run cost, or shorten the horizon only if the benefits truly stop.',
        'Ajusté au risque, le dossier détruit de la valeur à 10 %. Réduisez la première phase (coût unique plus bas) et le coût d’exploitation.');
      else v = t('Positive NPV, but cash comes back in ' + months(m.payback) + '. Long paybacks are where programmes get cancelled. A phase-1 scope costs less up front and starts paying sooner; a stronger year-1 ramp (up to 60%) helps too.',
        'VAN positive, mais l’argent revient en ' + months(m.payback) + '. C’est dans les longues périodes de récupération que les programmes se font annuler. Une phase 1 coûte moins au départ et rapporte plus tôt; une meilleure montée en charge (jusqu’à 60 %) aide aussi.');
      verdict(el, ok, v);
      if (ok) done(100, JSON.stringify({ lab: 'roi', one: st.one, run: st.run, ben: st.ben, ramp: st.ramp, rate: st.rate, years: st.years, risk: st.risk,
        npv: Math.round(m.npv), irr: m.irr == null ? null : Math.round(m.irr * 1000) / 10, payback: Math.round(m.payback * 10) / 10 }));
    }
    var stop = wire(el, function (e) { st[e.target.getAttribute('data-k')] = +e.target.value; draw(); });
    draw();
    return stop;
  }

  /* ================================================================ rfp: RFP decomposer
     Start (fails): no line tagged, weights 25/25/25/25, every bid factor 3, no decision.
     Passing setting: tags as in RFP.reqs[i].tag (R1 must, R2 red, R3 must, R4 nice, R5 hidden, R6 must, R7 red, R8 nice, R9 hidden,
       R10 must, R11 red, R12 hidden); weights price 20, technical 40, experience 25, plan 15; factors relationship 1, fit 4,
       capacity 2, competition 1, margin 2 (bid score 2.0 of 5); decision: no bid. */
  var RFP = {
    tags: ['must', 'nice', 'hidden', 'red'], minTags: 10, tol: 5,
    weights: { price: 20, tech: 40, exp: 25, plan: 15 },
    factors: { rel: 1, fit: 4, cap: 2, comp: 1, margin: 2 }, threshold: 3, decision: 'nobid',
    reqs: [
      { tag: 'must', en: 'The solution shall integrate with our policy administration system (PolicyCore 7) through its REST API to read coverage at claim intake.',
        fr: 'La solution doit s’intégrer à notre système d’administration des polices (PolicyCore 7) par son API REST pour lire la couverture à l’ouverture du dossier.',
        why: { en: 'Stated with "shall" and essential to the core process: a must-have.', fr: 'Formulé avec « doit » et essentiel au processus de base : un incontournable.' } },
      { tag: 'red', en: 'All lines of business shall be live within 4 months of contract signature.',
        fr: 'Toutes les branches d’assurance doivent être en production dans les 4 mois suivant la signature du contrat.',
        why: { en: 'Four months for a full claims platform with migration and integration is not credible: a red flag to raise in your questions, not a date to promise.',
               fr: 'Quatre mois pour une plateforme complète, avec migration et intégration, ce n’est pas crédible : un signal d’alarme à soulever dans vos questions, pas une date à promettre.' } },
      { tag: 'must', en: 'Claims data shall be stored and processed in Canada only.',
        fr: 'Les données de sinistres doivent être hébergées et traitées au Canada uniquement.',
        why: { en: 'A data-residency obligation: a must-have that rules out some hosting options.', fr: 'Une obligation de résidence des données : un incontournable qui exclut certaines options d’hébergement.' } },
      { tag: 'nice', en: 'A mobile app for field adjusters would be appreciated.',
        fr: 'Une application mobile pour les experts en sinistres sur le terrain serait appréciée.',
        why: { en: '"Would be appreciated" marks a nice-to-have: price it as an option.', fr: '« Serait appréciée » signale un souhaitable : chiffrez-le en option.' } },
      { tag: 'hidden', en: 'Context: Bellerive acquired Mutuelle Saint-Roch in March; its claims will be handled by the same team from 2027.',
        fr: 'Contexte : Bellerive a acquis la Mutuelle Saint-Roch en mars; ses sinistres seront traités par la même équipe dès 2027.',
        why: { en: 'Not phrased as a requirement, yet it means a second migration, a second policy system and higher volumes. Size it, or your price is wrong.',
               fr: 'Ce n’est pas formulé comme une exigence, mais cela veut dire une deuxième migration, un deuxième système de polices et plus de volume. Chiffrez-le, sinon votre prix est faux.' } },
      { tag: 'must', en: 'Claimant-facing screens and letters shall be available in French and English.',
        fr: 'Les écrans et les lettres destinés aux assurés doivent être offerts en français et en anglais.',
        why: { en: 'A legal and customer obligation in Québec: a must-have.', fr: 'Une obligation légale et une attente des clients au Québec : un incontournable.' } },
      { tag: 'red', en: 'The vendor shall accept unlimited liability for any data breach, whatever its cause.',
        fr: 'Le fournisseur doit accepter une responsabilité illimitée pour toute atteinte aux données, quelle qu’en soit la cause.',
        why: { en: '"Shall" does not make it signable: unlimited liability is a red flag for your legal team and a point to negotiate before you bid.',
               fr: '« Doit » ne le rend pas signable : une responsabilité illimitée est un signal d’alarme pour vos juristes et un point à négocier avant de soumissionner.' } },
      { tag: 'nice', en: 'Desirable: AI-assisted triage that routes simple claims to a fast track.',
        fr: 'Souhaitable : un tri assisté par l’IA qui dirige les sinistres simples vers un traitement accéléré.',
        why: { en: '"Desirable" marks a nice-to-have, though it is where you could stand out.', fr: '« Souhaitable » signale un souhaitable, même si c’est là que vous pourriez vous démarquer.' } },
      { tag: 'hidden', en: 'Today the actuarial team builds the quarterly regulator reports from spreadsheet extracts.',
        fr: 'Aujourd’hui, l’équipe actuarielle produit les rapports trimestriels à l’autorité de réglementation à partir d’extraits dans des chiffriers.',
        why: { en: 'The new platform will have to feed these reports, and the logic lives in undocumented spreadsheets: hidden scope and discovery work.',
               fr: 'La nouvelle plateforme devra alimenter ces rapports, et la logique vit dans des chiffriers non documentés : une portée cachée et du travail de découverte.' } },
      { tag: 'must', en: 'Every claim decision shall be recorded in a complete audit trail, with role-based access.',
        fr: 'Chaque décision sur un sinistre doit être consignée dans une piste d’audit complète, avec un accès selon les rôles.',
        why: { en: 'A regulatory control: must-have.', fr: 'Un contrôle réglementaire : un incontournable.' } },
      { tag: 'red', en: 'Price shall be fixed for the whole scope; no change requests will be accepted after signature.',
        fr: 'Le prix doit être fixe pour toute la portée; aucune demande de changement ne sera acceptée après la signature.',
        why: { en: 'Fixed price with no change control, on a scope that already hides an acquisition, is a margin trap: red flag.',
               fr: 'Un prix fixe sans gestion des changements, sur une portée qui cache déjà une acquisition, est un piège à marge : signal d’alarme.' } },
      { tag: 'hidden', en: 'Brokers will keep sending claims by fax and as e-mail attachments.',
        fr: 'Les courtiers continueront d’envoyer des sinistres par télécopieur et en pièces jointes de courriel.',
        why: { en: 'Nobody asked for document intake, yet fax and attachments mean scanning, OCR and classification: hidden scope.',
               fr: 'Personne n’a demandé de saisie de documents, mais télécopies et pièces jointes veulent dire numérisation, ROC et classification : une portée cachée.' } }],
    start: function () { return { tags: ['', '', '', '', '', '', '', '', '', '', '', ''], price: 25, tech: 25, exp: 25, plan: 25, rel: 3, fit: 3, cap: 3, comp: 3, margin: 3, decision: '' }; },
    pass: function () {
      return { tags: RFP.reqs.map(function (r) { return r.tag; }), price: 20, tech: 40, exp: 25, plan: 15, rel: 1, fit: 4, cap: 2, comp: 1, margin: 2, decision: 'nobid' };
    }
  };
  var RFP_W = ['price', 'tech', 'exp', 'plan'], RFP_F = ['rel', 'fit', 'cap', 'comp', 'margin'];
  function rfpModel(s) {
    var right = 0, sum = 0, wOk = true, near = 0, total = 0;
    RFP.reqs.forEach(function (r, i) { if (s.tags[i] === r.tag) right += 1; });
    RFP_W.forEach(function (k) { sum += s[k]; if (Math.abs(s[k] - RFP.weights[k]) > RFP.tol) wOk = false; });
    RFP_F.forEach(function (k) { total += s[k]; if (Math.abs(s[k] - RFP.factors[k]) <= 1) near += 1; });
    return { tagsRight: right, sum: sum, weightsOk: wOk && sum === 100, factorsNear: near, bidScore: total / RFP_F.length, decisionOk: s.decision === RFP.decision };
  }
  function rfpOk(m) { return m.tagsRight >= RFP.minTags && m.weightsOk && m.factorsNear >= 4 && m.decisionOk; }
  function gauge(v, min, max, thr, f) {     // a half-circle gauge; the needle points at v, the arc turns at thr
    function pt(x, r) { var a = Math.PI * (1 - (x - min) / (max - min)); return [100 + r * Math.cos(a), 100 - r * Math.sin(a)]; }
    function arc(a, b) { var p = pt(a, 80), e = pt(b, 80); return 'M' + p[0].toFixed(1) + ' ' + p[1].toFixed(1) + 'A80 80 0 0 1 ' + e[0].toFixed(1) + ' ' + e[1].toFixed(1); }
    var n = pt(clamp(v, min, max), 64), m1 = pt(thr, 70), m2 = pt(thr, 92);
    return '<svg class="il-gauge" viewBox="0 0 200 122" role="img" aria-label="' + esc(f.t('Bid score ', 'Pointage de soumission ') + f.dec(v, 1) + f.t(' of 5; bid at 3 or more', ' sur 5; soumissionner à 3 ou plus')) + '">' +
      '<path class="il-g-lo" d="' + arc(min, thr) + '"/><path class="il-g-hi" d="' + arc(thr, max) + '"/>' +
      '<line class="il-g-thr" x1="' + m1[0].toFixed(1) + '" y1="' + m1[1].toFixed(1) + '" x2="' + m2[0].toFixed(1) + '" y2="' + m2[1].toFixed(1) + '"/>' +
      '<line class="il-g-needle" x1="100" y1="100" x2="' + n[0].toFixed(1) + '" y2="' + n[1].toFixed(1) + '"/><circle class="il-g-hub" cx="100" cy="100" r="5"/>' +
      '<text class="il-g-lbl" x="20" y="118" text-anchor="middle">' + min + '</text><text class="il-g-lbl" x="180" y="118" text-anchor="middle">' + max + '</text></svg>';
  }
  function labRfp(el, done, f) {
    var st = RFP.start(), t = f.t, nChecks = 0, shown = false;
    var tagNames = { must: t('Must-have', 'Incontournable'), nice: t('Nice-to-have', 'Souhaitable'), hidden: t('Hidden requirement', 'Exigence cachée'), red: t('Red flag', 'Signal d’alarme') };
    var tagOpts = RFP.tags.map(function (k) { return [k, tagNames[k]]; });
    var rows = RFP.reqs.map(function (r, i) {
      return '<tr data-row="' + i + '"><td class="pos">R' + (i + 1) + '</td><td>' + esc(tx(r, f)) + '</td><td>' +
        sel('tag-' + i, t('Tag for R', 'Étiquette de R') + (i + 1), tagOpts, st.tags[i], t('Choose…', 'Choisir…')) + '</td><td class="il-res" data-res="' + i + '"></td></tr>';
    }).join('');
    el.innerHTML = '<div class="lab lab-rfp"><div class="lab-brief"><b>' + t('The setup:', 'La situation :') + '</b> ' +
      t('Bellerive Mutual (made up), a regional insurer, has issued an RFP for a new claims platform. Tag each requirement line, read the evaluation grid from section 6, score the bid factors from what you know, and decide whether to bid.',
        'La Mutuelle Bellerive (fictive), un assureur régional, a lancé un appel d’offres pour une nouvelle plateforme de sinistres. Étiquetez chaque ligne d’exigence, déduisez la grille d’évaluation de la section 6, notez les facteurs de soumission selon ce que vous savez et décidez si vous soumissionnez.') +
      '</div><div class="il-doc"><p><b>' + t('Section 6. Evaluation.', 'Section 6. Évaluation.') + '</b> ' +
      t('Proposals are scored out of 100. Technical merit counts for twice as much as price. Relevant insurance experience is worth 25 points, and the delivery plan is worth the remaining 15.',
        'Les propositions sont notées sur 100. Le mérite technique compte deux fois plus que le prix. L’expérience pertinente en assurance vaut 25 points, et le plan de livraison vaut les 15 points restants.') +
      '</p><p><b>' + t('What you know.', 'Ce que vous savez.') + '</b> ' +
      t('Your firm has never worked with Bellerive; the RFP arrived through the public tender portal. You delivered two claims platforms for other insurers in the last three years. Your two claims architects are committed to another client until the summer. The requirements mirror, almost word for word, the incumbent vendor’s product sheet. With a fixed price and unlimited liability, finance expects a thin margin at best.',
        'Votre firme n’a jamais travaillé avec Bellerive; l’appel d’offres est arrivé par le portail public. Vous avez livré deux plateformes de sinistres pour d’autres assureurs au cours des trois dernières années. Vos deux architectes en sinistres sont engagés chez un autre client jusqu’à l’été. Les exigences reprennent presque mot pour mot la fiche produit du fournisseur en place. Avec un prix fixe et une responsabilité illimitée, les finances prévoient au mieux une mince marge.') +
      '</p></div><table class="lab-table il-matrix"><caption class="small muted">' + t('Compliance matrix: 12 requirement lines', 'Matrice de conformité : 12 lignes d’exigences') + '</caption><thead><tr><th scope="col">#</th><th scope="col">' + t('Requirement', 'Exigence') +
      '</th><th scope="col">' + t('Your tag', 'Votre étiquette') + '</th><th scope="col">' + t('Check', 'Vérification') + '</th></tr></thead><tbody>' + rows + '</tbody></table>' +
      '<div class="lab-cols"><div class="lab-ctl"><h3 class="small il-h">' + t('Evaluation weights (points out of 100)', 'Pondération de l’évaluation (points sur 100)') + '</h3>' +
      slider('price', t('Price', 'Prix'), '', 0, 60, 5, st.price) + slider('tech', t('Technical solution', 'Solution technique'), '', 0, 60, 5, st.tech) +
      slider('exp', t('Relevant experience', 'Expérience pertinente'), '', 0, 60, 5, st.exp) + slider('plan', t('Delivery plan', 'Plan de livraison'), '', 0, 60, 5, st.plan) +
      '<p class="small il-sum" data-r="sum"></p><h3 class="small il-h">' + t('Bid / no-bid factors (1 = poor, 5 = strong)', 'Facteurs de soumission (1 = faible, 5 = fort)') + '</h3>' +
      slider('rel', t('Relationship', 'Relation'), t('do you know the buyer beyond the RFP?', 'connaissez-vous le client au-delà de l’appel d’offres?'), 1, 5, 1, st.rel) +
      slider('fit', t('Solution fit', 'Adéquation de la solution'), t('have you built this before?', 'avez-vous déjà réalisé ce genre de projet?'), 1, 5, 1, st.fit) +
      slider('cap', t('Delivery capacity', 'Capacité de livraison'), t('are the right people free?', 'les bonnes personnes sont-elles disponibles?'), 1, 5, 1, st.cap) +
      slider('comp', t('Competitive position', 'Position concurrentielle'), t('5 = open field, 1 = written for someone else', '5 = terrain ouvert, 1 = rédigé pour un autre'), 1, 5, 1, st.comp) +
      slider('margin', t('Margin', 'Marge'), t('after the commercial terms', 'après les conditions commerciales'), 1, 5, 1, st.margin) +
      seg('decision', t('Your decision', 'Votre décision'), [['bid', t('Bid: the fit is strong', 'Soumissionner : l’adéquation est forte')],
        ['low', t('Bid low to get a foot in the door', 'Soumissionner bas pour mettre le pied dans la porte')],
        ['nobid', t('No bid: decline courteously, ask to meet before the next one', 'Ne pas soumissionner : décliner poliment et demander une rencontre avant le prochain')]], st.decision) +
      actions(f, true) + '</div><div class="lab-out"><h3 class="small il-h">' + t('Bid score', 'Pointage de soumission') + '</h3><div data-r="gauge"></div>' +
      '<div class="lab-kpis"><div><span>' + t('Bid score', 'Pointage') + '</span><b data-r="score"></b><small>' + t('bid at 3.0 or more', 'soumissionner à 3,0 ou plus') + '</small></div>' +
      '<div><span>' + t('Lines tagged', 'Lignes étiquetées') + '</span><b data-r="tagged"></b><small>' + t('of 12', 'sur 12') + '</small></div></div>' +
      '<ul class="lab-checks" data-r="checks"></ul><p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function hideResults() {
      if (!shown) return;
      shown = false;
      Array.prototype.forEach.call(el.querySelectorAll('[data-res]'), function (c) { c.textContent = ''; c.className = 'il-res'; });
      q('[data-r=checks]').innerHTML = '';
    }
    function draw() {
      RFP_W.concat(RFP_F).forEach(function (k) { q('[data-o=' + k + ']').textContent = st[k]; });
      var m = rfpModel(st);
      q('[data-r=sum]').textContent = t('Total: ', 'Total : ') + m.sum + t(' of 100', ' sur 100') + (m.sum === 100 ? '' : t(' (must add up to 100)', ' (doit totaliser 100)'));
      q('[data-r=sum]').className = 'small il-sum' + (m.sum === 100 ? ' ok' : ' no');
      q('[data-r=gauge]').innerHTML = gauge(m.bidScore, 1, 5, RFP.threshold, f);
      q('[data-r=score]').textContent = f.dec(m.bidScore, 1);
      q('[data-r=tagged]').textContent = st.tags.filter(function (x) { return x; }).length;
      if (!shown) verdict(el, false, t('Tag every line, set the weights and the factors, choose, then press Check.', 'Étiquetez chaque ligne, réglez la pondération et les facteurs, décidez, puis appuyez sur Vérifier.'));
    }
    function check() {
      nChecks += 1; shown = true;
      var m = rfpModel(st);
      RFP.reqs.forEach(function (r, i) {
        var c = q('[data-res="' + i + '"]'), ok = st.tags[i] === r.tag;
        c.className = 'il-res ' + (ok ? 'ok' : 'no');
        c.textContent = (ok ? t('Right. ', 'Exact. ') : t('Answer: ', 'Réponse : ') + tagNames[r.tag] + '. ') + tx(r.why, f);
      });
      q('[data-r=checks]').innerHTML = checks([
        [m.tagsRight >= RFP.minTags, t('Tags right: ', 'Étiquettes exactes : ') + m.tagsRight + t(' of 12 (goal: 10)', ' sur 12 (objectif : 10)')],
        [m.weightsOk, t('Evaluation weights match section 6', 'La pondération correspond à la section 6'), t('technical twice price, experience 25, plan 15, total 100', 'technique deux fois le prix, expérience 25, plan 15, total 100')],
        [m.factorsNear >= 4, t('Bid factors within 1 of the evidence: ', 'Facteurs à 1 point près des faits : ') + m.factorsNear + t(' of 5', ' sur 5'),
          t('evidence: relationship 1, fit 4, capacity 2, competition 1, margin 2', 'faits : relation 1, adéquation 4, capacité 2, concurrence 1, marge 2')],
        [m.decisionOk, t('Bid decision', 'Décision de soumission')]]);
      var ok = rfpOk(m), v;
      if (ok) v = t('A disciplined no-bid. Strong fit is not enough when the RFP was written around the incumbent, you have no relationship, your architects are busy and the terms crush the margin. Declining well (and asking to meet before the next one) keeps the door open.',
        'Un refus discipliné. Une bonne adéquation ne suffit pas quand l’appel d’offres a été écrit pour le fournisseur en place, que vous n’avez aucune relation, que vos architectes sont occupés et que les conditions écrasent la marge. Bien décliner (et demander une rencontre avant le prochain) garde la porte ouverte.');
      else if (m.tagsRight < RFP.minTags) v = t('Read the wording and the context: "shall" plus an unreasonable term is a red flag, a context sentence that adds work is a hidden requirement. Each line now shows the answer.',
        'Lisez la formulation et le contexte : « doit » accompagné d’une condition déraisonnable est un signal d’alarme, une phrase de contexte qui ajoute du travail est une exigence cachée. Chaque ligne affiche maintenant la réponse.');
      else if (!m.weightsOk) v = t('The grid tells you where to spend your proposal effort. Section 6: experience 25, plan 15, so technical and price share 60, with technical twice price (40 and 20).',
        'La grille vous dit où investir l’effort de la proposition. Section 6 : expérience 25, plan 15, donc technique et prix se partagent 60, la technique valant deux fois le prix (40 et 20).');
      else if (m.factorsNear < 4) v = t('Score the factors from the facts, not from hope: no relationship (1), two similar platforms built (4), architects busy (2), an RFP mirroring the incumbent (1), thin margin (2).',
        'Notez les facteurs selon les faits, pas l’espoir : aucune relation (1), deux plateformes semblables livrées (4), architectes occupés (2), un appel d’offres calqué sur le fournisseur en place (1), marge mince (2).');
      else if (st.decision === 'low') v = t('Bidding low into fixed price, unlimited liability and hidden scope buys a loss, not a foothold. Your own score says ' + f.dec(m.bidScore, 1) + ' of 5.',
        'Soumissionner bas avec un prix fixe, une responsabilité illimitée et une portée cachée, c’est acheter une perte, pas une place. Votre propre pointage indique ' + f.dec(m.bidScore, 1) + ' sur 5.');
      else v = t('Your score says ' + f.dec(m.bidScore, 1) + ' of 5, below the 3.0 line. A bid team’s time is the scarcest thing you own: spend it where you can win.',
        'Votre pointage indique ' + f.dec(m.bidScore, 1) + ' sur 5, sous la barre de 3,0. Le temps d’une équipe de soumission est votre ressource la plus rare : investissez-le là où vous pouvez gagner.');
      verdict(el, ok, v);
      if (ok) done(checkScore(nChecks), JSON.stringify({ lab: 'rfp', tagsRight: m.tagsRight, weights: [st.price, st.tech, st.exp, st.plan], bidScore: m.bidScore, decision: st.decision, checks: nChecks }));
    }
    var stop = wire(el, function (e) {
      var k = e.target.getAttribute('data-k');
      if (k.indexOf('tag-') === 0) st.tags[+k.slice(4)] = e.target.value;
      else if (k === 'decision') st.decision = e.target.value;
      else st[k] = +e.target.value;
      hideResults(); draw();
    });
    function onClick(e) { var b = e.target.closest && e.target.closest('[data-act=check]'); if (b) check(); }
    el.addEventListener('click', onClick);
    draw();
    return function () { stop(); el.removeEventListener('click', onClick); };
  }

  /* ================================================================ triage: AI use-case triage
     Start (fails): every rating 3, nothing picked.
     Passing setting: pick use cases 1 (demand forecasting) and 2 (invoice matching), i.e. picks [0, 1]; ratings are optional
       (TRI.pass() also sets them to the hidden truth). */
  var TRI = {
    dims: ['v', 'f', 'd', 'r'], best: [0, 1],
    cases: [
      { name: { en: 'Demand forecasting for the top 2,000 products', fr: 'Prévision de la demande pour les 2 000 principaux produits' },
        desc: { en: 'Buyers order by gut feel; stock-outs cost an estimated $3M a year in lost sales. Five years of clean daily sales history sit in the ERP.',
                fr: 'Les acheteurs commandent au jugé; les ruptures coûtent environ 3 M$ par année en ventes perdues. Cinq ans d’historique de ventes quotidien, propre, dorment dans le PGI.' },
        truth: [5, 4, 5, 2], why: { en: 'High value, a proven technique and clean data: start here.', fr: 'Grande valeur, technique éprouvée et données propres : commencez ici.' } },
      { name: { en: 'Supplier invoice matching', fr: 'Rapprochement des factures fournisseurs' },
        desc: { en: '18,000 supplier invoices a month; 9 clerks key in the exceptions. Invoices, purchase orders and receipts are structured in the ERP, and the existing approval step catches mistakes.',
                fr: '18 000 factures fournisseurs par mois; 9 commis saisissent les exceptions. Factures, bons de commande et réceptions sont structurés dans le PGI, et l’étape d’approbation existante rattrape les erreurs.' },
        truth: [4, 5, 4, 1], why: { en: 'Repetitive, structured, low risk and a fast payback: a classic first win.', fr: 'Répétitif, structuré, peu risqué et rentable vite : une première victoire classique.' } },
      { name: { en: 'AI sales agent that quotes prices to customers', fr: 'Agent de vente IA qui cote les prix aux clients' },
        desc: { en: 'Would answer quote requests around the clock. Prices live in 14 spreadsheets that often disagree, and a quoted price is binding.',
                fr: 'Répondrait aux demandes de prix jour et nuit. Les prix vivent dans 14 chiffriers souvent contradictoires, et un prix coté engage l’entreprise.' },
        truth: [4, 2, 1, 5], why: { en: 'Valuable on paper, but the pricing data is not ready and a wrong binding price is a real risk: fix the price data first.',
                                     fr: 'Intéressant sur papier, mais les données de prix ne sont pas prêtes et un mauvais prix qui engage est un vrai risque : réglez d’abord les données de prix.' } },
      { name: { en: 'Autonomous forklifts in the main warehouse', fr: 'Chariots élévateurs autonomes à l’entrepôt principal' },
        desc: { en: 'Vendor pitch: 30% fewer forklift hours. Needs a new racking layout, $4M of equipment and a three-year rollout.',
                fr: 'Promesse du fournisseur : 30 % moins d’heures de chariot. Exige un nouvel aménagement des palettiers, 4 M$ d’équipement et un déploiement de trois ans.' },
        truth: [4, 1, 2, 3], why: { en: 'Real value, but not a first move: heavy capital, a long rollout and mostly a vendor’s job.', fr: 'Une vraie valeur, mais pas un premier pas : investissement lourd, long déploiement, surtout le travail d’un fournisseur.' } },
      { name: { en: 'HR policy chatbot', fr: 'Agent conversationnel sur les politiques RH' },
        desc: { en: 'Answers questions about leave and benefits. 300 employees; HR gets about 15 such questions a week. Policies sit in a dozen PDFs.',
                fr: 'Répond aux questions sur les congés et les avantages sociaux. 300 employés; les RH reçoivent environ 15 questions par semaine. Les politiques sont dans une douzaine de PDF.' },
        truth: [2, 4, 3, 2], why: { en: 'Easy to build, small value: 15 questions a week does not earn first place.', fr: 'Facile à construire, mais peu de valeur : 15 questions par semaine ne méritent pas la première place.' } },
      { name: { en: 'Supplier risk alerts from the news', fr: 'Alertes de risque fournisseur tirées des nouvelles' },
        desc: { en: 'Scan the news for trouble at 400 suppliers. There is no clean supplier master: names differ from one system to the next.',
                fr: 'Surveiller les nouvelles pour repérer les difficultés de 400 fournisseurs. Il n’y a pas de fichier maître fournisseurs propre : les noms diffèrent d’un système à l’autre.' },
        truth: [3, 3, 2, 2], why: { en: 'Medium value, and the supplier master needs cleaning before news can be matched to suppliers.', fr: 'Valeur moyenne, et le fichier maître doit être nettoyé avant de pouvoir relier les nouvelles aux fournisseurs.' } },
      { name: { en: 'Predictive maintenance for delivery trucks', fr: 'Maintenance prédictive des camions de livraison' },
        desc: { en: 'Breakdowns delay about 2% of deliveries. Only 20% of the fleet has telematics sensors.',
                fr: 'Les pannes retardent environ 2 % des livraisons. Seulement 20 % du parc a des capteurs télématiques.' },
        truth: [3, 3, 1, 2], why: { en: 'The data covers a fifth of the fleet: install sensors first and revisit next year.', fr: 'Les données couvrent le cinquième du parc : installez d’abord les capteurs et revenez-y l’an prochain.' } },
      { name: { en: 'Dynamic pricing on the web shop', fr: 'Tarification dynamique sur la boutique en ligne' },
        desc: { en: 'Prices that follow demand and competitors could lift margin by 2 points, but web prices must stay consistent with key-account contracts, and price history is messy.',
                fr: 'Des prix qui suivent la demande et la concurrence pourraient ajouter 2 points de marge, mais les prix en ligne doivent rester cohérents avec les contrats des grands comptes, et l’historique de prix est désordonné.' },
        truth: [5, 3, 2, 4], why: { en: 'Highest value on paper, but risky (key-account contracts, customer trust) and the data is not ready: a second-wave candidate.',
                                     fr: 'La plus grande valeur sur papier, mais risquée (contrats de grands comptes, confiance des clients) et les données ne sont pas prêtes : un candidat pour la deuxième vague.' } }],
    start: function () { var r = []; for (var i = 0; i < 8; i++) r.push([3, 3, 3, 3]); return { ratings: r, picks: [] }; },
    pass: function () { return { ratings: TRI.cases.map(function (c) { return c.truth.slice(); }), picks: [0, 1] }; }
  };
  function triModel(s) {
    var near = 0;
    TRI.cases.forEach(function (c, i) { for (var k = 0; k < 4; k++) if (Math.abs(s.ratings[i][k] - c.truth[k]) <= 1) near += 1; });
    var rank = s.ratings.map(function (r, i) { return { i: i, score: r[0] + r[1] + r[2] + (6 - r[3]) }; }).sort(function (a, b) { return b.score - a.score || a.i - b.i; });
    return { near: near, total: TRI.cases.length * 4, picksOk: sameSet(s.picks, TRI.best), picks: s.picks.slice(), rank: rank };
  }
  function triOk(m) { return m.picksOk; }
  function scatter(s, f, showTruth) {
    var W = 340, H = 300, L = 44, R = 12, T = 12, B = 44, out = '';
    function X(v) { return L + (W - L - R) * (v - 0.5) / 5; }
    function Y(v) { return T + (H - T - B) * (1 - (v - 0.5) / 5); }
    out += '<rect class="il-sc-sweet" x="' + X(3.5).toFixed(1) + '" y="' + Y(5.5).toFixed(1) + '" width="' + (X(5.5) - X(3.5)).toFixed(1) + '" height="' + (Y(3.5) - Y(5.5)).toFixed(1) + '"/>';
    for (var g = 1; g <= 5; g++) {
      out += '<line class="ch-grid" x1="' + X(g) + '" y1="' + T + '" x2="' + X(g) + '" y2="' + (H - B) + '"/><line class="ch-grid" x1="' + L + '" y1="' + Y(g) + '" x2="' + (W - R) + '" y2="' + Y(g) + '"/>' +
        '<text class="ch-ax" x="' + X(g) + '" y="' + (H - B + 14) + '" text-anchor="middle">' + g + '</text><text class="ch-ax" x="' + (L - 8) + '" y="' + (Y(g) + 4) + '" text-anchor="end">' + g + '</text>';
    }
    out += '<text class="ch-ax il-axt" x="' + ((L + W - R) / 2) + '" y="' + (H - 8) + '" text-anchor="middle">' + esc(f.t('Feasibility →', 'Faisabilité →')) + '</text>' +
      '<text class="ch-ax il-axt" x="12" y="' + ((T + H - B) / 2) + '" text-anchor="middle" transform="rotate(-90 12 ' + ((T + H - B) / 2) + ')">' + esc(f.t('Value →', 'Valeur →')) + '</text>';
    var groups = {}, pos = [], r = rng(42);
    s.ratings.forEach(function (rt, i) { var key = rt[1] + ',' + rt[0]; (groups[key] = groups[key] || []).push(i); });
    s.ratings.forEach(function (rt, i) {
      var key = rt[1] + ',' + rt[0], g2 = groups[key], k = g2.indexOf(i), n = g2.length, a = 2 * Math.PI * k / n + r() * 0.2;
      pos.push([X(rt[1]) + (n > 1 ? 12 * Math.cos(a) : 0), Y(rt[0]) + (n > 1 ? 12 * Math.sin(a) : 0)]);
    });
    if (showTruth) TRI.cases.forEach(function (c, i) {
      out += '<circle class="il-dot-truth" cx="' + X(c.truth[1]).toFixed(1) + '" cy="' + Y(c.truth[0]).toFixed(1) + '" r="10"/><text class="il-dot-tn" x="' + X(c.truth[1]).toFixed(1) + '" y="' + (Y(c.truth[0]) + 4).toFixed(1) + '" text-anchor="middle">' + (i + 1) + '</text>';
    });
    s.ratings.forEach(function (rt, i) {
      var cls = 'il-dot' + (s.picks.indexOf(i) >= 0 ? ' pick' : '') + (rt[3] >= 4 ? ' risky' : '') + (rt[2] <= 2 ? ' nodata' : '');
      out += '<circle class="' + cls + '" cx="' + pos[i][0].toFixed(1) + '" cy="' + pos[i][1].toFixed(1) + '" r="10"/><text class="il-dot-n' + (s.picks.indexOf(i) >= 0 ? ' pick' : '') + '" x="' + pos[i][0].toFixed(1) + '" y="' + (pos[i][1] + 4).toFixed(1) + '" text-anchor="middle">' + (i + 1) + '</text>';
    });
    var aria = f.t('Value against feasibility for the 8 use cases, as you rated them: ', 'Valeur selon la faisabilité pour les 8 cas d’usage, selon vos notes : ') +
      s.ratings.map(function (rt, i) { return (i + 1) + ' (' + rt[0] + ', ' + rt[1] + ')'; }).join('; ');
    return '<svg class="il-scatter" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(aria) + '">' + out + '</svg>' +
      '<div class="ch-legend"><span><i class="il-k-pick"></i>' + f.t('picked', 'choisi') + '</span><span><i class="il-k-risky"></i>' + f.t('risk 4 or 5', 'risque 4 ou 5') +
      '</span><span><i class="il-k-nodata"></i>' + f.t('data readiness 1 or 2', 'données prêtes 1 ou 2') + '</span>' + (showTruth ? '<span><i class="il-k-truth"></i>' + f.t('the truth', 'la réalité') + '</span>' : '') + '</div>';
  }
  function labTriage(el, done, f) {
    var st = TRI.start(), t = f.t, nChecks = 0, shown = false;
    var dimNames = [t('Value', 'Valeur'), t('Feasibility', 'Faisabilité'), t('Data readiness', 'Données prêtes'), t('Risk', 'Risque')];
    var dimHints = [t('1 low, 5 high', '1 faible, 5 élevée'), t('1 hard, 5 easy', '1 difficile, 5 facile'), t('1 none, 5 clean and available', '1 aucune, 5 propres et disponibles'), t('1 low, 5 high', '1 faible, 5 élevé')];
    var list = TRI.cases.map(function (c, i) {
      return '<li><p><b>' + (i + 1) + '. ' + esc(tx(c.name, f)) + '</b></p><p class="small muted">' + esc(tx(c.desc, f)) + '</p><div class="il-mini">' +
        TRI.dims.map(function (d, k) { return slider(d + '-' + i, dimNames[k], dimHints[k], 1, 5, 1, st.ratings[i][k]); }).join('') + '</div>' +
        tick('pick-' + i, t('Pursue first', 'À lancer en premier'), false) + '<p class="small il-res" data-res="' + i + '" hidden></p></li>';
    }).join('');
    el.innerHTML = '<div class="lab lab-tri"><div class="lab-brief"><b>' + t('The setup:', 'La situation :') + '</b> ' +
      t('Norvane Supply (made up), an industrial distributor with 300 staff, has a long list of AI ideas and budget for two. Rate each use case on value, feasibility, data readiness and risk from what the card says, watch the map, then pick the two to pursue first.',
        'Norvane Distribution (fictive), un distributeur industriel de 300 employés, a une longue liste d’idées d’IA et un budget pour deux. Notez chaque cas d’usage selon la valeur, la faisabilité, la maturité des données et le risque d’après la fiche, observez la carte, puis choisissez les deux à lancer en premier.') +
      '</div><div class="lab-cols"><div class="lab-ctl"><ol class="lab-answers il-cases">' + list + '</ol></div>' +
      '<div class="lab-out"><div class="il-sticky"><div data-r="scatter"></div><p class="small" data-r="rank"></p><p class="small" data-r="picks"></p>' + actions(f, true) +
      '<ul class="lab-checks" data-r="checks"></ul><p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function hideResults() {
      if (!shown) return;
      shown = false;
      Array.prototype.forEach.call(el.querySelectorAll('[data-res]'), function (p) { p.hidden = true; });
      q('[data-r=checks]').innerHTML = '';
    }
    function draw() {
      TRI.dims.forEach(function (d, k) { for (var i = 0; i < 8; i++) q('[data-o=' + d + '-' + i + ']').textContent = st.ratings[i][k]; });
      var m = triModel(st);
      q('[data-r=scatter]').innerHTML = scatter(st, f, shown);
      q('[data-r=rank]').textContent = t('Your ratings put first: ', 'Vos notes placent en tête : ') + m.rank.slice(0, 3).map(function (x) { return (x.i + 1) + ' (' + x.score + '/20)'; }).join(', ') +
        t(' (value + feasibility + data + low risk)', ' (valeur + faisabilité + données + faible risque)');
      q('[data-r=picks]').textContent = t('Picked: ', 'Choisis : ') + (st.picks.length ? st.picks.map(function (i) { return i + 1; }).join(', ') : t('none yet', 'aucun pour l’instant')) + t(' (pick two)', ' (en choisir deux)');
      if (!shown) verdict(el, false, t('Rate the cases, pick two, then press Check. The hidden truth for each case appears after checking.', 'Notez les cas, choisissez-en deux, puis appuyez sur Vérifier. La réalité de chaque cas apparaît après la vérification.'));
    }
    function check() {
      nChecks += 1; shown = true;
      var m = triModel(st);
      TRI.cases.forEach(function (c, i) {
        var p = q('[data-res="' + i + '"]'), best = TRI.best.indexOf(i) >= 0, picked = st.picks.indexOf(i) >= 0;
        p.hidden = false;
        p.className = 'small il-res ' + (best === picked ? 'ok' : 'no');
        p.textContent = (best ? t('Pursue first. ', 'À lancer en premier. ') : t('Not first. ', 'Pas en premier. ')) + t('Truth: value ', 'Réalité : valeur ') + c.truth[0] +
          t(', feasibility ', ', faisabilité ') + c.truth[1] + t(', data ', ', données ') + c.truth[2] + t(', risk ', ', risque ') + c.truth[3] + '. ' + tx(c.why, f);
      });
      q('[data-r=checks]').innerHTML = checks([
        [st.picks.length === 2, t('Exactly two picked', 'Exactement deux choisis')],
        [m.picksOk, t('The right two: high value, feasible, data ready, acceptable risk', 'Les deux bons : grande valeur, faisables, données prêtes, risque acceptable')],
        [m.near >= 24, t('Ratings within 1 of the truth: ', 'Notes à 1 point près de la réalité : ') + m.near + t(' of 32', ' sur 32'), t('not required, but it shows how you read the cards', 'non exigé, mais cela montre votre lecture des fiches')]]);
      q('[data-r=scatter]').innerHTML = scatter(st, f, true);
      var ok = triOk(m), v;
      if (ok) v = t('Right pair. Forecasting and invoice matching sit in the top-right with clean data and low risk: they deliver in months and earn the credibility the bolder ideas (dynamic pricing, the sales agent) will need later.',
        'La bonne paire. La prévision et le rapprochement des factures sont en haut à droite, avec des données propres et peu de risque : ils livrent en quelques mois et gagnent la crédibilité dont les idées audacieuses (tarification dynamique, agent de vente) auront besoin plus tard.');
      else if (st.picks.length !== 2) v = t('Pick exactly two. A first wave of more than two ideas spreads a small team thin.', 'Choisissez-en exactement deux. Une première vague de plus de deux idées disperse une petite équipe.');
      else if (st.picks.indexOf(7) >= 0 || st.picks.indexOf(2) >= 0) v = t('Value alone is a trap. The pricing ideas look biggest, but the data is not ready and a wrong price costs trust or a contract. Rank by value and feasibility and data and risk together.',
        'La valeur seule est un piège. Les idées de prix semblent les plus grosses, mais les données ne sont pas prêtes et un mauvais prix coûte la confiance ou un contrat. Classez selon valeur, faisabilité, données et risque ensemble.');
      else v = t('Not quite. The dashed outlines show where the truth lands: look for the cases that are both high value and easy, with clean data already in the ERP.',
        'Pas tout à fait. Les contours pointillés montrent la réalité : cherchez les cas à la fois de grande valeur et faciles, avec des données propres déjà dans le PGI.');
      verdict(el, ok, v);
      if (ok) done(Math.round(checkScore(nChecks) * (0.7 + 0.3 * m.near / m.total)), JSON.stringify({ lab: 'triage', picks: st.picks.map(function (i) { return i + 1; }), near: m.near, checks: nChecks }));
    }
    var stop = wire(el, function (e) {
      var k = e.target.getAttribute('data-k'), parts = k.split('-'), i = +parts[1];
      if (parts[0] === 'pick') {
        var at = st.picks.indexOf(i);
        if (e.target.checked && at < 0) st.picks.push(i);
        if (!e.target.checked && at >= 0) st.picks.splice(at, 1);
      } else st.ratings[i][TRI.dims.indexOf(parts[0])] = +e.target.value;
      hideResults(); draw();
    });
    function onClick(e) { var b = e.target.closest && e.target.closest('[data-act=check]'); if (b) check(); }
    el.addEventListener('click', onClick);
    draw();
    return function () { stop(); el.removeEventListener('click', onClick); };
  }

  /* ================================================================ readiness: AI-readiness score
     Start (fails): every dimension rated 5 (the CIO's self-assessment), no moves picked.
     Passing setting: ratings data 2, platform 3, skills 2, governance 1, culture 4 (any within 1 on at least 4 of 5),
       and the two moves 'gov' (data owners + AI-use policy) and 'data' (clean the pilot line's data). */
  var RD = {
    dims: [
      { key: 'data', name: { en: 'Data', fr: 'Données' }, truth: 2,
        cards: [{ en: 'Inspection results live in three plant systems that use different part codes.', fr: 'Les résultats d’inspection vivent dans trois systèmes d’usine qui utilisent des codes de pièces différents.' },
                { en: 'Only 40% of scrap records carry a cause code.', fr: 'Seulement 40 % des fiches de rebut portent un code de cause.' }] },
      { key: 'platform', name: { en: 'Platform', fr: 'Plateforme' }, truth: 3,
        cards: [{ en: 'A cloud tenant and a small data warehouse refreshed nightly; no pipeline to deploy models.', fr: 'Un environnement infonuagique et un petit entrepôt de données actualisé chaque nuit; aucun pipeline pour déployer des modèles.' },
                { en: 'IT patches on schedule and tracks cloud costs every month.', fr: 'Les TI appliquent les correctifs à temps et suivent les coûts infonuagiques chaque mois.' }] },
      { key: 'skills', name: { en: 'Skills', fr: 'Compétences' }, truth: 2,
        cards: [{ en: 'Two BI analysts, no data scientists; engineers live in spreadsheets.', fr: 'Deux analystes en intelligence d’affaires, aucun scientifique des données; les ingénieurs vivent dans les chiffriers.' },
                { en: 'One process engineer took a machine-learning course on her own time.', fr: 'Une ingénieure de procédés a suivi un cours d’apprentissage automatique sur son propre temps.' }] },
      { key: 'gov', name: { en: 'Governance', fr: 'Gouvernance' }, truth: 1,
        cards: [{ en: 'Nobody owns the product master data; three teams edit it.', fr: 'Personne n’est responsable des données maîtres des produits; trois équipes les modifient.' },
                { en: 'No AI-use policy; staff already paste customer drawings into public chatbots.', fr: 'Aucune politique d’usage de l’IA; des employés collent déjà des dessins de clients dans des agents conversationnels publics.' }] },
      { key: 'culture', name: { en: 'Culture', fr: 'Culture' }, truth: 4,
        cards: [{ en: 'Plant managers asked for this assessment themselves; a weekly continuous-improvement routine runs in every plant.', fr: 'Les directeurs d’usine ont eux-mêmes demandé ce diagnostic; une routine hebdomadaire d’amélioration continue roule dans chaque usine.' },
                { en: 'Operators submit about 200 improvement ideas a year, and management funds the best ones.', fr: 'Les opérateurs soumettent environ 200 idées d’amélioration par année, et la direction finance les meilleures.' }] }],
    moves: [
      { id: 'gpu', en: 'Buy a GPU server for on-premise AI', fr: 'Acheter un serveur GPU pour l’IA sur place',
        why: { en: 'The platform (3) is not the constraint; hardware without governed data is idle capital.', fr: 'La plateforme (3) n’est pas la contrainte; du matériel sans données gouvernées, c’est du capital qui dort.' } },
      { id: 'gov', en: 'Name data owners and publish an AI-use policy, with a small review board', fr: 'Nommer des responsables des données et publier une politique d’usage de l’IA, avec un petit comité d’examen',
        why: { en: 'Governance is the weakest (1) and it blocks everything; the chatbot leak is already happening.', fr: 'La gouvernance est la plus faible (1) et elle bloque tout; la fuite par les agents conversationnels a déjà lieu.' } },
      { id: 'hack', en: 'Run a company-wide generative-AI hackathon', fr: 'Organiser un hackathon d’IA générative pour toute l’entreprise',
        why: { en: 'Culture is already the strength (4); a hackathon with no policy breeds more shadow AI.', fr: 'La culture est déjà la force (4); un hackathon sans politique multiplie l’IA clandestine.' } },
      { id: 'hire', en: 'Hire a team of 10 data scientists', fr: 'Embaucher une équipe de 10 scientifiques des données',
        why: { en: 'They would spend a year cleaning data nobody owns. Fix governance and data first, then hire.', fr: 'Ils passeraient un an à nettoyer des données sans responsable. Réglez d’abord la gouvernance et les données, puis embauchez.' } },
      { id: 'data', en: 'Clean and connect inspection and scrap data for one pilot line', fr: 'Nettoyer et relier les données d’inspection et de rebut d’une ligne pilote',
        why: { en: 'Data (2) is the next blocker; fix it where the first use case will run, not everywhere at once.', fr: 'Les données (2) sont le prochain blocage; réglez-les là où roulera le premier cas d’usage, pas partout à la fois.' } },
      { id: 'copilot', en: 'Give every employee an AI-assistant licence', fr: 'Donner une licence d’assistant IA à chaque employé',
        why: { en: 'With no policy or data classification, this spreads the leak risk to everyone.', fr: 'Sans politique ni classification des données, cela étend le risque de fuite à tout le monde.' } },
      { id: 'train', en: 'Train 20 engineers in data literacy', fr: 'Former 20 ingénieurs à la littératie des données',
        why: { en: 'Useful, and soon: but skills (2) block less than governance (1) and pilot data.', fr: 'Utile, et bientôt : mais les compétences (2) bloquent moins que la gouvernance (1) et les données du pilote.' } },
      { id: 'lake', en: 'Launch a 12-month enterprise data-lake programme', fr: 'Lancer un programme de lac de données d’entreprise sur 12 mois',
        why: { en: 'A year of plumbing before anyone sees value. Start with one line.', fr: 'Un an de plomberie avant que quiconque voie de la valeur. Commencez par une ligne.' } }],
    right: ['gov', 'data'],
    levels: [{ en: 'Exploring', fr: 'Exploration' }, { en: 'Experimenting', fr: 'Expérimentation' }, { en: 'Formalizing', fr: 'Structuration' },
             { en: 'Scaling', fr: 'Déploiement à l’échelle' }, { en: 'Transforming', fr: 'Transformation' }],
    start: function () { return { ratings: [5, 5, 5, 5, 5], moves: [] }; },
    pass: function () { return { ratings: RD.dims.map(function (d) { return d.truth; }), moves: ['gov', 'data'] }; }
  };
  // The level follows the average, capped one step above the weakest dimension: the weakest link sets the pace.
  function rdLevel(r) {
    var avg = r.reduce(function (a, b) { return a + b; }, 0) / r.length, min = Math.min.apply(null, r);
    return { avg: avg, min: min, level: clamp(Math.min(Math.round(avg), min + 1), 1, 5) };
  }
  function rdModel(s) {
    var near = 0;
    RD.dims.forEach(function (d, i) { if (Math.abs(s.ratings[i] - d.truth) <= 1) near += 1; });
    var lv = rdLevel(s.ratings);
    return { near: near, avg: lv.avg, level: lv.level, movesOk: sameSet(s.moves, RD.right), moves: s.moves.slice() };
  }
  function rdOk(m) { return m.near >= 4 && m.movesOk; }
  function radar(vals, truth, labels) {
    var cx = 180, cy = 128, R = 88, n = vals.length, out = '';
    function pt(i, v) { var a = -Math.PI / 2 + 2 * Math.PI * i / n; return [cx + R * v / 5 * Math.cos(a), cy + R * v / 5 * Math.sin(a)]; }
    function poly(vs) { return vs.map(function (v, i) { var p = pt(i, v); return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' '); }
    for (var g = 1; g <= 5; g++) out += '<polygon class="il-rd-ring" points="' + poly([g, g, g, g, g]) + '"/>';
    for (var i = 0; i < n; i++) {
      var e = pt(i, 5), l = pt(i, 6.1), anchor = l[0] < cx - 5 ? 'end' : l[0] > cx + 5 ? 'start' : 'middle';
      out += '<line class="ch-grid" x1="' + cx + '" y1="' + cy + '" x2="' + e[0].toFixed(1) + '" y2="' + e[1].toFixed(1) + '"/>' +
        '<text class="ch-ax il-rd-lbl" x="' + l[0].toFixed(1) + '" y="' + (l[1] + 4).toFixed(1) + '" text-anchor="' + anchor + '">' + esc(labels[i]) + ' ' + vals[i] + (truth ? ' / ' + truth[i] : '') + '</text>';
    }
    if (truth) out += '<polygon class="il-rd-truth" points="' + poly(truth) + '"/>';
    out += '<polygon class="il-rd-you" points="' + poly(vals) + '"/>';
    return out;
  }
  function labReadiness(el, done, f) {
    var st = RD.start(), t = f.t, nChecks = 0, shown = false;
    var names = RD.dims.map(function (d) { return tx(d.name, f); });
    var cards = RD.dims.map(function (d, i) {
      return '<li><p><b>' + esc(names[i]) + '</b></p><ul class="il-ev">' + d.cards.map(function (c) { return '<li>' + esc(tx(c, f)) + '</li>'; }).join('') + '</ul>' +
        slider('dim-' + i, t('Your rating: ', 'Votre note : ') + esc(names[i]), t('1 absent, 2 ad hoc, 3 defined, 4 managed, 5 leading', '1 absent, 2 ponctuel, 3 défini, 4 maîtrisé, 5 exemplaire'), 1, 5, 1, st.ratings[i]) +
        '<p class="small il-res" data-res="' + i + '" hidden></p></li>';
    }).join('');
    var moves = RD.moves.map(function (mv, i) {
      return '<li>' + tick('move-' + i, esc(tx(mv, f)), false) + '<p class="small il-res" data-mres="' + i + '" hidden></p></li>';
    }).join('');
    el.innerHTML = '<div class="lab lab-rd"><div class="lab-brief"><b>' + t('The setup:', 'La situation :') + '</b> ' +
      t('Corvalis Composites (made up) makes carbon-fibre parts in three plants and wants "an AI strategy". Its CIO rated the company 5 out of 5 on every dimension. Read the evidence your team gathered on site, rate each dimension, then choose the first two moves.',
        'Corvalis Composites (fictive) fabrique des pièces en fibre de carbone dans trois usines et veut « une stratégie d’IA ». Son DPI a noté l’entreprise 5 sur 5 sur chaque dimension. Lisez les constats recueillis sur place par votre équipe, notez chaque dimension, puis choisissez les deux premiers gestes.') +
      '</div><div class="lab-cols"><div class="lab-ctl"><h3 class="small il-h">' + t('Evidence cards', 'Fiches de constats') + '</h3><ol class="lab-answers il-cases">' + cards + '</ol></div>' +
      '<div class="lab-out"><svg class="il-radar" viewBox="0 0 360 250" role="img" data-r="radar"></svg>' +
      '<div class="ch-legend"><span><i class="s1"></i>' + t('Your ratings', 'Vos notes') + '</span><span data-r="tkey" hidden><i class="il-k-truth"></i>' + t('Evidence-based truth', 'Réalité selon les faits') + '</span></div>' +
      '<div class="lab-kpis"><div><span>' + t('Readiness level', 'Niveau de maturité') + '</span><b data-r="level"></b><small data-r="levelname"></small></div>' +
      '<div><span>' + t('Average', 'Moyenne') + '</span><b data-r="avg"></b><small>' + t('the level is capped one step above the weakest dimension', 'le niveau est plafonné à un cran au-dessus de la dimension la plus faible') + '</small></div></div>' +
      '<fieldset class="il-moves"><legend>' + t('Your first two moves', 'Vos deux premiers gestes') + '</legend><ul class="il-plain">' + moves + '</ul></fieldset>' + actions(f, true) +
      '<ul class="lab-checks" data-r="checks"></ul><p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function hideResults() {
      if (!shown) return;
      shown = false;
      Array.prototype.forEach.call(el.querySelectorAll('[data-res],[data-mres]'), function (p) { p.hidden = true; });
      q('[data-r=checks]').innerHTML = ''; q('[data-r=tkey]').hidden = true;
    }
    function draw() {
      for (var i = 0; i < 5; i++) q('[data-o=dim-' + i + ']').textContent = st.ratings[i];
      var m = rdModel(st), svg = q('[data-r=radar]');
      svg.innerHTML = radar(st.ratings, shown ? RD.dims.map(function (d) { return d.truth; }) : null, names);
      svg.setAttribute('aria-label', t('Readiness profile: ', 'Profil de maturité : ') + names.map(function (n, i) { return n + ' ' + st.ratings[i]; }).join(', '));
      q('[data-r=level]').textContent = m.level + ' / 5';
      q('[data-r=levelname]').textContent = tx(RD.levels[m.level - 1], f);
      q('[data-r=avg]').textContent = f.dec(m.avg, 1);
      if (!shown) verdict(el, false, t('The ratings start at the CIO’s self-assessment. Rate from the evidence, pick two moves, then press Check.', 'Les notes partent de l’autoévaluation du DPI. Notez selon les constats, choisissez deux gestes, puis appuyez sur Vérifier.'));
    }
    function check() {
      nChecks += 1; shown = true;
      var m = rdModel(st);
      RD.dims.forEach(function (d, i) {
        var p = q('[data-res="' + i + '"]'), ok = Math.abs(st.ratings[i] - d.truth) <= 1;
        p.hidden = false; p.className = 'small il-res ' + (ok ? 'ok' : 'no');
        p.textContent = t('Evidence says ', 'Les constats indiquent ') + d.truth + (ok ? t(': close enough.', ' : assez proche.') : t(': you rated ', ' : vous avez noté ') + st.ratings[i] + '.');
      });
      RD.moves.forEach(function (mv, i) {
        var p = q('[data-mres="' + i + '"]'), right = RD.right.indexOf(mv.id) >= 0, picked = st.moves.indexOf(mv.id) >= 0;
        p.hidden = !(right || picked); p.className = 'small il-res ' + (right === picked ? 'ok' : 'no');
        p.textContent = (right ? t('First move. ', 'Premier geste. ') : t('Not first. ', 'Pas en premier. ')) + tx(mv.why, f);
      });
      q('[data-r=tkey]').hidden = false;
      q('[data-r=checks]').innerHTML = checks([
        [m.near >= 4, t('Ratings within 1 of the evidence: ', 'Notes à 1 point près des constats : ') + m.near + t(' of 5 (goal: 4)', ' sur 5 (objectif : 4)')],
        [st.moves.length === 2, t('Exactly two moves', 'Exactement deux gestes')],
        [m.movesOk, t('Weakest blocking dimensions first', 'Les dimensions bloquantes les plus faibles d’abord')]]);
      draw();
      var ok = rdOk(m), v;
      if (ok) v = t('Level ' + m.level + ', not 5: the weakest link sets the pace. Governance first (owners and a policy stop the leak and make data fixable), then data for one pilot line. The strong culture is your accelerator once those are in place.',
        'Niveau ' + m.level + ', pas 5 : le maillon le plus faible donne le rythme. La gouvernance d’abord (des responsables et une politique arrêtent la fuite et rendent les données réparables), puis les données d’une ligne pilote. La culture forte sera votre accélérateur une fois ces bases en place.');
      else if (m.near < 4) v = t('Rate what the evidence shows, not what the client hopes. No data owners and staff pasting drawings into public chatbots is a 1 for governance, however good the culture is.',
        'Notez ce que les constats montrent, pas ce que le client espère. Aucun responsable des données et des employés qui collent des dessins dans des agents publics, c’est 1 en gouvernance, peu importe la culture.');
      else if (st.moves.length !== 2) v = t('Choose exactly two moves. A client remembers a short, ordered list.', 'Choisissez exactement deux gestes. Un client retient une liste courte et ordonnée.');
      else v = t('Your moves build on a dimension that is not the blocker. Fix the weakest dimension that blocks everything else first: here governance, then the data a pilot needs.',
        'Vos gestes misent sur une dimension qui ne bloque pas. Réglez d’abord la dimension la plus faible qui bloque tout le reste : ici la gouvernance, puis les données dont un pilote a besoin.');
      verdict(el, ok, v);
      if (ok) done(checkScore(nChecks), JSON.stringify({ lab: 'readiness', ratings: st.ratings, moves: st.moves, level: m.level, checks: nChecks }));
    }
    var stop = wire(el, function (e) {
      var k = e.target.getAttribute('data-k'), parts = k.split('-'), i = +parts[1];
      if (parts[0] === 'move') {
        var mid = RD.moves[i].id, at = st.moves.indexOf(mid);
        if (e.target.checked && at < 0) st.moves.push(mid);
        if (!e.target.checked && at >= 0) st.moves.splice(at, 1);
      } else st.ratings[i] = +e.target.value;
      hideResults(); draw();
    });
    function onClick(e) { var b = e.target.closest && e.target.closest('[data-act=check]'); if (b) check(); }
    el.addEventListener('click', onClick);
    draw();
    return function () { stop(); el.removeEventListener('click', onClick); };
  }

  /* ================================================================ sevenr: 7R picker
     Start (fails): "lift and shift everything", every application on rehost (2 of 8 defensible).
     Passing setting: the first accepted answer for each app: retire, repurchase, refactor, rehost, retain, relocate, replatform, retire
       (accepted alternatives: RouteWise replatform, ShipTrack replatform, utility VMs rehost). */
  var SR = {
    order: ['retire', 'retain', 'rehost', 'relocate', 'replatform', 'repurchase', 'refactor'],
    names: { retire: { en: 'Retire', fr: 'Retirer' }, retain: { en: 'Retain', fr: 'Conserver' }, rehost: { en: 'Rehost', fr: 'Réhéberger' },
             relocate: { en: 'Relocate', fr: 'Relocaliser' }, replatform: { en: 'Replatform', fr: 'Replateformer' }, repurchase: { en: 'Repurchase (SaaS)', fr: 'Racheter (SaaS)' },
             refactor: { en: 'Refactor', fr: 'Refactoriser' } },
    // rule-of-thumb factors: one-time cost as a share of the app's migration base, and yearly saving as a share of its run cost
    cost: { retire: [0.1, 1], retain: [0, 0], rehost: [0.3, 0.15], relocate: [0.2, 0.1], replatform: [0.6, 0.35], repurchase: [0.5, 0.4], refactor: [1.5, 0.5] },
    wave: { retire: 1, relocate: 1, rehost: 1, replatform: 2, repurchase: 2, refactor: 3, retain: 0 },
    apps: [
      { name: 'FaxGate', year: 2006, base: 20000, run: 30000, ok: ['retire'],
        value: { en: 'Low', fr: 'Faible' }, cond: { en: 'Poor', fr: 'Mauvais' },
        lic: { en: 'Vendor gone; no support', fr: 'Fournisseur disparu; aucun soutien' },
        deps: { en: 'None; 4 users', fr: 'Aucune; 4 utilisateurs' },
        notes: { en: 'Fax-to-e-mail gateway. Every carrier now sends EDI or e-mail.', fr: 'Passerelle télécopie-courriel. Tous les transporteurs envoient maintenant de l’EDI ou des courriels.' },
        why: { en: 'Nobody needs it: retiring saves its whole run cost.', fr: 'Personne n’en a besoin : le retirer économise tout son coût d’exploitation.' } },
      { name: 'TimeClock 4', year: 2011, base: 80000, run: 90000, ok: ['repurchase'],
        value: { en: 'Medium (commodity)', fr: 'Moyenne (banalisée)' }, cond: { en: 'Fair', fr: 'Passable' },
        lic: { en: 'On-premise support ends next year; the vendor sells the same product as SaaS', fr: 'Le soutien sur place prend fin l’an prochain; le fournisseur vend le même produit en SaaS' },
        deps: { en: 'Payroll export file', fr: 'Fichier d’exportation vers la paie' },
        notes: { en: 'Time and attendance for 600 warehouse staff.', fr: 'Gestion du temps et des présences de 600 employés d’entrepôt.' },
        why: { en: 'A commodity with a SaaS version from the same vendor: buy it, do not rebuild it.', fr: 'Un produit banalisé offert en SaaS par le même fournisseur : achetez-le, ne le reconstruisez pas.' } },
      { name: 'RouteWise', year: 2009, base: 400000, run: 220000, ok: ['refactor', 'replatform'],
        value: { en: 'High (differentiator)', fr: 'Élevée (différenciatrice)' }, cond: { en: 'Poor', fr: 'Mauvais' },
        lic: { en: 'Built in-house', fr: 'Développé à l’interne' },
        deps: { en: 'Orders, fleet telematics, driver app', fr: 'Commandes, télématique du parc, appli des chauffeurs' },
        notes: { en: 'Route optimiser; a monolith that cannot scale for the holiday peak. The business wants new features every month.', fr: 'Optimiseur de tournées; un monolithe incapable de suivre le pic des Fêtes. L’entreprise veut de nouvelles fonctions chaque mois.' },
        why: { en: 'The differentiator that must scale and change often earns the expensive option: refactor (replatforming to containers first is a defensible step).',
               fr: 'Le différenciateur qui doit grandir et changer souvent mérite l’option coûteuse : refactoriser (passer d’abord aux conteneurs est une étape défendable).' } },
      { name: 'ShipTrack', year: 2018, base: 100000, run: 60000, ok: ['rehost', 'replatform'],
        value: { en: 'Medium', fr: 'Moyenne' }, cond: { en: 'Good', fr: 'Bon' },
        lic: { en: 'Open-source stack', fr: 'Pile logicielle libre' },
        deps: { en: 'RouteWise status feed', fr: 'Flux d’état de RouteWise' },
        notes: { en: 'Customer tracking portal on virtual machines; modern code, no changes planned.', fr: 'Portail de suivi client sur machines virtuelles; code moderne, aucun changement prévu.' },
        why: { en: 'Healthy and stable: move it as is (or onto a managed runtime). Rebuilding it adds cost and no value.', fr: 'Sain et stable : déplacez-le tel quel (ou vers un environnement géré). Le reconstruire coûte sans rien ajouter.' } },
      { name: 'CustomsLink', year: 2014, base: 150000, run: 70000, ok: ['retain'],
        value: { en: 'High', fr: 'Élevée' }, cond: { en: 'Fair', fr: 'Passable' },
        lic: { en: 'Certified by the border agency', fr: 'Certifié par l’agence frontalière' },
        deps: { en: 'Runs at the customs broker’s site, not in the data centre', fr: 'Roule chez le courtier en douane, pas au centre de données' },
        notes: { en: 'Any hosting change triggers a six-month recertification; renewal is due in two years.', fr: 'Tout changement d’hébergement déclenche une recertification de six mois; le renouvellement est dans deux ans.' },
        why: { en: 'Moving it now buys six months of recertification for no gain. Retain it and plan the move with the renewal.', fr: 'Le déplacer maintenant coûte six mois de recertification sans gain. Conservez-le et planifiez le déménagement avec le renouvellement.' } },
      { name: 'Utility VMs (40)', year: 2015, base: 200000, run: 150000, ok: ['relocate', 'rehost'],
        value: { en: 'Low to medium', fr: 'Faible à moyenne' }, cond: { en: 'Fair; poorly documented', fr: 'Passable; peu documenté' },
        lic: { en: 'Hypervisor licences', fr: 'Licences d’hyperviseur' },
        deps: { en: 'File shares, print, batch jobs', fr: 'Partages de fichiers, impression, traitements par lots' },
        notes: { en: 'The data-centre lease ends in 9 months.', fr: 'Le bail du centre de données prend fin dans 9 mois.' },
        why: { en: 'Nine months and no documentation: move the whole cluster as is (relocate, or rehost), then sort it out in the cloud.', fr: 'Neuf mois et aucune documentation : déplacez la grappe telle quelle (relocaliser ou réhéberger), puis faites le tri dans le nuage.' } },
      { name: 'ReportHub', year: 2012, base: 150000, run: 180000, ok: ['replatform'],
        value: { en: 'Medium', fr: 'Moyenne' }, cond: { en: 'Fair', fr: 'Passable' },
        lic: { en: 'Expensive commercial database licences', fr: 'Licences coûteuses de base de données commerciale' },
        deps: { en: 'Standard SQL; BI tools on top', fr: 'SQL standard; outils de BI par-dessus' },
        notes: { en: 'Reporting database; licences are most of its run cost.', fr: 'Base de données de rapports; les licences sont l’essentiel du coût d’exploitation.' },
        why: { en: 'Standard SQL on costly licences: move it to a managed open-source database and keep the reports.', fr: 'Du SQL standard sur des licences coûteuses : passez à une base libre gérée et gardez les rapports.' } },
      { name: 'OldNet intranet', year: 2010, base: 20000, run: 25000, ok: ['retire'],
        value: { en: 'None', fr: 'Aucune' }, cond: { en: 'Poor', fr: 'Mauvais' },
        lic: { en: 'Out of support', fr: 'Sans soutien' },
        deps: { en: 'None', fr: 'Aucune' },
        notes: { en: 'Content moved to the new intranet last year; read-only, still two servers.', fr: 'Contenu transféré vers le nouvel intranet l’an dernier; en lecture seule, toujours deux serveurs.' },
        why: { en: 'Archive what the records policy requires, then switch it off.', fr: 'Archivez ce que la politique de conservation exige, puis éteignez-le.' } }],
    minRight: 6,
    start: function () { return { picks: SR.apps.map(function () { return 'rehost'; }) }; },
    pass: function () { return { picks: SR.apps.map(function (a) { return a.ok[0]; }) }; }
  };
  function srModel(s) {
    var right = 0, one = 0, save = 0, waves = { 0: [], 1: [], 2: [], 3: [] };
    SR.apps.forEach(function (a, i) {
      var p = s.picks[i], c = SR.cost[p] || [0, 0];
      if (a.ok.indexOf(p) >= 0) right += 1;
      one += a.base * c[0]; save += a.run * c[1];
      if (p) waves[SR.wave[p]].push(i);
    });
    return { right: right, oneTime: one, saving: save, paybackYears: save > 0 ? one / save : null, waves: waves };
  }
  function srOk(m) { return m.right >= SR.minRight; }
  function labSevenr(el, done, f) {
    var st = SR.start(), t = f.t, nChecks = 0, shown = false;
    var opts = SR.order.map(function (k) { return [k, tx(SR.names[k], f)]; });
    var list = SR.apps.map(function (a, i) {
      return '<li><p><b>' + esc(a.name) + '</b> · ' + a.year + '</p><dl class="il-facts">' +
        '<div><dt>' + t('Business value', 'Valeur d’affaires') + '</dt><dd>' + esc(tx(a.value, f)) + '</dd></div>' +
        '<div><dt>' + t('Technical condition', 'État technique') + '</dt><dd>' + esc(tx(a.cond, f)) + '</dd></div>' +
        '<div><dt>' + t('Licence', 'Licence') + '</dt><dd>' + esc(tx(a.lic, f)) + '</dd></div>' +
        '<div><dt>' + t('Dependencies', 'Dépendances') + '</dt><dd>' + esc(tx(a.deps, f)) + '</dd></div>' +
        '<div><dt>' + t('Notes', 'Notes') + '</dt><dd>' + esc(tx(a.notes, f)) + '</dd></div>' +
        '<div><dt>' + t('Run cost a year', 'Coût d’exploitation annuel') + '</dt><dd>' + esc(f.big(a.run)) + '</dd></div></dl>' +
        sel('app-' + i, t('Strategy for ', 'Stratégie pour ') + esc(a.name), opts, st.picks[i]) + '<p class="small il-res" data-res="' + i + '" hidden></p></li>';
    }).join('');
    el.innerHTML = '<div class="lab lab-sr"><div class="lab-brief"><b>' + t('The setup:', 'La situation :') + '</b> ' +
      t('Tidemark Logistics (made up) is leaving its data centre: the lease ends in 9 months. The infrastructure team’s plan is "lift and shift everything". Choose one of the 7 Rs for each application: retire, retain, rehost (lift and shift), relocate (move the virtualization cluster as is), replatform (small changes, managed services), repurchase (move to SaaS) or refactor (re-architect).',
        'Tidemark Logistique (fictive) quitte son centre de données : le bail prend fin dans 9 mois. Le plan de l’équipe d’infrastructure : « tout déplacer tel quel ». Choisissez un des 7 R pour chaque application : retirer, conserver, réhéberger (déplacer tel quel), relocaliser (déplacer la grappe de virtualisation telle quelle), replateformer (petits changements, services gérés), racheter (passer au SaaS) ou refactoriser (repenser l’architecture).') +
      '</div><div class="lab-cols"><div class="lab-ctl"><ol class="lab-answers il-cases">' + list + '</ol></div>' +
      '<div class="lab-out"><div class="il-sticky"><h3 class="small il-h">' + t('Migration waves', 'Vagues de migration') + '</h3><div class="il-waves" data-r="waves"></div>' +
      '<div class="lab-kpis"><div><span>' + t('One-time cost', 'Coût unique') + '</span><b data-r="one"></b><small>' + t('rule-of-thumb estimate', 'estimation approximative') + '</small></div>' +
      '<div><span>' + t('Yearly saving', 'Économie annuelle') + '</span><b data-r="save"></b><small data-r="pb"></small></div></div>' +
      '<div class="lab-pyr-shape" data-r="tally" aria-hidden="true"></div>' + actions(f, true) +
      '<ul class="lab-checks" data-r="checks"></ul><p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function hideResults() {
      if (!shown) return;
      shown = false;
      Array.prototype.forEach.call(el.querySelectorAll('[data-res]'), function (p) { p.hidden = true; });
      q('[data-r=checks]').innerHTML = '';
    }
    function draw() {
      var m = srModel(st);
      var wl = [[1, t('Wave 1 · months 0 to 6', 'Vague 1 · mois 0 à 6')], [2, t('Wave 2 · months 6 to 12', 'Vague 2 · mois 6 à 12')],
                [3, t('Wave 3 · months 12 to 24', 'Vague 3 · mois 12 à 24')], [0, t('Stays where it is', 'Reste en place')]];
      q('[data-r=waves]').innerHTML = wl.map(function (w) {
        var items = m.waves[w[0]];
        return '<div class="il-wave"><b>' + w[1] + '</b><ul>' + (items.length ? items.map(function (i) {
          return '<li>' + esc(SR.apps[i].name) + ' <span class="muted">· ' + esc(tx(SR.names[st.picks[i]], f)) + '</span></li>';
        }).join('') : '<li class="muted">' + t('none', 'aucune') + '</li>') + '</ul></div>';
      }).join('');
      q('[data-r=one]').textContent = f.big(m.oneTime);
      q('[data-r=save]').textContent = f.big(m.saving);
      q('[data-r=pb]').textContent = m.paybackYears == null ? t('no saving', 'aucune économie') : t('payback about ', 'récupération en environ ') + f.dec(m.paybackYears, 1) + t(' years', ' ans');
      var top = Math.max(m.oneTime, m.saving * 3, 1);
      q('[data-r=tally]').innerHTML = bars([['e', m.oneTime / top, t('One-time ', 'Coût unique ') + f.big(m.oneTime)], ['u', m.saving * 3 / top, t('Saving over 3 years ', 'Économie sur 3 ans ') + f.big(m.saving * 3)]]);
      if (!shown) verdict(el, false, t('Start: lift and shift everything. Choose a strategy per application, watch the waves and the tally, then press Check.', 'Au départ : tout déplacer tel quel. Choisissez une stratégie par application, observez les vagues et le bilan, puis appuyez sur Vérifier.'));
    }
    function check() {
      nChecks += 1; shown = true;
      var m = srModel(st);
      SR.apps.forEach(function (a, i) {
        var p = q('[data-res="' + i + '"]'), ok = a.ok.indexOf(st.picks[i]) >= 0;
        p.hidden = false; p.className = 'small il-res ' + (ok ? 'ok' : 'no');
        p.textContent = (ok ? t('Defensible. ', 'Défendable. ') : t('Better: ', 'Mieux : ') + a.ok.map(function (k) { return tx(SR.names[k], f); }).join(t(' or ', ' ou ')) + '. ') + tx(a.why, f);
      });
      q('[data-r=checks]').innerHTML = checks([[m.right >= SR.minRight, t('Defensible choices: ', 'Choix défendables : ') + m.right + t(' of 8 (goal: 6)', ' sur 8 (objectif : 6)')]]);
      var ok = srOk(m), v;
      if (ok) v = t('A portfolio, not a blanket rule: switch off what nobody needs, buy the commodity, move the healthy and the urgent as is, and spend real engineering only on the differentiator. That is how a migration pays for itself.',
        'Un portefeuille, pas une règle unique : éteindre ce dont personne n’a besoin, acheter le banal, déplacer tel quel ce qui est sain ou urgent, et réserver le vrai génie logiciel au différenciateur. C’est ainsi qu’une migration se paie elle-même.');
      else if (st.picks.every(function (p) { return p === st.picks[0]; })) v = t('One strategy for everything is the classic mistake: lift and shift moves waste (FaxGate, OldNet) to the cloud and leaves the differentiator unable to scale. Decide app by app.',
        'Une seule stratégie pour tout, c’est l’erreur classique : tout déplacer tel quel transporte le gaspillage (FaxGate, OldNet) dans le nuage et laisse le différenciateur incapable de grandir. Décidez application par application.');
      else v = t('Read the clues per app: no users means retire, a vendor SaaS means repurchase, a certification clock means retain, a lease deadline means move as is, a differentiator that must change means refactor. Each card now explains.',
        'Lisez les indices de chaque application : aucun utilisateur, on retire; un SaaS du fournisseur, on rachète; une certification en cours, on conserve; un bail qui finit, on déplace tel quel; un différenciateur qui doit évoluer, on refactorise. Chaque fiche l’explique maintenant.');
      verdict(el, ok, v);
      if (ok) done(checkScore(nChecks), JSON.stringify({ lab: 'sevenr', picks: st.picks, right: m.right, checks: nChecks }));
    }
    var stop = wire(el, function (e) { st.picks[+e.target.getAttribute('data-k').split('-')[1]] = e.target.value; hideResults(); draw(); });
    function onClick(e) { var b = e.target.closest && e.target.closest('[data-act=check]'); if (b) check(); }
    el.addEventListener('click', onClick);
    draw();
    return function () { stop(); el.removeEventListener('click', onClick); };
  }

  /* ================================================================ stake: stakeholder map
     Start (fails): nobody placed, no moves, no actions.
     Passing setting: places hl, hh, hh, hl, lh, hh, lh, ll (CFO, COO, CIO, CISO, union rep, ops director, innovation manager,
       procurement) with the matching moves (satisfied, close, close, satisfied, informed, close, informed, monitor), and actions:
       ops director 'coopt', innovation manager 'champion'. (Union rep in hh with 'close' is also accepted.) */
  var ST = {
    cells: ['hl', 'hh', 'll', 'lh'],            // grid order: top row high power, left column low interest
    moveOf: { hh: 'close', hl: 'satisfied', lh: 'informed', ll: 'monitor' },
    moves: { close: { en: 'Manage closely', fr: 'Gérer de près' }, satisfied: { en: 'Keep satisfied', fr: 'Garder satisfait' },
             informed: { en: 'Keep informed', fr: 'Tenir informé' }, monitor: { en: 'Monitor', fr: 'Surveiller' } },
    cellNames: { hh: { en: 'High power, high interest', fr: 'Pouvoir élevé, intérêt élevé' }, hl: { en: 'High power, low interest', fr: 'Pouvoir élevé, intérêt faible' },
                 lh: { en: 'Low power, high interest', fr: 'Pouvoir faible, intérêt élevé' }, ll: { en: 'Low power, low interest', fr: 'Pouvoir faible, intérêt faible' } },
    actions: { champion: { en: 'Make them a visible champion: early demos, a story to share', fr: 'En faire un champion visible : démos en primeur, une histoire à raconter' },
               coopt: { en: 'Neutralize the risk: bring them into the pilot design and adopt their KPIs', fr: 'Neutraliser le risque : l’associer à la conception du pilote et reprendre ses indicateurs' },
               escalate: { en: 'Escalate over their head to the sponsor', fr: 'Passer par-dessus sa tête auprès du commanditaire' },
               distance: { en: 'Keep them at arm’s length until results are in', fr: 'Le tenir à distance jusqu’aux résultats' } },
    people: [
      { name: 'Diane Lavoie', role: { en: 'CFO', fr: 'Chef des finances' }, q: 'hl',
        notes: { en: 'Releases the budget for each phase. Sees the programme once a quarter at the investment committee and wants a one-page payback view, not the details.',
                 fr: 'Débloque le budget de chaque phase. Voit le programme une fois par trimestre au comité d’investissement et veut une page sur la récupération, pas les détails.' },
        why: { en: 'Decides the money, follows from a distance: keep satisfied with short, regular payback updates.', fr: 'Décide de l’argent, suit de loin : à garder satisfaite avec des mises à jour brèves et régulières sur la récupération.' } },
      { name: 'Marc Tremblay', role: { en: 'COO, programme sponsor', fr: 'Chef de l’exploitation, commanditaire' }, q: 'hh',
        notes: { en: 'Sponsor of the programme. Chairs the weekly steering committee and asked for the pilot himself.', fr: 'Commanditaire du programme. Préside le comité directeur hebdomadaire et a lui-même demandé le pilote.' },
        why: { en: 'The sponsor: decides and cares. Manage closely.', fr: 'Le commanditaire : il décide et s’en soucie. À gérer de près.' } },
      { name: 'Priya Raman', role: { en: 'CIO', fr: 'Dirigeante principale de l’information' }, q: 'hh',
        notes: { en: 'Owns the data platform and the integration budget. Wants a say in every architecture choice and attends the design reviews.', fr: 'Responsable de la plateforme de données et du budget d’intégration. Veut son mot à dire sur chaque choix d’architecture et assiste aux revues de conception.' },
        why: { en: 'Controls platform and budget and is engaged every week: manage closely.', fr: 'Contrôle la plateforme et un budget, et s’implique chaque semaine : à gérer de près.' } },
      { name: 'Owen Clarke', role: { en: 'CISO', fr: 'Chef de la sécurité de l’information' }, q: 'hl',
        notes: { en: 'Can stop any go-live that fails a security review. Not involved day to day; engages when data leaves the company.', fr: 'Peut bloquer toute mise en production qui échoue à la revue de sécurité. Peu présent au quotidien; s’implique quand des données sortent de l’entreprise.' },
        why: { en: 'A veto with low day-to-day interest: keep satisfied, and bring him the data-flow design early.', fr: 'Un droit de veto mais peu d’intérêt au quotidien : à garder satisfait, en lui présentant tôt les flux de données.' } },
      { name: 'Sylvie Gagnon', role: { en: 'Union representative', fr: 'Représentante syndicale' }, q: 'lh', alt: 'hh',
        notes: { en: 'The collective agreement requires 60 days’ notice and consultation before job changes, but gives no veto. Has asked twice for the plan; members fear job cuts.',
                 fr: 'La convention collective exige 60 jours d’avis et une consultation avant tout changement d’emploi, sans droit de veto. A demandé le plan deux fois; les membres craignent des pertes d’emplois.' },
        why: { en: 'Very interested, no formal veto: keep informed, early and honestly (manage closely is also defensible, given how fast trust can turn).',
               fr: 'Très intéressée, sans veto formel : à tenir informée, tôt et franchement (gérer de près se défend aussi, vu la vitesse à laquelle la confiance peut basculer).' } },
      { name: 'Robert Fortin', role: { en: 'Operations director (sceptical)', fr: 'Directeur des opérations (sceptique)' }, q: 'hh', action: 'coopt',
        notes: { en: 'Runs the three distribution centres where the pilot happens and can quietly starve it of people. Calls AI "a consultant’s toy" in meetings.',
                 fr: 'Dirige les trois centres de distribution où se déroule le pilote et peut l’affamer en personnel sans bruit. Qualifie l’IA de « jouet de consultant » en réunion.' },
        why: { en: 'Power and interest, pointed against you: manage closely and turn the risk into ownership by designing the pilot with him. Escalating makes an enemy.',
               fr: 'Du pouvoir et de l’intérêt, tournés contre vous : à gérer de près, en transformant le risque en adhésion par un pilote conçu avec lui. Passer par-dessus sa tête vous fait un ennemi.' } },
      { name: 'Léa Nguyen', role: { en: 'Innovation manager (enthusiastic)', fr: 'Gestionnaire de l’innovation (enthousiaste)' }, q: 'lh', action: 'champion',
        notes: { en: 'Enthusiastic; shares every update on the intranet. Has no budget and no say on go-live.', fr: 'Enthousiaste; partage chaque nouvelle sur l’intranet. N’a ni budget ni mot à dire sur la mise en production.' },
        why: { en: 'Low power, high interest: keep informed, and arm her as a visible champion who spreads the story.', fr: 'Peu de pouvoir, beaucoup d’intérêt : à tenir informée, et à outiller comme championne visible qui raconte l’histoire.' } },
      { name: 'Kevin Bouchard', role: { en: 'Procurement lead', fr: 'Responsable de l’approvisionnement' }, q: 'll',
        notes: { en: 'Runs the purchasing process by the rules when a purchase order is needed. Does not set the budget or the scope.', fr: 'Applique le processus d’achat selon les règles quand un bon de commande est nécessaire. Ne fixe ni le budget ni la portée.' },
        why: { en: 'Low power and low interest on this programme: monitor, and bring him in before the purchase order.', fr: 'Peu de pouvoir et peu d’intérêt pour ce programme : à surveiller, en l’impliquant avant le bon de commande.' } }],
    minPlaced: 6, minMoves: 6,
    start: function () { return { place: ['', '', '', '', '', '', '', ''], moves: ['', '', '', '', '', '', '', ''], actions: { 5: '', 6: '' } }; },
    pass: function () {
      return { place: ST.people.map(function (p) { return p.q; }), moves: ST.people.map(function (p) { return ST.moveOf[p.q]; }), actions: { 5: 'coopt', 6: 'champion' } };
    }
  };
  function stModel(s) {
    var placed = 0, moves = 0, acts = 0;
    ST.people.forEach(function (p, i) {
      if (s.place[i] === p.q || (p.alt && s.place[i] === p.alt)) placed += 1;
      if (s.moves[i] === ST.moveOf[p.q] || (p.alt && s.moves[i] === ST.moveOf[p.alt])) moves += 1;
      if (p.action && s.actions[i] === p.action) acts += 1;
    });
    return { placed: placed, moves: moves, actionsRight: acts, actionsOk: acts === 2 };
  }
  function stOk(m) { return m.placed >= ST.minPlaced && m.moves >= ST.minMoves && m.actionsOk; }
  function labStake(el, done, f) {
    var st = ST.start(), t = f.t, nChecks = 0, shown = false, selected = -1;
    var moveOpts = ['close', 'satisfied', 'informed', 'monitor'].map(function (k) { return [k, tx(ST.moves[k], f)]; });
    var actOpts = ['champion', 'coopt', 'escalate', 'distance'].map(function (k) { return [k, tx(ST.actions[k], f)]; });
    function short(p) { return p.name.split(' ')[0] + ' · ' + tx(p.role, f).split(' (')[0]; }
    var list = ST.people.map(function (p, i) {
      return '<li><p><b>' + esc(p.name) + '</b> · ' + esc(tx(p.role, f)) + '</p><p class="small muted">' + esc(tx(p.notes, f)) + '</p>' +
        '<p class="small" data-where="' + i + '"></p>' +
        sel('move-' + i, t('Move for ', 'Approche pour ') + esc(p.name.split(' ')[0]), moveOpts, st.moves[i], t('Choose…', 'Choisir…')) +
        (p.action ? sel('act-' + i, t('Key action for ', 'Action clé pour ') + esc(p.name.split(' ')[0]), actOpts, st.actions[i], t('Choose…', 'Choisir…')) : '') +
        '<p class="small il-res" data-res="' + i + '" hidden></p></li>';
    }).join('');
    function cellHtml(c) {
      return '<div class="il-cell il-q-' + c + '" data-cell="' + c + '"><div class="il-cell-head"><b>' + esc(tx(ST.cellNames[c], f)) + '</b>' +
        '<button type="button" class="ui-btn sm il-place" data-place="' + c + '" disabled>' + t('Place here', 'Placer ici') + '</button></div><div class="il-chips" data-chips="' + c + '"></div></div>';
    }
    el.innerHTML = '<div class="lab lab-st"><div class="lab-brief"><b>' + t('The setup:', 'La situation :') + '</b> ' +
      t('You lead the AI programme at Halverson Foods (made up), a food distributor automating order picking and demand planning. Place each of the 8 stakeholders on the power / interest grid (drag a name, or select it and then choose "Place here" in a cell), choose a move for each, and a key action for the two people marked with one.',
        'Vous dirigez le programme d’IA chez Aliments Halverson (fictive), un distributeur alimentaire qui automatise la préparation des commandes et la planification de la demande. Placez chacune des 8 parties prenantes sur la grille pouvoir / intérêt (glissez un nom, ou sélectionnez-le puis choisissez « Placer ici » dans une case), choisissez une approche pour chacune, et une action clé pour les deux personnes qui en ont une.') +
      '</div><div class="lab-cols"><div class="lab-ctl"><ol class="lab-answers il-cases">' + list + '</ol></div>' +
      '<div class="lab-out"><div class="il-sticky"><p class="small" data-r="sel" aria-live="polite"></p>' +
      '<div class="il-tray il-cell" data-cell=""><div class="il-cell-head"><b>' + t('Not placed yet', 'Pas encore placés') + '</b><button type="button" class="ui-btn sm il-place" data-place="" disabled>' + t('Take off the grid', 'Retirer de la grille') + '</button></div><div class="il-chips" data-chips=""></div></div>' +
      '<div class="il-grid-wrap"><span class="il-ax-y">' + t('Power ↑', 'Pouvoir ↑') + '</span><div class="il-grid">' + ST.cells.map(cellHtml).join('') + '</div><span class="il-ax-x">' + t('Interest →', 'Intérêt →') + '</span></div>' +
      actions(f, true) + '<ul class="lab-checks" data-r="checks"></ul><p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function hideResults() {
      if (!shown) return;
      shown = false;
      Array.prototype.forEach.call(el.querySelectorAll('[data-res]'), function (p) { p.hidden = true; });
      q('[data-r=checks]').innerHTML = '';
    }
    function drawChips() {
      ['', 'hh', 'hl', 'lh', 'll'].forEach(function (c) {
        q('[data-chips="' + c + '"]').innerHTML = ST.people.map(function (p, i) {
          if (st.place[i] !== c) return '';
          return '<button type="button" class="il-chip" draggable="true" data-chip="' + i + '" aria-pressed="' + (selected === i) + '">' + esc(short(p)) + '</button>';
        }).join('');
      });
      Array.prototype.forEach.call(el.querySelectorAll('[data-place]'), function (b) { b.disabled = selected < 0 || st.place[selected] === b.getAttribute('data-place'); });
      q('[data-r=sel]').textContent = selected < 0 ? t('Select a name, then a cell. Or drag a name onto a cell.', 'Sélectionnez un nom, puis une case. Ou glissez un nom sur une case.') :
        t('Selected: ', 'Sélection : ') + ST.people[selected].name + t('. Now choose "Place here" in a cell.', '. Choisissez maintenant « Placer ici » dans une case.');
      ST.people.forEach(function (p, i) {
        q('[data-where="' + i + '"]').textContent = t('On the grid: ', 'Sur la grille : ') + (st.place[i] ? tx(ST.cellNames[st.place[i]], f) : t('not placed', 'pas placé'));
      });
    }
    function draw() {
      drawChips();
      if (!shown) verdict(el, false, t('Place everyone, choose the moves and the two key actions, then press Check.', 'Placez tout le monde, choisissez les approches et les deux actions clés, puis appuyez sur Vérifier.'));
    }
    function place(i, c) {
      st.place[i] = c; selected = -1; hideResults(); draw();
      var chip = q('[data-chip="' + i + '"]'); if (chip) chip.focus();
    }
    function check() {
      nChecks += 1; shown = true;
      var m = stModel(st);
      ST.people.forEach(function (p, i) {
        var r = q('[data-res="' + i + '"]'), okQ = st.place[i] === p.q || (p.alt && st.place[i] === p.alt),
            okM = st.moves[i] === ST.moveOf[p.q] || (p.alt && st.moves[i] === ST.moveOf[p.alt]), okA = !p.action || st.actions[i] === p.action;
        r.hidden = false; r.className = 'small il-res ' + (okQ && okM && okA ? 'ok' : 'no');
        r.textContent = tx(ST.cellNames[p.q], f) + ', ' + tx(ST.moves[ST.moveOf[p.q]], f).toLowerCase() + (p.action ? ', ' + tx(ST.actions[p.action], f).replace(/\s*:.*$/, '').toLowerCase() : '') + '. ' + tx(p.why, f);
      });
      q('[data-r=checks]').innerHTML = checks([
        [m.placed >= ST.minPlaced, t('Placed in the right quadrant: ', 'Placés dans le bon quadrant : ') + m.placed + t(' of 8 (goal: 6)', ' sur 8 (objectif : 6)')],
        [m.moves >= ST.minMoves, t('Moves that fit: ', 'Approches justes : ') + m.moves + t(' of 8 (goal: 6)', ' sur 8 (objectif : 6)')],
        [m.actionsOk, t('Key actions right: ', 'Actions clés justes : ') + m.actionsRight + t(' of 2', ' sur 2')]]);
      var ok = stOk(m), v;
      if (ok) v = t('A map you can run the programme from. The two moves that matter most: turn the sceptical operations director into a co-designer (his people make or break the pilot), and give the innovation manager a story to tell. Escalating over Robert would have won a meeting and lost the pilot.',
        'Une carte qui permet de piloter le programme. Les deux gestes les plus importants : faire du directeur des opérations sceptique un coconcepteur (ses équipes font ou défont le pilote), et donner à la gestionnaire de l’innovation une histoire à raconter. Passer par-dessus Robert aurait gagné une réunion et perdu le pilote.');
      else if (m.placed < ST.minPlaced) v = t('Read power as "can decide, fund or block" and interest as "how much they engage or are affected". A job title is not power: the CISO has a veto, the innovation manager has none.',
        'Lisez le pouvoir comme « peut décider, financer ou bloquer » et l’intérêt comme « à quel point la personne s’implique ou est touchée ». Un titre n’est pas du pouvoir : le chef de la sécurité a un veto, la gestionnaire de l’innovation n’en a aucun.');
      else if (m.moves < ST.minMoves) v = t('The move follows the quadrant: high/high manage closely, high power keep satisfied, high interest keep informed, the rest monitor.',
        'L’approche découle du quadrant : élevé/élevé, gérer de près; pouvoir élevé, garder satisfait; intérêt élevé, tenir informé; le reste, surveiller.');
      else v = t('The map is right, the key actions are not. A powerful sceptic is a risk to neutralize by involvement, not escalation; an enthusiast without power is a champion to equip.',
        'La carte est juste, pas les actions clés. Un sceptique puissant est un risque à neutraliser en l’impliquant, pas en passant par-dessus lui; un enthousiaste sans pouvoir est un champion à outiller.');
      verdict(el, ok, v);
      if (ok) done(checkScore(nChecks), JSON.stringify({ lab: 'stake', place: st.place, moves: st.moves, actions: st.actions, checks: nChecks }));
    }
    var stop = wire(el, function (e) {
      var k = e.target.getAttribute('data-k'), parts = k.split('-'), i = +parts[1];
      if (parts[0] === 'move') st.moves[i] = e.target.value; else st.actions[i] = e.target.value;
      hideResults(); draw();
    });
    function onClick(e) {
      if (!e.target.closest) return;
      var chip = e.target.closest('[data-chip]'), pl = e.target.closest('[data-place]'), ck = e.target.closest('[data-act=check]');
      if (chip) { var i = +chip.getAttribute('data-chip'); selected = selected === i ? -1 : i; drawChips(); var c2 = q('[data-chip="' + i + '"]'); if (c2) c2.focus(); }
      else if (pl && selected >= 0) place(selected, pl.getAttribute('data-place'));
      else if (ck) check();
    }
    function onKey(e) {                // Escape drops the current selection
      if (e.key === 'Escape' && selected >= 0) { var i = selected; selected = -1; drawChips(); var c = q('[data-chip="' + i + '"]'); if (c) c.focus(); }
    }
    function onDragStart(e) {
      var chip = e.target.closest && e.target.closest('[data-chip]');
      if (!chip || !e.dataTransfer) return;
      e.dataTransfer.setData('text/plain', chip.getAttribute('data-chip')); e.dataTransfer.effectAllowed = 'move';
    }
    function cellOf(e) { return e.target.closest && e.target.closest('[data-cell]'); }
    function onDragOver(e) { var c = cellOf(e); if (c) { e.preventDefault(); c.classList.add('is-over'); } }
    function onDragLeave(e) { var c = cellOf(e); if (c && !c.contains(e.relatedTarget)) c.classList.remove('is-over'); }
    function onDrop(e) {
      var c = cellOf(e); if (!c) return;
      e.preventDefault(); c.classList.remove('is-over');
      var i = parseInt(e.dataTransfer.getData('text/plain'), 10);
      if (i >= 0 && i < ST.people.length) place(i, c.getAttribute('data-cell'));
    }
    var evs = [['click', onClick], ['keydown', onKey], ['dragstart', onDragStart], ['dragover', onDragOver], ['dragleave', onDragLeave], ['drop', onDrop]];
    evs.forEach(function (x) { el.addEventListener(x[0], x[1]); });
    draw();
    return function () { stop(); evs.forEach(function (x) { el.removeEventListener(x[0], x[1]); }); };
  }

  var LABS = { roi: labRoi, rfp: labRfp, triage: labTriage, readiness: labReadiness, sevenr: labSevenr, stake: labStake };
  PX.lab = function (el, name, onDone, lang) {
    var f = LABS[name];
    if (!el || !f) return function () {};
    var F = fmt(lang === 'fr' ? 'fr' : 'en'), fired = false, stop = function () {};
    function done(score, detail) {
      if (fired) return;
      fired = true;
      if (onDone) { try { onDone(clamp(Math.round(score), 0, 100), detail); } catch (e) { console.error(e); } }
    }
    function mount() { stop = f(el, done, F) || function () {}; }
    function onReset(e) {               // Reset: tear the lab down and mount its start state again
      var b = e.target.closest && e.target.closest('[data-act=reset]');
      if (!b || !el.contains(b)) return;
      stop(); mount();
      var nb = el.querySelector('[data-act=reset]'); if (nb) nb.focus();
    }
    el.addEventListener('click', onReset);
    mount();
    return function () { stop(); el.removeEventListener('click', onReset); };
  };
  PX.labTest = { fmt: fmt, rng: rng,
                 ROI: ROI, roiFlows: roiFlows, roiNpv: roiNpv, roiIrr: roiIrr, roiPayback: roiPayback, roiModel: roiModel, roiChecks: roiChecks, roiOk: roiOk,
                 RFP: RFP, rfpModel: rfpModel, rfpOk: rfpOk,
                 TRI: TRI, triModel: triModel, triOk: triOk,
                 RD: RD, rdLevel: rdLevel, rdModel: rdModel, rdOk: rdOk,
                 SR: SR, srModel: srModel, srOk: srOk,
                 ST: ST, stModel: stModel, stOk: stOk };
})();
