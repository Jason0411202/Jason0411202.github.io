/**
 * 日期工具。
 *
 * 所有存檔日期都是使用者當地時區的日曆日（'YYYY-MM-DD' 字串），不是時間點。
 * 日期運算一律以 UTC 進行，不受夏令時間影響；字串在此只是「哪一天」的標籤。
 */

const DAY_MS = 24 * 60 * 60 * 1000;
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
const WEEKDAYS_ZH = ['日', '一', '二', '三', '四', '五', '六'];

/** 當地日曆日，格式 'YYYY-MM-DD'。 */
export function toDateString(date = new Date()) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

/** 今天的當地日曆日。 */
export function todayDateString(now = new Date()) {
  return toDateString(now);
}

export function isValidDateString(value) {
  if (typeof value !== 'string' || !DATE_RE.test(value)) return false;
  const t = Date.parse(`${value}T00:00:00Z`);
  return !Number.isNaN(t) && new Date(t).toISOString().slice(0, 10) === value;
}

export function addDays(dateStr, days) {
  const d = new Date(`${dateStr}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + days);
  return d.toISOString().slice(0, 10);
}

/** 相隔整天數；`to` 較晚時為正。 */
export function daysBetween(from, to) {
  return Math.round((Date.parse(`${to}T00:00:00Z`) - Date.parse(`${from}T00:00:00Z`)) / DAY_MS);
}

/** 0 = 週日，6 = 週六。 */
export function weekdayIndex(dateStr) {
  return new Date(`${dateStr}T00:00:00Z`).getUTCDay();
}

export function weekdayLabel(dateStr) {
  return `週${WEEKDAYS_ZH[weekdayIndex(dateStr)]}`;
}

/** '12/5（四）'；傳入 `{ weekday: false }` 時為 '12/5'。 */
export function formatMonthDay(dateStr, { weekday = true } = {}) {
  if (!isValidDateString(dateStr)) return '—';
  const [, m, d] = dateStr.split('-');
  const base = `${Number(m)}/${Number(d)}`;
  return weekday ? `${base}（${WEEKDAYS_ZH[weekdayIndex(dateStr)]}）` : base;
}

/**
 * 相對於今天的說法：今天／明天／後天／3 天後／昨天／5 天前；
 * 傳入 `{ overdue: true }` 時，過去的日期顯示「逾期 5 天」。
 */
export function relativeDay(dateStr, today = todayDateString(), { overdue = false } = {}) {
  if (!isValidDateString(dateStr)) return '—';
  const n = daysBetween(today, dateStr);
  if (n === 0) return '今天';
  if (n === 1) return '明天';
  if (n === 2) return '後天';
  if (n > 0) return `${n} 天後`;
  if (overdue) return `逾期 ${-n} 天`;
  if (n === -1) return '昨天';
  return `${-n} 天前`;
}

/** 距離下一個當地午夜的毫秒數，另加少許緩衝。 */
export function msUntilNextLocalMidnight(now = new Date(), marginMs = 5000) {
  const next = new Date(now);
  next.setHours(24, 0, 0, 0);
  return next.getTime() - now.getTime() + marginMs;
}
