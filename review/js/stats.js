/**
 * 統計：針對 records 的純函式。
 */
import { addDays, todayDateString, weekdayIndex } from './dates.js';
import { isValidScore, lastRating } from './scheduler.js';
import { scoreLevel } from './score.js';

/** 'YYYY-MM-DD' → 當天送出的評分數。 */
export function ratingCountsByDate(records) {
  const counts = new Map();
  for (const r of Object.values(records || {})) {
    for (const rating of r?.ratings || []) {
      if (rating?.date) counts.set(rating.date, (counts.get(rating.date) || 0) + 1);
    }
  }
  return counts;
}

/**
 * 連續有評分的天數，截至今天；今天還沒評時從昨天往回算，
 * 因為這一天還沒結束，不算中斷。
 */
export function computeStreak(records, today = todayDateString()) {
  const counts = ratingCountsByDate(records);
  let day = counts.has(today) ? today : addDays(today, -1);
  let streak = 0;
  while (counts.has(day)) {
    streak++;
    day = addDays(day, -1);
  }
  return streak;
}

/** `sinceDate`（含）之後的評分數。 */
export function countRatingsSince(records, sinceDate) {
  let count = 0;
  for (const r of Object.values(records || {})) {
    for (const rating of r?.ratings || []) {
      if (rating?.date && rating.date >= sinceDate) count++;
    }
  }
  return count;
}

/** 最近 7 天（含今天）的評分數。 */
export function countRatingsThisWeek(records, today = todayDateString()) {
  return countRatingsSince(records, addDays(today, -6));
}

/** 至少有一次評分的紀錄數。 */
export function countMarked(records) {
  return Object.values(records || {}).filter(r => r?.ratings?.length).length;
}

export function countMistakes(records) {
  return Object.values(records || {}).filter(r => r?.is_mistake).length;
}

export function heatLevel(count) {
  if (count <= 0) return 0;
  if (count === 1) return 1;
  if (count <= 3) return 2;
  if (count <= 6) return 3;
  return 4;
}

/**
 * 類似 GitHub 的活動方格：`weeks` 欄（週日起算），最後一欄包含今天，今天之後標為 `future`。
 * @returns {{columns: Array<Array<{date:string, count:number, level:number, future:boolean}>>, total:number, activeDays:number}}
 */
export function buildHeatmap(records, today = todayDateString(), weeks = 17) {
  const counts = ratingCountsByDate(records);
  const start = addDays(today, -((weeks - 1) * 7 + weekdayIndex(today)));
  const columns = [];
  let total = 0;
  let activeDays = 0;
  for (let w = 0; w < weeks; w++) {
    const column = [];
    for (let d = 0; d < 7; d++) {
      const date = addDays(start, w * 7 + d);
      const future = date > today;
      const count = future ? 0 : counts.get(date) || 0;
      total += count;
      if (count > 0) activeDays++;
      column.push({ date, count, level: heatLevel(count), future });
    }
    columns.push(column);
  }
  return { columns, total, activeDays };
}

/** 單位最近一次評分的分數；沒有標記回 null。 */
function latestScore(records, id) {
  if (!records || !Object.hasOwn(records, id)) return null;
  const score = lastRating(records[id])?.score;
  return isValidScore(score) ? score : null;
}

/** 依各單位最近一次評分歸類：{ weak, mid, good, none, total }。 */
export function levelCounts(units, records) {
  const counts = { weak: 0, mid: 0, good: 0, none: 0, total: 0 };
  for (const unit of units || []) {
    counts.total++;
    const score = latestScore(records, unit.id);
    counts[score === null ? 'none' : scoreLevel(score)]++;
  }
  return counts;
}

/** 已標記單位最近一次分數的平均；沒有任何標記回 null。 */
export function averageScore(units, records) {
  let sum = 0;
  let n = 0;
  for (const unit of units || []) {
    const score = latestScore(records, unit.id);
    if (score === null) continue;
    sum += score;
    n++;
  }
  return n ? sum / n : null;
}
