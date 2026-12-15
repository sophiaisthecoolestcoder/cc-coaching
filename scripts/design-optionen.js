/* Palette switch for design-optionen.html. Not shipped with the site.
   Sets data-palette on <html>, mirrors it into ?palette= so a link to
   this page opens on the same option, and points "Ganze Seite" at the
   real page in that palette (main.js reads the same parameter). */
(function () {
  'use strict';

  var KNOWN = ['erde', 'rot', 'gruen', 'duo'];
  var root = document.documentElement;
  var full = document.querySelector('[data-full-page]');

  function apply(name) {
    if (KNOWN.indexOf(name) === -1) name = 'erde';
    root.setAttribute('data-palette', name);

    document.querySelectorAll('[data-set-palette]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-set-palette') === name));
    });

    var q = '?palette=' + name;
    if (full) full.href = 'index.html' + q;
    var p = new URLSearchParams(window.location.search);
    p.set('palette', name);
    var qs = p.toString();
    history.replaceState(null, '', window.location.pathname + (qs ? '?' + qs : '') + window.location.hash);
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-set-palette]');
    if (b) apply(b.getAttribute('data-set-palette'));
  });

  var params = new URLSearchParams(window.location.search);

  // ?nur=a|b|c shows a single header full-screen, for presenting one option.
  var solo = document.getElementById('hx-' + params.get('nur'));
  if (solo) {
    document.body.classList.add('do-solo');
    solo.closest('.do-block').classList.add('is-solo');
  }

  apply(params.get('palette') || 'erde');   // open on the first new option
})();
