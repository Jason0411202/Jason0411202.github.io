/* ============================================================
 * 複習中心 — 清單頁
 * 列出目錄中的全部單位與已不在目錄的紀錄，可篩選、搜尋、排序，
 * 展開評分歷史，並把目前的結果交給自選複習。篩選狀態寫在網址。
 * ============================================================ */
import { $, $$, ICONS, confirmDialog, escapeHtml, toast } from './ui.js';
import { loadCatalog, pageUrl, unitUrl } from './catalog.js';
import {
  deleteRecord,
  getRecords,
  getSettings,
  onStoreChange,
  restoreRecord,
  scheduleToday
} from './store.js';
import { isDue, lastRating, reviewedOn } from './scheduler.js';
import { daysBetween, formatMonthDay, todayDateString } from './dates.js';
import { scoreChip } from './rating.js';

const PAGE_SIZE = 100;
const MAX_REVIEW = 100;
const SEARCH_DELAY = 200;
const CUSTOM_KEY = 'lesson-review:custom';

const VIEWS = [
  ['all', '全部'],
  ['marked', '已標記'],
  ['due', '今天到期'],
  ['mistakes', '弱項'],
  ['new', '未標記']
];
const SORTS = [
  ['course', '課程順序'],
  ['next', '下次複習'],
  ['recent', '最近評分'],
  ['score', '分數低到高'],
  ['count', '評分次數']
];
const DEFAULT_SORT = { due: 'next', mistakes: 'next' };

const state = { view: 'all', series: '', lesson: '', q: '', sort: '', limit: PAGE_SIZE };
const expanded = new Set();
const ctx = { catalog: null, rows: [], visible: [], today: '', settings: null, seriesIndex: new Map() };

/* ─────────── 網址 ─────────── */

function readUrl() {
  const params = new URLSearchParams(location.search);
  const view = params.get('view');
  state.view = VIEWS.some(([id]) => id === view) ? view : 'all';
  state.q = (params.get('q') ?? '').slice(0, 200);
  const series = ctx.catalog.seriesById.get(params.get('series') ?? '');
  state.series = series ? series.id : '';
  const lesson = series?.lessons.find((item) => item.n === params.get('lesson'));
  state.lesson = lesson ? lesson.n : '';
  const sort = params.get('sort');
  state.sort = SORTS.some(([id]) => id === sort) ? sort : '';
}

function writeUrl() {
  const params = new URLSearchParams();
  if (state.view !== 'all') params.set('view', state.view);
  if (state.series) params.set('series', state.series);
  if (state.lesson) params.set('lesson', state.lesson);
  if (state.q.trim()) params.set('q', state.q.trim());
  if (state.sort) params.set('sort', state.sort);
  const text = params.toString();
  history.replaceState(null, '', text ? `?${text}` : location.pathname);
}

/* ─────────── 資料 ─────────── */

const normalize = (text) => String(text ?? '').normalize('NFKC').toLowerCase();
const haystacks = new WeakMap();

/** 目錄單位的搜尋文字。標籤會透露解法，只有設定允許顯示時才納入。 */
function haystackOf(unit, withTags) {
  let entry = haystacks.get(unit);
  if (!entry) {
    const number = unit.kind === 'problem' ? unit.id.split('/')[1] : '';
    // 節的 label 去掉編號後是中文短標題（「延遲的數量級」），列上看得到，也要找得到。
    const label = unit.kind === 'section' ? unit.label.replace(/^\d+\s*/, '') : '';
    const base = [unit.title, label, unit.lesson.title, number && `#${number}`, number].filter(Boolean).join('\n');
    entry = { plain: normalize(base), tagged: normalize([base, ...unit.tags].join('\n')) };
    haystacks.set(unit, entry);
  }
  return withTags ? entry.tagged : entry.plain;
}

function makeRow(id, unit, record, today) {
  const removed = !unit;
  const series = unit ? unit.series : ctx.catalog.seriesOf(id);
  const last = lastRating(record);
  const seriesIndex = series ? ctx.seriesIndex.get(series.id) : ctx.seriesIndex.size;
  return {
    id,
    unit,
    removed,
    series,
    record,
    last,
    // 已移除的單位不會進入複習佇列，因此不算到期或弱項，與總覽的統計一致
    due: !removed && Boolean(record) && isDue(record, today),
    weak: !removed && Boolean(record?.is_mistake),
    marked: Boolean(record),
    count: record?.ratings.length ?? 0,
    reviewedToday: Boolean(record) && reviewedOn(record, today),
    title: unit ? unit.title : record?.title || id,
    order: seriesIndex * 100000 + (unit ? unit.order : 50000)
  };
}

function buildRows() {
  const records = getRecords();
  const today = todayDateString();
  const rows = [];
  for (const unit of ctx.catalog.units.values()) {
    rows.push(makeRow(unit.id, unit, Object.hasOwn(records, unit.id) ? records[unit.id] : null, today));
  }
  const removed = Object.keys(records).filter((id) => !ctx.catalog.units.has(id)).sort();
  for (const id of removed) rows.push(makeRow(id, null, records[id], today));
  ctx.rows = rows;
  ctx.today = today;
  ctx.settings = getSettings();
}

function matchesFilters(row, terms) {
  if (state.series && row.series?.id !== state.series) return false;
  if (state.lesson && row.unit?.lesson.n !== state.lesson) return false;
  if (!terms.length) return true;
  const text = row.unit
    ? haystackOf(row.unit, !ctx.settings.hide_tags)
    : normalize(`${row.title}\n${row.id}`);
  return terms.every((term) => text.includes(term));
}

const inView = {
  all: () => true,
  marked: (row) => row.marked,
  due: (row) => row.due,
  mistakes: (row) => row.weak,
  new: (row) => !row.marked
};

const stampOf = (row) => row.last?.at || row.last?.date || '';
const FAR = '9999-12-31';
const SORTERS = {
  course: () => 0,
  next: (a, b) => Number(b.due) - Number(a.due) || Number(b.weak) - Number(a.weak) ||
    (a.record?.next_review || FAR).localeCompare(b.record?.next_review || FAR),
  recent: (a, b) => stampOf(b).localeCompare(stampOf(a)),
  score: (a, b) => (a.last?.score ?? 9) - (b.last?.score ?? 9),
  count: (a, b) => b.count - a.count
};

const effectiveSort = () => state.sort || DEFAULT_SORT[state.view] || 'course';

function compute() {
  const terms = normalize(state.q.trim().replace(/^#/, '')).split(/\s+/).filter(Boolean);
  const base = ctx.rows.filter((row) => matchesFilters(row, terms));
  const counts = {};
  for (const [id] of VIEWS) counts[id] = base.filter(inView[id]).length;
  const by = SORTERS[effectiveSort()];
  const visible = base.filter(inView[state.view]).sort((a, b) => by(a, b) || a.order - b.order || a.id.localeCompare(b.id));
  ctx.visible = visible;
  return counts;
}

/* ─────────── 文字 ─────────── */

const fullDate = (date) => `${date.slice(0, 4)}/${formatMonthDay(date)}`;

function metaText(row) {
  if (row.unit) return `${row.series.name} · Lesson ${row.unit.lesson.n} · ${row.unit.label}`;
  return `${row.series ? `${row.series.name} · ` : ''}${row.id}`;
}

function levelHtml(row) {
  if (!row.last) return '<span class="rv-muted">未標記</span>';
  return `${scoreChip(row.last.score)}<span class="rv-row-line rv-muted">評分 ${row.count} 次</span>`;
}

function nextHtml(row) {
  if (row.removed) return '<span class="rv-muted">原文已移除或改名</span>';
  if (!row.marked) return '<span class="rv-muted">尚未排程</span>';
  const next = row.record.next_review;
  const weak = row.weak ? '<span class="rv-weak">弱項</span>' : '';
  if (row.due) {
    const late = next && next < ctx.today ? daysBetween(next, ctx.today) : 0;
    const sub = late ? `排定 ${formatMonthDay(next)}` : '';
    return `<span class="rv-row-line">${weak}<span class="rv-due">${late ? `逾期 ${late} 天` : '今天到期'}</span></span>` +
      (sub ? `<span class="rv-row-line rv-muted">${escapeHtml(sub)}</span>` : '');
  }
  const first = row.reviewedToday ? '今天已評分' : '';
  if (!next) return `<span class="rv-row-line">${weak}${first}</span>`;
  const line1 = first || `下次 ${formatMonthDay(next)}`;
  const line2 = first ? `下次 ${formatMonthDay(next)}` : relative(next);
  return `<span class="rv-row-line">${weak}${escapeHtml(line1)}</span><span class="rv-row-line rv-muted">${escapeHtml(line2)}</span>`;
}

function relative(date) {
  const n = daysBetween(ctx.today, date);
  if (n <= 0) return '今天';
  if (n === 1) return '明天';
  if (n === 2) return '後天';
  return `${n} 天後`;
}

function ratingNote(rating) {
  const parts = [];
  if (rating.stage === 'code') parts.push('展開過 AC 程式');
  else if (rating.stage === 'ideas') parts.push('展開過解題思路');
  if (rating.auto) parts.push('依展開內容推估');
  return parts.join('，');
}

const detailIds = new Map();
function detailIdOf(id) {
  if (!detailIds.has(id)) detailIds.set(id, `rv-detail-${detailIds.size}`);
  return detailIds.get(id);
}

function detailHtml(row) {
  const record = row.record;
  const history = record
    ? `<ol class="rv-history">${[...record.ratings].reverse().map((rating) => `
        <li>
          <span class="rv-history-date rv-num">${escapeHtml(fullDate(rating.date))}</span>
          ${scoreChip(rating.score)}
          <span class="rv-muted">${escapeHtml(ratingNote(rating))}</span>
        </li>`).join('')}</ol>`
    : '<p class="rv-muted rv-detail-empty">尚未標記。讀完原文後，可在文章頁右下角的面板評分，也可以直接在複習頁標記。</p>';
  const canSchedule = row.marked && !row.removed && !row.due && !row.reviewedToday;
  const actions = [];
  if (!row.removed) {
    actions.push(`<a class="rv-btn rv-btn-primary rv-btn-sm" href="${escapeHtml(pageUrl('session', { mode: 'custom', ids: row.id }))}">${row.marked ? '現在複習' : '開始標記'}</a>`);
  }
  if (canSchedule) actions.push('<button type="button" class="rv-btn rv-btn-sm" data-act="schedule">排進今天</button>');
  if (row.marked) actions.push('<button type="button" class="rv-btn rv-btn-sm rv-btn-danger" data-act="delete">刪除紀錄</button>');
  const first = record?.first_seen ? `<span class="rv-hint">第一次標記：${escapeHtml(fullDate(record.first_seen))}</span>` : '';
  const removedNote = row.removed
    ? '<p class="rv-hint rv-detail-note">這一項對應的小節已不在目錄中，不會排入複習，只能刪除紀錄。</p>'
    : '';
  return `
    <div class="rv-detail" id="${detailIdOf(row.id)}">
      ${history}
      ${removedNote}
      <div class="rv-btn-row rv-detail-actions">${actions.join('')}${first}</div>
    </div>`;
}

function cfTagClass(tag) {
  const match = /^CF\s+(\d+)$/.exec(tag);
  if (!match) return '';
  const r = Number(match[1]);
  if (r < 1200) return ' rv-cf cf-newbie';
  if (r < 1400) return ' rv-cf cf-pupil';
  if (r < 1600) return ' rv-cf cf-specialist';
  if (r < 1900) return ' rv-cf cf-expert';
  if (r < 2100) return ' rv-cf cf-cm';
  if (r < 2400) return ' rv-cf cf-master';
  return ' rv-cf cf-gm';
}

function rowHtml(row) {
  const open = expanded.has(row.id);
  const tags = row.unit && !ctx.settings.hide_tags && row.unit.tags.length
    ? `<span class="rv-tags">${row.unit.tags.map((tag) => `<span class="rv-tag${cfTagClass(tag)}">${escapeHtml(tag)}</span>`).join('')}</span>`
    : '';
  const open_link = row.unit
    ? `<a class="rv-icon-btn rv-row-open" data-act="open" href="${escapeHtml(unitUrl(row.unit))}" target="_blank" rel="noopener" title="開啟原文" aria-label="開啟原文：${escapeHtml(row.title)}">${ICONS.external}</a>`
    : '<span class="rv-row-open"></span>';
  return `<li class="rv-row${open ? ' is-open' : ''}${row.removed ? ' is-removed' : ''}" data-id="${escapeHtml(row.id)}">
    <div class="rv-row-main">
      <button type="button" class="rv-row-toggle" data-act="toggle" aria-expanded="${open}" aria-controls="${detailIdOf(row.id)}">
        <span class="rv-row-chev" aria-hidden="true">${ICONS.chevron}</span>
        <span class="rv-row-text">
          <span class="rv-row-name">${escapeHtml(row.title)}</span>
          <span class="rv-meta rv-row-meta">${escapeHtml(metaText(row))}</span>
          ${tags}
        </span>
      </button>
      <div class="rv-row-state">
        <div class="rv-row-level">${levelHtml(row)}</div>
        <div class="rv-row-next">${nextHtml(row)}</div>
      </div>
      ${open_link}
    </div>
    ${open ? detailHtml(row) : ''}
  </li>`;
}

/* ─────────── 畫面 ─────────── */

// id → { html, el }。內容沒變的列沿用原本的元素，焦點與捲動才不會被重畫打斷。
const rowCache = new Map();
const template = document.createElement('template');

function reconcileList(rows) {
  const list = $('#list');
  const active = document.activeElement;
  const focus = active && list.contains(active)
    ? { id: active.closest('li')?.dataset.id, act: active.dataset.act ?? null }
    : null;

  const shown = new Set();
  const elements = rows.map((row) => {
    shown.add(row.id);
    const html = rowHtml(row);
    let entry = rowCache.get(row.id);
    if (!entry || entry.html !== html) {
      template.innerHTML = html;
      entry = { html, el: template.content.firstElementChild };
      rowCache.set(row.id, entry);
    }
    return entry.el;
  });
  for (const id of [...rowCache.keys()]) if (!shown.has(id)) rowCache.delete(id);

  let ref = list.firstElementChild;
  for (const el of elements) {
    if (el === ref) ref = ref.nextElementSibling;
    else list.insertBefore(el, ref);
  }
  while (ref) {
    const next = ref.nextElementSibling;
    ref.remove();
    ref = next;
  }

  if (focus && !list.contains(document.activeElement)) restoreFocus(list, focus);
}

function restoreFocus(list, { id, act }) {
  const li = [...list.children].find((el) => el.dataset.id === id);
  if (!li) return;
  const target = (act && li.querySelector(`[data-act="${act}"]`)) || li.querySelector('[data-act="toggle"]');
  target?.focus({ preventScroll: true });
}

function fillSelect(select, options, value) {
  const html = options.map(([id, label]) => `<option value="${escapeHtml(id)}">${escapeHtml(label)}</option>`).join('');
  if (select.innerHTML !== html) select.innerHTML = html;
  select.value = value;
}

let lessonOptionsFor = null;

function syncControls(counts) {
  for (const button of $$('#views button')) {
    button.setAttribute('aria-pressed', String(button.dataset.view === state.view));
    $('[data-count]', button).textContent = String(counts[button.dataset.view]);
  }
  $('#series').value = state.series;
  const series = ctx.catalog.seriesById.get(state.series);
  $('#lesson-field').hidden = !series;
  if (series && lessonOptionsFor !== series.id) {
    fillSelect($('#lesson'), [['', '全部課程'], ...series.lessons.map((lesson) => [lesson.n, `Lesson ${lesson.n}　${lesson.title}`])], state.lesson);
    lessonOptionsFor = series.id;
  }
  if (series) $('#lesson').value = state.lesson;
  else lessonOptionsFor = null;
  $('#sort').value = effectiveSort();
}

function render() {
  if (!ctx.catalog) return;
  buildRows();
  const counts = compute();
  syncControls(counts);

  const total = ctx.visible.length;
  const shown = ctx.visible.slice(0, state.limit);
  reconcileList(shown);
  $('#list-card').hidden = total === 0;

  const removed = ctx.visible.filter((row) => row.removed).length;
  $('#result-count').textContent = total
    ? `共 ${total} 項${removed ? `，含 ${removed} 項原文已移除的紀錄` : ''}`
    : '';

  const more = total - shown.length;
  $('#more').hidden = more <= 0;
  $('#more-btn').textContent = `顯示更多（還有 ${more} 項）`;

  const reviewable = ctx.visible.filter((row) => !row.removed);
  const n = Math.min(reviewable.length, MAX_REVIEW);
  const button = $('#review-these');
  button.hidden = n === 0;
  button.textContent = reviewable.length > MAX_REVIEW ? `複習前 ${MAX_REVIEW} 項` : `複習這 ${n} 項`;

  renderEmpty(total);
}

function renderEmpty(total) {
  const box = $('#empty');
  box.hidden = total > 0;
  if (total > 0) return;
  const filtered = Boolean(state.q.trim() || state.series || state.lesson);
  const messages = {
    all: ['目錄中沒有項目', ''],
    marked: ['還沒有已標記的項目', '在文章頁讀完一節後，從右下角的面板評分，這裡就會出現紀錄。'],
    due: ['今天沒有到期的項目', '尚未到期的項目可以在總覽提前複習。'],
    mistakes: ['目前沒有弱項', '連續兩天評 2 分以下的項目會列為弱項。'],
    new: ['全部項目都已標記', '']
  };
  const [title, body] = filtered ? ['沒有符合條件的項目', '調整搜尋文字或篩選條件後再試。'] : messages[state.view];
  const clear = filtered ? '<button type="button" class="rv-btn" data-act="clear">清除篩選</button>' : '';
  const all = !filtered && state.view !== 'all' ? '<button type="button" class="rv-btn" data-act="all">查看全部</button>' : '';
  box.innerHTML = `<h2>${escapeHtml(title)}</h2>${body ? `<p>${escapeHtml(body)}</p>` : ''}${clear || all ? `<div class="rv-btn-row">${clear}${all}</div>` : ''}`;
}

function showError(error) {
  const box = $('#status');
  const file = location.protocol === 'file:';
  box.hidden = false;
  $('#app').hidden = true;
  box.innerHTML = `<h2>無法載入課程目錄</h2>
    <p>${escapeHtml(file ? '請透過網站或本機伺服器開啟這個頁面。' : error?.message || '請檢查網路連線後再試。')}</p>
    <div class="rv-btn-row"><button type="button" class="rv-btn rv-btn-primary" id="retry">重新載入</button></div>`;
  $('#retry').addEventListener('click', () => {
    box.innerHTML = '<p>載入中⋯⋯</p>';
    start();
  });
}

/* ─────────── 操作 ─────────── */

function setState(patch, { resetLimit = true } = {}) {
  Object.assign(state, patch);
  if (resetLimit) state.limit = PAGE_SIZE;
  writeUrl();
  render();
}

function rowOf(id) {
  return ctx.rows.find((row) => row.id === id) ?? null;
}

function fail(error) {
  toast(error?.message || String(error), { type: 'error' });
}

function undoRestore(id, previous, expectedAt, message) {
  try {
    restoreRecord(id, previous, { expectedAt });
    toast(message);
  } catch (error) {
    fail(error);
  }
}

async function deleteRow(id) {
  const row = rowOf(id);
  if (!row?.record) return;
  const ok = await confirmDialog({
    title: '刪除這筆紀錄',
    message: `「${row.title}」的 ${row.count} 次評分與排程會一併刪除，${row.removed ? '清單中不再列出。' : '之後回到未標記。'}`,
    confirmText: '刪除',
    danger: true
  });
  if (!ok) return;
  let removed;
  try {
    removed = deleteRecord(id);
  } catch (error) {
    fail(error);
    return;
  }
  if (!removed) {
    toast('這筆紀錄已經不存在');
    return;
  }
  expanded.delete(id);
  render();
  toast('已刪除紀錄', {
    action: { label: '復原', onClick: () => undoRestore(id, removed, null, '已復原紀錄') }
  });
}

function scheduleRow(id) {
  const row = rowOf(id);
  if (!row?.record) return;
  const previous = structuredClone(row.record);
  const expectedAt = lastRating(previous)?.at ?? '';
  try {
    scheduleToday(id);
  } catch (error) {
    fail(error);
    return;
  }
  toast('已排進今天的複習', {
    action: { label: '復原', onClick: () => undoRestore(id, previous, expectedAt, '已復原排程') }
  });
}

function reviewThese() {
  const ids = ctx.visible.filter((row) => !row.removed).slice(0, MAX_REVIEW).map((row) => row.id);
  if (!ids.length) return;
  try {
    sessionStorage.setItem(CUSTOM_KEY, JSON.stringify(ids));
  } catch {
    toast('瀏覽器不允許暫存資料，無法開始自選複習', { type: 'error' });
    return;
  }
  location.assign(pageUrl('session', { mode: 'custom' }));
}

function clearFilters() {
  $('#q').value = '';
  setState({ q: '', series: '', lesson: '' });
}

function onListClick(event) {
  const li = event.target.closest('#list > li');
  if (!li) return;
  const id = li.dataset.id;
  const control = event.target.closest('[data-act]');
  const act = control?.dataset.act;
  if (act === 'open') return;
  if (act === 'schedule') return scheduleRow(id);
  if (act === 'delete') return void deleteRow(id);
  if (event.target.closest('a, button')) return;
  // 點選列上的空白處也能展開，鍵盤使用者則透過展開按鈕。
  if (event.target.closest('.rv-row-main')) toggleRow(id);
}

function toggleRow(id) {
  if (expanded.has(id)) expanded.delete(id);
  else expanded.add(id);
  render();
}

function bind() {
  const list = $('#list');
  list.addEventListener('click', (event) => {
    if (event.target.closest('[data-act="toggle"]')) {
      toggleRow(event.target.closest('li').dataset.id);
      return;
    }
    onListClick(event);
  });

  for (const button of $$('#views button')) {
    button.addEventListener('click', () => setState({ view: button.dataset.view }));
  }
  $('#series').addEventListener('change', (event) => setState({ series: event.target.value, lesson: '' }));
  $('#lesson').addEventListener('change', (event) => setState({ lesson: event.target.value }));
  $('#sort').addEventListener('change', (event) => setState({ sort: event.target.value }));

  let timer = null;
  let composing = false;
  const apply = () => {
    clearTimeout(timer);
    setState({ q: $('#q').value });
  };
  $('#q').addEventListener('input', () => {
    if (composing) return;
    clearTimeout(timer);
    timer = setTimeout(apply, SEARCH_DELAY);
  });
  $('#q').addEventListener('compositionstart', () => { composing = true; });
  $('#q').addEventListener('compositionend', () => {
    composing = false;
    clearTimeout(timer);
    timer = setTimeout(apply, SEARCH_DELAY);
  });

  $('#more-btn').addEventListener('click', () => {
    const before = state.limit;
    state.limit += PAGE_SIZE;
    render();
    const first = $('#list').children[before];
    first?.querySelector('[data-act="toggle"]')?.focus({ preventScroll: true });
  });
  $('#review-these').addEventListener('click', reviewThese);
  $('#empty').addEventListener('click', (event) => {
    const act = event.target.closest('[data-act]')?.dataset.act;
    if (act === 'clear') clearFilters();
    if (act === 'all') setState({ view: 'all' });
  });
}

function initControls() {
  fillSelect($('#series'), [['', '全部系列'], ...ctx.catalog.series.map((series) => [series.id, series.name])], state.series);
  fillSelect($('#sort'), SORTS, effectiveSort());
  $('#q').value = state.q;
  const total = ctx.catalog.units.size;
  $('#head-note').textContent = `目錄共 ${total} 個小節與題目。可依狀態篩選、查看評分歷史，也可以挑選項目自選複習。`;
}

let started = false;

async function start() {
  try {
    ctx.catalog = await loadCatalog();
  } catch (error) {
    showError(error);
    return;
  }
  if (started) return;
  started = true;
  ctx.catalog.series.forEach((series, index) => ctx.seriesIndex.set(series.id, index));
  readUrl();
  initControls();
  bind();
  $('#status').hidden = true;
  $('#app').hidden = false;
  render();

  onStoreChange((name) => {
    if (name === 'records' || name === 'settings') render();
  });
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') render();
  });
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) render();
  });
}

start();
