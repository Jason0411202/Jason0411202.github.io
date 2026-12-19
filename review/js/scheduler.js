/**
 * 間隔重複排程：純函式，無副作用。
 *
 * 評分 1–5 對應的基本間隔：1 → 1 天、2 → 2 天、3 → 4 天、4 → 8 天、5 → 21 天。
 * 連續高分（≥ 4）時間隔逐次加倍：基本間隔 × 2^(連續次數 − 1)，上限 180 天。
 * 自動推估的評分可信度較低，間隔打 7 折（至少 1 天）。
 *
 * 錯題：最近兩個「日」的評分都 ≤ 2。錯題每天都會進入佇列，直到評分改善為止，同一天不重複。
 * 連續次數與錯題都以「天」計：同一天評多次，只算當天最後一次。
 */
import { addDays, todayDateString } from './dates.js';

export { addDays, todayDateString };

export const BASE_INTERVALS = Object.freeze({ 1: 1, 2: 2, 3: 4, 4: 8, 5: 21 });
export const MAX_INTERVAL_DAYS = 180;
export const AUTO_INTERVAL_FACTOR = 0.7;
export const DEFAULT_DAILY_CAP = 20;
export const MAX_DAILY_CAP = 200;

export function isValidScore(score) {
  return Number.isInteger(score) && score >= 1 && score <= 5;
}

/**
 * 每天只留最後一次評分。同一天重評（其他分頁、關掉卡片後再開）
 * 不會拉長連續次數，也不會讓兩次低分立刻變成錯題。評分須依時間順序排列。
 */
export function dailyRatings(history) {
  const out = [];
  for (const rating of Array.isArray(history) ? history : []) {
    const prev = out[out.length - 1];
    if (prev && rating?.date && prev.date === rating.date) out[out.length - 1] = rating;
    else out.push(rating);
  }
  return out;
}

/** 結尾連續幾天的評分 ≥ 4。 */
export function countTrailingGoodStreak(history) {
  const days = dailyRatings(history);
  let count = 0;
  for (let i = days.length - 1; i >= 0; i--) {
    if (days[i].score >= 4) count++;
    else break;
  }
  return count;
}

/**
 * `newRating` 排出的間隔天數。
 * @param {{score:number, auto?:boolean}} newRating
 * @param {Array<{score:number}>} history  完整歷史，須已包含這次評分
 */
export function intervalFor(newRating, history) {
  const score = isValidScore(newRating?.score) ? newRating.score : 1;
  let interval = BASE_INTERVALS[score];
  if (score >= 4) {
    const streak = Math.max(1, countTrailingGoodStreak(history));
    interval = Math.min(interval * 2 ** (streak - 1), MAX_INTERVAL_DAYS);
  }
  if (newRating?.auto) interval = Math.max(1, Math.floor(interval * AUTO_INTERVAL_FACTOR));
  return interval;
}

/**
 * 下次複習日期。
 * @param {{date:string, score:number, auto?:boolean}} newRating
 * @param {Array} history  完整歷史，須已包含這次評分
 * @returns {string} 'YYYY-MM-DD'
 */
export function nextReviewDate(newRating, history) {
  return addDays(newRating.date, intervalFor(newRating, history));
}

/** 若今天送出，各分數 1–5 會排出幾天的間隔。 */
export function previewIntervals(history = [], { auto = false, today = todayDateString() } = {}) {
  const out = {};
  for (let score = 1; score <= 5; score++) {
    const rating = { date: today, score, auto };
    out[score] = intervalFor(rating, [...history, rating]);
  }
  return out;
}

/** 最近兩個「日」的評分是否都 ≤ 2。 */
export function isMistake(history) {
  const days = dailyRatings(history);
  if (days.length < 2) return false;
  return days.slice(-2).every(r => r.score <= 2);
}

export function lastRating(record) {
  const ratings = record?.ratings;
  return Array.isArray(ratings) && ratings.length ? ratings[ratings.length - 1] : null;
}

export function reviewedOn(record, date) {
  return lastRating(record)?.date === date;
}

/** 今天到期：排程日在今天或更早，或是錯題；今天已評過的不算。 */
export function isDue(record, today = todayDateString()) {
  if (!record || reviewedOn(record, today)) return false;
  if (record.is_mistake) return true;
  return typeof record.next_review === 'string' && record.next_review <= today;
}

/** 到期項目的急迫程度排序：錯題優先，其次到期日較早，最後依 id。 */
export function compareDue([idA, a], [idB, b]) {
  return Number(Boolean(b.is_mistake)) - Number(Boolean(a.is_mistake)) ||
    (a.next_review || '').localeCompare(b.next_review || '') ||
    idA.localeCompare(idB);
}

/** 所有到期的 id，最急的在前。 */
export function getDueIds(records, today = todayDateString()) {
  return Object.entries(records || {})
    .filter(([, r]) => isDue(r, today))
    .sort(compareDue)
    .map(([id]) => id);
}

/** `fallback` 預設為 DEFAULT_DAILY_CAP；範圍 1–MAX_DAILY_CAP。 */
export function normalizeCap(cap, fallback = DEFAULT_DAILY_CAP) {
  const n = Number.parseInt(cap, 10);
  return Number.isFinite(n) && n >= 1 ? Math.min(n, MAX_DAILY_CAP) : fallback;
}

/**
 * 今天已複習的數量：今天評過，且更早的日子也評過。
 * 第一次標記不算複習，不佔用每日上限。
 */
export function countReviewedToday(records, today = todayDateString()) {
  let count = 0;
  for (const r of Object.values(records || {})) {
    const ratings = Array.isArray(r?.ratings) ? r.ratings : [];
    if (lastRating(r)?.date === today && ratings.some(x => x.date < today)) count++;
  }
  return count;
}

/** 今天還能再複習幾項。 */
export function remainingCap(records, cap = DEFAULT_DAILY_CAP, today = todayDateString()) {
  return Math.max(0, normalizeCap(cap) - countReviewedToday(records, today));
}

/** 今日佇列的長度，等同 getTodayQueue(...).length，但不洗牌。 */
export function countTodayQueue(records, cap = DEFAULT_DAILY_CAP, today = todayDateString()) {
  return Math.min(getDueIds(records, today).length, remainingCap(records, cap, today));
}

/** 今日佇列：最急的到期項目，取到今日剩餘額度為止，並洗牌。 */
export function getTodayQueue(records, cap = DEFAULT_DAILY_CAP, today = todayDateString(), random = Math.random) {
  return shuffle(getDueIds(records, today).slice(0, remainingCap(records, cap, today)), random);
}

/** 所有錯題（不論今天是否已評過），洗牌。 */
export function getMistakeQueue(records, random = Math.random) {
  const ids = Object.entries(records || {})
    .filter(([, r]) => r?.is_mistake)
    .map(([id]) => id)
    .sort();
  return shuffle(ids, random);
}

/** 提前複習：尚未到期、最快到期的項目。 */
export function getAheadQueue(records, limit = 10, today = todayDateString()) {
  return Object.entries(records || {})
    .filter(([, r]) => r && !isDue(r, today) && !reviewedOn(r, today) &&
      typeof r.next_review === 'string' && r.next_review > today)
    .sort(([idA, a], [idB, b]) => a.next_review.localeCompare(b.next_review) || idA.localeCompare(idB))
    .slice(0, Math.max(0, limit))
    .map(([id]) => id);
}

/**
 * 今天之後下一個有複習的日期與數量。錯題最晚算明天到期。
 * @returns {{date:string, count:number} | null}
 */
export function nextUpcoming(records, today = todayDateString()) {
  const tomorrow = addDays(today, 1);
  let date = null;
  let count = 0;
  for (const r of Object.values(records || {})) {
    if (!r) continue;
    let when = typeof r.next_review === 'string' ? r.next_review : null;
    if (r.is_mistake && (!when || when > tomorrow)) when = tomorrow;
    if (!when || when <= today) continue;
    if (!date || when < date) {
      date = when;
      count = 1;
    } else if (when === date) {
      count++;
    }
  }
  return date ? { date, count } : null;
}

/** Fisher–Yates 洗牌，回傳新陣列。 */
export function shuffle(items, random = Math.random) {
  const a = [...items];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
