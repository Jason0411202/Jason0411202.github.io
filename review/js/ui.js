/* ============================================================
 * 複習系統 — 共用介面工具
 * 圖示、提示訊息（toast）、對話框；文章頁面板與複習中心共用。
 * 樣式在 review/css/review.css。
 * ============================================================ */

export const $ = (selector, root = document) => root.querySelector(selector);
export const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

const ESCAPES = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };

export function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (ch) => ESCAPES[ch]);
}

/* ─────────── 圖示 ─────────── */
const icon = (body) =>
  `<svg class="rv-icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${body}</svg>`;

export const ICONS = Object.freeze({
  review: icon('<path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4.2L5 21V4a1 1 0 0 1 1-1z"/><path d="m9 9.6 2.2 2.2L15.2 8"/>'),
  close: icon('<path d="M6 6l12 12M18 6 6 18"/>'),
  check: icon('<path d="M5 12.5 10 17.5 19 7"/>'),
  undo: icon('<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>'),
  external: icon('<path d="M14 4h6v6"/><path d="M10 14 20 4"/><path d="M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5"/>'),
  arrow: icon('<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>'),
  chevron: icon('<path d="m9 6 6 6-6 6"/>')
});

/* ─────────── 樣式載入 ─────────── */

/** 在文章頁動態加入樣式表。載入完成才 resolve，避免面板先以無樣式的狀態閃現。 */
export function loadStyle(url) {
  const href = String(url);
  const found = $$('link[rel="stylesheet"]').find((link) => link.href === href);
  if (found) return Promise.resolve();
  return new Promise((resolve, reject) => {
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = href;
    link.addEventListener('load', () => resolve(), { once: true });
    link.addEventListener('error', () => reject(new Error(`無法載入樣式：${href}`)), { once: true });
    document.head.append(link);
  });
}

/* ─────────── 提示訊息 ─────────── */

/**
 * 畫面下方的短暫提示。action 存在時會多停留一段時間，讓人來得及按。
 * @returns {() => void} 提前關閉
 */
export function toast(message, { type = 'info', action = null, duration = 3200 } = {}) {
  let stack = $('.rv-toasts');
  if (!stack) {
    stack = document.createElement('div');
    stack.className = 'rv-toasts';
    stack.setAttribute('role', 'status');
    stack.setAttribute('aria-live', 'polite');
    document.body.append(stack);
  }
  while (stack.children.length >= 3) stack.firstElementChild.remove();

  const el = document.createElement('div');
  el.className = type === 'error' ? 'rv-toast rv-toast-error' : 'rv-toast';
  const text = document.createElement('span');
  text.textContent = message;
  el.append(text);

  let timer = null;
  const dismiss = () => {
    clearTimeout(timer);
    el.remove();
  };
  if (action) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = action.label;
    button.addEventListener('click', () => {
      dismiss();
      action.onClick();
    });
    el.append(button);
  }
  stack.append(el);

  const minimum = action ? 6000 : type === 'error' ? 5000 : 0;
  const arm = () => {
    clearTimeout(timer);
    timer = setTimeout(dismiss, Math.max(duration, minimum));
  };
  el.addEventListener('mouseenter', () => clearTimeout(timer));
  el.addEventListener('mouseleave', arm);
  arm();
  return dismiss;
}

/* ─────────── 對話框 ─────────── */

/**
 * @param {{title: string, message?: string, content?: Node|null,
 *   buttons: Array<{value: string, label: string, kind?: 'primary'|'danger', autofocus?: boolean}>}} options
 * @returns {Promise<string>} 按下的按鈕的 value；按 Esc 或點背景為空字串
 */
export function openDialog({ title, message = '', content = null, buttons }) {
  return new Promise((resolve) => {
    const dialog = document.createElement('dialog');
    dialog.className = 'rv-dialog';
    const form = document.createElement('form');
    form.method = 'dialog';
    const heading = document.createElement('h2');
    heading.textContent = title;
    form.append(heading);
    if (message) {
      const p = document.createElement('p');
      p.textContent = message;
      form.append(p);
    }
    if (content) form.append(content);
    const actions = document.createElement('div');
    actions.className = 'rv-dialog-actions';
    for (const item of buttons) {
      const button = document.createElement('button');
      button.className = `rv-btn${item.kind ? ` rv-btn-${item.kind}` : ''}`;
      button.value = item.value;
      button.textContent = item.label;
      button.autofocus = Boolean(item.autofocus);
      actions.append(button);
    }
    form.append(actions);
    dialog.append(form);
    dialog.addEventListener('close', () => {
      resolve(dialog.returnValue || '');
      dialog.remove();
    });
    dialog.addEventListener('click', (event) => {
      if (event.target === dialog) dialog.close('');
    });
    document.body.append(dialog);
    dialog.showModal();
  });
}

/** 確認用對話框。會造成資料消失的動作，預設焦點放在「取消」。 */
export async function confirmDialog({ title, message = '', confirmText = '確定', danger = false }) {
  const value = await openDialog({
    title,
    message,
    buttons: [
      { value: 'cancel', label: '取消', autofocus: danger },
      { value: 'ok', label: confirmText, kind: danger ? 'danger' : 'primary', autofocus: !danger }
    ]
  });
  return value === 'ok';
}
