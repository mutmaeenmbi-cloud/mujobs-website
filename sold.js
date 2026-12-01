(function () {
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  // pinned problem stack
  var ps = document.querySelector('[data-ps]');
  if (ps) {
    var cards = ps.querySelectorAll('.psc'), n = cards.length;
    function layout() {
      var r = ps.getBoundingClientRect(), span = r.height - innerHeight + 130;
      var p = reduce ? 0 : clamp(-r.top / Math.max(span, 1), 0, 1);
      var f = p * (n - 1);
      cards.forEach(function (c, i) {
        var d = i - f, a = Math.abs(d), h = c.parentNode.clientHeight || 400;
        var y = d * (h * .62), rot = clamp(d, -1.4, 1.4) * 5.5, op = clamp(1.15 - a * .95, 0, 1), s = 1 - clamp(a, 0, 1) * .06;
        c.style.opacity = op;
        c.style.transform = 'translateY(' + y + 'px) rotate(' + rot + 'deg) scale(' + s + ')';
        c.style.zIndex = String(10 - Math.round(a * 3));
      });
    }
    layout(); addEventListener('scroll', layout, { passive: true }); addEventListener('resize', layout);
  }
  // vs comparison reveal handled by .rv/.in from global.js
  // pipeline: cycle active step, show bubble on step 3
  var pl = document.querySelector('[data-pl]');
  if (pl) {
    var items = pl.querySelectorAll('.pc'), bub = pl.querySelector('.pbub'), k = 0, timer = null, seen = false;
    function tick() {
      items.forEach(function (it, i) { it.classList.toggle('on', i === k); });
      if (bub) bub.classList.toggle('on', k >= 3 && k <= 4);
      k = (k + 1) % items.length;
    }
    new IntersectionObserver(function (es) {
      if (es[0].isIntersecting && !seen) { seen = true; tick(); if (!reduce) timer = setInterval(tick, 1700); }
    }, { threshold: .3 }).observe(pl);
    items.forEach(function (it, i) { it.addEventListener('mouseenter', function () { k = i; clearInterval(timer); tick(); }); });
  }
  // timeline scroll progress
  var tl = document.querySelector('[data-tl]');
  if (tl) {
    var steps = tl.querySelectorAll('.tli');
    function tlp() {
      var r = tl.getBoundingClientRect(), p = clamp((innerHeight * .6 - r.top) / r.height, 0, 1);
      tl.style.setProperty('--p', p.toFixed(3));
      steps.forEach(function (s) { var sr = s.getBoundingClientRect(); s.classList.toggle('on', sr.top < innerHeight * .62); });
    }
    tlp(); addEventListener('scroll', tlp, { passive: true });
  }
})();
(function () {
  var bl = document.querySelector('[data-bl]'); if (!bl) return;
  var sec = document.getElementById('blind'), btns = sec.querySelectorAll('[data-b]'), n = sec.querySelector('[data-n]'), l = sec.querySelector('[data-l]');
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function count(to) {
    var from = parseInt(n.textContent, 10) || 0, t0 = null;
    if (reduce) { n.textContent = to; return; }
    requestAnimationFrame(function s(t) { if (!t0) t0 = t; var p = Math.min((t - t0) / 900, 1); n.textContent = Math.round(from + (to - from) * p); if (p < 1) requestAnimationFrame(s); });
  }
  new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { o.disconnect(); setTimeout(function () { bl.classList.add('go'); }, 500); } }, { threshold: .35 }).observe(bl);
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      var all = b.dataset.b === 'all';
      btns.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      bl.classList.add('go'); bl.classList.toggle('all', all);
      count(all ? 70 : 70); n.parentNode.classList.toggle('plus', all); l.textContent = all ? bl.dataset.all : bl.dataset.in;
    });
  });
})();
