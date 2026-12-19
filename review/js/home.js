// 首頁的複習整合：最上方的「今日複習」區塊，以及系列卡片上的進度。
// 沒有任何紀錄時什麼都不畫，也不抓 review/catalog.json；有紀錄後才載入目錄並顯示。
// 系列卡片由 index.html 的 renderSeriesPicker 整批重畫，重畫後以 series-picker:rendered 事件同步補回進度。

import { loadCatalog, pageUrl } from './catalog.js';
import { formatMonthDay, msUntilNextLocalMidnight, todayDateString } from './dates.js';
import { seriesSummary } from './queue.js';
import { levelBar } from './rating.js';
import { computeStreak, levelCounts } from './stats.js';
import { capFor, getRecords, getSettings, onStoreChange } from './store.js';
import { escapeHtml } from './ui.js';

const todayBox = document.getElementById('review-today');
const picker = document.getElementById('series-picker');

// 目前要顯示的內容：{ today: string, progress: Map<category, string> }；沒有紀錄時為 null
let view = null;
let lastToday = null;
let token = 0;
const renderedProgress = new WeakMap();

const unitWord = (series) => (series.kind === 'problem' ? '題' : '節');
const hasRecords = (records) => Object.keys(records).length > 0;
// 「·」在 Noto Sans TC 是全形寬度，改由等寬字型顯示（rv-meta）
const SEP = '<span class="rv-meta rv-sep"> · </span>';

/* ─────────── 資料 ─────────── */

function buildView(catalog, records) {
  const today = todayDateString();
  const settings = getSettings();
  const rows = catalog.series.map((series) => ({
    series,
    summary: seriesSummary(series, records, capFor(series, settings), today)
  }));

  const progress = new Map();
  for (const { series, summary } of rows) {
    if (summary.marked > 0) progress.set(series.category, progressHtml(series, summary, records));
  }
  return { today: todayHtml(rows, computeStreak(records, today), today), progress };
}

/** 各系列 next 中最早的日期，與當天到期的合計數量。 */
function nextOverall(rows) {
  let date = null;
  let count = 0;
  for (const { summary } of rows) {
    const next = summary.next;
    if (!next) continue;
    if (!date || next.date < date) {
      date = next.date;
      count = next.count;
    } else if (next.date === date) {
      count += next.count;
    }
  }
  return date ? { date, count } : null;
}

/* ─────────── 今日複習 ─────────── */

function todayHtml(rows, streak, today) {
  const overview = pageUrl('overview');
  const link = `<a class="rv-today-link" href="${escapeHtml(overview)}">總覽 →</a>`;
  const dueRows = rows.filter((row) => row.summary.due > 0);

  if (!dueRows.length) {
    const next = nextOverall(rows);
    const text = next
      ? `今天沒有要複習的項目，下次 ${formatMonthDay(next.date)}${next.count} 項`
      : '今天沒有要複習的項目';
    return `
      <div class="rv-today-head rv-today-idle">
        <h2 class="rv-today-title">今日複習</h2>
        <p class="rv-today-idle-text">${escapeHtml(text)}</p>
        ${link}
      </div>`;
  }

  const dueTotal = dueRows.reduce((sum, row) => sum + row.summary.due, 0);
  const streakText = streak > 0 ? `${SEP}連續 ${streak} 天` : '';
  return `
    <div class="rv-today-head">
      <div class="rv-today-heading">
        <h2 class="rv-today-title">今日複習</h2>
        <p class="rv-today-sum"><strong class="rv-today-num">${dueTotal}</strong> 項到期${streakText}</p>
      </div>
      ${link}
    </div>
    <div class="rv-today-tiles">${dueRows.map(tileHtml).join('')}</div>`;
}

function tileHtml({ series, summary }) {
  const unit = unitWord(series);
  const { due, queued } = summary;
  let count;
  let note = '';
  let button;
  if (queued > 0) {
    count = `<strong>${queued}</strong> ${unit}`;
    if (due > queued) note = `另有 ${due - queued} ${unit}超過今日上限`;
    button = { label: '開始', href: pageUrl('session', { series: series.id }) };
  } else {
    // 到期項目都超過今日上限：額度已用完，可選擇繼續
    count = '今日額度已完成';
    note = `尚有 ${due} ${unit}到期`;
    button = { label: '繼續', href: pageUrl('session', { mode: 'extra', series: series.id }) };
  }
  return `
      <div class="rv-tile" style="--rv-accent: ${escapeHtml(series.accent || 'var(--ink)')};">
        <div class="rv-tile-info">
          <span class="rv-tile-name">${escapeHtml(series.name)}</span>
          <span class="rv-tile-count">${count}</span>
          ${note ? `<span class="rv-tile-note">${escapeHtml(note)}</span>` : ''}
        </div>
        <a class="rv-btn rv-btn-primary rv-btn-sm" href="${escapeHtml(button.href)}">${button.label}</a>
      </div>`;
}

/* ─────────── 系列卡片上的進度 ─────────── */

function progressHtml(series, summary, records) {
  const unit = unitWord(series);
  const due = summary.due > 0 ? `<span class="rv-series-due">${summary.due} ${unit}到期</span>` : '';
  return `${levelBar(levelCounts(series.units, records))}<span class="rv-series-text"><span>${summary.marked} / ${summary.total} ${unit}</span>${due}</span>`;
}

function applyProgress() {
  const slots = [...document.querySelectorAll('.rv-series[data-category]')];
  let any = false;
  for (const slot of slots) {
    const html = view?.progress.get(slot.dataset.category) ?? '';
    if (html) any = true;
    if (renderedProgress.get(slot) !== html) {
      slot.innerHTML = html;
      renderedProgress.set(slot, html);
    }
    slot.hidden = !html;
  }
  // 有任何一張卡片出現進度時，卡片才改成由上而下排列，沒有紀錄時維持原本的版面
  picker?.classList.toggle('rv-has-progress', any);
}

function applyToday() {
  if (!todayBox) return;
  if (!view) {
    todayBox.hidden = true;
    if (lastToday !== null) todayBox.innerHTML = '';
    lastToday = null;
    return;
  }
  if (view.today !== lastToday) {
    todayBox.innerHTML = view.today;
    lastToday = view.today;
  }
  todayBox.hidden = false;
}

function render() {
  applyToday();
  applyProgress();
}

/* ─────────── 更新 ─────────── */

async function refresh() {
  const mine = ++token;
  if (!hasRecords(getRecords())) {
    view = null;
    render();
    return;
  }
  let catalog;
  try {
    catalog = await loadCatalog();
  } catch {
    // 目錄載入失敗時維持原本的首頁；下次更新會再試一次
    if (mine === token) {
      view = null;
      render();
    }
    return;
  }
  if (mine !== token) return;
  // 等待目錄期間紀錄可能已改變，因此在這裡重新讀取
  const records = getRecords();
  view = hasRecords(records) ? buildView(catalog, records) : null;
  render();
}

let midnightTimer = null;
function armMidnight() {
  clearTimeout(midnightTimer);
  midnightTimer = setTimeout(() => {
    refresh();
    armMidnight();
  }, msUntilNextLocalMidnight());
}

if (todayBox || picker) {
  document.addEventListener('series-picker:rendered', applyProgress);
  onStoreChange((name) => {
    if (name === 'records' || name === 'settings') refresh();
  });
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) refresh();
  });
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') refresh();
  });
  armMidnight();
  refresh();
}
