/* &together Demo3 T-173: /insights/videos/ #latest 4x2 YouTube grid.
   Opens each .vy42 card's thumbnail button (.yt-thumb-btn, T-174) in the lite modal (classes from youtube-strip.css).
   No YouTube requests until a thumbnail is clicked. The card title is a plain link to the video's own page.
   Standalone: #latest has no data-yt-strip, so youtube-16x9.js never turns it into a carousel. */
(function () {
  'use strict';
  var btns = document.querySelectorAll('.vy42 .yt-thumb-btn[data-yt]');
  if (!btns.length) return;
  var modal = null, lastFocus = null, prevOverflow = '';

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
    modal.className = 'yt-modal';
    modal.hidden = true;
    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.innerHTML = '<div class="yt-modal-box is-wide"><button type="button" class="yt-modal-close" aria-label="Close video">×</button></div><p class="yt-modal-cap"></p>';
    document.body.appendChild(modal);
    modal.addEventListener('click', function (e) { if (e.target === modal) closeModal(); });
    modal.querySelector('.yt-modal-close').addEventListener('click', closeModal);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !modal.hidden) closeModal(); trapFocus(e); });
    return modal;
  }

  function openModal(btn) {
    var id = btn.getAttribute('data-yt'), title = btn.getAttribute('data-yt-title') || 'YouTube video';
    var m = ensureModal(), box = m.querySelector('.yt-modal-box');
    var old = box.querySelector('iframe'); if (old) old.remove();
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0&playsinline=1';
    f.title = title;
    f.setAttribute('allow', 'autoplay; encrypted-media; picture-in-picture; fullscreen');
    f.setAttribute('allowfullscreen', '');
    f.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
      f.setAttribute('tabindex', '-1'); /* T-086: Esc keeps working; Tab stays on the Close button */
    box.appendChild(f);
    m.setAttribute('aria-label', title);
    m.querySelector('.yt-modal-cap').textContent = title;
    lastFocus = btn;
    prevOverflow = document.documentElement.style.overflow;
    document.documentElement.style.overflow = 'hidden';
    m.hidden = false;
    m.querySelector('.yt-modal-close').focus();
  }

  function closeModal() {
    if (!modal || modal.hidden) return;
    var f = modal.querySelector('iframe'); if (f) f.remove();
    modal.hidden = true;
    document.documentElement.style.overflow = prevOverflow;
    if (lastFocus) { lastFocus.focus(); lastFocus = null; }
  }

  Array.prototype.forEach.call(btns, function (btn) {
    btn.addEventListener('click', function (e) { e.preventDefault(); openModal(btn); });
  });
})();
