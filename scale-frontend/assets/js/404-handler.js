/**
 * 404-handler.js
 * On a deployed site (Render), the server handles 404s automatically
 * via render.yaml. This file only adds a safety net for local development.
 */

(function () {
  'use strict';

  // Only run on local file system — not on deployed site
  const isLocal = (
    window.location.protocol === 'file:' ||
    window.location.hostname === 'localhost' ||
    window.location.hostname === '127.0.0.1'
  );

  if (!isLocal) return; // Do nothing on production — Render handles it

  // ── Known valid pages ──────────────────────────────────────
  const VALID_PAGES = [
    'index.html',
    'register.html',
    'success.html',
    'admin.html',
    'resources.html',
    'coming-soon.html',
    '404.html',
    '',
    '/',
  ];

  // ── Intercept all <a> link clicks (local only) ─────────────
  document.addEventListener('click', function (e) {
    const anchor = e.target.closest('a');
    if (!anchor) return;

    const href = anchor.getAttribute('href');
    if (!href) return;

    if (
      href.startsWith('http') ||
      href.startsWith('//') ||
      href.startsWith('#') ||
      href.startsWith('mailto:') ||
      href.startsWith('tel:') ||
      href.startsWith('javascript:')
    ) return;

    if (anchor.target === '_blank') return;

    const cleanHref = href.split('?')[0].split('#')[0];
    const filename  = cleanHref.split('/').pop() || '';

    const isValid = VALID_PAGES.some(p =>
      filename === p ||
      cleanHref === p ||
      cleanHref.endsWith(p)
    );

    if (isValid) return;

    e.preventDefault();
    window.location.href = '404.html?from=' + encodeURIComponent(href);
  });

})();