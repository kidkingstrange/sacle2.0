
// (function () {
//   "use strict";

//   /**
//    * Apply .scrolled class to the body as the page is scrolled down
//    */
//   function toggleScrolled() {
//     const selectBody = document.querySelector('body');
//     const selectHeader = document.querySelector('#header');
//     if (!selectHeader) return;
//     if (
//       !selectHeader.classList.contains('scroll-up-sticky') &&
//       !selectHeader.classList.contains('sticky-top') &&
//       !selectHeader.classList.contains('fixed-top')
//     ) return;
//     window.scrollY > 100
//       ? selectBody.classList.add('scrolled')
//       : selectBody.classList.remove('scrolled');
//   }

//   document.addEventListener('scroll', toggleScrolled);
//   window.addEventListener('load', toggleScrolled);

//   /**
//    * Mobile nav toggle
//    */
//   const mobileNavToggleBtn = document.querySelector('.mobile-nav-toggle');

//   function mobileNavToggle() {
//     document.querySelector('body').classList.toggle('mobile-nav-active');
//     mobileNavToggleBtn.classList.toggle('bi-list');
//     mobileNavToggleBtn.classList.toggle('bi-x');
//   }

//   if (mobileNavToggleBtn) {
//     mobileNavToggleBtn.addEventListener('click', mobileNavToggle);
//   }

//   /**
//    * Hide mobile nav on same-page/hash links
//    */
//   document.querySelectorAll('#navmenu a').forEach(navmenu => {
//     navmenu.addEventListener('click', () => {
//       if (document.querySelector('.mobile-nav-active')) {
//         mobileNavToggle();
//       }
//     });
//   });

//   /**
//    * Toggle mobile nav dropdowns
//    */
//   document.querySelectorAll('.navmenu .toggle-dropdown').forEach(navmenu => {
//     navmenu.addEventListener('click', function (e) {
//       e.preventDefault();
//       this.parentNode.classList.toggle('active');
//       this.parentNode.nextElementSibling.classList.toggle('dropdown-active');
//       e.stopImmediatePropagation();
//     });
//   });

//   /**
//    * Scroll top button
//    */
//   let scrollTop = document.querySelector('.scroll-top');

//   function toggleScrollTop() {
//     if (scrollTop) {
//       window.scrollY > 100
//         ? scrollTop.classList.add('active')
//         : scrollTop.classList.remove('active');
//     }
//   }

//   if (scrollTop) {
//     scrollTop.addEventListener('click', (e) => {
//       e.preventDefault();
//       window.scrollTo({ top: 0, behavior: 'smooth' });
//     });
//   }

//   window.addEventListener('load', toggleScrollTop);
//   document.addEventListener('scroll', toggleScrollTop);

//   /**
//    * AOS (Animate On Scroll) init
//    */
//   function aosInit() {
//     AOS.init({
//       duration: 600,
//       easing: 'ease-in-out',
//       once: true,
//       mirror: false
//     });
//   }
//   window.addEventListener('load', aosInit);

//   /**
//    * PureCounter init
//    */
//   new PureCounter();

//   /**
//    * FAQ accordion toggle
//    * Works with both the original .faq-item h3 pattern and .faq-toggle
//    */
//   document.querySelectorAll('.faq-item h3, .faq-item .faq-toggle').forEach((faqItem) => {
//     faqItem.addEventListener('click', () => {
//       faqItem.parentNode.classList.toggle('faq-active');
//     });
//   });

//   /**
//    * Swiper sliders init
//    */
//   function initSwiper() {
//     document.querySelectorAll(".init-swiper").forEach(function (swiperElement) {
//       let config = JSON.parse(
//         swiperElement.querySelector(".swiper-config").innerHTML.trim()
//       );
//       if (swiperElement.classList.contains("swiper-tab")) {
//         initSwiperWithCustomPagination(swiperElement, config);
//       } else {
//         new Swiper(swiperElement, config);
//       }
//     });
//   }
//   window.addEventListener("load", initSwiper);

//   /**
//    * Correct scrolling position upon page load for URLs containing hash links
//    */
//   window.addEventListener('load', function () {
//     if (window.location.hash) {
//       const target = document.querySelector(window.location.hash);
//       if (target) {
//         setTimeout(() => {
//           let scrollMarginTop = getComputedStyle(target).scrollMarginTop;
//           window.scrollTo({
//             top: target.offsetTop - parseInt(scrollMarginTop),
//             behavior: 'smooth'
//           });
//         }, 100);
//       }
//     }
//   });

//   /**
//    * Navmenu Scrollspy
//    */
//   let navmenulinks = document.querySelectorAll('.navmenu a');

//   function navmenuScrollspy() {
//     navmenulinks.forEach(navmenulink => {
//       if (!navmenulink.hash) return;
//       let section = document.querySelector(navmenulink.hash);
//       if (!section) return;
//       let position = window.scrollY + 200;
//       if (position >= section.offsetTop && position <= section.offsetTop + section.offsetHeight) {
//         document.querySelectorAll('.navmenu a.active').forEach(link => link.classList.remove('active'));
//         navmenulink.classList.add('active');
//       } else {
//         navmenulink.classList.remove('active');
//       }
//     });
//   }

//   window.addEventListener('load', navmenuScrollspy);
//   document.addEventListener('scroll', navmenuScrollspy);

// })();

(function () {
  "use strict";

  /**
   * Apply .scrolled class to the body as the page is scrolled down
   */
  function toggleScrolled() {
    const selectBody = document.querySelector('body');
    const selectHeader = document.querySelector('#header');
    if (!selectHeader) return;
    if (
      !selectHeader.classList.contains('scroll-up-sticky') &&
      !selectHeader.classList.contains('sticky-top') &&
      !selectHeader.classList.contains('fixed-top')
    ) return;
    window.scrollY > 100
      ? selectBody.classList.add('scrolled')
      : selectBody.classList.remove('scrolled');
  }

  document.addEventListener('scroll', toggleScrolled);
  window.addEventListener('load', toggleScrolled);

  /**
   * Mobile nav toggle
   */
  const mobileNavToggleBtn = document.querySelector('.mobile-nav-toggle');

  function mobileNavToggle() {
    document.querySelector('body').classList.toggle('mobile-nav-active');
    mobileNavToggleBtn.classList.toggle('bi-list');
    mobileNavToggleBtn.classList.toggle('bi-x');
  }

  if (mobileNavToggleBtn) {
    mobileNavToggleBtn.addEventListener('click', mobileNavToggle);
  }

  /**
   * Hide mobile nav on same-page/hash links
   */
  document.querySelectorAll('#navmenu a').forEach(navmenu => {
    navmenu.addEventListener('click', () => {
      if (document.querySelector('.mobile-nav-active')) {
        mobileNavToggle();
      }
    });
  });

  /**
   * Toggle mobile nav dropdowns
   */
  document.querySelectorAll('.navmenu .toggle-dropdown').forEach(navmenu => {
    navmenu.addEventListener('click', function (e) {
      e.preventDefault();
      this.parentNode.classList.toggle('active');
      this.parentNode.nextElementSibling.classList.toggle('dropdown-active');
      e.stopImmediatePropagation();
    });
  });

  /**
   * Scroll top button
   */
  let scrollTop = document.querySelector('.scroll-top');

  function toggleScrollTop() {
    if (scrollTop) {
      window.scrollY > 100
        ? scrollTop.classList.add('active')
        : scrollTop.classList.remove('active');
    }
  }

  if (scrollTop) {
    scrollTop.addEventListener('click', (e) => {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  window.addEventListener('load', toggleScrollTop);
  document.addEventListener('scroll', toggleScrollTop);

  /**
   * AOS (Animate On Scroll) init
   */
  function aosInit() {
    AOS.init({
      duration: 600,
      easing: 'ease-in-out',
      once: true,
      mirror: false
    });
  }
  window.addEventListener('load', aosInit);

  /**
   * PureCounter init
   */
  new PureCounter();

  /**
   * FAQ accordion toggle
   * Works with both the original .faq-item h3 pattern and .faq-toggle
   */
  document.querySelectorAll('.faq-item h3, .faq-item .faq-toggle').forEach((faqItem) => {
    faqItem.addEventListener('click', () => {
      faqItem.parentNode.classList.toggle('faq-active');
    });
  });

  /**
   * Swiper sliders init
   */
  function initSwiper() {
    document.querySelectorAll(".init-swiper").forEach(function (swiperElement) {
      let config = JSON.parse(
        swiperElement.querySelector(".swiper-config").innerHTML.trim()
      );
      if (swiperElement.classList.contains("swiper-tab")) {
        initSwiperWithCustomPagination(swiperElement, config);
      } else {
        new Swiper(swiperElement, config);
      }
    });
  }
  window.addEventListener("load", initSwiper);

  /**
   * Correct scrolling position upon page load for URLs containing hash links
   */
  window.addEventListener('load', function () {
    if (window.location.hash) {
      const target = document.querySelector(window.location.hash);
      if (target) {
        setTimeout(() => {
          let scrollMarginTop = getComputedStyle(target).scrollMarginTop;
          window.scrollTo({
            top: target.offsetTop - parseInt(scrollMarginTop),
            behavior: 'smooth'
          });
        }, 100);
      }
    }
  });

  /**
   * Navmenu Scrollspy
   */
  let navmenulinks = document.querySelectorAll('.navmenu a');

  function navmenuScrollspy() {
    navmenulinks.forEach(navmenulink => {
      if (!navmenulink.hash) return;
      let section = document.querySelector(navmenulink.hash);
      if (!section) return;
      let position = window.scrollY + 200;
      if (position >= section.offsetTop && position <= section.offsetTop + section.offsetHeight) {
        document.querySelectorAll('.navmenu a.active').forEach(link => link.classList.remove('active'));
        navmenulink.classList.add('active');
      } else {
        navmenulink.classList.remove('active');
      }
    });
  }

  window.addEventListener('load', navmenuScrollspy);
  document.addEventListener('scroll', navmenuScrollspy);

})();

/* ================================================================
   SCALE CONFERENCE — ANIMATION ENHANCEMENTS
   Layers on top of AOS. No external deps beyond what's already loaded.
================================================================ */
(function () {
  'use strict';

  /* ── 1. SCROLL PROGRESS BAR ─────────────────────────────────── */
  const progressBar = document.createElement('div');
  progressBar.id = 'sc-progress';
  Object.assign(progressBar.style, {
    position:   'fixed',
    top:        '0',
    left:       '0',
    height:     '3px',
    width:      '0%',
    background: 'linear-gradient(90deg,#7b2fff,#ff6b1a)',
    zIndex:     '99999',
    transition: 'width 0.1s linear',
    pointerEvents: 'none',
  });
  document.body.appendChild(progressBar);

  document.addEventListener('scroll', () => {
    const docH  = document.documentElement.scrollHeight - window.innerHeight;
    const pct   = docH > 0 ? (window.scrollY / docH) * 100 : 0;
    progressBar.style.width = pct + '%';
  });

  /* ── 2. HERO TYPING EFFECT ──────────────────────────────────── */
  // Cycles through rotating sub-taglines beneath the headline
  const rotatingPhrases = [
    'Systems & Operations',
    'Mindset & Clarity',
    'The Offer & Money',
    'Acquisition & Growth',
    'People & Leadership',
    'Legacy & Vision',
  ];

  function insertTypingTarget() {
    const heroTag = document.querySelector('.hero-badge');
    if (!heroTag) return;
    // Insert after the badge pill
    const wrap = document.createElement('div');
    wrap.id = 'sc-typing-wrap';
    Object.assign(wrap.style, {
      display:    'flex',
      alignItems: 'center',
      gap:        '8px',
      marginTop:  '10px',
      fontFamily: "'Montserrat', sans-serif",
      fontSize:   '0.82rem',
      color:      'rgba(255,255,255,0.55)',
      letterSpacing: '0.5px',
      minHeight:  '1.4em',
    });
    wrap.innerHTML = '<span style="color:#ff6b1a">▸</span> Diagnosing: <span id="sc-typed" style="color:#fff;font-weight:600;border-right:2px solid #ff6b1a;padding-right:3px;"></span>';
    const badgeWrap = heroTag.closest('.hero-tag') || heroTag.parentNode;
    badgeWrap.insertAdjacentElement('afterend', wrap);
    runTyping(document.getElementById('sc-typed'), rotatingPhrases);
  }

  function runTyping(el, phrases) {
    if (!el) return;
    let pi = 0, ci = 0, deleting = false;
    const SPEED_TYPE = 55, SPEED_DEL = 28, PAUSE = 1800;

    function tick() {
      const phrase = phrases[pi % phrases.length];
      if (!deleting) {
        el.textContent = phrase.slice(0, ++ci);
        if (ci >= phrase.length) {
          deleting = true;
          setTimeout(tick, PAUSE);
          return;
        }
      } else {
        el.textContent = phrase.slice(0, --ci);
        if (ci <= 0) {
          deleting = false;
          pi++;
        }
      }
      setTimeout(tick, deleting ? SPEED_DEL : SPEED_TYPE);
    }
    setTimeout(tick, 800);
  }

  /* ── 3. HERO STAT CARDS — COUNTER ANIMATION ON SCROLL ──────── */
  function animateCounter(el) {
    if (el.dataset.animated) return;
    el.dataset.animated = '1';
    const raw  = el.textContent.trim();
    const suffix = raw.replace(/[\d.]/g, '');           // e.g. 'K+', '%', ''
    const num    = parseFloat(raw.replace(/[^\d.]/g, ''));
    if (isNaN(num)) return;
    const dur    = 1400;
    const start  = performance.now();
    function step(now) {
      const p   = Math.min((now - start) / dur, 1);
      const val = num * (1 - Math.pow(1 - p, 3));      // ease-out cubic
      el.textContent = (num % 1 === 0 ? Math.round(val) : val.toFixed(1)) + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  function observeCounters() {
    const counters = document.querySelectorAll('.stat-value');
    if (!counters.length) return;
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          animateCounter(e.target);
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.5 });
    counters.forEach(c => io.observe(c));
  }

  /* ── 4. FEATURE BOXES — TILT ON HOVER ──────────────────────── */
  function addTilt() {
    document.querySelectorAll('.feature-box, .hero-stat-card, .stats-card').forEach(card => {
      card.addEventListener('mousemove', e => {
        const r    = card.getBoundingClientRect();
        const cx   = r.left + r.width  / 2;
        const cy   = r.top  + r.height / 2;
        const dx   = (e.clientX - cx) / (r.width  / 2);
        const dy   = (e.clientY - cy) / (r.height / 2);
        card.style.transform    = `perspective(600px) rotateY(${dx * 7}deg) rotateX(${-dy * 7}deg) translateY(-4px)`;
        card.style.transition   = 'transform 0.1s ease';
        card.style.willChange   = 'transform';
      });
      card.addEventListener('mouseleave', () => {
        card.style.transform  = '';
        card.style.transition = 'transform 0.45s ease';
      });
    });
  }

  /* ── 5. STEP ITEMS — ANIMATED CONNECTOR LINE ────────────────── */
  function animateStepLine() {
    const wrapper = document.querySelector('.steps-wrapper');
    if (!wrapper) return;

    // Inject a vertical progress line behind the steps
    const line = document.createElement('div');
    line.id = 'sc-step-line';
    Object.assign(line.style, {
      position:   'absolute',
      left:       '50%',
      top:        '0',
      width:      '2px',
      height:     '0%',
      background: 'linear-gradient(180deg,#7b2fff,#ff6b1a)',
      transform:  'translateX(-50%)',
      transition: 'height 0.6s ease',
      zIndex:     '0',
      borderRadius: '2px',
    });
    if (getComputedStyle(wrapper).position === 'static') {
      wrapper.style.position = 'relative';
    }
    wrapper.prepend(line);

    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          line.style.height = '100%';
          io.disconnect();
        }
      });
    }, { threshold: 0.15 });
    io.observe(wrapper);
  }

  /* ── 6. FAQ ITEMS — SMOOTH OPEN ANIMATION ───────────────────── */
  function smoothFaq() {
    document.querySelectorAll('.faq-item h3, .faq-item .faq-toggle').forEach(trigger => {
      trigger.addEventListener('click', () => {
        const item    = trigger.closest('.faq-item');
        const content = item.querySelector('.faq-content');
        if (!content) return;
        if (item.classList.contains('faq-active')) {
          // Collapse
          content.style.maxHeight = content.scrollHeight + 'px';
          requestAnimationFrame(() => {
            content.style.transition = 'max-height 0.35s ease, opacity 0.3s ease';
            content.style.maxHeight  = '0';
            content.style.opacity    = '0';
          });
        } else {
          // Expand
          content.style.maxHeight  = '0';
          content.style.opacity    = '0';
          content.style.overflow   = 'hidden';
          requestAnimationFrame(() => {
            content.style.transition = 'max-height 0.4s ease, opacity 0.35s ease';
            content.style.maxHeight  = content.scrollHeight + 'px';
            content.style.opacity    = '1';
          });
        }
      });
    });
  }

  /* ── 7. CTA TIER CARDS — ANIMATED HIGHLIGHT CYCLE ──────────── */
  function animateTiers() {
    const tiers = document.querySelectorAll('.csp-tier');
    if (!tiers.length) return;
    let idx = 0;
    function pulse() {
      tiers.forEach((t, i) => {
        t.style.transition = 'transform 0.4s ease, box-shadow 0.4s ease, opacity 0.4s ease';
        if (i === idx) {
          t.style.transform  = 'scale(1.07)';
          t.style.boxShadow  = '0 0 18px rgba(255,107,26,0.45)';
          t.style.opacity    = '1';
        } else {
          t.style.transform  = 'scale(1)';
          t.style.boxShadow  = 'none';
          t.style.opacity    = '0.65';
        }
      });
      idx = (idx + 1) % tiers.length;
    }
    pulse();
    setInterval(pulse, 1200);
  }

  /* ── 8. NAVBAR LINK UNDERLINE SLIDE ─────────────────────────── */
  function navUnderline() {
    const navLinks = document.querySelectorAll('#navmenu a');
    navLinks.forEach(a => {
      a.style.position    = 'relative';
      a.style.overflow    = 'hidden';
      const line = document.createElement('span');
      Object.assign(line.style, {
        position:   'absolute',
        bottom:     '0',
        left:       '0',
        width:      '0',
        height:     '2px',
        background: '#ff6b1a',
        transition: 'width 0.28s ease',
        borderRadius: '2px',
      });
      a.appendChild(line);
      a.addEventListener('mouseenter', () => { line.style.width = '100%'; });
      a.addEventListener('mouseleave', () => { if (!a.classList.contains('active')) line.style.width = '0'; });
    });
  }

  /* ── 9. CONTACT CARDS — STAGGER FLOAT-IN ────────────────────── */
  function floatContactCards() {
    const cards = document.querySelectorAll('.contact-card');
    if (!cards.length) return;
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          const delay = parseInt(e.target.dataset.ccDelay || '0');
          setTimeout(() => {
            e.target.style.transition = 'opacity 0.55s ease, transform 0.55s ease';
            e.target.style.opacity    = '1';
            e.target.style.transform  = 'translateY(0)';
          }, delay);
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.2 });
    cards.forEach((c, i) => {
      c.style.opacity   = '0';
      c.style.transform = 'translateY(28px)';
      c.dataset.ccDelay = String(i * 120);
      io.observe(c);
    });
  }

  /* ── 10. SECTION HEADINGS — GRADIENT SHIMMER ────────────────── */
  function shimmerHeadings() {
    const style = document.createElement('style');
    style.textContent = `
      @keyframes sc-shimmer {
        0%   { background-position: -200% center; }
        100% { background-position:  200% center; }
      }
      .section-title h2, .section-heading {
        background: linear-gradient(
          90deg,
          #ffffff 0%,
          #ff6b1a 40%,
          #7b2fff 60%,
          #ffffff 100%
        );
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: sc-shimmer 5s linear infinite;
      }
    `;
    document.head.appendChild(style);
  }

  /* ── 11. QUIZ START BUTTON — PULSE RING ─────────────────────── */
  function pulseQuizBtn() {
    const btn = document.querySelector('.btn-start-quiz');
    if (!btn) return;
    const style = document.createElement('style');
    style.textContent = `
      @keyframes sc-pulse-ring {
        0%   { box-shadow: 0 0 0 0 rgba(255,107,26,0.5); }
        70%  { box-shadow: 0 0 0 18px rgba(255,107,26,0); }
        100% { box-shadow: 0 0 0 0 rgba(255,107,26,0); }
      }
      .btn-start-quiz { animation: sc-pulse-ring 2s ease-out infinite; }
    `;
    document.head.appendChild(style);
  }

  /* ── 12. HERO SECTION — FLOATING ORBS ──────────────────────── */
  function heroOrbs() {
    const hero = document.querySelector('.hero.section');
    if (!hero) return;
    if (getComputedStyle(hero).position === 'static') hero.style.position = 'relative';
    hero.style.overflow = 'hidden';

    const defs = [
      { size: 320, x: '10%',  y: '-15%', color: 'rgba(123,47,255,0.07)', dur: 14 },
      { size: 260, x: '75%',  y: '60%',  color: 'rgba(255,107,26,0.06)', dur: 18 },
      { size: 180, x: '55%',  y: '-20%', color: 'rgba(123,47,255,0.05)', dur: 11 },
    ];

    const styleEl = document.createElement('style');
    styleEl.textContent = defs.map((d, i) => `
      @keyframes sc-orb-${i} {
        0%,100% { transform: translate(0,0) scale(1); }
        33%     { transform: translate(${15 + i * 8}px,${-20 + i * 5}px) scale(1.06); }
        66%     { transform: translate(${-10 + i * 5}px,${15 + i * 3}px) scale(0.97); }
      }
    `).join('');
    document.head.appendChild(styleEl);

    defs.forEach((d, i) => {
      const orb = document.createElement('div');
      Object.assign(orb.style, {
        position:     'absolute',
        width:        d.size + 'px',
        height:       d.size + 'px',
        borderRadius: '50%',
        background:   d.color,
        left:         d.x,
        top:          d.y,
        filter:       'blur(60px)',
        animation:    `sc-orb-${i} ${d.dur}s ease-in-out infinite`,
        pointerEvents:'none',
        zIndex:       '0',
      });
      hero.prepend(orb);
    });
  }

  /* ── 13. TESTIMONIAL CARDS — CARD FLIP REVEAL ───────────────── */
  function testimonialReveal() {
    const cards = document.querySelectorAll('.testimonial-item');
    if (!cards.length) return;
    const styleEl = document.createElement('style');
    styleEl.textContent = `
      .testimonial-item {
        opacity: 0;
        transform: translateY(30px) scale(0.97);
        transition: opacity 0.6s ease, transform 0.6s ease;
      }
      .testimonial-item.sc-visible {
        opacity: 1;
        transform: translateY(0) scale(1);
      }
    `;
    document.head.appendChild(styleEl);
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          e.target.classList.add('sc-visible');
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.15 });
    cards.forEach(c => io.observe(c));
  }

  /* ── INIT ────────────────────────────────────────────────────── */
  function init() {
    shimmerHeadings();      // run first (CSS injection)
    heroOrbs();
    insertTypingTarget();
    observeCounters();
    addTilt();
    animateStepLine();
    smoothFaq();
    animateTiers();
    navUnderline();
    floatContactCards();
    pulseQuizBtn();
    testimonialReveal();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

})();