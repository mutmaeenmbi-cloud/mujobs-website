/* Shared behaviour for every page. Everything degrades gracefully without JS. */
(function () {
  var doc = document.documentElement;
  var de = doc.lang === 'de';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  doc.classList.add('js');

  // scroll progress bar + floating CTA (only when the page has a contact section)
  var bar = document.createElement('div'); bar.className = 'pbar'; bar.setAttribute('aria-hidden', 'true'); document.body.appendChild(bar);
  var target = document.getElementById('kontakt');
  var sticky = null;
  if (target) {
    sticky = document.createElement('a'); sticky.className = 'sticky'; sticky.href = '#kontakt';
    sticky.innerHTML = (de ? 'Besetzung besprechen' : 'Discuss a hire') + ' <span aria-hidden="true">→</span>';
    document.body.appendChild(sticky);
  }
  function onScroll() {
    var h = doc.scrollHeight - innerHeight;
    bar.style.transform = 'scaleX(' + (h > 0 ? Math.min(scrollY / h, 1) : 0) + ')';
    if (sticky) {
      var r = target.getBoundingClientRect();
      sticky.classList.toggle('show', scrollY > 600 && r.top > innerHeight * 0.6);
    }
    var hd = document.querySelector('.header'); if (hd) hd.classList.toggle('scrolled', scrollY > 8);
  }
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // reveal on scroll
  var rv = document.querySelectorAll('.rv, .cmp, .comparison');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: 0.12 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  // spotlight hover on cards
  if (fine && !reduce) {
    document.addEventListener('pointermove', function (e) {
      var c = e.target.closest && e.target.closest('.spot');
      if (!c) return;
      var r = c.getBoundingClientRect();
      c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }

  // hero parallax
  var par = document.querySelectorAll('[data-par]');
  if (par.length && fine && !reduce) {
    addEventListener('pointermove', function (e) {
      var x = e.clientX / innerWidth - .5, y = e.clientY / innerHeight - .5;
      par.forEach(function (el) { var d = parseFloat(el.getAttribute('data-par')); el.style.transform = 'translate(' + (x * d) + 'px,' + (y * d) + 'px)'; });
    }, { passive: true });
  }

  // headline word reveal
  if (!reduce) document.querySelectorAll('[data-words]').forEach(function (h) {
    var n = 0;
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (c) {
        if (c.nodeType === 3) {
          var frag = document.createDocumentFragment();
          c.textContent.split(/(\s+)/).forEach(function (w) {
            if (!w) return;
            if (/^\s+$/.test(w)) { frag.appendChild(document.createTextNode(w)); return; }
            var s = document.createElement('span'); s.className = 'wd'; s.style.setProperty('--w', n++); s.textContent = w; frag.appendChild(s);
          });
          node.replaceChild(frag, c);
        } else if (c.nodeType === 1) walk(c);
      });
    })(h);
  });

  // count-up numbers
  document.querySelectorAll('[data-count]').forEach(function (el) {
    var raw = el.getAttribute('data-count'), val = parseFloat(raw.replace(',', '.'));
    var dec = (raw.split(/[.,]/)[1] || '').length, suf = el.getAttribute('data-suffix') || '', done = false;
    new IntersectionObserver(function (es, o) {
      if (!es[0].isIntersecting || done) return; done = true; o.disconnect();
      if (reduce) { el.textContent = (de ? raw : raw.replace(',', '.')) + suf; return; }
      var t0 = null;
      requestAnimationFrame(function step(t) {
        if (!t0) t0 = t;
        var p = Math.min((t - t0) / 1200, 1), v = val * (1 - Math.pow(1 - p, 3));
        el.textContent = (de ? v.toFixed(dec).replace('.', ',') : v.toFixed(dec)) + suf;
        if (p < 1) requestAnimationFrame(step);
      });
    }, { threshold: .6 }).observe(el);
  });

  // filter bars: <div data-filterbar> buttons[data-f] filter [data-sector] items
  document.querySelectorAll('[data-filterbar]').forEach(function (bar) {
    var items = document.querySelectorAll('[data-sector]'), btns = bar.querySelectorAll('button'), count = document.querySelector('[data-count-out]');
    function pick(v) {
      btns.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.f === v)); });
      var n = 0; items.forEach(function (it) { var show = v === 'all' || it.dataset.sector === v; it.hidden = !show; if (show) n++; });
      if (count) count.textContent = n + ' ' + (de ? (n === 1 ? 'Projekt' : 'Projekte') : (n === 1 ? 'project' : 'projects'));
    }
    btns.forEach(function (b) { b.addEventListener('click', function () { pick(b.dataset.f); }); });
    pick('all');
  });

  // generic tabs: [data-jtabs] with [role=tab][aria-controls] and .tp panels
  document.querySelectorAll('[data-jtabs]').forEach(function (root) {
    var tabs = root.querySelectorAll('[role=tab]');
    tabs.forEach(function (tab, i) {
      function sel() {
        tabs.forEach(function (t) { t.setAttribute('aria-selected', 'false'); t.tabIndex = -1; });
        root.querySelectorAll('.tp').forEach(function (p) { p.classList.remove('on'); });
        tab.setAttribute('aria-selected', 'true'); tab.tabIndex = 0;
        root.querySelector('#' + tab.getAttribute('aria-controls')).classList.add('on');
      }
      tab.addEventListener('click', sel);
      tab.addEventListener('keydown', function (e) {
        var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (d) { var n = tabs[(i + d + tabs.length) % tabs.length]; n.focus(); n.click(); e.preventDefault(); }
      });
    });
  });

  // checklist with progress
  document.querySelectorAll('[data-checks]').forEach(function (box) {
    var inputs = box.querySelectorAll('input[type=checkbox]'), out = box.querySelector('[data-prog]'), fill = box.querySelector('[data-fill]');
    function up() {
      var n = 0; inputs.forEach(function (i) { if (i.checked) n++; });
      if (out) out.textContent = n + ' / ' + inputs.length;
      if (fill) fill.style.transform = 'scaleX(' + (n / inputs.length) + ')';
      box.classList.toggle('done', n === inputs.length);
    }
    inputs.forEach(function (i) { i.addEventListener('change', up); }); up();
  });

  // carousels: section[data-railwrap] .rail with .arrows buttons
  document.querySelectorAll('[data-railwrap]').forEach(function (w) {
    var rail = w.querySelector('.rail');
    w.querySelectorAll('.arrows button').forEach(function (b) {
      b.addEventListener('click', function () { rail.scrollBy({ left: (b.dataset.d === 'next' ? 1 : -1) * 400, behavior: reduce ? 'auto' : 'smooth' }); });
    });
  });

  // request form -> prefilled email
  document.querySelectorAll('form.rf').forEach(function (rf) {
    rf.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = rf.querySelector('input').value.trim();
      location.href = 'mailto:mujtaba@mujobs.de?subject=' + encodeURIComponent((rf.dataset.subject || 'Search') + (v ? ': ' + v : '')) +
        '&body=' + encodeURIComponent(rf.dataset.body + (v ? '\n\n' + v : ''));
    });
  });
})();

/* ---- polish layer ---- */
(function () {
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  var de = document.documentElement.lang === 'de';
  // stagger reveals inside grids
  document.querySelectorAll('.cgrid,.kband,.evg,.ms,.stages,.bento,.roles').forEach(function (g) {
    Array.prototype.forEach.call(g.children, function (c, i) { c.style.setProperty('--i', i % 6); });
  });
  // marquee band before the final CTA
  var fin = document.querySelector('.fin');
  if (fin) {
    var w = de ? ['Immobilien', 'Technologie', 'Marketing & Kreativ', 'Vertrieb', 'Finanzen', 'Pharma & Healthcare', 'Executive Support'] : ['Real estate', 'Technology', 'Marketing & creative', 'Sales', 'Finance', 'Pharma & healthcare', 'Executive support'];
    var h = ''; for (var k = 0; k < 2; k++) w.forEach(function (x) { h += '<span>' + x + '</span>'; });
    var m = document.createElement('div'); m.className = 'mq'; m.setAttribute('aria-hidden', 'true'); m.innerHTML = '<div>' + h + '</div>';
    fin.parentNode.insertBefore(m, fin);
  }
  if (!fine || reduce) return;
  // cursor glow
  var g = document.createElement('div'); g.className = 'glow'; document.body.appendChild(g);
  addEventListener('pointermove', function (e) { g.style.opacity = 1; g.style.transform = 'translate(' + e.clientX + 'px,' + e.clientY + 'px)'; }, { passive: true });
  document.addEventListener('mouseleave', function () { g.style.opacity = 0; });
  // card tilt
  document.addEventListener('pointermove', function (e) {
    var c = e.target.closest && e.target.closest('.cc,.kt,.evg>div,.relart');
    if (!c) return;
    var r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
    c.style.transition = 'transform .12s ease-out';
    c.style.transform = 'perspective(900px) rotateX(' + (-y * 5) + 'deg) rotateY(' + (x * 6) + 'deg) translateY(-4px)';
  }, { passive: true });
  document.addEventListener('pointerout', function (e) {
    var c = e.target.closest && e.target.closest('.cc,.kt,.evg>div,.relart');
    if (c && !c.contains(e.relatedTarget)) { c.style.transition = 'transform .5s cubic-bezier(.2,.8,.2,1)'; c.style.transform = ''; }
  });
  // magnetic buttons
  document.querySelectorAll('.button').forEach(function (b) {
    b.addEventListener('pointermove', function (e) { var r = b.getBoundingClientRect(); b.style.transform = 'translate(' + ((e.clientX - r.left - r.width / 2) * .18) + 'px,' + ((e.clientY - r.top - r.height / 2) * .28) + 'px)'; });
    b.addEventListener('pointerleave', function () { b.style.transform = ''; });
  });
})();
