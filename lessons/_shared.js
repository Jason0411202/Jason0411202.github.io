/* ============================================================
 * Open Source Contribution Course Series — Shared JS
 * 純原生 JS，無依賴
 * 提供：reading progress / TOC scrollspy / 章節連結 / code copy / 複習面板
 * 複習面板（review/js/panel.js）在頁面有 .lesson-article > section[id] 時才動態載入，
 * 載入失敗（例如以 file:// 開啟）時靜默略過，不影響文章閱讀。
 * ============================================================ */
(function () {
  'use strict';

  // 動態 import 的相對路徑要以本檔網址為基準，必須在腳本執行當下記下。
  const scriptSrc = document.currentScript && document.currentScript.src;

  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ─────────── Reading progress bar ─────────── */
  function initReadingProgress() {
    const bar = document.querySelector('.reading-progress');
    if (!bar) return;
    let ticking = false;
    function update() {
      const scrollTop = window.scrollY;
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      const pct = docHeight > 0 ? Math.min(100, (scrollTop / docHeight) * 100) : 0;
      bar.style.width = pct + '%';
      ticking = false;
    }
    window.addEventListener('scroll', () => {
      if (!ticking) {
        requestAnimationFrame(update);
        ticking = true;
      }
    }, { passive: true });
    update();
  }

  /* ─────────── TOC scrollspy ─────────── */
  function initTocScrollspy() {
    const sections = document.querySelectorAll('.lesson-article > section[id]');
    const tocLinks = document.querySelectorAll('.toc-link');
    if (!sections.length || !tocLinks.length) return;

    const linkMap = new Map();
    tocLinks.forEach((link) => {
      const href = link.getAttribute('href');
      if (href && href.startsWith('#')) linkMap.set(href.slice(1), link);
    });

    const setActive = (id) => {
      tocLinks.forEach((l) => l.classList.remove('active'));
      const link = linkMap.get(id);
      if (link) {
        link.classList.add('active');
        // 確保 active 連結捲動到 nav 視野內
        const nav = document.querySelector('.sticky-nav-inner');
        if (nav) {
          const linkRect = link.getBoundingClientRect();
          const navRect = nav.getBoundingClientRect();
          if (linkRect.left < navRect.left || linkRect.right > navRect.right) {
            link.scrollIntoView({ behavior: prefersReducedMotion ? 'auto' : 'smooth', inline: 'center', block: 'nearest' });
          }
        }
      }
    };

    const observer = new IntersectionObserver((entries) => {
      const visible = entries
        .filter((e) => e.isIntersecting)
        .sort((a, b) => a.target.getBoundingClientRect().top - b.target.getBoundingClientRect().top);
      if (visible[0]) setActive(visible[0].target.id);
    }, {
      rootMargin: '-80px 0px -55% 0px',
      threshold: 0,
    });

    sections.forEach((s) => observer.observe(s));
  }

  /* ─────────── In-page links ─────────── */
  // 點擊章節連結時，如果頁面或導覽列還在捲動，Chrome 會略過這次跳轉，頁面停在原處。
  // 網址與歷史紀錄仍由瀏覽器處理，這裡自行捲到目標，終點與瀏覽器的跳轉相同。
  function initInPageLinks() {
    document.addEventListener('click', (event) => {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const link = event.target.closest('a[href^="#"]');
      const target = link && document.getElementById(decodeURIComponent(link.hash.slice(1)));
      if (target) target.scrollIntoView();
    });
  }

  /* ─────────── Code copy buttons ─────────── */
  function initCodeCopy() {
    const blocks = document.querySelectorAll('.code-block');
    blocks.forEach((block) => {
      const btn = block.querySelector('.code-copy-btn');
      const codeEl = block.querySelector('pre code') || block.querySelector('pre');
      if (!btn || !codeEl) return;
      btn.addEventListener('click', async () => {
        const text = codeEl.innerText;
        try {
          await navigator.clipboard.writeText(text);
        } catch (e) {
          // fallback
          const ta = document.createElement('textarea');
          ta.value = text;
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand('copy'); } catch (_) {}
          document.body.removeChild(ta);
        }
        const original = btn.textContent;
        btn.textContent = '✓ 已複製';
        btn.classList.add('copied');
        setTimeout(() => {
          btn.textContent = original;
          btn.classList.remove('copied');
        }, 1500);
      });
    });
  }

  /* ─────────── 複習面板 ─────────── */
  function initReviewPanel() {
    if (!scriptSrc || !document.querySelector('.lesson-article > section[id]')) return;
    try {
      import(new URL('../review/js/panel.js', scriptSrc).href)
        .then((mod) => mod.start())
        .catch(() => {});
    } catch (_) {}
  }

  /* ─────────── Boot ─────────── */
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
  function boot() {
    initReadingProgress();
    initTocScrollspy();
    initInPageLinks();
    initCodeCopy();
    initReviewPanel();
  }
})();
