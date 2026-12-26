/* ============================================================
   KROMABOT — Landing page interactions
   ============================================================ */

(function () {
    'use strict';

    /* ---------- Theme toggle con persistenza ---------- */
    const root = document.documentElement;
    const toggle = document.getElementById('theme-toggle');

    // Ripristina preferenza salvata, altrimenti rispetta il sistema
    const saved = localStorage.getItem('kromabot-theme');
    if (saved) {
        root.setAttribute('data-theme', saved);
    } else if (window.matchMedia('(prefers-color-scheme: light)').matches) {
        root.setAttribute('data-theme', 'light');
    }

    if (toggle) {
        toggle.addEventListener('click', function () {
            const current = root.getAttribute('data-theme');
            const next = current === 'dark' ? 'light' : 'dark';
            root.setAttribute('data-theme', next);
            localStorage.setItem('kromabot-theme', next);
        });
    }

    /* ---------- Menu mobile ---------- */
    const navToggle = document.querySelector('.nav-toggle');
    const navMenu = document.getElementById('nav-menu');

    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function () {
            const isOpen = navMenu.classList.toggle('open');
            navToggle.setAttribute('aria-expanded', String(isOpen));
        });

        // Chiudi il menu al click su un link
        navMenu.querySelectorAll('a').forEach(function (link) {
            link.addEventListener('click', function () {
                navMenu.classList.remove('open');
                navToggle.setAttribute('aria-expanded', 'false');
            });
        });
    }

    /* ---------- Reveal on scroll (IntersectionObserver) ---------- */
    const revealEls = document.querySelectorAll('.reveal');

    if ('IntersectionObserver' in window) {
        const observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('visible');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.12 });

        revealEls.forEach(function (el) { observer.observe(el); });
    } else {
        // Fallback: mostra tutto
        revealEls.forEach(function (el) { el.classList.add('visible'); });
    }
})();