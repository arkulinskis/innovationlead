/* il-lang.js: the page chrome in the French class.
   The app is written in English; the French class's CONTENT comes from the server already in Québec French. This
   engine translates the interface around it (headings, buttons, labels, placeholders, toasts) with the dictionary in
   il-fr.js (window.IL_FR = {"English": "Français"}, window.IL_FR_RX = [[regex source, replacement], ...]), generated
   by tools/build_lang.py from tools/lang/*.json.

   IL.setLang('fr' | 'en')  switch; 'en' puts every original text back.
   IL.lang()                the current language.
   IL.tr('English text')    the French for one string (or the string itself), for engines that build text.
   Elements (and everything inside) with [data-il-skip] are never touched (people's own writing, codes, names).
   A MutationObserver translates whatever Anvil draws later (pages, lists, dialogs, notifications). */
(function () {
  'use strict';
  var IL = window.IL = window.IL || {};
  var lang = 'en', obs = null, ATTRS = ['placeholder', 'aria-label', 'title', 'alt', 'data-label'];
  var orig = new WeakMap();          // text node -> original English text
  var origAttr = new WeakMap();      // element -> {attr: original}
  var rx = null;

  function dict() { return window.IL_FR || {}; }
  function rules() {
    if (rx === null) {
      rx = (window.IL_FR_RX || []).map(function (r) { return [new RegExp('^' + r[0] + '$'), r[1]]; });
    }
    return rx;
  }
  function norm(s) { return s.replace(/\s+/g, ' ').trim(); }
  function tr(s) {
    if (s == null) return s;
    var k = norm(String(s));
    if (!k) return s;
    var d = dict();
    if (Object.prototype.hasOwnProperty.call(d, k)) return d[k];
    var R = rules();
    for (var i = 0; i < R.length; i++) {
      if (R[i][0].test(k)) {
        return k.replace(R[i][0], function () {
          var args = arguments;
          return R[i][1].replace(/\$(\d)/g, function (_m, n) { var v = args[+n]; if (v == null) return ''; var t = tr(v); return t == null ? v : t; });
        });
      }
    }
    if (k.indexOf(' · ') !== -1) {   // "Continue · ROL · Module 1": translate each part on its own
      var parts = k.split(' · '), hit = false;
      parts = parts.map(function (p) { var x = tr(p); if (x != null) { hit = true; return x; } return p; });
      if (hit) return parts.join(' · ');
    }
    return null;
  }
  IL.tr = function (s) { if (lang !== 'fr') return s; var t = tr(s); return t == null ? s : t; };
  IL.lang = function () { return lang; };

  function skipped(el) {
    while (el && el.nodeType === 1) {
      if (el.hasAttribute('data-il-skip') || el.tagName === 'SCRIPT' || el.tagName === 'STYLE' ||
          el.tagName === 'TEXTAREA' || el.isContentEditable) return true;
      el = el.parentNode;
    }
    return false;
  }
  function doText(node) {
    var v = node.nodeValue;
    if (!v || !/[A-Za-z]/.test(v)) return;
    if (skipped(node.parentNode)) return;
    var t = tr(v);
    if (t == null || t === norm(v)) return;
    if (!orig.has(node) || norm(orig.get(node)) !== norm(v)) orig.set(node, v);
    var lead = v.match(/^\s*/)[0], trail = v.match(/\s*$/)[0];
    node.nodeValue = lead + t + trail;
  }
  function doAttrs(el) {
    if (skipped(el)) return;
    for (var i = 0; i < ATTRS.length; i++) {
      var a = ATTRS[i], v = el.getAttribute(a);
      if (!v || !/[A-Za-z]/.test(v)) continue;
      var t = tr(v);
      if (t == null || t === v) continue;
      var o = origAttr.get(el) || {};
      o[a] = v;
      origAttr.set(el, o);
      el.setAttribute(a, t);
    }
    if (el.tagName === 'INPUT' && (el.type === 'button' || el.type === 'submit') && el.value) {
      var tv = tr(el.value);
      if (tv != null) el.value = tv;
    }
  }
  function walk(root) {
    if (!root) return;
    if (root.nodeType === 3) { doText(root); return; }
    if (root.nodeType !== 1 && root.nodeType !== 9 && root.nodeType !== 11) return;
    if (root.nodeType === 1) { if (skipped(root)) return; doAttrs(root); }
    var w = document.createTreeWalker(root, 5 /* SHOW_ELEMENT | SHOW_TEXT */, null);
    var n;
    while ((n = w.nextNode())) {
      if (n.nodeType === 3) doText(n); else doAttrs(n);
    }
  }
  function restore(root) {
    var w = document.createTreeWalker(root, 5, null);
    var n;
    while ((n = w.nextNode())) {
      if (n.nodeType === 3) {
        if (orig.has(n)) { n.nodeValue = orig.get(n); orig.delete(n); }
      } else if (origAttr.has(n)) {
        var o = origAttr.get(n);
        for (var a in o) { if (Object.prototype.hasOwnProperty.call(o, a)) n.setAttribute(a, o[a]); }
        origAttr.delete(n);
      }
    }
  }
  function title() {
    if (lang !== 'fr') return;
    var parts = document.title.split(' · ');
    var t = parts.map(function (p) { var x = tr(p); return x == null ? p : x; }).join(' · ');
    if (t !== document.title) document.title = t;
  }
  function start() {
    if (obs) return;
    obs = new MutationObserver(function (recs) {
      for (var i = 0; i < recs.length; i++) {
        var r = recs[i];
        if (r.type === 'characterData') doText(r.target);
        else if (r.type === 'attributes') doAttrs(r.target);
        else for (var j = 0; j < r.addedNodes.length; j++) walk(r.addedNodes[j]);
      }
      title();
    });
    obs.observe(document.documentElement, { childList: true, subtree: true, characterData: true,
                                             attributes: true, attributeFilter: ATTRS });
    var t = document.querySelector('title');
    if (t) new MutationObserver(title).observe(t, { childList: true, characterData: true, subtree: true });
  }
  function stop() { if (obs) { obs.disconnect(); obs = null; } }

  IL.setLang = function (l) {
    l = l === 'fr' ? 'fr' : 'en';
    lang = l;
    document.documentElement.setAttribute('lang', l === 'fr' ? 'fr-CA' : 'en');
    document.documentElement.setAttribute('data-class', l);
    if (l === 'fr') { walk(document.body); title(); start(); }
    else { stop(); restore(document.body); }
  };
  // Start in the stored class before the first page draws (state.py stores 'il_lang' through UI.store).
  try {
    var pre = (window.UI && window.UI.config && window.UI.config.key) ? window.UI.config.key + '.' : '';
    var saved = window.localStorage.getItem(pre + 'il_lang');
    if (saved && saved.indexOf('fr') !== -1) {
      lang = 'fr';
      document.documentElement.setAttribute('lang', 'fr-CA');
      document.documentElement.setAttribute('data-class', 'fr');
      if (document.body) { walk(document.body); start(); }
      else document.addEventListener('DOMContentLoaded', function () { walk(document.body); start(); });
    }
  } catch (e) { /* private mode: English until switched */ }
})();
