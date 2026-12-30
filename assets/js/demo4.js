/* &together Demo 4 — Interactive carousels, expanders, and click-to-load YouTube-nocookie modal.
   Clean progressive enhancement: without JS, all cards and expander diagrams remain visible and links work directly. */
(function () {
  var root = document.documentElement;
  root.classList.add('d4-js');

  /* ---------- 1. Testimonials 3-up carousel (Home) ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('[data-d4-tcar]'), function (car) {
    var track = car.querySelector('.d4-tcar-track');
    var cards = Array.prototype.slice.call(car.querySelectorAll('.d4-tcard'));
    var prev = car.querySelector('[data-d4-prev]');
    var next = car.querySelector('[data-d4-next]');
    var dotsWrap = car.querySelector('.d4-car-dots');
    var live = car.querySelector('[data-d4-live]');
    if (!track || !cards.length) return;

    var index = 0;

    function perView() {
      if (window.matchMedia('(max-width: 767px)').matches) return 1;
      if (window.matchMedia('(max-width: 1023px)').matches) return 2;
      return 3;
    }

    function maxIndex() {
      return Math.max(0, cards.length - perView());
    }

    function buildDots() {
      if (!dotsWrap) return;
      var count = maxIndex() + 1;
      dotsWrap.innerHTML = '';
      for (var i = 0; i < count; i++) {
        (function (pos) {
          var b = document.createElement('button');
          b.type = 'button';
          b.className = 'd4-car-dot';
          b.setAttribute('role', 'tab');
          b.setAttribute('aria-label', 'Show testimonials starting at ' + (pos + 1));
          b.addEventListener('click', function () {
            index = pos;
            render(true);
          });
          dotsWrap.appendChild(b);
        })(i);
      }
    }

    function render(announce) {
      var n = perView();
      var max = maxIndex();
      if (index > max) index = max;
      if (index < 0) index = 0;
      var gap = parseFloat(getComputedStyle(track).columnGap || getComputedStyle(track).gap) || 24;
      var w = cards[0].getBoundingClientRect().width;
      track.style.transform = 'translateX(' + (-(index * (w + gap))) + 'px)';
      if (prev) prev.disabled = index === 0;
      if (next) next.disabled = index >= max;
      if (dotsWrap) {
        Array.prototype.forEach.call(dotsWrap.querySelectorAll('.d4-car-dot'), function (d, i) {
          var on = i === index;
          d.classList.toggle('is-active', on);
          d.setAttribute('aria-selected', on ? 'true' : 'false');
        });
      }
      var maxVisH = 0;
      cards.forEach(function (c, i) {
        var visible = i >= index && i < index + n;
        c.setAttribute('aria-hidden', visible ? 'false' : 'true');
        if (visible) maxVisH = Math.max(maxVisH, c.offsetHeight);
      });
      var vp = car.querySelector('.d4-car-vp');
      if (vp && maxVisH > 0) vp.style.height = (maxVisH + 6) + 'px';
      if (announce && live) {
        live.textContent = 'Showing reviews ' + (index + 1) + ' to ' + Math.min(cards.length, index + n) + ' of ' + cards.length;
      }
    }

    if (prev) prev.addEventListener('click', function () { index = Math.max(0, index - 1); render(true); });
    if (next) next.addEventListener('click', function () { index = Math.min(maxIndex(), index + 1); render(true); });
    car.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { index = Math.max(0, index - 1); render(true); }
      if (e.key === 'ArrowRight') { index = Math.min(maxIndex(), index + 1); render(true); }
    });

    var lastPV = perView();
    buildDots();
    render(false);
    window.addEventListener('resize', function () {
      var pv = perView();
      if (pv !== lastPV) { lastPV = pv; buildDots(); }
      render(false);
    });
  });

  /* ---------- 2. 4-up compact carousels (Our Approach videos & Our Team media) ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('[data-d4-car4]'), function (car) {
    var track = car.querySelector('.d4-car4-track');
    var items = Array.prototype.slice.call(car.querySelectorAll('.d4-car4-item'));
    var prev = car.querySelector('[data-d4-prev]');
    var next = car.querySelector('[data-d4-next]');
    var fill = car.querySelector('.d4-prog-fill');
    var countEl = car.querySelector('.d4-car4-count');
    if (!track || !items.length) return;

    var index = 0;

    function perView() {
      if (window.matchMedia('(max-width: 767px)').matches) return 1;
      if (window.matchMedia('(max-width: 1023px)').matches) return 2;
      return 4;
    }

    function maxIndex() {
      return Math.max(0, items.length - perView());
    }

    function render() {
      var n = perView();
      var max = maxIndex();
      if (index > max) index = max;
      if (index < 0) index = 0;
      var gap = parseFloat(getComputedStyle(track).columnGap || getComputedStyle(track).gap) || 20;
      var w = items[0].getBoundingClientRect().width;
      track.style.transform = 'translateX(' + (-(index * (w + gap))) + 'px)';
      var first = index + 1;
      var last = Math.min(items.length, index + n);
      if (countEl) countEl.textContent = first + '–' + last + ' of ' + items.length;
      if (fill) {
        var pct = Math.min(100, (last / items.length) * 100);
        fill.style.width = pct + '%';
      }
      if (prev) prev.disabled = index === 0;
      if (next) next.disabled = index >= max;
      items.forEach(function (it, i) {
        var visible = i >= index && i < index + n;
        it.setAttribute('aria-hidden', visible ? 'false' : 'true');
        Array.prototype.forEach.call(it.querySelectorAll('a, button'), function (el) {
          el.tabIndex = visible ? 0 : -1;
        });
      });
    }

    if (prev) prev.addEventListener('click', function () { index = Math.max(0, index - 1); render(); });
    if (next) next.addEventListener('click', function () { index = Math.min(maxIndex(), index + 1); render(); });
    car.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { index = Math.max(0, index - 1); render(); }
      if (e.key === 'ArrowRight') { index = Math.min(maxIndex(), index + 1); render(); }
    });
    window.addEventListener('resize', render);
    render();
  });

  /* ---------- 3. Interactive Expanders (Our Approach &plan) ---------- */
  var expBtns = Array.prototype.slice.call(document.querySelectorAll('[data-d4-exp-btn]'));
  expBtns.forEach(function (btn) {
    var targetId = btn.getAttribute('aria-controls');
    var panel = targetId ? document.getElementById(targetId) : null;
    if (!panel) return;
    // Collapse on JS init (visible by default for no-JS fallback)
    panel.hidden = true;
    btn.setAttribute('aria-expanded', 'false');

    function setOpen(open) {
      panel.hidden = !open;
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      var ic = btn.querySelector('.d4-exp-icon');
      if (ic) ic.textContent = open ? '−' : '+';
    }

    btn.addEventListener('click', function () {
      var isOpen = btn.getAttribute('aria-expanded') === 'true';
      setOpen(!isOpen);
    });

    var closeBtn = panel.querySelector('[data-d4-exp-close]');
    if (closeBtn) {
      closeBtn.addEventListener('click', function () {
        setOpen(false);
        btn.focus();
      });
    }
  });

  /* ---------- 4. Click-to-load youtube-nocookie modal ---------- */
  var ytCards = Array.prototype.slice.call(document.querySelectorAll('[data-d4-yt]'));
  if (ytCards.length) {
    var modal = null;
    var lastFocus = null;

        /* T-086: keep Tab focus inside the open video pop-up */
    function trapFocus(e) {
      if (e.key !== 'Tab' || !modal || modal.hidden) return;
      var f = Array.prototype.slice.call(modal.querySelectorAll('a[href], button:not([disabled]), iframe:not([tabindex="-1"]), [tabindex]:not([tabindex="-1"])'));
      if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (!modal.contains(document.activeElement)) { e.preventDefault(); first.focus(); }
      else if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }

    function ensureModal() {
      if (modal) return modal;
      modal = document.createElement('div');
      modal.className = 'd4-modal';
      modal.hidden = true;
      modal.setAttribute('role', 'dialog');
      modal.setAttribute('aria-modal', 'true');
      modal.setAttribute('aria-label', 'Video player');
      modal.innerHTML = '<div class="d4-modal-box"><button type="button" class="d4-modal-close" aria-label="Close video">×</button></div><p class="d4-modal-cap"></p>';
      document.body.appendChild(modal);
      modal.addEventListener('click', function (e) { if (e.target === modal) closeModal(); });
      modal.querySelector('.d4-modal-close').addEventListener('click', closeModal);
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && modal && !modal.hidden) closeModal(); trapFocus(e); });
      return modal;
    }

    function openModal(card) {
      var m = ensureModal();
      var box = m.querySelector('.d4-modal-box');
      var id = card.getAttribute('data-d4-yt');
      var title = card.getAttribute('data-d4-yt-title') || 'Video';
      var old = box.querySelector('iframe');
      if (old) old.remove();
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0&playsinline=1';
      f.title = title;
      f.setAttribute('allow', 'autoplay; encrypted-media; picture-in-picture; fullscreen');
      f.setAttribute('allowfullscreen', '');
      f.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
      f.setAttribute('tabindex', '-1'); /* T-086: Esc keeps working; Tab stays on the Close button */
      box.appendChild(f);
      m.querySelector('.d4-modal-cap').textContent = title;
      lastFocus = card;
      m.hidden = false;
      document.documentElement.style.overflow = 'hidden';
      m.querySelector('.d4-modal-close').focus();
    }

    function closeModal() {
      if (!modal) return;
      var f = modal.querySelector('iframe');
      if (f) f.remove();
      modal.hidden = true;
      document.documentElement.style.overflow = '';
      if (lastFocus) lastFocus.focus({ preventScroll: true });
    }

    ytCards.forEach(function (card) {
      card.addEventListener('click', function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button === 1) return;
        e.preventDefault();
        openModal(card);
      });
    });
  }
})();
