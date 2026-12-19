/* ============================================================
 * 複習系統 — 集中式複習頁
 * 一次一張卡：先回想，再展開原文對照，最後評分。評分立刻存檔，中途離開不會遺失。
 * 參數：?mode=today|extra|mistakes|ahead|custom，&series=<id>，&ids=a,b（視為 custom）。
 * 原文由 content.js 從課程頁取出；佇列由 queue.js 產生。
 * ============================================================ */
import { $, ICONS, escapeHtml, toast } from './ui.js';
import { RatingControl, doneInfo, progressInfo, scoreChip } from './rating.js';
import { SITE_ROOT, loadCatalog, loadQuestions, pageUrl, unitUrl } from './catalog.js';
import { buildQueue, recordsOf } from './queue.js';
import { activateStyles, loadUnitContent, preload } from './content.js';
import {
  capFor,
  getRecord,
  getRecords,
  getSettings,
  onStoreChange,
  restoreRecord,
  submitRating
} from './store.js';
import { autoScore, scoreLabel, stageOf } from './score.js';
import { lastRating, nextUpcoming } from './scheduler.js';
import { formatMonthDay, msUntilNextLocalMidnight, relativeDay, todayDateString } from './dates.js';

const MODES = {
  today: '今日複習',
  extra: '繼續複習',
  mistakes: '弱項複習',
  ahead: '提前複習',
  custom: '自選複習'
};
const CUSTOM_KEY = 'lesson-review:custom';
const MAX_CUSTOM = 200;
const ADVANCE_MS = 1600;
const MOVE_CANCEL_PX = 12;

const root = $('#rv-root');

let catalog = null;
let settings = null;
let params = null;
let view = 'loading'; // loading | error | empty | card | summary
let S = null; // 這一輪複習
let C = null; // 目前的卡片
let els = null; // 複習畫面上的固定元件
let rating = null; // RatingControl
let advanceTimer = null;
let midnightTimer = null;
let initSeq = 0;

/* ─────────── 小工具 ─────────── */

const html = (text) => {
  const template = document.createElement('template');
  template.innerHTML = text;
  return template.content;
};

const wordOf = (units) => {
  const kinds = new Set(units.map((unit) => unit.kind));
  if (kinds.size !== 1) return '項';
  return kinds.has('problem') ? '題' : '節';
};

const unitsOfIds = (ids) => ids.map((id) => catalog.units.get(id)).filter(Boolean);

const seriesId = () => params?.series?.id ?? null;

function scopeSeries() {
  return params.series ? [params.series] : catalog.series;
}

function capsOf(scope) {
  return Object.fromEntries(scope.map((series) => [series.id, capFor(series, settings)]));
}

function modeName() {
  const name = MODES[params.mode];
  return params.series ? `${params.series.name} · ${name}` : name;
}

const modeNameHtml = () => escapeHtml(modeName()).replace(' · ', '<span class="rv-dot">·</span>');

function setTitle(text) {
  document.title = `${text} — 複習中心`;
}

function unitTitleOf(id) {
  return catalog.units.get(id)?.title ?? getRecord(id)?.title ?? id;
}

function btnLink(label, href, kind = '') {
  return `<a class="rv-btn${kind ? ` rv-btn-${kind}` : ''}" href="${escapeHtml(href)}">${escapeHtml(label)}</a>`;
}

function btnAct(label, act, kind = '') {
  return `<button type="button" class="rv-btn${kind ? ` rv-btn-${kind}` : ''}" data-act="${act}">${escapeHtml(label)}</button>`;
}

function clearTimers() {
  document.documentElement.style.removeProperty('--rv-dock-h');
  cancelAutoAdvance();
  clearTimeout(midnightTimer);
  midnightTimer = null;
}

/* ─────────── 參數與佇列 ─────────── */

function readCustom() {
  try {
    const list = JSON.parse(sessionStorage.getItem(CUSTOM_KEY) ?? '[]');
    return Array.isArray(list) ? list.filter((id) => typeof id === 'string') : [];
  } catch {
    return [];
  }
}

function parseParams() {
  const query = new URLSearchParams(location.search);
  const series = catalog.seriesById.get(query.get('series') ?? '') ?? null;
  let mode = Object.hasOwn(MODES, query.get('mode')) ? query.get('mode') : 'today';
  let ids = null;
  if (query.has('ids')) {
    ids = query.get('ids').split(',').map((id) => id.trim()).filter(Boolean);
    mode = 'custom';
  } else if (mode === 'custom') {
    ids = readCustom();
  }
  return { mode, series, ids };
}

function buildSessionQueue(records) {
  if (params.mode === 'custom') {
    const unique = [...new Set(params.ids ?? [])].filter((id) => catalog.units.has(id));
    return unique.slice(0, MAX_CUSTOM);
  }
  const scope = scopeSeries();
  return buildQueue(params.mode, scope, records, capsOf(scope));
}

/* ─────────── 啟動 ─────────── */

async function init() {
  const seq = ++initSeq;
  clearTimers();
  S = null;
  C = null;
  if (view !== 'empty') {
    view = 'loading';
    root.innerHTML = '<p class="rv-muted rv-loading" role="status">載入中…</p>';
  }
  try {
    catalog = await loadCatalog();
  } catch (error) {
    if (seq === initSeq) renderLoadError(error);
    return;
  }
  if (seq !== initSeq) return;
  settings = getSettings();
  params = parseParams();
  const records = getRecords();
  const queue = buildSessionQueue(records);
  if (queue.length) startSession(queue);
  else renderEmpty(records);
  scheduleMidnight();
}

/** 頁面開著跨過午夜時，更新依日期計算的文字（到期狀態、今天的佇列）。進行中的這一輪不重排。 */
function scheduleMidnight() {
  clearTimeout(midnightTimer);
  midnightTimer = setTimeout(onDayChange, msUntilNextLocalMidnight());
}

function onDayChange() {
  if (view === 'empty') {
    init();
    return;
  }
  if (view === 'summary') renderSummary({ first: false });
  else if (view === 'card' && C) refreshCard();
  scheduleMidnight();
}

function refreshCard() {
  if (C.phase === 'ready') {
    C.record = getRecord(C.id);
    syncRating();
  }
  updateStatus();
}

function renderLoadError(error) {
  view = 'error';
  setTitle('無法載入');
  const file = location.protocol === 'file:';
  root.innerHTML = `
    <section class="rv-panel rv-empty">
      <h1>無法載入課程目錄</h1>
      <p>${escapeHtml(file ? '請透過網站或本機伺服器開啟這個頁面。' : error?.message || '請檢查網路連線後重新載入。')}</p>
      <div class="rv-btn-row">${btnAct('重新載入', 'reload', 'primary')}</div>
    </section>`;
}

/* ─────────── 空佇列 ─────────── */

function renderEmpty(records) {
  view = 'empty';
  const today = todayDateString();
  const scope = scopeSeries();
  const scoped = Object.assign({}, ...scope.map((series) => recordsOf(series, records)));
  const total = Object.keys(scoped).length;
  const word = wordOf(scope.flatMap((series) => series.units));
  const caps = capsOf(scope);
  const aheadCount = buildQueue('ahead', scope, records, caps).length;
  const series = seriesId();
  const overview = pageUrl('overview', { series });
  const aheadButton = aheadCount
    ? btnLink(`提前複習（${aheadCount}）`, pageUrl('session', { mode: 'ahead', series }), 'primary')
    : '';

  let title;
  let body;
  let actions;
  if (params.mode === 'custom') {
    title = '沒有可複習的項目';
    body = '沒有指定項目，或指定的項目已不在課程目錄中。';
    actions = btnLink('前往清單', pageUrl('items'), 'primary') + btnLink('回到總覽', overview);
  } else if (!total) {
    title = '還沒有複習紀錄';
    body = '在文章頁讀完一節或一題後，於右下角的面板選擇 1 到 5 分，系統就會安排下次複習的日期。';
    actions = btnLink('前往文章入口', new URL('index.html', SITE_ROOT).href, 'primary') + btnLink('回到總覽', overview);
  } else if (params.mode === 'mistakes') {
    title = '目前沒有弱項';
    body = '連續兩天評 2 分以下的項目會列為弱項，之後每天都會排入複習。';
    actions = btnLink('回到總覽', overview, 'primary');
  } else if (params.mode === 'ahead') {
    title = '沒有可提前複習的項目';
    body = '目前沒有已排程且尚未到期的項目。';
    actions = btnLink('回到總覽', overview, 'primary');
  } else if (params.mode === 'extra') {
    title = '沒有需要繼續複習的項目';
    body = '到期的項目都已排進今日複習，或今天已經複習完。';
    actions = aheadButton + btnLink('回到總覽', overview, aheadButton ? '' : 'primary');
  } else {
    const extra = buildQueue('extra', scope, records, caps).length;
    if (extra) {
      title = '今日額度已完成';
      body = `已達每日上限，還有 ${extra} ${word}到期，明天會優先排入；也可以現在繼續。`;
      actions = btnLink(`現在繼續（${extra}）`, pageUrl('session', { mode: 'extra', series }), 'primary') +
        btnLink('回到總覽', overview);
    } else {
      const next = nextUpcoming(scoped, today);
      title = '今天沒有要複習的項目';
      body = next
        ? `下次複習：${formatMonthDay(next.date)}，${next.count} ${word}。`
        : '目前沒有已排程的項目。';
      actions = aheadButton + btnLink('回到總覽', overview, aheadButton ? '' : 'primary');
    }
  }

  setTitle(title);
  root.innerHTML = `
    <section class="rv-panel rv-empty">
      <p class="rv-meta">${escapeHtml(modeName())}</p>
      <h1>${escapeHtml(title)}</h1>
      <p>${escapeHtml(body)}</p>
      <div class="rv-btn-row">${actions}</div>
    </section>`;
}

/* ─────────── 複習畫面 ─────────── */

function startSession(queue) {
  S = {
    queue,
    index: 0,
    token: 0,
    startedAt: new Date().toISOString(),
    results: new Map(), // id → { score, auto, record, elsewhere? }
    skipped: new Set(),
    finished: false,
    writing: false,
    rest: []
  };
  renderShell();
  showCard();
}

function renderShell() {
  view = 'card';
  root.innerHTML = `
    <div class="rv-sess">
      <div class="rv-sess-bar">
        <p class="rv-sess-mode">${modeNameHtml()}</p>
        <p class="rv-sess-pos rv-num" data-el="pos"></p>
        <p class="rv-sess-stats" data-el="stats"></p>
        <button type="button" class="rv-btn rv-btn-sm rv-sess-end" data-act="end">結束</button>
      </div>
      <div class="rv-progress" role="progressbar" aria-label="複習進度" aria-valuemin="0" data-el="progress"><i data-el="fill"></i></div>
      <article class="rv-card" data-el="card">
        <header class="rv-card-head">
          <div class="rv-card-metarow">
            <p class="rv-meta" data-el="meta"></p>
            <button type="button" class="rv-btn rv-btn-sm" data-act="tags" data-el="tags" hidden>顯示標籤</button>
          </div>
          <h1 class="rv-card-title" tabindex="-1" data-el="title"></h1>
          <div class="rv-card-sub">
            <p class="rv-card-status" data-el="status"></p>
            <a class="rv-open" data-el="open" target="_blank" rel="noopener">開啟原文${ICONS.external}</a>
          </div>
        </header>
        <div class="rv-card-body" tabindex="-1" data-el="body"></div>
        <div class="rv-dock" data-el="dock">
          <div data-el="rating"></div>
          <button type="button" class="rv-btn rv-skip" data-act="skip">跳過</button>
        </div>
      </article>
      <p class="rv-keys" data-el="keys"></p>
    </div>`;
  els = {};
  for (const el of root.querySelectorAll('[data-el]')) els[el.dataset.el] = el;
  rating = new RatingControl(els.rating, { onSubmit: onSubmitRating });
  new ResizeObserver(() => {
    const height = els.dock.hidden ? 0 : els.dock.offsetHeight;
    document.documentElement.style.setProperty('--rv-dock-h', `${height}px`);
  }).observe(els.dock);
}

const tagsHidden = () => settings.hide_tags && !C.showTags;

function showCard() {
  cancelAutoAdvance();
  const id = S.queue[S.index];
  const unit = catalog.units.get(id);
  const problem = unit.kind === 'problem';
  const needsQuestions = !problem && Boolean(unit.series.questions);
  const c = {
    token: ++S.token,
    id,
    unit,
    record: getRecord(id),
    phase: 'ready', // ready | done
    load: 'loading', // loading | ready | error
    content: null,
    error: null,
    revealed: problem,
    viewed: { ideas: false, code: false },
    showTags: false,
    questions: [],
    questionsReady: !needsQuestions,
    result: null,
    undoing: false
  };
  C = c;
  els.dock.hidden = false;
  renderHead();
  renderBody();
  syncRating({ resetSelection: true });
  renderKeys();
  updateBar();
  window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
  els.title.focus({ preventScroll: true });

  loadContent(c);
  if (needsQuestions) {
    loadQuestions(unit.series).then((map) => {
      if (C !== c) return;
      c.questions = map.get(id) ?? [];
      c.questionsReady = true;
      if (c.phase !== 'done') renderBody();
    });
  }
  const upcoming = catalog.units.get(S.queue[S.index + 1]);
  if (upcoming) preload(upcoming);
}

function renderHead() {
  const { unit } = C;
  els.meta.textContent = `${unit.series.name} · Lesson ${unit.lesson.n} · ${unit.label}`;
  els.title.textContent = unit.title;
  els.open.href = unitUrl(unit);
  els.tags.hidden = !(unit.kind === 'problem' && unit.tags.length && tagsHidden());
  updateStatus();
}

function updateStatus() {
  const info = progressInfo(C.record);
  els.status.textContent = info.text;
  els.status.classList.toggle('rv-due', info.due);
}

function updateBar() {
  const total = S.queue.length;
  const position = Math.min(S.index + 1, total);
  const passed = S.index + (C?.phase === 'done' ? 1 : 0);
  els.pos.textContent = `${position} / ${total}`;
  els.stats.textContent = `已評分 ${S.results.size}，跳過 ${S.skipped.size}`;
  els.fill.style.width = `${Math.round((passed / total) * 100)}%`;
  els.progress.setAttribute('aria-valuemax', String(total));
  els.progress.setAttribute('aria-valuenow', String(passed));
  setTitle(`${modeName()} ${position}/${total}`);
}

function renderKeys() {
  const problem = C?.unit.kind === 'problem';
  const keys = [
    ['1–5', '評分'],
    ['Enter', '送出'],
    problem ? ['H', '解題思路'] : ['E', '顯示內容'],
    ...(problem ? [['A', 'AC 程式']] : []),
    ['S', '跳過'],
    ['Z', '復原']
  ];
  els.keys.innerHTML = keys.map(([key, text]) => `<span><kbd>${key}</kbd> ${text}</span>`).join('');
}

/* ─────────── 內容區 ─────────── */

function suggestedScore() {
  return C.unit.kind === 'problem' && settings.auto_score ? autoScore(C.viewed) : null;
}

function syncRating({ resetSelection = false } = {}) {
  rating.update({
    kind: C.unit.kind,
    history: C.record?.ratings ?? [],
    suggested: suggestedScore(),
    ...(resetSelection ? { selected: null } : {})
  });
}

function questionsHtml(c) {
  if (!c.questions.length) return '';
  const items = c.questions.map((text) => `<li>${escapeHtml(text)}</li>`).join('');
  return c.revealed
    ? `<div class="rv-recall rv-recall-compact"><p class="rv-recall-lead">回想題</p><ol class="rv-questions">${items}</ol></div>`
    : `<ol class="rv-questions">${items}</ol>`;
}

function errorHtml(c) {
  return `
    <div class="rv-load-error" role="alert">
      <h2>無法顯示內容</h2>
      <p>${escapeHtml(c.error?.message || '載入原文時發生錯誤。')}</p>
      <div class="rv-btn-row">
        ${btnAct('重試', 'retry', 'primary')}
        <a class="rv-btn" href="${escapeHtml(unitUrl(c.unit))}" target="_blank" rel="noopener">開啟原文</a>
      </div>
      <p class="rv-hint">仍可依記憶評分。</p>
    </div>`;
}

const skeletonHtml = () =>
  '<div class="rv-skeleton" role="status" aria-label="載入中"><i></i><i></i><i></i><i class="rv-short"></i></div>';

function renderBody() {
  const c = C;
  const frag = document.createDocumentFragment();
  if (c.phase === 'done') {
    frag.append(html(doneHtml(c)));
  } else if (c.unit.kind === 'problem' || c.revealed) {
    if (c.unit.kind !== 'problem') frag.append(html(questionsHtml(c)));
    if (c.load === 'ready') frag.append(c.content.element);
    else frag.append(html(c.load === 'error' ? errorHtml(c) : skeletonHtml()));
  } else if (c.questionsReady) {
    const lead = c.questions.length ? '先在心中回答，再展開原文對照。' : '先回想這一節的重點，再展開原文對照。';
    frag.append(html(`
      <div class="rv-recall">
        <p class="rv-recall-lead">${lead}</p>
        ${questionsHtml(c)}
      </div>`));
    frag.append(html(c.load === 'error'
      ? errorHtml(c)
      : `<div class="rv-btn-row"><button type="button" class="rv-btn rv-btn-primary" data-act="reveal">顯示內容</button></div>`));
  }
  els.body.replaceChildren(frag);
}

async function loadContent(c, { previous = null } = {}) {
  if (!previous) {
    c.load = 'loading';
    c.error = null;
  }
  const hidden = tagsHidden();
  try {
    const content = await loadUnitContent(c.unit, { hideTags: hidden });
    if (C !== c) return;
    await activateStyles(content.styles);
    if (C !== c) return;
    if (hidden !== tagsHidden()) {
      // 載入途中標籤的顯示設定變了，以新的設定再取一次。
      loadContent(c, { previous });
      return;
    }
    for (const key of ['ideas', 'code']) {
      if (previous?.folds[key]?.open && content.folds[key]) content.folds[key].open = true;
    }
    bindFolds(c, content);
    c.content = content;
    c.load = 'ready';
  } catch (error) {
    if (C !== c) return;
    if (previous) return; // 重新取得失敗時保留原本的內容
    c.load = 'error';
    c.error = error;
  }
  if (c.phase !== 'done') renderBody();
}

/** 展開過的摺疊區記入 viewed，推估分數隨之改變。toggle 不冒泡，所以用 capture。 */
function bindFolds(c, content) {
  content.element.addEventListener('toggle', (event) => {
    if (!event.target.open) return;
    if (event.target === content.folds.ideas) c.viewed.ideas = true;
    else if (event.target === content.folds.code) c.viewed.code = true;
    else return;
    if (C === c && c.phase === 'ready') syncRating();
  }, true);
}

function reveal() {
  if (!C || C.phase !== 'ready' || C.unit.kind === 'problem' || C.revealed) return;
  C.revealed = true;
  renderBody();
  els.body.focus({ preventScroll: true });
}

function retry() {
  if (!C || C.load !== 'error') return;
  loadContent(C);
  renderBody();
}

function showTags() {
  if (!C || C.unit.kind !== 'problem') return;
  C.showTags = true;
  els.tags.hidden = true;
  if (C.load === 'ready') loadContent(C, { previous: C.content });
}

function toggleFold(key) {
  if (!C || C.phase !== 'ready' || C.load !== 'ready') return;
  const fold = C.content.folds[key];
  if (fold) fold.open = !fold.open;
}

/* ─────────── 評分、復原、略過 ─────────── */

function onSubmitRating({ score, auto }) {
  const c = C;
  if (!c || c.phase !== 'ready') return;
  S.writing = true;
  let result;
  try {
    result = submitRating(
      c.id,
      { score, auto, stage: c.unit.kind === 'problem' ? stageOf(c.viewed) : null },
      { title: c.unit.title, href: `${c.unit.path}#${c.unit.anchor}` }
    );
  } finally {
    S.writing = false;
  }
  c.record = result.record;
  c.result = { previous: result.previous, rating: result.rating, record: result.record, undoNote: '', countdown: true };
  c.phase = 'done';
  S.results.set(c.id, { score, auto, record: result.record });
  S.skipped.delete(c.id);
  els.dock.hidden = true;
  renderBody();
  updateStatus();
  updateBar();
  els.body.querySelector('[data-act="next"]')?.focus({ preventScroll: true });
  startAutoAdvance(c);
}

function doneHtml(c) {
  const { record, rating: given, undoNote } = c.result;
  const info = doneInfo({ record, rating: given });
  const last = S.index >= S.queue.length - 1;
  return `
    <div class="rv-done" role="status">
      <span class="rv-done-icon">${ICONS.check}</span>
      <h2 class="rv-done-title">${escapeHtml(info.title)}</h2>
      <p class="rv-done-next">下次複習：<strong>${escapeHtml(info.next)}</strong></p>
      ${info.note ? `<p class="rv-done-note">${escapeHtml(info.note)}</p>` : ''}
      ${undoNote ? `<p class="rv-done-warn">${escapeHtml(undoNote)}</p>` : ''}
      <div class="rv-btn-row">
        ${undoNote ? '' : `<button type="button" class="rv-btn" data-act="undo">${ICONS.undo}復原</button>`}
        <button type="button" class="rv-btn rv-btn-primary" data-act="next">${last ? '查看總結' : '下一項'}</button>
      </div>
      ${c.result.countdown ? `<div class="rv-countdown" aria-hidden="true"><i style="--dur:${ADVANCE_MS}ms"></i></div>` : ''}
    </div>`;
}

function undo() {
  const c = C;
  if (!c || c.phase !== 'done' || c.undoing || c.result?.undoNote) return;
  cancelAutoAdvance();
  c.undoing = true;
  S.writing = true;
  try {
    restoreRecord(c.id, c.result.previous, { expectedAt: c.result.rating.at });
    c.record = getRecord(c.id);
    c.phase = 'ready';
    c.result = null;
    S.results.delete(c.id);
    els.dock.hidden = false;
    renderBody();
    updateStatus();
    syncRating();
    updateBar();
    els.title.focus({ preventScroll: true });
  } catch (error) {
    if (error?.code === 'CONFLICT') {
      // 其他分頁剛重新評分，以那次的紀錄為準。
      const current = getRecord(c.id);
      const last = lastRating(current);
      c.record = current;
      if (current && last) {
        S.results.set(c.id, { score: last.score, auto: Boolean(last.auto), record: current });
        c.result.record = current;
        c.result.undoNote = `這一項剛在其他分頁重新評分（${scoreLabel(last.score)}），已保留那次的紀錄，下次複習 ${formatMonthDay(current.next_review, { weekday: false })}。`;
      } else {
        c.result.undoNote = error.message;
      }
    } else {
      c.result.undoNote = `復原失敗：${error?.message || error}`;
    }
    renderBody();
    updateStatus();
    updateBar();
    els.body.querySelector('[data-act="next"]')?.focus({ preventScroll: true });
  } finally {
    c.undoing = false;
    S.writing = false;
  }
}

function skip() {
  if (!C || C.phase !== 'ready' || S.finished) return;
  S.skipped.add(C.id);
  advance();
}

function next() {
  if (!C || C.phase !== 'done' || S.finished) return;
  cancelAutoAdvance();
  advance();
}

/** 其他分頁在這輪開始後評分過的項目，直接算已完成，不再要求評分。 */
function ratedElsewhere(id) {
  if (S.results.has(id)) return null;
  const last = lastRating(getRecord(id));
  return last?.at && last.at > S.startedAt ? last : null;
}

function advance() {
  if (S.finished) return;
  S.index++;
  const passed = [];
  while (S.index < S.queue.length) {
    const id = S.queue[S.index];
    const last = ratedElsewhere(id);
    if (!last) break;
    S.results.set(id, { score: last.score, auto: Boolean(last.auto), record: getRecord(id), elsewhere: true });
    passed.push(unitTitleOf(id));
    S.index++;
  }
  if (passed.length) {
    toast(passed.length === 1
      ? `「${passed[0]}」已在其他分頁評分，略過`
      : `${passed.length} 項已在其他分頁評分，略過`);
  }
  if (S.index >= S.queue.length) finish();
  else showCard();
}

/* ─────────── 自動進入下一張 ─────────── */

function startAutoAdvance(c) {
  cancelAutoAdvance();
  let origin = null;
  const onMove = (event) => {
    origin ??= { x: event.clientX, y: event.clientY };
    if (Math.hypot(event.clientX - origin.x, event.clientY - origin.y) > MOVE_CANCEL_PX) cancelAutoAdvance();
  };
  const timer = setTimeout(() => {
    cancelAutoAdvance();
    // 計時結束時卡片可能已經換掉或被復原，只有同一張仍是已送出狀態才前進。
    if (C === c && c.phase === 'done' && !c.undoing && !S.finished) advance();
  }, ADVANCE_MS);
  advanceTimer = { timer, onMove, card: c };
  document.addEventListener('pointermove', onMove);
}

function cancelAutoAdvance() {
  if (!advanceTimer) return;
  const { timer, onMove, card } = advanceTimer;
  advanceTimer = null;
  clearTimeout(timer);
  document.removeEventListener('pointermove', onMove);
  if (card.result) card.result.countdown = false;
  root.querySelector('.rv-countdown')?.remove();
}

/* ─────────── 結束與總結 ─────────── */

function finish() {
  if (!S || S.finished) return;
  const doneCurrent = C?.phase === 'done';
  S.rest = S.queue
    .slice(S.index + (doneCurrent ? 1 : 0))
    .filter((id) => !S.results.has(id) && !ratedElsewhere(id));
  S.finished = true;
  cancelAutoAdvance();
  C = null;
  renderSummary();
}

function renderSummary({ first = true } = {}) {
  view = 'summary';
  document.documentElement.style.removeProperty('--rv-dock-h');
  const today = todayDateString();
  const records = getRecords();
  const entries = [...S.results];
  const rated = entries.length;
  const average = rated ? entries.reduce((sum, [, result]) => sum + result.score, 0) / rated : 0;
  const word = wordOf(unitsOfIds(S.queue));
  const remaining = S.rest.length;

  const scope = scopeSeries();
  const weak = buildQueue('mistakes', scope, records, capsOf(scope)).length;
  const series = seriesId();

  const rows = entries.map(([id, result]) => {
    const unit = catalog.units.get(id);
    const record = records[id] ?? result.record;
    const next = record?.next_review;
    const meta = unit ? `${unit.series.name} · Lesson ${unit.lesson.n} · ${unit.label}` : '';
    return `
      <li>
        <div class="rv-result-main">
          <span class="rv-result-title">${escapeHtml(unitTitleOf(id))}</span>
          ${meta ? `<span class="rv-meta">${escapeHtml(meta)}</span>` : ''}
        </div>
        <span class="rv-result-score">${scoreChip(result.score)}${result.auto ? '<span class="rv-muted">（推估）</span>' : ''}</span>
        <span class="rv-result-next">
          ${record?.is_mistake ? '<span class="rv-due">弱項</span>' : ''}
          ${next ? `<span class="rv-muted">下次 ${escapeHtml(formatMonthDay(next, { weekday: false }))}，${escapeHtml(relativeDay(next, today))}</span>` : ''}
        </span>
      </li>`;
  }).join('');

  const facts = [
    rated ? `評分 ${rated} ${word}` : '',
    rated ? `平均 ${average.toFixed(1)} 分` : '',
    `跳過 ${S.skipped.size} ${word}`,
    `未看 ${remaining} ${word}`
  ].filter(Boolean).join('，');
  const title = !rated ? '這次沒有評分任何項目' : remaining ? '已結束這一輪複習' : '複習完成';

  setTitle(title);
  root.innerHTML = `
    <section class="rv-panel rv-summary">
      <p class="rv-meta">${escapeHtml(modeName())}</p>
      <h1>${escapeHtml(title)}</h1>
      <p class="rv-summary-facts">${escapeHtml(facts)}</p>
      ${rows ? `<ul class="rv-result-list">${rows}</ul>` : ''}
      <div class="rv-btn-row">
        ${btnLink('回到總覽', pageUrl('overview', { series }), 'primary')}
        ${remaining ? btnAct(`繼續複習（${remaining}）`, 'continue') : ''}
        ${weak && params.mode !== 'mistakes' ? btnAct(`複習弱項（${weak}）`, 'mistakes') : ''}
      </div>
    </section>`;
  if (first) {
    window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
    root.querySelector('.rv-btn-primary')?.focus({ preventScroll: true });
  }
}

function continueRest() {
  const series = seriesId();
  try {
    sessionStorage.setItem(CUSTOM_KEY, JSON.stringify(S.rest));
    location.href = pageUrl('session', { mode: 'custom', series });
  } catch {
    // sessionStorage 被封鎖時改用網址參數。
    location.href = pageUrl('session', { ids: S.rest.join(','), series });
  }
}

/* ─────────── 事件 ─────────── */

root.addEventListener('click', (event) => {
  const el = event.target.closest('[data-act]');
  if (!el || el.disabled) return;
  switch (el.dataset.act) {
    case 'reload': init(); break;
    case 'end': finish(); break;
    case 'skip': skip(); break;
    case 'reveal': reveal(); break;
    case 'retry': retry(); break;
    case 'undo': undo(); break;
    case 'next': next(); break;
    case 'tags': showTags(); break;
    case 'continue': continueRest(); break;
    case 'mistakes': location.href = pageUrl('session', { mode: 'mistakes', series: seriesId() }); break;
    default: break;
  }
});

document.addEventListener('keydown', (event) => {
  if (event.key === 'Tab') cancelAutoAdvance(); // 鍵盤操作時不要自動換卡
  if (event.defaultPrevented || event.ctrlKey || event.altKey || event.metaKey || event.isComposing) return;
  if (view !== 'card' || !S || S.finished || !C) return;
  if (event.target.closest?.('input, textarea, select, dialog, [contenteditable]')) return;
  if (event.key === 'Enter' && event.repeat) return; // 長按 Enter 會連續跳過多張

  const key = event.key.toLowerCase();
  if (C.phase === 'done') {
    if (key === 'enter' && !event.target.closest?.('button, a, summary')) {
      event.preventDefault();
      next();
    } else if (key === 'z') {
      event.preventDefault();
      undo();
    }
    return;
  }
  if (rating.handleKey(event)) {
    event.preventDefault();
    return;
  }
  if (event.repeat) return;
  const handlers = {
    e: reveal,
    h: () => toggleFold('ideas'),
    a: () => toggleFold('code'),
    s: skip
  };
  if (Object.hasOwn(handlers, key) && !event.target.closest?.('summary')) {
    event.preventDefault();
    handlers[key]();
  }
});

/** 本分頁自己的寫入（評分、復原）已直接更新畫面，不必重畫。 */
onStoreChange((name) => {
  if (S?.writing) return;
  if (name === 'records') refreshRecords();
  else if (name === 'settings') refreshSettings();
});

function refreshRecords() {
  if (view === 'empty') {
    init();
  } else if (view === 'summary') {
    renderSummary({ first: false });
  } else if (view === 'card' && C && C.phase === 'ready') {
    C.record = getRecord(C.id);
    updateStatus();
    syncRating();
  }
}

function refreshSettings() {
  const before = settings;
  settings = getSettings();
  if (view === 'empty') {
    init();
    return;
  }
  if (view !== 'card' || !C) return;
  if (before.hide_tags !== settings.hide_tags && C.unit.kind === 'problem') {
    C.showTags = false;
    renderHead();
    if (C.load === 'ready') loadContent(C, { previous: C.content });
  }
  if (C.phase === 'ready') syncRating();
}

document.addEventListener('visibilitychange', () => {
  if (document.visibilityState !== 'visible') return;
  // 離開期間日期可能已經換天，紀錄也可能在別處變動過。
  if (view === 'empty') init();
  else if (view === 'summary') renderSummary({ first: false });
  else if (view === 'card' && C) {
    settings = getSettings();
    refreshCard();
  }
});

init();
