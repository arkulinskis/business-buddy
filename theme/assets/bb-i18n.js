/* bb-i18n.js: the reader's language (English, French, Spanish). Loaded in <head>, before the app.
   window.BBL.lang        "en" | "fr" | "es" (remembered in this browser; ?lang=fr in the address picks one too)
   window.BBL.load()      -> Promise of the dictionary as JSON text, for client_code/lang.py ("{}" in English)
   window.BBL.set(code)   remember a language and reload the page in it
   window.BBL.english     true while the open page has no translation yet: its body stays English as a whole
   window.BBL.misses()    English sentences still showing on a translated page (used by the tests)
   The dictionaries (bb-fr.js, bb-es.js) map the exact English text to the translation. Text in the templates is swapped
   as it enters the page; Python texts come translated from lang.t(). What people typed is never touched: mark it data-en. */
(function () {
  'use strict';
  var KEY = 'businessbuddy.lang', CODES = ['en', 'fr', 'es'], self = document.currentScript;
  var asked = (location.search.match(/[?&]lang=(en|fr|es)\b/) || [])[1], kept = null;
  try { if (asked) localStorage.setItem(KEY, JSON.stringify(asked)); kept = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
  var lang = asked || (CODES.indexOf(kept) > 0 ? kept : 'en');
  var B = window.BBL = { lang: lang, dict: {}, english: false };
  document.documentElement.lang = lang;
  B.set = function (code) {
    try { localStorage.setItem(KEY, JSON.stringify(CODES.indexOf(code) >= 0 ? code : 'en')); } catch (e) {}
    var u = location.pathname + location.search.replace(/([?&])lang=\w+&?/, '$1').replace(/[?&]$/, '');
    if (u !== location.pathname + location.search) history.replaceState(null, '', u + location.hash);
    location.reload();
  };
  var loaded = lang === 'en' ? Promise.resolve() : new Promise(function (ok) {
    var s = document.createElement('script');
    s.src = self.getAttribute('data-' + lang);
    s.onload = ok;
    s.onerror = function () { console.warn('The ' + lang + ' texts did not load: English stays.'); B.lang = 'en'; document.documentElement.lang = 'en'; ok(); };
    document.head.appendChild(s);
  });
  B.load = function () { return loaded.then(function () { if (B.lang !== 'en') { start(); } return JSON.stringify({ lang: B.lang, dict: B.dict }); }); };
  if (lang === 'en') { B.misses = function () { return []; }; return; }

  var ATTRS = ['placeholder', 'aria-label', 'title', 'alt'], done = new WeakMap(), on = false;
  function skip(el) {
    if (!el || !el.closest) return true;
    if (el.closest('script,style,textarea,[data-en],[contenteditable]')) return true;
    return B.english && !!el.closest('.ui-main') && !el.closest('.ndbb-langbar');
  }
  function look(s) { return B.dict[s.replace(/\s+/g, ' ').trim()]; }
  function text(n) {
    var v = n.nodeValue;
    if (!v || !/[A-Za-z]/.test(v) || done.get(n) === v || skip(n.parentElement)) return;
    var t = look(v);
    if (t && t !== v) { t = (/^\s/.test(v) ? ' ' : '') + t + (/\s$/.test(v) ? ' ' : ''); done.set(n, t); n.nodeValue = t; }
  }
  function attrs(el) {
    for (var i = 0; i < ATTRS.length; i++) {
      var v = el.getAttribute(ATTRS[i]);
      if (v && !skip(el)) { var t = look(v); if (t && t !== v) el.setAttribute(ATTRS[i], t); }
    }
  }
  function walk(root) {
    if (root.nodeType === 3) return text(root);
    if (root.nodeType !== 1) return;
    attrs(root);
    var w = document.createTreeWalker(root, 5, null), n;
    while ((n = w.nextNode())) n.nodeType === 3 ? text(n) : attrs(n);
  }
  function start() {
    if (on) return; on = true;
    walk(document.body);
    new MutationObserver(function (list) {
      list.forEach(function (m) {
        if (m.type === 'childList') m.addedNodes.forEach(walk);
        else if (m.type === 'characterData') text(m.target);
        else attrs(m.target);
      });
    }).observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  }
  B.misses = function () {
    var out = [], w = document.createTreeWalker(document.body, 4, null), n;
    var EN = /\b(the|your|you|and|is|are|of|to|for|with|from|not|this|that|what|how|open|add|save|the|before|after|month|day|step)\b/i;
    while ((n = w.nextNode())) {
      var v = n.nodeValue.trim(), p = n.parentElement;
      if (v.length > 2 && EN.test(v) && !skip(p) && !(p.closest('[lang]').lang !== lang) && !p.closest('[class*="lk-"], .ytp') && p.offsetParent) out.push(v.slice(0, 140));
    }
    return out;
  };
})();
