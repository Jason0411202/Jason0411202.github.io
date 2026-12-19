/**
 * 複習佇列：依系列組出今日、額外、錯題、提前四種佇列，並找出「下一個要讀的單位」。
 * 純函式；series 與 units 的結構見 catalog.js。每個系列各有自己的每日上限，互不影響。
 */
import {
  DEFAULT_DAILY_CAP,
  compareDue,
  countReviewedToday,
  getAheadQueue,
  getDueIds,
  lastRating,
  nextUpcoming,
  normalizeCap,
  remainingCap,
  shuffle,
  todayDateString
} from './scheduler.js';
import { countMarked, countMistakes } from './stats.js';

/** 題目系列（CSES）每日上限的預設值；其他系列用 DEFAULT_DAILY_CAP。 */
export const DEFAULT_PROBLEM_CAP = 5;

export function defaultCap(series) {
  return series?.kind === 'problem' ? DEFAULT_PROBLEM_CAP : DEFAULT_DAILY_CAP;
}

function capOf(series, caps) {
  const set = caps && Object.hasOwn(caps, series.id) ? caps[series.id] : undefined;
  return normalizeCap(set, defaultCap(series));
}

/** 只含該系列、而且仍在 series.units 裡的紀錄。 */
export function recordsOf(series, records) {
  const out = {};
  if (!records) return out;
  for (const unit of series?.units || []) {
    if (Object.hasOwn(records, unit.id)) out[unit.id] = records[unit.id];
  }
  return out;
}

export function seriesSummary(series, records, cap, today = todayDateString()) {
  const scoped = recordsOf(series, records);
  const normalizedCap = normalizeCap(cap, defaultCap(series));
  const due = getDueIds(scoped, today).length;
  return {
    total: series.units.length,
    marked: countMarked(scoped),
    mistakes: countMistakes(scoped),
    due,
    queued: Math.min(due, remainingCap(scoped, normalizedCap, today)),
    reviewedToday: countReviewedToday(scoped, today),
    cap: normalizedCap,
    next: nextUpcoming(scoped, today)
  };
}

/**
 * @param {'today'|'extra'|'mistakes'|'ahead'} mode
 * @param {object[]} seriesList
 * @param {Object} records
 * @param {Object<string, number>} caps  seriesId → 每日上限（由呼叫端用 capFor 算好）
 * @param {{today?: string, random?: () => number, limit?: number}} [options]
 */
export function buildQueue(mode, seriesList, records, caps, { today = todayDateString(), random = Math.random, limit = 10 } = {}) {
  const parts = [];
  for (const series of seriesList || []) {
    const scoped = recordsOf(series, records);
    if (mode === 'today') {
      parts.push(getDueIds(scoped, today).slice(0, remainingCap(scoped, capOf(series, caps), today)));
    } else if (mode === 'extra') {
      parts.push(getDueIds(scoped, today).slice(remainingCap(scoped, capOf(series, caps), today)));
    } else if (mode === 'mistakes') {
      parts.push(Object.keys(scoped).filter(id => scoped[id]?.is_mistake).sort());
    } else if (mode === 'ahead') {
      parts.push(getAheadQueue(scoped, limit, today));
    } else {
      throw new Error(`未知的佇列模式：${mode}`);
    }
  }
  const merged = parts.flat();
  if (mode === 'today' || mode === 'mistakes') return shuffle(merged, random);
  if (mode === 'extra') {
    return merged
      .map(id => [id, records[id]])
      .sort(compareDue)
      .map(([id]) => id);
  }
  return merged
    .sort((a, b) => records[a].next_review.localeCompare(records[b].next_review) || a.localeCompare(b))
    .slice(0, Math.max(0, limit));
}

/** 供比較「最近評分」用的時間戳；缺 `at` 時退回日期。 */
function stampOf(record) {
  const last = lastRating(record);
  return last ? last.at || last.date || '' : null;
}

/**
 * 每個系列最多一個建議單位：最近一次評分的單位之後第一個未標記的單位；
 * 後面都標記過就從頭找；全部標記過就沒有。沒有任何紀錄的系列不列入。
 */
export function nextUnits(seriesList, records, limit = 3) {
  const picks = [];
  for (const series of seriesList || []) {
    const units = series?.units || [];
    const marked = (unit) => Boolean(records && Object.hasOwn(records, unit.id) && lastRating(records[unit.id]));
    let latestIndex = -1;
    let latestStamp = '';
    units.forEach((unit, i) => {
      if (!marked(unit)) return;
      const stamp = stampOf(records[unit.id]);
      if (latestIndex < 0 || stamp > latestStamp) {
        latestIndex = i;
        latestStamp = stamp;
      }
    });
    if (latestIndex < 0) continue;
    const after = units.findIndex((unit, i) => i > latestIndex && !marked(unit));
    const target = after >= 0 ? after : units.findIndex(unit => !marked(unit));
    if (target >= 0) picks.push({ unit: units[target], stamp: latestStamp });
  }
  return picks
    .sort((a, b) => (a.stamp < b.stamp ? 1 : a.stamp > b.stamp ? -1 : 0))
    .slice(0, Math.max(0, limit))
    .map(p => p.unit);
}
