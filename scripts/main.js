/* ============================================================
   MAIN - CC Coaching & Consulting

   Vanilla, no dependencies, no third-party requests.
   Jobs: mobile navigation, scroll reveal,
   eased anchor and wheel scrolling, and the active nav link.
   ============================================================ */

(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;


  /* ---- Palette preview -------------------------------- *
     ?palette=erde | rot | gruen | duo shows the page in one of the
     palette options from tokens.css. Review aid while the colour scheme is
     being chosen; without the parameter nothing changes. */

  var PALETTES = ['erde', 'rot', 'gruen', 'duo'];
  var wanted = new URLSearchParams(window.location.search).get('palette');
  if (wanted && PALETTES.indexOf(wanted) !== -1) {
    document.documentElement.setAttribute('data-palette', wanted);
    // Keep the choice when following the DE/EN switch.
    document.querySelectorAll('.lang-switch a').forEach(function (a) {
      a.href = a.getAttribute('href') + '?palette=' + wanted;
    });
  }

  /* ---- Mobile navigation ------------------------------ */

  var nav = document.querySelector('[data-nav]');
  var openBtn = document.querySelector('[data-nav-open]');
  var closeBtn = document.querySelector('[data-nav-close]');

  function setNav(open) {
    if (!nav) return;
    nav.classList.toggle('is-open', open);
    if (openBtn) openBtn.setAttribute('aria-expanded', String(open));
    document.body.style.overflow = open ? 'hidden' : '';
    if (open && closeBtn) closeBtn.focus();
    else if (!open && openBtn) openBtn.focus();
  }

  if (openBtn) openBtn.addEventListener('click', function () { setNav(true); });
  if (closeBtn) closeBtn.addEventListener('click', function () { setNav(false); });

  /* Any link inside the overlay closes it. */
  if (nav) {
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setNav(false);
    });
  }

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && nav && nav.classList.contains('is-open')) {
      setNav(false);
    }
  });


  /* ---- Scroll reveal ----------------------------------
     One primitive: fade + rise, staggered within a group.
     Under reduced motion everything is shown at once. */

  var revealables = document.querySelectorAll('[data-reveal]');

  if (reduceMotion || !('IntersectionObserver' in window)) {
    revealables.forEach(function (el) { el.classList.add('is-visible'); });
  } else {
    var stagger = parseInt(
      getComputedStyle(document.documentElement)
        .getPropertyValue('--reveal-stagger'), 10
    ) || 60;

    var observer = new IntersectionObserver(function (entries) {
      var shown = 0;
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var delay = shown * stagger;
        shown++;
        setTimeout(function () {
          entry.target.classList.add('is-visible');
        }, delay);
        observer.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.1 });

    revealables.forEach(function (el) { observer.observe(el); });
  }



  /* ---- Smooth scrolling ------------------------------------
     CSS already sets scroll-behavior: smooth, which is the fallback when
     JavaScript is unavailable. When it is available we take over, so that
     in-page navigation uses the same easing curve as every other transition
     on the site (--ease) rather than the browser's generic one.

     Native smooth scrolling is switched off from here, not from the
     stylesheet: if this file fails to load, the CSS fallback still works. */

  function cubicBezier(p1x, p1y, p2x, p2y) {
    function A(a1, a2) { return 1 - 3 * a2 + 3 * a1; }
    function B(a1, a2) { return 3 * a2 - 6 * a1; }
    function C(a1) { return 3 * a1; }
    function calc(t, a1, a2) { return ((A(a1, a2) * t + B(a1, a2)) * t + C(a1)) * t; }
    function slope(t, a1, a2) { return 3 * A(a1, a2) * t * t + 2 * B(a1, a2) * t + C(a1); }
    return function (x) {
      if (x <= 0) return 0;
      if (x >= 1) return 1;
      var t = x;
      for (var i = 0; i < 6; i++) {
        var s = slope(t, p1x, p2x);
        if (s === 0) break;
        t -= (calc(t, p1x, p2x) - x) / s;
      }
      return calc(t, p1y, p2y);
    };
  }

  /* Ease in and out: the page gathers speed gently, travels, and settles
     softly on the section - no jolt at the start of a long journey from
     the cover. (--ease, used elsewhere, starts at full speed.) */
  var easeScroll = cubicBezier(0.65, 0, 0.35, 1);
  var root = document.documentElement;

  function targetOffset(el) {
    /* scroll-padding-top carries the sticky-header offset, so reading it
       keeps this in step with --header-h instead of duplicating the value. */
    var pad = parseFloat(getComputedStyle(root).scrollPaddingTop) || 0;
    var max = document.body.scrollHeight - window.innerHeight;
    /* Rounded up: a fractional offset can leave a hairline of the band
       above showing under the header. */
    var y = Math.ceil(el.getBoundingClientRect().top + window.scrollY - pad);
    return Math.max(0, Math.min(y, max));
  }

  /* The stretch of the page over which the cover hands over to the bar
     (set by the Cover -> bar block below; 0 while there is no flight). */
  var coverZone = 0;
  var ZONE_MS = 1700;   /* a journey across the whole cover zone takes this long */

  /* Cubic Hermite from 0 to 1 with start and end slopes m0, m1
     (in units of the segment's average speed). */
  function hermite(t, m0, m1) {
    var t2 = t * t, t3 = t2 * t;
    return (-2 * t3 + 3 * t2) + (t3 - 2 * t2 + t) * m0 + (t3 - t2) * m1;
  }

  function scrollToElement(el, done) {
    var start = window.scrollY;
    var end = targetOffset(el);
    var dist = end - start;

    if (reduceMotion || Math.abs(dist) < 2) {
      window.scrollTo(0, end);
      done();
      return;
    }

    /* Longer journeys take longer, so the speed stays calm: about 0.6 s
       for a screen, never more than 1.8 s for the whole page. */
    var calm = function (d) { return Math.min(1800, Math.max(600, 500 + Math.sqrt(Math.abs(d)) * 18)); };
    var dur = calm(dist);
    var pos = function (p) { return start + dist * easeScroll(p); };

    /* Across the cover the titles fly into the bar, tied to the scroll
       position: that stretch is travelled slowly, so they glide rather
       than rush. The journey is split at the zone's edge into two
       segments joined at the same speed, so there is no jolt. */
    var lo = Math.min(start, end), hi = Math.max(start, end);
    var inZone = coverZone > 0 ? Math.max(0, Math.min(hi, coverZone) - lo) : 0;
    if (inZone >= 2) {
      var tz = Math.max(700, ZONE_MS * inZone / coverZone);
      var rest = Math.abs(dist) - inZone;
      if (rest < 2) {
        dur = tz;
      } else {
        var tr = Math.max(500, calm(rest) - 200);
        var down = dist > 0;
        var d1 = down ? inZone : rest, t1 = down ? tz : tr;
        var d2 = down ? rest : inZone, t2 = down ? tr : tz;
        /* Speed at the joint: the zone side eases in (or out) quadratically,
           the other side never exceeds what keeps it monotone. */
        var vz = 2 * inZone / tz, vr = 2.5 * rest / tr;
        var v = Math.min(vz, vr);
        var sgn = down ? 1 : -1;
        dur = t1 + t2;
        pos = function (p) {
          var t = p * dur;
          if (t < t1) return start + sgn * d1 * hermite(t / t1, 0, v * t1 / d1);
          return start + sgn * (d1 + d2 * hermite((t - t1) / t2, v * t2 / d2, 0));
        };
      }
    }

    var t0 = performance.now();
    var finished = false;

    /* Browsers throttle or pause rAF in background tabs. Without this guard
       a paused animation would strand the reader mid-page with the hash and
       focus never updated, so the scroll always completes one way or another. */
    var guard = setTimeout(complete, dur + 300);

    function complete() {
      if (finished) return;
      finished = true;
      clearTimeout(guard);
      window.scrollTo(0, end);
      done();
    }

    requestAnimationFrame(function frame(now) {
      if (finished) return;
      var p = Math.min(1, (now - t0) / dur);
      window.scrollTo(0, pos(p));
      if (p < 1) requestAnimationFrame(frame);
      else complete();
    });
  }

  if ('requestAnimationFrame' in window) {
    root.style.scrollBehavior = 'auto';

    document.addEventListener('click', function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey ||
          e.shiftKey || e.altKey) return;

      var link = e.target.closest('a[href]');
      if (!link) return;

      var href = link.getAttribute('href');
      if (!href || href.charAt(0) !== '#' || href === '#') return;

      var el = document.getElementById(href.slice(1));
      if (!el) return;

      e.preventDefault();
      scrollToElement(el, function () {
        if (window.history && history.replaceState) {
          history.replaceState(null, '', href);
        }
        /* Keyboard and screen-reader users must land on the section, not
           stay behind on the link they just activated. */
        if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1');
        el.focus({ preventScroll: true });
      });
    });
  }

  /* Arriving from another page (Impressum -> index.html#was) the browser
     jumps before fonts and images have settled, and can land a little off.
     Once everything has loaded, align the section with the header again. */
  if (window.location.hash.length > 1) {
    window.addEventListener('load', function () {
      var el = document.getElementById(window.location.hash.slice(1));
      if (el) window.scrollTo(0, targetOffset(el));
    });
  }


  /* ---- Cover -> bar ----------------------------------------
     The bar is fixed on top of the cover in the cover's own colour
     (components.css). p runs from 0 at the top of the page to 1 when the
     cover has scrolled away under the bar; it is written to --hp, which
     turns the bar from the cover's colour into its own ivory, fades in
     logo, DE/EN, menu button and rule, and softens the cover's lower edge.

     On wide screens each cover index entry also flies into its place in
     the bar's nav, one after another, scaling down to the bar's size, and
     crossfades with the real nav link as it lands. Everything is tied to
     the scroll position, so scrolling back up takes it all back into the
     cover. Reduced motion: no flight, only the fades. */

  var bar = document.querySelector('.site-header--cover');
  var cover = document.querySelector('.cover');

  if (bar && cover && 'requestAnimationFrame' in window) {
    var STAGGER = 0.06;   /* delay between entries, as a share of p */
    var LAND = 0.15;      /* last share of each flight: the crossfade */
    var COLOUR = 0.3;     /* last share of p: the bar turns ivory */
    var TAU = 320;        /* ms: how far the titles trail behind the scroll */
    var coverLinks = Array.prototype.slice.call(cover.querySelectorAll('.cover__nav a'));
    var barLinks = coverLinks.map(function (a) {
      return bar.querySelector('.nav__list a[href="' + a.getAttribute('href') + '"]');
    });
    var wide = window.matchMedia('(min-width: 60rem)');
    var span = 1, flights = [], flight = false, ticking = false;
    var fp = 0, lastT = 0;   /* the titles' own progress, trailing p */

    var clamp01 = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };

    var textRect = function (el) {
      var r = document.createRange();
      r.selectNodeContents(el);
      return r.getBoundingClientRect();
    };

    var resetLinks = function () {
      coverLinks.concat(barLinks).forEach(function (a) {
        if (!a) return;
        a.style.transform = a.style.transformOrigin = '';
        if (a.parentNode && a.parentNode.style) a.parentNode.style.removeProperty('--line');
        a.style.opacity = a.style.visibility = '';
      });
    };

    var measure = function () {
      resetLinks();
      span = Math.max(1, cover.offsetHeight - bar.offsetHeight);
      flight = !reduceMotion && wide.matches && coverLinks.length > 0 &&
               barLinks.every(Boolean);
      cover.classList.toggle('has-flight', flight);
      bar.classList.toggle('has-flight', flight);
      flights = [];
      fp = clamp01(window.scrollY / span);
      lastT = 0;
      coverZone = flight ? span : 0;
      if (!flight) return;
      var y = window.scrollY;
      coverLinks.forEach(function (a, i) {
        var from = textRect(a), box = a.getBoundingClientRect(), to = textRect(barLinks[i]);
        a.style.transformOrigin = (from.left - box.left) + 'px ' + (from.top - box.top) + 'px';
        flights.push({
          x0: from.left, y0: from.top + y,      /* document position: it scrolls */
          x1: to.left, y1: to.top,              /* viewport position: the bar is fixed */
          s: to.height / from.height
        });
      });
    };

    var update = function (now) {
      ticking = false;
      var y = window.scrollY;
      var p = clamp01(y / span);
      bar.style.setProperty('--hp', p.toFixed(3));
      /* The bar keeps the cover's colour for most of the way and only turns
         ivory at the end, as the next section comes up under it: eased
         over the last COLOUR share of p. */
      bar.style.setProperty('--hc', easeScroll(clamp01((p - (1 - COLOUR)) / COLOUR)).toFixed(3));
      cover.style.setProperty('--hp', p.toFixed(3));   /* softens its edge */
      bar.classList.toggle('is-shown', p > 0.02);
      if (!flight) return;

      /* The titles do not follow the scroll one to one: their progress
         trails it with a soft time constant, so a quick flick of the wheel
         still lets them glide into place. */
      now = now || performance.now();
      var dt = lastT ? Math.min(100, now - lastT) : 0;
      lastT = now;
      fp += (p - fp) * (1 - Math.exp(-dt / TAU));
      /* Far below the cover (a jump to the end, a link from another
         page) there is nothing to watch: the titles are simply in place. */
      if (y > span + window.innerHeight) fp = p;
      if (Math.abs(p - fp) < 0.0005) fp = p;
      else request();
      if (fp === p) lastT = 0;
      cover.classList.toggle('is-flying', fp > 0);

      var n = flights.length;
      var win = 1 - (n - 1) * STAGGER;
      flights.forEach(function (f, i) {
        var a = coverLinks[i], b = barLinks[i];
        var lp = clamp01((fp - i * STAGGER) / win);
        var e = easeScroll(lp);
        var dx = (f.x1 - f.x0) * e;
        var dy = (f.y1 - (f.y0 - y)) * e;
        var sc = 1 + (f.s - 1) * e;
        var q = clamp01((lp - (1 - LAND)) / LAND);
        a.style.transform = lp > 0
          ? 'translate(' + dx.toFixed(2) + 'px,' + dy.toFixed(2) + 'px) scale(' + sc.toFixed(4) + ')'
          : '';
        /* The entry's rules: gone over the first half of the way out,
           back over the last half of the way home. */
        a.parentNode.style.setProperty('--line', clamp01(1 - lp * 2).toFixed(3));
        a.style.opacity = String(1 - q);
        a.style.visibility = q >= 1 ? 'hidden' : '';
        b.style.opacity = String(q);
        b.style.visibility = q <= 0 ? 'hidden' : '';
      });
    };

    var request = function () {
      if (!ticking) { ticking = true; requestAnimationFrame(update); }
    };
    var remeasure = function () { measure(); update(); };

    bar.classList.add('is-linked');
    remeasure();
    window.addEventListener('scroll', request, { passive: true });
    window.addEventListener('resize', remeasure);
    window.addEventListener('load', remeasure);
    if (wide.addEventListener) wide.addEventListener('change', remeasure);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(remeasure);
  }


  /* ---- Last section -> footer -----------------------------
     While the footer scrolls up into view (fp from 0 to 1), the lower edge
     of the section above it softens into the footer's colour and firms up
     again: the softness (--fs) rises and falls with fp, smoothly, and is 0
     at rest at either end, so both bands keep their clean edge. */

  var footer = document.querySelector('.site-footer');
  var lastMain = footer && footer.previousElementSibling;
  var lead = lastMain && lastMain.tagName === 'MAIN' ? lastMain.lastElementChild : null;

  if (lead && lead.classList.contains('section') && 'requestAnimationFrame' in window) {
    var footTicking = false;
    var footUpdate = function () {
      footTicking = false;
      var top = footer.getBoundingClientRect().top;
      var fp = Math.max(0, Math.min(1, (window.innerHeight - top) / footer.offsetHeight));
      var fs = Math.sin(Math.PI * fp);
      lead.style.setProperty('--fs', (fs * fs).toFixed(3));
    };
    lead.classList.add('is-footer-lead');
    footUpdate();
    window.addEventListener('scroll', function () {
      if (!footTicking) { footTicking = true; requestAnimationFrame(footUpdate); }
    }, { passive: true });
    window.addEventListener('resize', footUpdate);
  }


  /* ---- Active nav link -------------------------------- */

  var sections = document.querySelectorAll('section[id]');
  var navLinks = document.querySelectorAll('[data-nav-link]');

  if (sections.length && navLinks.length && 'IntersectionObserver' in window) {
    var linkFor = {};
    navLinks.forEach(function (link) {
      var id = (link.getAttribute('href') || '').replace('#', '');
      if (id) linkFor[id] = link;
    });

    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var link = linkFor[entry.target.id];
        if (!link) return;
        if (entry.isIntersecting) {
          navLinks.forEach(function (l) { l.classList.remove('is-active'); });
          link.classList.add('is-active');
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px', threshold: 0 });

    sections.forEach(function (s) { spy.observe(s); });
  }


  /* ---- Smooth wheel scrolling ------------------------------
     Mouse wheels move the page in hard 100px steps. Here each wheel or
     trackpad delta moves a target, and the page glides toward it, closing
     a fixed share of the gap every frame. Touch keeps the device's own
     momentum, and so do keyboard, scrollbar and find-in-page: any scroll
     this code did not make stops the glide at once.

     Left alone: reduced motion, pinch/ctrl-zoom, horizontal gestures,
     the open mobile menu, and anything inside a scrollable box. */

  var GLIDE = 0.12;   /* share of the remaining distance per frame */

  function scrollsInside(node, dy) {
    for (var el = node; el && el !== document.body && el !== root; el = el.parentElement) {
      if (el.nodeType !== 1) continue;
      var oy = getComputedStyle(el).overflowY;
      if ((oy === 'auto' || oy === 'scroll') && el.scrollHeight > el.clientHeight) {
        if (dy < 0 ? el.scrollTop > 0 : el.scrollTop + el.clientHeight < el.scrollHeight) return true;
      }
    }
    return false;
  }

  if (!reduceMotion && 'requestAnimationFrame' in window &&
      !window.matchMedia('(pointer: coarse)').matches) {
    var glideTarget = 0, glideNow = 0, gliding = false;

    var glideStep = function () {
      if (!gliding) return;
      glideNow += (glideTarget - glideNow) * GLIDE;
      if (Math.abs(glideTarget - glideNow) < 0.5) glideNow = glideTarget;
      window.scrollTo(0, glideNow);
      if (glideNow !== glideTarget) requestAnimationFrame(glideStep);
      else gliding = false;
    };

    window.addEventListener('wheel', function (e) {
      if (e.ctrlKey || e.defaultPrevented) return;
      if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
      if (nav && nav.classList.contains('is-open')) return;
      if (scrollsInside(e.target, e.deltaY)) return;

      e.preventDefault();
      var unit = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? window.innerHeight : 1;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      if (!gliding) glideTarget = glideNow = window.scrollY;
      glideTarget = Math.max(0, Math.min(max, glideTarget + e.deltaY * unit));
      if (!gliding) { gliding = true; requestAnimationFrame(glideStep); }
    }, { passive: false });

    window.addEventListener('scroll', function () {
      if (gliding && Math.abs(window.scrollY - glideNow) > 2) gliding = false;
    }, { passive: true });
  }
})();
