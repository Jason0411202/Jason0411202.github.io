/* ============================================================
 * 複習系統 — 原文內容載入
 * 從課程頁 HTML 取出單一小節（或一題）與它的回想題，整理成可直接放進複習頁的 DOM。
 * 文章 HTML 是唯一的來源：複習頁不另存內容，文章改了這裡就跟著改。
 * 課程頁的文件依堂快取在記憶體；樣式沿用 _shared.css，只有 cses.css 需要依內容啟用或停用。
 * ============================================================ */
import { SITE_ROOT } from './catalog.js';
import { getSettings } from './store.js';

const MAX_DOCS = 6;
const FETCH_TIMEOUT_MS = 20000;
const COPY_RESET_MS = 1500;
const SAFE_PROTOCOLS = new Set(['http:', 'https:', 'mailto:']);
const FONT_HOSTS = new Set(['fonts.googleapis.com', 'fonts.gstatic.com']);
const SHARED_CSS = new URL('lessons/_shared.css', SITE_ROOT).href;
const PLAYER_JS = new URL('lessons/cses/cses_player.js', SITE_ROOT).href;

/* ─────────── 課程頁文件快取 ─────────── */

// 一個課程頁約 0.5 MB，解析後的 DOM 更大，所以只留最近用到的幾堂。
// 失敗的請求不留在快取裡，重試時才會重新連線。
const lessons = new Map();

function contentError(code, message, cause) {
  const error = new Error(message, { cause });
  error.code = code;
  return error;
}

function lessonHref(unit) {
  return new URL(unit.path, SITE_ROOT).href;
}

async function fetchLesson(url) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), FETCH_TIMEOUT_MS);
  try {
    let response;
    try {
      // no-cache：每次都向伺服器確認是否有新版，文章更新後不會拿到瀏覽器快取的舊內容。
      response = await fetch(url, { signal: controller.signal, cache: 'no-cache' });
    } catch (cause) {
      const message = location.protocol === 'file:'
        ? '無法讀取原文。請透過網站或本機伺服器開啟這個頁面。'
        : controller.signal.aborted
          ? '連線逾時，請稍後重試。'
          : '無法連線到原文頁面，請檢查網路連線後重試。';
      throw contentError('NETWORK', message, cause);
    }
    if (!response.ok) throw contentError('HTTP', `原文頁面無法開啟（HTTP ${response.status}）。`);
    let text;
    try {
      text = await response.text();
    } catch (cause) {
      throw contentError('NETWORK', '原文頁面下載中斷，請重試。', cause);
    }
    const doc = new DOMParser().parseFromString(text, 'text/html');
    return { doc, styles: collectStyles(doc, url) };
  } finally {
    clearTimeout(timer);
  }
}

function getLesson(url) {
  let entry = lessons.get(url);
  if (entry) {
    lessons.delete(url);
  } else {
    entry = fetchLesson(url);
    entry.catch(() => {
      if (lessons.get(url) === entry) lessons.delete(url);
    });
  }
  lessons.set(url, entry);
  while (lessons.size > MAX_DOCS) lessons.delete(lessons.keys().next().value);
  return entry;
}

/** 原文 `<head>` 裡，字型與 _shared.css 以外的樣式表（目前只有 cses.css）。 */
function collectStyles(doc, baseUrl) {
  const out = [];
  for (const link of doc.querySelectorAll('link[rel~="stylesheet" i][href]')) {
    let url;
    try {
      url = new URL(link.getAttribute('href'), baseUrl);
    } catch {
      continue;
    }
    if (FONT_HOSTS.has(url.hostname) || url.href === SHARED_CSS) continue;
    if (!out.includes(url.href)) out.push(url.href);
  }
  return out;
}

/** 預先載入下一張卡片所在的課程頁；失敗時靜默略過，輪到該卡片時會再顯示錯誤。 */
export function preload(unit) {
  if (!unit?.path) return;
  getLesson(lessonHref(unit)).catch(() => {});
}

/* ─────────── 樣式表 ─────────── */

const styleLinks = new Map();

function styleLink(url) {
  let entry = styleLinks.get(url);
  if (entry) return entry;
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.dataset.rvLessonStyle = '';
  const ready = new Promise((resolve) => {
    // 樣式載入失敗時仍然顯示內容，只是少了該樣式。
    link.addEventListener('load', resolve, { once: true });
    link.addEventListener('error', resolve, { once: true });
  });
  link.href = url;
  document.head.append(link);
  entry = { link, ready };
  styleLinks.set(url, entry);
  return entry;
}

/**
 * 讓 urls 裡的樣式表生效，其他課程的樣式表停用。
 * cses.css 會改到一般表格的表頭，所以顯示其他系列時必須停用。
 */
export async function activateStyles(urls = []) {
  const wanted = new Set(urls);
  for (const [url, entry] of styleLinks) {
    if (!wanted.has(url)) entry.link.disabled = true;
  }
  const pending = [];
  for (const url of wanted) {
    const entry = styleLink(url);
    entry.link.disabled = false;
    pending.push(entry.ready);
  }
  await Promise.all(pending);
}

/* ─────────── 圖解動畫 ─────────── */

/**
 * `<cses-anim>` 的播放器：第一次遇到動畫時才載入，之後插入的動畫由瀏覽器自動接手。
 * 載入失敗時動畫顯示第一個畫面與全部說明，下一張有動畫的卡片會再試一次。
 */
function loadPlayer() {
  if (customElements.get('cses-anim') || document.querySelector('script[data-rv-player]')) return;
  const script = document.createElement('script');
  script.dataset.rvPlayer = '';
  script.addEventListener('error', () => script.remove(), { once: true });
  script.src = PLAYER_JS;
  document.head.append(script);
}

/* ─────────── 內容整理 ─────────── */

/**
 * 以下的整理都在 DOMParser 產生的文件裡進行：那裡的 <img> 不會發出請求，
 * 網址改成絕對網址之後才 importNode，避免先以複習頁的網址請求出錯誤的圖片路徑。
 */
function prepareSection(section, { baseUrl, anchor, hideTags }) {
  // 標題的 id 也算在內：指向標題的連結會捲到卡片頂端。
  const ids = new Set([anchor, ...[...section.querySelectorAll('[id]')].map((el) => el.id)]);
  section.querySelector(':scope > .section-eyebrow')?.remove();
  section.querySelector(':scope > h2')?.remove();
  for (const el of section.querySelectorAll('script, iframe, object, embed, link, style')) el.remove();
  for (const el of section.querySelectorAll('*')) {
    for (const attr of [...el.attributes]) {
      if (/^on/i.test(attr.name)) el.removeAttribute(attr.name);
    }
  }
  if (hideTags) {
    for (const fold of section.querySelectorAll('.cses-tags-fold')) fold.remove();
    for (const tag of section.querySelectorAll('.cses-tag')) tag.remove();
  } else {
    for (const fold of section.querySelectorAll('details.cses-tags-fold')) fold.open = true;
  }
  // 窄螢幕上寬表格改為在自己的範圍內橫向捲動，不讓整頁出現水平捲軸。
  for (const table of section.querySelectorAll('table')) {
    const wrap = section.ownerDocument.createElement('div');
    wrap.className = 'rv-table-scroll';
    table.replaceWith(wrap);
    wrap.append(table);
  }

  section.removeAttribute('id');
  section.dataset.anchor = anchor;

  const base = new URL(baseUrl);
  for (const link of section.querySelectorAll('a[href]')) {
    const raw = link.getAttribute('href').trim();
    let url;
    try {
      url = new URL(raw, base);
    } catch {
      link.removeAttribute('href');
      continue;
    }
    if (!SAFE_PROTOCOLS.has(url.protocol)) {
      link.removeAttribute('href');
      continue;
    }
    const samePage = url.origin === base.origin && url.pathname === base.pathname && url.search === base.search;
    if (samePage && (raw === '' || raw.startsWith('#') || url.hash)) {
      const target = decodeHash(url.hash);
      if (target === '' || ids.has(target)) {
        // 同一小節內的連結留在卡片內捲動。
        link.setAttribute('href', `#${url.hash.slice(1)}`);
        link.dataset.rvAnchor = target;
        continue;
      }
    }
    link.setAttribute('href', url.href);
    if (url.protocol !== 'mailto:') {
      link.setAttribute('target', '_blank');
      link.setAttribute('rel', 'noopener');
    }
  }
  for (const img of section.querySelectorAll('img[src]')) {
    try {
      img.setAttribute('src', new URL(img.getAttribute('src').trim(), base).href);
    } catch { /* 無效的網址交給瀏覽器顯示替代文字 */ }
  }
}

/** 回想題寫在該小節的 <template data-recall> 裡，瀏覽器不會顯示它。取出後從內容中移除。 */
function takeQuestions(section) {
  const template = section.querySelector(':scope > template[data-recall]');
  if (!template) return [];
  template.remove();
  return [...template.content.querySelectorAll('li')].map((li) => li.textContent.trim()).filter(Boolean);
}

function decodeHash(hash) {
  const text = hash.replace(/^#/, '');
  try {
    return decodeURIComponent(text);
  } catch {
    return text;
  }
}

/* ─────────── 卡片內的互動 ─────────── */

function reducedMotion() {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

/** `.code-copy-btn` 在原文由 _shared.js 綁定；這裡的行為與文字都和它相同。 */
async function copyCode(button) {
  const codeEl = button.closest('.code-block')?.querySelector('pre code, pre');
  if (!codeEl) return;
  const text = codeEl.innerText;
  try {
    await navigator.clipboard.writeText(text);
  } catch {
    const area = document.createElement('textarea');
    area.value = text;
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.append(area);
    area.select();
    try { document.execCommand('copy'); } catch { /* 無法複製時維持原狀 */ }
    area.remove();
  }
  if (button.classList.contains('copied')) return;
  const original = button.textContent;
  button.textContent = '✓ 已複製';
  button.classList.add('copied');
  setTimeout(() => {
    button.textContent = original;
    button.classList.remove('copied');
  }, COPY_RESET_MS);
}

function scrollToAnchor(article, id) {
  const target = id ? [...article.querySelectorAll('[id]')].find((el) => el.id === id) : null;
  for (let box = target?.parentElement?.closest('details'); box; box = box.parentElement?.closest('details')) {
    box.open = true;
  }
  (target ?? article).scrollIntoView({ behavior: reducedMotion() ? 'auto' : 'smooth', block: 'start' });
}

function bindInteractions(article) {
  article.addEventListener('click', (event) => {
    const copy = event.target.closest?.('.code-copy-btn');
    if (copy) {
      copyCode(copy);
      return;
    }
    const link = event.target.closest?.('a[data-rv-anchor]');
    if (link) {
      event.preventDefault();
      scrollToAnchor(article, link.dataset.rvAnchor);
    }
  });
}

/* ─────────── 對外 API ─────────── */

/**
 * 取出單位對應的原文。
 * @param {object} unit  catalog.js 的 Unit
 * @param {{hideTags?: boolean}} [options]  hideTags 預設取自設定，CSES 的標籤會透露解法
 * @returns {Promise<{element: HTMLElement, questions: string[], folds: {ideas: HTMLDetailsElement|null, code: HTMLDetailsElement|null}, styles: string[]}>}
 */
export async function loadUnitContent(unit, { hideTags = getSettings().hide_tags } = {}) {
  const url = lessonHref(unit);
  const { doc, styles } = await getLesson(url);
  const source = doc.getElementById(unit.anchor);
  if (!source) {
    lessons.delete(url);
    throw contentError('MISSING', '原文中找不到這個小節，可能已改名或移除。');
  }
  const section = source.cloneNode(true);
  const questions = takeQuestions(section);
  prepareSection(section, { baseUrl: url, anchor: unit.anchor, hideTags });

  const element = document.createElement('article');
  element.className = 'lesson-article rv-lesson';
  element.append(document.importNode(section, true));
  bindInteractions(element);
  if (element.querySelector('cses-anim')) loadPlayer();

  const [ideas = null, code = null] = element.querySelectorAll('details.cses-fold');
  return { element, questions, folds: { ideas, code }, styles };
}
