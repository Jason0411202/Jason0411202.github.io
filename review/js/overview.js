/* ============================================================
 * 複習中心 — 總覽頁
 * 今日複習、繼續閱讀、統計、評分紀錄熱度圖與各系列（或各堂課）的進度。
 * ?series=<id> 時只計算該系列；沒有或未知的 id 視為跨系列。
 * ============================================================ */
import { $, ICONS, escapeHtml } from './ui.js';
import { SITE_ROOT, loadCatalog, pageUrl, unitUrl } from './catalog.js';
import { capFor, getRecords, getSettings, onStoreChange } from './store.js';
import { buildQueue, nextUnits, recordsOf, seriesSummary } from './queue.js';
import { averageScore, buildHeatmap, computeStreak, countMistakes, countRatingsThisWeek, levelCounts, ratingCountsByDate } from './stats.js';
import { formatMonthDay, msUntilNextLocalMidnight, todayDateString, weekdayLabel } from './dates.js';
import { isDue } from './scheduler.js';
import { levelBar, levelLegend } from './rating.js';

const main = $('#main');
const esc = escapeHtml;

const CELL = 13;
const GAP = 3;
const DAY_LABEL_WIDTH = 28;
const MIN_WEEKS = 12;
const MAX_WEEKS = 53;

let catalog = null;
let heat = null;
let lastHtml = '';
let lastWidth = 0;
let pending = false;

const unitWord = (series) => (series.kind === 'problem' ? '題' : '節');

/* ─────────── 資料 ─────────── */

function seriesFromUrl() {
  const id = new URLSearchParams(location.search).get('series');
  return (id && catalog.seriesById.get(id)) || null;
}

function collect() {
  const today = todayDateString();
  const records = getRecords();
  const settings = getSettings();
  const single = seriesFromUrl();
  const scope = single ? [single] : catalog.series;

  const caps = {};
  const all = catalog.series.map((series) => {
    caps[series.id] = capFor(series, settings);
    return {
      series,
      summary: seriesSummary(series, records, caps[series.id], today),
      counts: levelCounts(series.units, records)
    };
  });
  const rows = all.filter((row) => scope.includes(row.series));

  // 標記數與弱項只算仍在目錄裡的單位，才會與各系列的數字一致。
  const scoped = {};
  for (const series of scope) Object.assign(scoped, recordsOf(series, records));
  // 活動統計（連續天數、近 7 天、熱度圖）則包含原文已移除的單位，過去的紀錄不因課程改版而消失。
  const activity = single
    ? Object.fromEntries(Object.entries(records).filter(([id]) => catalog.seriesOf(id) === single))
    : records;

  const sum = (key) => rows.reduce((total, row) => total + row.summary[key], 0);
  let upcoming = null;
  for (const { summary } of rows) {
    const next = summary.next;
    if (!next) continue;
    if (!upcoming || next.date < upcoming.date) upcoming = { ...next };
    else if (next.date === upcoming.date) upcoming.count += next.count;
  }

  return {
    today, records, single, scope, caps, all, rows, scoped, activity,
    hasRecords: Object.keys(scoped).length > 0,
    queued: sum('queued'),
    due: sum('due'),
    reviewedToday: sum('reviewedToday'),
    marked: sum('marked'),
    total: sum('total'),
    mistakes: countMistakes(scoped),
    upcoming,
    hasAhead: buildQueue('ahead', scope, records, caps, { today, limit: 1 }).length > 0
  };
}

/* ─────────── 區塊 ─────────── */

const button = (href, label, { primary = false, small = false } = {}) =>
  `<a class="rv-btn${primary ? ' rv-btn-primary' : ''}${small ? ' rv-btn-sm' : ''}" href="${esc(href)}">${label}</a>`;

function headHtml(d) {
  if (!d.single) {
    return `<div class="rv-page-head"><h1>複習中心</h1><p>${d.scope.length} 個系列，共 ${d.total} 項</p></div>`;
  }
  const s = d.single;
  return `<div class="rv-page-head"><h1>${esc(s.name)}</h1><p class="rv-meta">${s.lessons.length} 堂 · ${s.units.length} ${unitWord(s)}</p></div>`;
}

function tabsHtml(d) {
  const tab = (href, label, due, current) =>
    `<a class="rv-tab" href="${esc(href)}"${current ? ' aria-current="true"' : ''}>${esc(label)}${due ? `<span class="rv-count" title="${due} 項到期">${due}</span>` : ''}</a>`;
  const items = [tab(pageUrl('overview'), '全部', d.all.reduce((n, row) => n + row.summary.due, 0), !d.single)];
  for (const { series, summary } of d.all) {
    items.push(tab(pageUrl('overview', { series: series.id }), series.name, summary.due, d.single === series));
  }
  return `<nav class="rv-tabs" aria-label="系列">${items.join('')}</nav>`;
}

function secondaryButtons(d, { skipAhead = false } = {}) {
  const sid = d.single?.id;
  const out = [];
  if (d.mistakes > 0) out.push(button(pageUrl('session', { mode: 'mistakes', series: sid }), `只複習弱項（${d.mistakes}）`));
  if (!skipAhead && d.hasAhead) out.push(button(pageUrl('session', { mode: 'ahead', series: sid }), '提前複習'));
  return out;
}

function onboardingHtml(d) {
  const target = d.single && d.single.lessons.length ? new URL(d.single.lessons[0].path, SITE_ROOT).href : new URL('index.html', SITE_ROOT).href;
  const label = d.single ? `開始閱讀「${esc(d.single.name)}」` : '前往文章';
  return `
    <div class="rv-today-state">
      <h3>尚無複習紀錄</h3>
      <ol class="rv-steps">
        <li><span class="rv-step-n" aria-hidden="true">1</span><span>在文章頁讀完一節。</span></li>
        <li><span class="rv-step-n" aria-hidden="true">2</span><span>以右下角的面板選擇 1–5 分，送出後建立紀錄。</span></li>
        <li><span class="rv-step-n" aria-hidden="true">3</span><span>到期時回到這裡複習。</span></li>
      </ol>
      <div class="rv-btn-row">
        ${button(target, label, { primary: true })}
        <a class="rv-link" href="${esc(pageUrl('settings'))}">匯入備份</a>
      </div>
      <p class="rv-hint">紀錄只存在這個瀏覽器。</p>
    </div>`;
}

function rowsHtml(d) {
  const shown = d.rows.filter((row) => row.summary.due > 0);
  return `<ul class="rv-today-list">${shown.map(({ series, summary }) => {
    const over = summary.due - summary.queued;
    const word = unitWord(series);
    let note = '';
    let action;
    if (summary.queued === 0) {
      note = `今日額度已完成，另有 ${over} ${word}到期`;
      action = button(pageUrl('session', { mode: 'extra', series: series.id }), '繼續', { small: true });
    } else {
      if (over > 0) note = `另有 ${over} ${word}超過今日上限`;
      action = button(pageUrl('session', { series: series.id }), '開始', { small: true });
    }
    return `
      <li>
        <div class="rv-today-name"><a href="${esc(pageUrl('overview', { series: series.id }))}">${esc(series.name)}</a>${note ? `<span class="rv-hint">${note}</span>` : ''}</div>
        <span class="rv-today-amount rv-num">${summary.queued} ${word}</span>
        ${action}
      </li>`;
  }).join('')}</ul>`;
}

function todayHtml(d) {
  const sid = d.single?.id;
  const unit = d.single ? unitWord(d.single) : '項';
  let body;

  if (!d.hasRecords) {
    body = onboardingHtml(d);
  } else if (d.queued > 0) {
    let overNote = '';
    if (d.single && d.due > d.queued) overNote = `<p class="rv-hint">另有 ${d.due - d.queued} ${unit}超過今日上限</p>`;
    const start = d.single
      ? button(pageUrl('session', { series: sid }), '開始複習', { primary: true })
      : button(pageUrl('session'), '全部一起複習', { primary: true });
    body = `
      <div class="rv-today-hero">
        <p class="rv-today-big"><span class="rv-big">${d.queued}</span><span class="rv-big-unit">${unit}</span></p>
        <p class="rv-today-cap">今天要複習</p>
        ${overNote}
      </div>
      ${d.single ? '' : rowsHtml(d)}
      <div class="rv-btn-row">${[start, ...secondaryButtons(d)].join('')}</div>`;
  } else if (d.due > 0) {
    body = `
      <div class="rv-today-state">
        <h3>今日額度已完成</h3>
        <p class="rv-muted">今天已複習 ${d.reviewedToday} ${unit}，另有 ${d.due} ${unit}到期。</p>
        <div class="rv-btn-row">${[
          button(pageUrl('session', { mode: 'extra', series: sid }), `現在繼續（${d.due}）`, { primary: true }),
          ...secondaryButtons(d)
        ].join('')}</div>
      </div>`;
  } else {
    const next = d.upcoming
      ? `下次複習：${formatMonthDay(d.upcoming.date)}，${d.upcoming.count} ${unit}。`
      : '目前沒有排定的複習。';
    const done = d.reviewedToday > 0 ? `今天已複習 ${d.reviewedToday} ${unit}。` : '';
    const buttons = secondaryButtons(d);
    body = `
      <div class="rv-today-state">
        <h3>今天沒有要複習的項目</h3>
        <p class="rv-muted">${done}${next}</p>
        ${buttons.length ? `<div class="rv-btn-row">${buttons.join('')}</div>` : ''}
      </div>`;
  }

  return `
    <section class="rv-panel rv-today" aria-labelledby="rv-today-h">
      <div class="rv-panel-head"><h2 id="rv-today-h">今日複習</h2><span class="rv-hint">${formatMonthDay(d.today)}</span></div>
      ${body}
    </section>`;
}

function nextHtml(d) {
  if (!d.hasRecords) return '';
  const units = nextUnits(d.scope, d.records, d.single ? 1 : 3);
  const body = units.length
    ? `<ul class="rv-next-list">${units.map((unit) => `
        <li>
          <a class="rv-next-item" href="${esc(unitUrl(unit))}">
            <span class="rv-next-text">
              <span class="rv-meta rv-next-meta">${esc([unit.series.name, `Lesson ${unit.lesson.n}`, unit.label].filter(Boolean).join(' · '))}</span>
              <span class="rv-next-title">${esc(unit.title)}</span>
            </span>
            ${ICONS.arrow}
          </a>
        </li>`).join('')}</ul>`
    : '<p class="rv-muted rv-next-done">已標記的系列都讀完了。</p>';
  return `
    <section class="rv-panel rv-next" aria-labelledby="rv-next-h">
      <div class="rv-panel-head"><h2 id="rv-next-h">繼續閱讀</h2></div>
      ${body}
    </section>`;
}

function statsHtml(d) {
  const counts = ratingCountsByDate(d.activity);
  const streak = computeStreak(d.activity, d.today);
  const streakNote = counts.has(d.today) ? '今天已有紀錄' : streak > 0 ? '今天標記一項即可延續' : '今天標記一項即可開始';
  const percent = d.total ? Math.round((d.marked / d.total) * 100) : 0;
  const week = countRatingsThisWeek(d.activity, d.today);
  const tile = (label, num, unit, note, href = '') => {
    const inner = `
      <span class="rv-stat-label">${label}</span>
      <span class="rv-stat-value"><span class="rv-stat-num">${num}</span>${unit ? `<span class="rv-stat-unit">${unit}</span>` : ''}</span>
      <span class="rv-stat-note">${note}</span>`;
    return href ? `<a class="rv-stat rv-stat-link" href="${esc(href)}">${inner}</a>` : `<div class="rv-stat">${inner}</div>`;
  };
  return `
    <div class="rv-stats">
      ${tile('連續天數', streak, '天', streakNote)}
      ${tile('已標記', d.marked, `/ ${d.total}`, `占全部 ${percent}%`)}
      ${tile('近 7 天評分', week, '次', '含今天')}
      ${tile('弱項', d.mistakes, '項', '連續兩天評 2 分以下', d.mistakes ? pageUrl('items', { view: 'mistakes', series: d.single?.id }) : '')}
    </div>`;
}

function heatPanelHtml() {
  return `
    <section class="rv-panel rv-heat-panel" aria-labelledby="rv-heat-h">
      <div class="rv-panel-head"><h2 id="rv-heat-h">評分紀錄</h2><span class="rv-hint" data-heat-summary></span></div>
      <div class="rv-heat-host" data-heat></div>
    </section>`;
}

function progressHtml(d) {
  let rows;
  if (d.single) {
    const series = d.single;
    rows = series.lessons.map((lesson) => {
      const counts = levelCounts(lesson.units, d.records);
      const due = lesson.units.filter((unit) => isDue(d.records[unit.id], d.today)).length;
      return {
        href: pageUrl('items', { series: series.id, lesson: lesson.n }),
        name: `<span class="rv-prog-n">${esc(lesson.n)}</span><span class="rv-prog-title">${esc(lesson.title)}</span>`,
        title: `Lesson ${lesson.n}　${lesson.title}`,
        counts,
        avg: averageScore(lesson.units, d.records),
        due
      };
    });
  } else {
    rows = d.rows.map(({ series, summary, counts }) => ({
      href: pageUrl('overview', { series: series.id }),
      name: `<span class="rv-prog-title">${esc(series.name)}</span><span class="rv-prog-sub">${series.lessons.length} 堂</span>`,
      title: series.name,
      counts,
      avg: averageScore(series.units, d.records),
      due: summary.due
    }));
  }
  const list = rows.map((row) => {
    const marked = row.counts.total - row.counts.none;
    return `
      <li>
        <a class="rv-prog-row" href="${esc(row.href)}" title="${esc(row.title)}">
          <span class="rv-prog-name">${row.name}</span>
          <span class="rv-prog-bar">${levelBar(row.counts)}</span>
          <span class="rv-prog-count rv-num">${marked} / ${row.counts.total}</span>
          <span class="rv-prog-avg rv-num">${row.avg === null ? '' : `平均 ${row.avg.toFixed(1)}`}</span>
          <span class="rv-prog-due rv-num">${row.due ? `到期 ${row.due}` : ''}</span>
        </a>
      </li>`;
  }).join('');
  return `
    <section class="rv-panel rv-progress" aria-labelledby="rv-prog-h">
      <div class="rv-panel-head"><h2 id="rv-prog-h">進度</h2>${levelLegend()}</div>
      <ul class="rv-prog-list">${list}</ul>
    </section>`;
}

function pageHtml(d) {
  const next = nextHtml(d);
  return `
    ${headHtml(d)}
    ${tabsHtml(d)}
    <div class="rv-ov-row${next ? '' : ' rv-ov-single'}">
      ${todayHtml(d)}
      ${next}
    </div>
    ${statsHtml(d)}
    ${heatPanelHtml()}
    ${progressHtml(d)}`;
}

/* ─────────── 熱度圖 ─────────── */

function monthLabels(columns) {
  const marks = [];
  columns.forEach((column, index) => {
    const first = column.find((cell) => cell.date.endsWith('-01'));
    if (first) marks.push({ index, month: Number(first.date.slice(5, 7)) });
  });
  // 第一欄在月中時補上所屬月份，但不與下一個標籤擠在一起。
  if (!marks.length || marks[0].index >= 3) marks.unshift({ index: 0, month: Number(columns[0][0].date.slice(5, 7)) });
  return marks;
}

function drawHeat() {
  const host = $('[data-heat]');
  if (!host || !heat) return;
  const width = host.clientWidth;
  if (!width) return;
  const weeks = Math.max(MIN_WEEKS, Math.min(MAX_WEEKS, Math.floor((width - DAY_LABEL_WIDTH + GAP) / (CELL + GAP))));
  const map = buildHeatmap(heat.activity, heat.today, weeks);
  const summary = `近 ${weeks} 週共 ${map.total} 次評分，${map.activeDays} 天有紀錄`;

  const months = monthLabels(map.columns)
    .map((m) => `<span style="left:${m.index * (CELL + GAP)}px">${m.month} 月</span>`)
    .join('');
  const days = [0, 1, 2, 3, 4, 5, 6]
    .map((i) => `<span>${i % 2 === 1 ? weekdayLabel(map.columns[0][i].date).slice(1) : ''}</span>`)
    .join('');
  const cells = map.columns.map((column) => column.map((cell) => {
    const title = cell.future ? '' : `${formatMonthDay(cell.date)}：${cell.count ? `${cell.count} 次評分` : '沒有評分'}`;
    const today = cell.date === heat.today ? ' rv-heat-today' : '';
    return `<i class="rv-heat-cell rv-heat-${cell.level}${cell.future ? ' rv-heat-future' : ''}${today}"${title ? ` title="${esc(title)}"` : ''}></i>`;
  }).join('')).join('');

  host.innerHTML = `<div class="rv-heat-fit">
    <div class="rv-heat" role="img" aria-label="${esc(summary)}">
      <div class="rv-heat-months" style="width:${weeks * (CELL + GAP) - GAP}px">${months}</div>
      <div class="rv-heat-body">
        <div class="rv-heat-days" aria-hidden="true">${days}</div>
        <div class="rv-heat-cells" style="grid-template-columns:repeat(${weeks},${CELL}px)">${cells}</div>
      </div>
    </div>
    <div class="rv-heat-legend" aria-hidden="true">少<i class="rv-heat-cell rv-heat-0"></i><i class="rv-heat-cell rv-heat-1"></i><i class="rv-heat-cell rv-heat-2"></i><i class="rv-heat-cell rv-heat-3"></i><i class="rv-heat-cell rv-heat-4"></i>多</div></div>`;
  const label = $('[data-heat-summary]');
  if (label) label.textContent = summary;
}

/* ─────────── 畫面 ─────────── */

function render() {
  if (!catalog) return;
  const d = collect();
  heat = { activity: d.activity, today: d.today };
  document.title = `${d.single ? `${d.single.name} — ` : ''}總覽 — 複習中心`;
  const html = pageHtml(d);
  if (html !== lastHtml) {
    main.innerHTML = html;
    lastHtml = html;
  }
  main.removeAttribute('aria-busy');
  drawHeat();
}

function scheduleRender() {
  if (pending) return;
  pending = true;
  queueMicrotask(() => {
    pending = false;
    render();
  });
}

function showError(error) {
  lastHtml = '';
  heat = null;
  const local = location.protocol === 'file:';
  main.removeAttribute('aria-busy');
  main.innerHTML = `
    <div class="rv-panel rv-empty">
      <h2>無法載入課程目錄</h2>
      <p>${local ? '請透過網站或本機伺服器開啟這個頁面。' : esc(error?.message || '請檢查網路連線後重新載入。')}</p>
      <div class="rv-btn-row"><button type="button" class="rv-btn rv-btn-primary" data-retry>重新載入</button></div>
    </div>`;
}

async function start() {
  try {
    catalog = await loadCatalog();
  } catch (error) {
    showError(error);
    return;
  }
  render();
}

main.addEventListener('click', (event) => {
  if (!event.target.closest('[data-retry]')) return;
  start();
});

onStoreChange(scheduleRender);
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible') scheduleRender();
});
window.addEventListener('pageshow', (event) => {
  if (event.persisted) scheduleRender();
});

// 視窗縮放時只重算熱度圖的週數。
new ResizeObserver(() => {
  const width = main.clientWidth;
  if (width === lastWidth) return;
  lastWidth = width;
  drawHeat();
}).observe(main);

// 日期換天後，今日複習的內容要跟著更新。
(function armMidnight() {
  setTimeout(() => {
    scheduleRender();
    armMidnight();
  }, msUntilNextLocalMidnight());
})();

start();
