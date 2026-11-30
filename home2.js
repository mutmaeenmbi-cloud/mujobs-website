(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var lang = document.documentElement.lang === 'de' ? 'de-DE' : 'en-GB';
  var fmt = function (n) { return n.toLocaleString(lang); };

  // scroll progress + sticky CTA
  var bar = document.querySelector('.pbar'), sticky = document.querySelector('.sticky');
  function onScroll() {
    var h = document.documentElement.scrollHeight - innerHeight;
    if (bar) bar.style.transform = 'scaleX(' + (h > 0 ? scrollY / h : 0) + ')';
    if (sticky) sticky.classList.toggle('show', scrollY > 700 && scrollY < h - 900);
  }
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // hero live counter cycles through the four search stages
  var rows = document.querySelectorAll('.live .row');
  if (rows.length) {
    var i = 0;
    var tick = function () { rows.forEach(function (r, k) { r.classList.toggle('on', k <= i); }); i = (i + 1) % (rows.length + 1); };
    tick(); if (!reduce) setInterval(tick, 1500); else rows.forEach(function (r) { r.classList.add('on'); });
  }

  // sector picker (tabs)
  var tabs = document.querySelectorAll('.tabs [role=tab]');
  tabs.forEach(function (tab, idx) {
    function select() {
      tabs.forEach(function (t) { t.setAttribute('aria-selected', 'false'); t.tabIndex = -1; });
      document.querySelectorAll('.panel').forEach(function (p) { p.classList.remove('on'); });
      tab.setAttribute('aria-selected', 'true'); tab.tabIndex = 0;
      document.getElementById(tab.getAttribute('aria-controls')).classList.add('on');
    }
    tab.addEventListener('click', select);
    tab.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (d) { var n = tabs[(idx + d + tabs.length) % tabs.length]; n.focus(); n.click(); e.preventDefault(); }
    });
  });

  // funnel of dots
  var fx = document.querySelector('.fx');
  if (fx) {
    var data = JSON.parse(fx.getAttribute('data-funnel'));
    var mode = 'inbound', stage = 0, auto = true, timer = null;
    var grid = fx.querySelector('.dots2'), list = fx.querySelector('.stages'), time = fx.querySelector('.ftime');
    var segBtns = fx.querySelectorAll('.seg button');
    function rank(total) { // deterministic shuffle so lit dots scatter
      var a = [], s = 7, k; for (k = 0; k < total; k++) a.push(k);
      for (k = total - 1; k > 0; k--) { s = (s * 9301 + 49297) % 233280; var j = Math.floor(s / 233280 * (k + 1)); var t = a[k]; a[k] = a[j]; a[j] = t; }
      var r = new Array(total); a.forEach(function (v, pos) { r[v] = pos; }); return r;
    }
    function build() {
      var st = data[mode].stages, total = st[0][0], big = total < 100;
      grid.className = 'dots2' + (big ? ' big' : '');
      grid.style.setProperty('--cols', big ? (innerWidth < 700 ? 6 : 10) : (innerWidth < 700 ? 24 : 43));
      var r = rank(total), html = '';
      for (var k = 0; k < total; k++) html += '<i data-r="' + r[k] + '" style="--d:' + Math.min(k * 1.2, 500) + 'ms"></i>';
      grid.innerHTML = html;
      list.innerHTML = st.map(function (s, k) {
        return '<li><button type="button" data-s="' + k + '"><b>' + fmt(s[0]) + '</b><span>' + s[1] + '</span></button></li>';
      }).join('');
      list.querySelectorAll('button').forEach(function (b) {
        b.addEventListener('click', function () { auto = false; clearInterval(timer); stage = +b.dataset.s; paint(); });
      });
      time.textContent = data[mode].time;
      paint();
    }
    function paint() {
      var st = data[mode].stages, c = st[stage][0], last = stage === st.length - 1;
      grid.querySelectorAll('i').forEach(function (d) {
        var on = +d.dataset.r < c; d.classList.toggle('lit', on); d.classList.toggle('hire', on && last);
      });
      list.querySelectorAll('button').forEach(function (b, k) { b.setAttribute('aria-current', k === stage ? 'true' : 'false'); });
    }
    function play() {
      clearInterval(timer);
      if (reduce) return;
      timer = setInterval(function () { if (!auto) return; stage = (stage + 1) % data[mode].stages.length; paint(); }, 1800);
    }
    segBtns.forEach(function (b) {
      b.addEventListener('click', function () {
        segBtns.forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true'); mode = b.dataset.m; stage = 0; auto = true; build(); play();
      });
    });
    build();
    new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { play(); o.disconnect(); } }, { threshold: .3 }).observe(fx);
  }

  // method line
  var mx = document.querySelector('.mx');
  if (mx) new IntersectionObserver(function (es, o) {
    if (es[0].isIntersecting) { mx.classList.add('in'); mx.querySelector('ol').style.setProperty('--p', 1); o.disconnect(); }
  }, { threshold: .35 }).observe(mx);

  // carousel arrows
  var rail = document.querySelector('.rail');
  document.querySelectorAll('.arrows button').forEach(function (b) {
    b.addEventListener('click', function () { rail.scrollBy({ left: (b.dataset.d === 'next' ? 1 : -1) * 400, behavior: reduce ? 'auto' : 'smooth' }); });
  });

  // request form -> prefilled email
  var rf = document.getElementById('rolefill');
  if (rf) rf.addEventListener('submit', function (e) {
    e.preventDefault();
    var v = rf.querySelector('input').value.trim();
    location.href = 'mailto:mujtaba@mujobs.de?subject=' + encodeURIComponent((rf.dataset.subject || 'Search') + (v ? ': ' + v : '')) +
      '&body=' + encodeURIComponent(rf.dataset.body + (v ? '\n\n' + v : ''));
  });
})();
