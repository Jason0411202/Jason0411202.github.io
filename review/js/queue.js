/**
 * 複習佇列：依系列組出今日、錯題、提前三種佇列，並找出「下一個要讀的單位」。
 * 純函式；series 與 units 的結構見 catalog.js。
 */
import {
  countReviewedToday,
  getAheadQueue,
  getDueIds,
  lastRating,
  nextUpcoming,
  shuffle,
  todayDateString
} from './scheduler.js';
import { countMarked, countMistakes } from './stats.js';

/** 只含該系列、而且仍在 series.units 裡的紀錄。 */
export function recordsOf(series, records) {
  const out = {};
  if (!records) return out;
  for (const unit of series?.units || []) {
    if (Object.hasOwn(records, unit.id)) out[unit.id] = records[unit.id];
  }
  return out;
}

export function seriesSummary(series, records, today = todayDateString()) {
  const scoped = recordsOf(series, records);
  return {
    total: series.units.length,
    marked: countMarked(scoped),
    mistakes: countMistakes(scoped),
    due: getDueIds(scoped, today).length,
    reviewedToday: countReviewedToday(scoped, today),
    next: nextUpcoming(scoped, today)
  };
}

/** 弱項在前，其次到期日較早的在前；兩者都相同時回傳 0。 */
function compareUrgency(a, b) {
  return Number(Boolean(b?.is_mistake)) - Number(Boolean(a?.is_mistake)) ||
    (a?.next_review || '').localeCompare(b?.next_review || '');
}

/**
 * @param {'today'|'mistakes'|'ahead'} mode
 * @param {object[]} seriesList
 * @param {Object} records
 * @param {{today?: string, random?: () => number, limit?: number}} [options]
 *   today：全部到期項目；弱項在前，其次依到期日由舊到新，兩者都相同的項目隨機排列。
 *   同一堂課的小節常在同一天到期，照原本的順序出現會互相提示答案。
 */
export function buildQueue(mode, seriesList, records, { today = todayDateString(), random = Math.random, limit = 10 } = {}) {
  const parts = [];
  for (const series of seriesList || []) {
    const scoped = recordsOf(series, records);
    if (mode === 'today') {
      parts.push(getDueIds(scoped, today));
    } else if (mode === 'mistakes') {
      parts.push(Object.keys(scoped).filter(id => scoped[id]?.is_mistake).sort());
    } else if (mode === 'ahead') {
      parts.push(getAheadQueue(scoped, limit, today));
    } else {
      throw new Error(`未知的佇列模式：${mode}`);
    }
  }
  const merged = parts.flat();
  if (mode === 'mistakes') return shuffle(merged, random);
  // 先洗牌再做穩定排序，急迫程度相同的項目就維持隨機的相對順序。
  if (mode === 'today') return shuffle(merged, random).sort((a, b) => compareUrgency(records[a], records[b]));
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
