(function () {
  document.documentElement.classList.add('js');
  var header = document.querySelector('.header');
  function onScroll() { if (header) header.classList.toggle('scrolled', window.scrollY > 8); }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  var targets = document.querySelectorAll('.rv, .comparison');
  if (!('IntersectionObserver' in window)) { targets.forEach(function (el) { el.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.15 });
  targets.forEach(function (el) { io.observe(el); });

  document.querySelectorAll('[data-count]').forEach(function (el) {
    var raw = el.getAttribute('data-count'), target = parseFloat(raw.replace(',', '.'));
    var dec = (raw.split(/[.,]/)[1] || '').length, suffix = el.getAttribute('data-suffix') || '', done = false;
    var o = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting || done) return; done = true;
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { el.textContent = raw + suffix; return; }
      var t0 = null;
      (function step(t) {
        if (!t0) t0 = t;
        var p = Math.min((t - t0) / 1200, 1), v = target * (1 - Math.pow(1 - p, 3));
        el.textContent = v.toFixed(dec).replace('.', ',') + suffix;
        if (p < 1) requestAnimationFrame(step);
      })(performance.now());
      requestAnimationFrame(function s(t) { });
    }, { threshold: 0.6 });
    o.observe(el);
  });
})();
