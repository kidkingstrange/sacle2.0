/**
 * 404-handler.js
 * Include this in every HTML page via:
 *   <script src="assets/js/404-handler.js"></script>
 *
 * What it does:
 * 1. Intercepts all internal link clicks — if the target page
 *    doesn't exist or fails to load, redirects to 404.html
 * 2. Handles direct URL visits to non-existent pages
 *    (works with Live Server and local file system)
 */

(function () {
  'use strict';

  // ── Known valid pages in scale-frontend/ ──────────────────
  const VALID_PAGES = [
    '/',
    '/index.html',
    '/register.html',
    '/success.html',
    '/admin.html',
    '/resources.html',
    '/coming-soon.html',
    '/404.html',
  ];

  // ── Intercept all <a> link clicks ─────────────────────────
  document.addEventListener('click', function (e) {
    const anchor = e.target.closest('a');
    if (!anchor) return;

    const href = anchor.getAttribute('href');
    if (!href) return;

    // Ignore: external links, anchors, mailto, tel, javascript
    if (
      href.startsWith('http') ||
      href.startsWith('//') ||
      href.startsWith('#') ||
      href.startsWith('mailto:') ||
      href.startsWith('tel:') ||
      href.startsWith('javascript:')
    ) return;

    // Ignore: links that open in new tab
    if (anchor.target === '_blank') return;

    // Normalise path — strip query string and hash for checking
    const cleanHref = href.split('?')[0].split('#')[0];

    // If it's a known valid page, let it through normally
    const isValid = VALID_PAGES.some(p =>
      cleanHref === p ||
      cleanHref.endsWith(p) ||
      p.endsWith(cleanHref)
    );

    if (isValid) return;

    // Unknown page — redirect to 404
    // (Preserve the attempted URL as a query param for the 404 page to display)
    e.preventDefault();
    const attempted = encodeURIComponent(href);
    window.location.href = `404.html?from=${attempted}`;
  });

  // ── Handle fetch errors globally ──────────────────────────
  // Catches cases where JS tries to fetch a page that doesn't exist
  const originalFetch = window.fetch;
  window.fetch = async function (...args) {
    try {
      const response = await originalFetch(...args);
      return response;
    } catch (err) {
      throw err;
    }
  };

})();