/* ============================================================
 * 複習系統 — 文章頁浮動面板
 * 右下角的圓球與面板：目前小節（或題目）、評分、本堂清單。
 * 由 lessons/_shared.js 動態載入；沒有單位或設定關閉時不掛載任何東西。
 * 圓球的樣式在 review/css/review.css（首頁共用），面板在 review/css/panel.css，面板的 class 以 rv-pn 開頭。
 * ============================================================ */
import { ICONS, escapeHtml, loadStyle } from './ui.js';
import { RatingControl, doneInfo, progressInfo, scoreChip } from './rating.js';
import { autoScore, stageOf } from './score.js';
import {
  getRecord, getRecords, getSettings, getUi, onStoreChange, restoreRecord, submitRating, updateUi
} from './store.js';
import { isDue, todayDateString } from './scheduler.js';
import { isUnit, kindOf, splitEyebrow, unitId, unitTitle } from './units.js';
import { loadCatalog, pageUrl } from './catalog.js';
import { seriesSummary } from './queue.js';

const REFERENCE_LINE = 0.4;      // 參考線：視窗高度的 40%
const STILL_FRAMES = 30;         // 跳轉後連續這麼多格沒有移動，視為捲動已經結束
const DRIFT_PX = 40;             // 抵達目標後再移動超過這個距離，解除鎖定
const MARGIN = 8;
const MOBILE_QUERY = '(max-width: 720px)';
const HINT_TEXT = '讀完後依掌握程度選分，系統會安排下次複習的日期。紀錄只存在這個瀏覽器。';

const isFiniteNumber = (value) => typeof value === 'number' && Number.isFinite(value);
const clamp = (value, low, high) => Math.min(Math.max(value, low), Math.max(low, high));

/* ─────────── 由 DOM 找出本頁的單位 ─────────── */

function relativeHref(anchor) {
  const match = /(?:^|\/)(lessons\/[^?#]+?)(?:\.html)?$/.exec(safeDecode(location.pathname));
  return match ? `${match[1]}.html#${anchor}` : undefined;
}

function safeDecode(text) {
  try {
    return decodeURIComponent(text);
  } catch {
    return text;
  }
}

/** 文章的直接子 section（排除參考資料）；其中屬於複習單位的帶有 unit。 */
function collectEntries() {
  const entries = [];
  for (const el of document.querySelectorAll('.lesson-article > section')) {
    if (el.id === 'references' || el.classList.contains('references')) continue;
    const eyebrow = el.querySelector('.section-eyebrow')?.textContent ?? '';
    const heading = el.querySelector('h2')?.textContent ?? '';
    const entry = { key: entries.length, el, domId: el.id, title: unitTitle(heading, eyebrow), unit: null };
    if (isUnit(location.pathname, { id: el.id, classes: [...el.classList], noReview: el.hasAttribute('data-no-review') })) {
      const id = unitId(location.pathname, el.id);
      if (id) {
        entry.unit = { id, anchor: el.id, title: entry.title, label: splitEyebrow(eyebrow).label, kind: kindOf(id) };
      }
    }
    entries.push(entry);
  }
  return entries;
}

/* ─────────── 啟動 ─────────── */

export async function start() {
  if (window.__lessonReviewPanel) return;
  const entries = collectEntries();
  const units = entries.filter((entry) => entry.unit);
  if (!units.length) return;
  if (!getSettings().show_launcher) return;

  const base = import.meta.url;
  await Promise.all([
    loadStyle(new URL('../css/review.css', base)),
    loadStyle(new URL('../css/panel.css', base))
  ]);
  window.__lessonReviewPanel = true;
  mount(entries, units);
}

function mount(entries, units) {
  const kind = units[0].unit.kind;
  const noun = kind === 'problem' ? '題目' : '小節';
  const countNoun = kind === 'problem' ? '題' : '節';
  const mobile = window.matchMedia(MOBILE_QUERY);
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  const state = {
    open: false,
    enabled: true,
    current: null,
    results: new Map(),   // unitId → { record, previous, rating }：送出後的結果，保留到離開頁面
    pending: new Map(),   // unitId → 已選但尚未送出的分數
    viewed: new Map(),    // unitId → { ideas, code }：CSES 展開過的內容
    msg: '',
    series: null,
    catalogLoading: false,
    busy: false,          // 自己寫入儲存時，略過 onStoreChange 的重畫
    pos: readPosition(),
    rowByKey: new Map(),
    lock: null,          // 跳轉後鎖定的小節：{ entry, arrivedAt }，arrivedAt 是抵達目標時的位置
    frame: 0
  };

  /* ─────────── 結構 ─────────── */
  const launcher = document.createElement('button');
  launcher.type = 'button';
  launcher.className = 'rv-ball';
  launcher.setAttribute('aria-controls', 'rv-pn-panel');
  launcher.innerHTML = '<span class="rv-ball-icon"></span><i class="rv-ball-dot" hidden></i>';

  const panel = document.createElement('section');
  panel.className = 'rv-pn';
  panel.id = 'rv-pn-panel';
  panel.setAttribute('aria-label', '複習面板');
  panel.hidden = true;
  panel.innerHTML = `
    <div class="rv-pn-head">
      <span class="rv-pn-brand" title="拖曳移動，連按兩下回到預設位置">複習</span>
      <span class="rv-pn-count"></span>
      <button type="button" class="rv-icon-btn rv-pn-close" aria-label="收起面板" title="收起（Esc）">${ICONS.close}</button>
    </div>
    <div class="rv-pn-body">
      <div class="rv-pn-cur">
        <p class="rv-pn-pos"></p>
        <p class="rv-pn-name"></p>
        <p class="rv-pn-info"></p>
        <div class="rv-pn-rate"></div>
        <p class="rv-pn-hint"></p>
        <div class="rv-pn-done" role="status" hidden></div>
        <p class="rv-pn-skip" hidden></p>
        <p class="rv-pn-msg" role="alert" hidden></p>
      </div>
      <div class="rv-pn-listwrap">
        <p class="rv-pn-listtitle">本堂${noun}</p>
        <ul class="rv-pn-list"></ul>
      </div>
      <div class="rv-pn-foot">
        <a class="rv-pn-link rv-pn-session" href="#">今日複習 →</a>
        <a class="rv-pn-link rv-pn-overview" href="#">總覽 →</a>
      </div>
    </div>`;

  const q = (selector) => panel.querySelector(selector);
  const ui = {
    head: q('.rv-pn-head'),
    count: q('.rv-pn-count'),
    close: q('.rv-pn-close'),
    pos: q('.rv-pn-pos'),
    name: q('.rv-pn-name'),
    info: q('.rv-pn-info'),
    rate: q('.rv-pn-rate'),
    hint: q('.rv-pn-hint'),
    done: q('.rv-pn-done'),
    skip: q('.rv-pn-skip'),
    msg: q('.rv-pn-msg'),
    list: q('.rv-pn-list'),
    session: q('.rv-pn-session'),
    overview: q('.rv-pn-overview')
  };
  ui.hint.textContent = HINT_TEXT;
  ui.overview.href = pageUrl('overview');
  ui.session.href = pageUrl('session');

  const control = new RatingControl(ui.rate, { onSubmit: (result) => submit(result) });

  // 清單：每個單位一列，建立一次，之後只更新狀態。
  units.forEach((entry, index) => {
    const li = document.createElement('li');
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'rv-pn-row';
    button.dataset.key = String(entry.key);
    button.title = entry.unit.title;
    button.innerHTML = `<span class="rv-pn-num">${escapeHtml(numberText(entry, index, true))}</span>` +
      `<span class="rv-pn-ttl">${escapeHtml(entry.unit.title)}</span><span class="rv-pn-st"></span>`;
    li.append(button);
    ui.list.append(li);
    state.rowByKey.set(entry.key, button);
  });

  document.body.append(launcher, panel);

  /* ─────────── 文字與資料 ─────────── */

  /** 清單與標題顯示的編號：CSES 用題號，其他用在本堂中的順序。 */
  function numberText(entry, index, padded) {
    if (entry.unit.kind === 'problem') {
      const digits = /\d+/.exec(entry.unit.label)?.[0];
      if (digits) return digits;
    }
    return padded ? String(index + 1).padStart(2, '0') : String(index + 1);
  }

  const indexOfUnit = (entry) => units.indexOf(entry);

  function suggestedFor(entry) {
    if (entry.unit.kind !== 'problem' || !getSettings().auto_score) return null;
    return autoScore(state.viewed.get(entry.unit.id) ?? {});
  }

  function saveUi(patch) {
    try {
      updateUi(patch);
    } catch {
      /* 介面狀態存不下來不影響閱讀 */
    }
  }

  function readPosition() {
    const pos = getUi().panel_pos;
    return pos && isFiniteNumber(pos.left) && isFiniteNumber(pos.top) ? { left: pos.left, top: pos.top } : null;
  }

  /* ─────────── 繪製 ─────────── */

  function renderCount(records) {
    const marked = units.filter((entry) => records[entry.unit.id]).length;
    ui.count.textContent = `已標記 ${marked} / ${units.length}`;
  }

  function renderLauncher(records = getRecords()) {
    const icon = launcher.querySelector('.rv-ball-icon');
    icon.innerHTML = state.open ? ICONS.close : ICONS.review;
    launcher.setAttribute('aria-expanded', String(state.open));
    const label = state.open ? '收起複習面板' : '開啟複習面板';
    launcher.setAttribute('aria-label', label);
    launcher.title = `${label}（R）`;

    const dot = launcher.querySelector('.rv-ball-dot');
    const unit = state.current?.unit;
    const record = unit ? records[unit.id] : null;
    if (!record) {
      dot.hidden = true;
      return;
    }
    dot.hidden = false;
    dot.dataset.state = isDue(record, todayDateString()) ? 'due' : 'marked';
  }

  function renderList(records = getRecords()) {
    const today = todayDateString();
    for (const entry of units) {
      const row = state.rowByKey.get(entry.key);
      const record = records[entry.unit.id];
      const status = row.querySelector('.rv-pn-st');
      if (!record) {
        status.innerHTML = '';
      } else if (isDue(record, today)) {
        status.innerHTML = '<span class="rv-due">到期</span>';
      } else {
        const last = record.ratings[record.ratings.length - 1];
        status.innerHTML = last ? scoreChip(last.score) : '';
      }
      const isCurrent = state.current === entry;
      if (isCurrent) row.setAttribute('aria-current', 'true');
      else row.removeAttribute('aria-current');
    }
  }

  function renderDone(result) {
    const unit = state.current.unit;
    const info = doneInfo(result);
    const index = indexOfUnit(state.current);
    const hasNext = index >= 0 && index < units.length - 1;
    ui.done.innerHTML = `
      <p class="rv-pn-done-title">${ICONS.check}<span>${escapeHtml(info.title)}</span></p>
      <p class="rv-pn-done-next">下次複習：${escapeHtml(info.next)}</p>
      ${info.note ? `<p class="rv-note">${escapeHtml(info.note)}</p>` : ''}
      <div class="rv-btn-row">
        <button type="button" class="rv-btn rv-btn-sm" data-act="undo">${ICONS.undo}復原</button>
        ${hasNext
          ? `<button type="button" class="rv-btn rv-btn-sm rv-btn-primary" data-act="next">下一${unit.kind === 'problem' ? '題' : '節'}${ICONS.arrow}</button>`
          : `<a class="rv-btn rv-btn-sm rv-btn-primary" href="${escapeHtml(pageUrl('overview'))}">總覽${ICONS.arrow}</a>`}
      </div>`;
  }

  /** reset：換了單位或剛復原，選擇改回該單位暫存的分數；否則保留目前的選擇。 */
  function renderCurrent({ reset = false } = {}) {
    const entry = state.current;
    if (!entry) return;
    const unit = entry.unit;
    ui.msg.textContent = state.msg;
    ui.msg.hidden = !state.msg;

    if (!unit) {
      ui.pos.textContent = '目前位置';
      ui.name.textContent = entry.title;
      ui.info.hidden = true;
      ui.rate.hidden = true;
      ui.hint.hidden = true;
      ui.done.hidden = true;
      ui.skip.hidden = false;
      ui.skip.textContent = `這一段不列入複習，可從清單選擇${noun}。`;
      return;
    }

    const records = getRecords();
    const record = records[unit.id] ?? null;
    const info = progressInfo(record);
    const index = indexOfUnit(entry);
    ui.pos.textContent = `目前${noun} ${numberText(entry, index, false)} / ${units.length}`;
    ui.name.textContent = unit.title;
    ui.info.hidden = false;
    ui.info.textContent = info.text;
    ui.info.classList.toggle('rv-due', info.due);
    ui.skip.hidden = true;

    const result = state.results.get(unit.id);
    ui.rate.hidden = Boolean(result);
    ui.done.hidden = !result;
    ui.hint.hidden = Boolean(result) || Object.keys(records).length > 0;
    if (result) {
      renderDone(result);
      control.update({ kind: unit.kind, history: record?.ratings ?? [], suggested: null, selected: null });
    } else {
      control.update({
        kind: unit.kind,
        history: record?.ratings ?? [],
        suggested: suggestedFor(entry),
        selected: reset ? (state.pending.get(unit.id) ?? null) : undefined
      });
    }
  }

  function renderFooter() {
    const series = state.series;
    if (!series) {
      ui.session.textContent = '今日複習 →';
      ui.session.href = pageUrl('session');
      return;
    }
    const { due } = seriesSummary(series, getRecords());
    const unitName = series.kind === 'problem' ? '題' : '節';
    ui.session.textContent = due > 0 ? `今日複習 ${due} ${unitName} →` : '今日複習 →';
    ui.session.href = pageUrl('session', { series: series.id });
  }

  function renderAll({ reset = false } = {}) {
    const records = getRecords();
    renderCount(records);
    renderCurrent({ reset });
    renderList(records);
    renderLauncher(records);
    if (state.open) renderFooter();
    scheduleLayout();
  }

  /* ─────────── 清單捲動：只動容器本身 ─────────── */

  function scrollWithin(container, el) {
    const box = container.getBoundingClientRect();
    const item = el.getBoundingClientRect();
    if (item.top < box.top) container.scrollTop -= box.top - item.top;
    else if (item.bottom > box.bottom) container.scrollTop += item.bottom - box.bottom;
  }

  function ensureRowVisible() {
    if (!state.open || !state.current?.unit) return;
    const row = state.rowByKey.get(state.current.key);
    if (row) scrollWithin(ui.list, row);
  }

  /* ─────────── 目前單位：參考線與鎖定 ─────────── */

  function detect() {
    const line = window.innerHeight * REFERENCE_LINE;
    let found = null;
    for (const entry of entries) {
      if (entry.el.getBoundingClientRect().top <= line) found = entry;
      else break;
    }
    return found ?? units[0];
  }

  function refresh() {
    state.frame = 0;
    setCurrent(state.lock?.entry ?? detect());
  }

  function schedule() {
    if (!state.frame) state.frame = requestAnimationFrame(refresh);
  }

  function setCurrent(entry) {
    const previous = state.current;
    if (previous === entry) return;
    if (previous?.unit && !state.results.has(previous.unit.id)) {
      if (control.selected) state.pending.set(previous.unit.id, control.selected);
      else state.pending.delete(previous.unit.id);
    }
    state.current = entry;
    state.msg = '';
    renderCurrent({ reset: true });
    renderList();
    renderLauncher();
    ensureRowVisible();
    scheduleLayout();
  }

  /** 把小節捲到頂端時的 scrollY，和瀏覽器處理錨點的結果相同；靠近頁尾的小節捲不到頂端，以最大捲動距離為準。 */
  function topOf(entry) {
    const margin = parseFloat(getComputedStyle(entry.el).scrollMarginTop) || 0;
    const limit = document.documentElement.scrollHeight - window.innerHeight;
    return clamp(entry.el.getBoundingClientRect().top + window.scrollY - margin, 0, limit);
  }

  const arrived = (entry) => Math.abs(topOf(entry) - window.scrollY) < 2;

  /** 跳轉期間鎖定目前小節，捲動途中經過的小節才不會讓面板跳動。 */
  function setLock(entry) {
    const lock = { entry, arrivedAt: null };
    state.lock = lock;
    let last = window.scrollY;
    let still = 0;
    // 捲動何時開始、每格間隔多久，都取決於電腦的負載，所以以畫格計數，不以時間判斷。
    // 頁面載入完成之前，瀏覽器可能還沒開始捲到網址的錨點，不列入計數。
    const watch = () => {
      if (state.lock !== lock) return;
      const y = window.scrollY;
      if (arrived(entry)) {
        lock.arrivedAt = y;
        return;
      }
      still = y === last && document.readyState === 'complete' ? still + 1 : 0;
      last = y;
      if (still < STILL_FRAMES) requestAnimationFrame(watch);
      else unlock();   // 捲動被打斷而停在別處：以畫面上的位置為準
    };
    watch();
  }

  function unlock() {
    if (!state.lock) return;
    state.lock = null;
    schedule();
  }

  function onScroll() {
    const lock = state.lock;
    if (lock && lock.arrivedAt != null && Math.abs(window.scrollY - lock.arrivedAt) > DRIFT_PX) unlock();
    schedule();
  }

  function jump(entry, { focus = false } = {}) {
    setLock(entry);
    if (focus) focusSection(entry.el);
    const top = topOf(entry);
    try {
      window.scrollTo({ top, behavior: reduceMotion.matches ? 'instant' : 'smooth' });
    } catch {
      window.scrollTo(0, top);
    }
    refresh();
  }

  /** 瀏覽器會捲動「最後點擊處」的容器；把焦點移到小節，之後按 PageDown 才會捲動文章，而不是面板的清單。 */
  function focusSection(el) {
    if (el.hasAttribute('tabindex')) return el.focus({ preventScroll: true });
    el.setAttribute('tabindex', '-1');
    el.style.outline = 'none';
    el.addEventListener('blur', () => {
      el.removeAttribute('tabindex');
      el.style.outline = '';
    }, { once: true });
    el.focus({ preventScroll: true });
  }

  /* ─────────── 評分 ─────────── */

  function submit({ score, auto }) {
    const entry = state.current;
    if (!entry?.unit || state.results.has(entry.unit.id)) return;
    const unit = entry.unit;
    const stage = unit.kind === 'problem' ? stageOf(state.viewed.get(unit.id) ?? {}) : null;
    state.busy = true;
    let result;
    try {
      result = submitRating(unit.id, { score, auto, stage }, { title: unit.title, href: relativeHref(unit.anchor) });
    } finally {
      state.busy = false;
    }
    state.results.set(unit.id, result);
    state.pending.delete(unit.id);
    state.msg = '';
    renderAll();
  }

  function undo() {
    const unit = state.current?.unit;
    const result = unit && state.results.get(unit.id);
    if (!result) return false;
    state.busy = true;
    try {
      restoreRecord(unit.id, result.previous, { expectedAt: result.rating.at });
      state.results.delete(unit.id);
      if (!result.rating.auto) state.pending.set(unit.id, result.rating.score);
      state.msg = '';
    } catch (error) {
      if (error?.code === 'CONFLICT') state.results.delete(unit.id);
      state.msg = error?.message || String(error);
    } finally {
      state.busy = false;
    }
    renderAll({ reset: true });
    return true;
  }

  function goNext(options) {
    const index = indexOfUnit(state.current);
    if (index >= 0 && index < units.length - 1) jump(units[index + 1], options);
  }

  /* ─────────── 開關與位置 ─────────── */

  function setOpen(open, { persist = true } = {}) {
    state.open = open && state.enabled;
    panel.hidden = !state.open;
    if (state.open) {
      renderAll();
      layout();
      ensureRowVisible();
      ensureCatalog();
    } else {
      renderLauncher();
    }
    if (persist) saveUi({ panel_open: state.open });
  }

  function ensureCatalog() {
    if (state.series || state.catalogLoading) return;
    state.catalogLoading = true;
    loadCatalog()
      .then((catalog) => {
        state.series = catalog.seriesOf(units[0].unit.id);
        if (state.open) renderFooter();
      })
      .catch(() => { /* 目錄載入失敗：頁尾維持「今日複習 →」 */ })
      .finally(() => { state.catalogLoading = false; });
  }

  let layoutFrame = 0;
  function scheduleLayout() {
    if (layoutFrame || !state.open) return;
    layoutFrame = requestAnimationFrame(() => {
      layoutFrame = 0;
      layout();
    });
  }

  /** 位置夾在畫面內。面板高度隨內容變動，所以每次都用目前的尺寸重算，不改寫已存的位置。 */
  function layout() {
    const style = panel.style;
    if (mobile.matches || !state.pos) {
      style.left = style.top = style.right = style.bottom = '';
      return;
    }
    const width = panel.offsetWidth;
    const height = panel.offsetHeight;
    if (!width || !height) return;
    const root = document.documentElement;
    style.right = 'auto';
    style.bottom = 'auto';
    style.left = `${clamp(state.pos.left, MARGIN, root.clientWidth - MARGIN - width)}px`;
    style.top = `${clamp(state.pos.top, MARGIN, root.clientHeight - MARGIN - height)}px`;
  }

  function startDrag(event) {
    if (event.button !== 0 || mobile.matches || event.target.closest('button')) return;
    const rect = panel.getBoundingClientRect();
    const origin = { x: event.clientX, y: event.clientY, left: rect.left, top: rect.top };
    let moved = false;
    ui.head.setPointerCapture?.(event.pointerId);
    ui.head.classList.add('rv-pn-dragging');

    const move = (e) => {
      if (e.pointerId !== event.pointerId) return;
      const dx = e.clientX - origin.x;
      const dy = e.clientY - origin.y;
      if (!moved && Math.hypot(dx, dy) < 3) return;
      moved = true;
      state.pos = { left: origin.left + dx, top: origin.top + dy };
      layout();
      // 夾在畫面內之後的位置才是要記住的位置。
      state.pos = { left: Math.round(parseFloat(panel.style.left)), top: Math.round(parseFloat(panel.style.top)) };
    };
    const end = (e) => {
      if (e.pointerId !== event.pointerId) return;
      ui.head.removeEventListener('pointermove', move);
      ui.head.removeEventListener('pointerup', end);
      ui.head.removeEventListener('pointercancel', end);
      ui.head.classList.remove('rv-pn-dragging');
      if (moved) saveUi({ panel_pos: state.pos });
    };
    ui.head.addEventListener('pointermove', move);
    ui.head.addEventListener('pointerup', end);
    ui.head.addEventListener('pointercancel', end);
  }

  function resetPosition(event) {
    if (event.target.closest('button')) return;
    state.pos = null;
    saveUi({ panel_pos: null });
    layout();
  }

  /* ─────────── 事件 ─────────── */

  launcher.addEventListener('click', () => setOpen(!state.open));
  ui.close.addEventListener('click', () => setOpen(false));
  ui.head.addEventListener('pointerdown', startDrag);
  ui.head.addEventListener('dblclick', resetPosition);

  ui.list.addEventListener('click', (event) => {
    const button = event.target.closest('.rv-pn-row');
    if (!button) return;
    const entry = entries.find((item) => String(item.key) === button.dataset.key);
    if (entry) jump(entry, { focus: event.detail > 0 });
  });

  ui.done.addEventListener('click', (event) => {
    const button = event.target.closest('button[data-act]');
    if (!button) return;
    if (button.dataset.act === 'undo') undo();
    else if (button.dataset.act === 'next') goNext({ focus: event.detail > 0 });
  });

  // 以滑鼠點擊按鈕後焦點會留在按鈕上，之後的 Enter 會變成再按一次那顆按鈕。
  // 鍵盤操作（click 的 detail 為 0）保留焦點。
  const dropFocus = (event) => {
    if (event.detail === 0) return;
    const active = document.activeElement;
    if (active && active !== document.body && (panel.contains(active) || active === launcher) && active.matches('button')) {
      active.blur();
    }
  };
  panel.addEventListener('click', dropFocus);
  launcher.addEventListener('click', dropFocus);

  // 文章內的 summary 與複製鈕被滑鼠點過後也會留住焦點，之後的 Enter 會變成再按一次，
  // 而不是送出評分。面板開啟時，滑鼠點擊後放掉焦點；鍵盤操作不受影響。
  document.addEventListener('click', (event) => {
    if (!state.open || event.detail === 0) return;
    const held = event.target.closest?.('summary, .code-copy-btn');
    if (!held || panel.contains(held)) return;
    setTimeout(() => {
      if (document.activeElement === held) held.blur();
    });
  });

  // CSES：展開解題思路與 AC 程式會影響推估分數。toggle 不冒泡，用 capture。
  document.addEventListener('toggle', (event) => {
    const details = event.target;
    if (!(details instanceof HTMLDetailsElement) || !details.open || !details.classList.contains('cses-fold')) return;
    const entry = units.find((item) => item.el.contains(details));
    if (!entry || entry.unit.kind !== 'problem') return;
    const folds = [...entry.el.querySelectorAll('details.cses-fold')];
    const stage = ['ideas', 'code'][folds.indexOf(details)];
    if (!stage) return;
    const viewed = { ideas: false, code: false, ...state.viewed.get(entry.unit.id), [stage]: true };
    state.viewed.set(entry.unit.id, viewed);
    if (state.current === entry && !state.results.has(entry.unit.id)) renderCurrent();
  }, true);

  // 點文章內的錨點連結（章節導覽等）：與清單相同，鎖定為目標小節，捲動途中面板不跳動。
  document.addEventListener('click', (event) => {
    if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest?.('a[href^="#"]');
    if (!link || panel.contains(link)) return;
    const entry = entries.find((item) => item.domId && item.domId === safeDecode(link.getAttribute('href').slice(1)));
    if (!entry) return;
    setLock(entry);
    refresh();
  });

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('wheel', unlock, { passive: true });
  window.addEventListener('touchmove', unlock, { passive: true });
  window.addEventListener('keydown', (event) => {
    if (!['ArrowUp', 'ArrowDown', 'PageUp', 'PageDown', 'Home', 'End', ' '].includes(event.key)) return;
    const target = event.target;
    if (!(target instanceof Element)) return;
    if (target.closest('input, textarea, select') || target.isContentEditable) return;
    if (event.key === ' ' && target.closest('button, summary, a')) return;
    unlock();
  }, { passive: true });

  window.addEventListener('resize', () => scheduleLayout());
  mobile.addEventListener?.('change', () => layout());

  document.addEventListener('keydown', onKeydown);

  function rateActive() {
    const unit = state.current?.unit;
    return Boolean(unit) && !state.results.has(unit.id);
  }

  function onKeydown(event) {
    if (!state.enabled || event.defaultPrevented || event.repeat || event.isComposing) return;
    if (event.ctrlKey || event.altKey || event.metaKey) return;
    const target = event.target;
    if (target instanceof Element &&
        (target.closest('input, textarea, select, dialog, [role="dialog"]') || target.isContentEditable)) return;

    const key = event.key;
    if (key === 'r' || key === 'R') {
      event.preventDefault();
      setOpen(!state.open);
      return;
    }
    if (!state.open) return;

    if (key === 'Escape') {
      const inside = panel.contains(document.activeElement);
      setOpen(false);
      if (inside) launcher.focus({ preventScroll: true });
    } else if (key === 'z' || key === 'Z') {
      if (undo()) event.preventDefault();
    } else if (/^[1-5]$/.test(key) || key === 'Enter') {
      if (rateActive() && control.handleKey(event)) event.preventDefault();
    }
  }

  onStoreChange((name) => {
    if (state.busy) return;
    if (name === 'settings' && !getSettings().show_launcher) {
      state.enabled = false;
      setOpen(false, { persist: false });
      launcher.hidden = true;
      return;
    }
    if (name === 'settings' && !state.enabled) {
      state.enabled = true;
      launcher.hidden = false;
    }
    if (name === 'records' || name === 'settings') renderAll();
  });

  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) renderAll();
  });

  /* ─────────── 初始狀態 ─────────── */
  const hashEntry = entries.find((entry) => entry.domId && entry.domId === safeDecode(location.hash.slice(1)));
  if (hashEntry) setLock(hashEntry);
  refresh();
  renderAll({ reset: true });
  setOpen(getUi().panel_open === true, { persist: false });
}
