/**
 * 複習紀錄與設定的儲存層：同步 API，底層是 localStorage。
 *
 * localStorage 與 window 只在函式執行時才存取，載入模組不需要它們存在
 * （Node 測試可先塞假物件，瀏覽器封鎖儲存時讀取也不會丟例外）。
 * 讀取時一律重新驗證並正規化：無效評分丟棄，is_mistake 由 ratings 重算，next_review 缺漏時重算。
 */
import { isValidDateString, toDateString } from './dates.js';
import { isMistake, isValidScore, lastRating, nextReviewDate, normalizeCap } from './scheduler.js';
import { defaultCap } from './queue.js';

export const SCHEMA_VERSION = 1;
export const BACKUP_APP_ID = 'lesson-review';

const KEYS = Object.freeze({
  records: 'lesson-review:records',
  settings: 'lesson-review:settings',
  ui: 'lesson-review:ui'
});

const UNIT_ID_RE = /^[a-z0-9_]+\/[A-Za-z0-9_.#-]+$/;
const SERIES_ID_RE = /^[a-z0-9][a-z0-9-]{0,63}$/;
const STAGES = new Set(['ideas', 'code']);
const MAX_ID_LENGTH = 160;
const MAX_TITLE_LENGTH = 200;
const MAX_HREF_LENGTH = 300;

const MSG_FULL = '瀏覽器的儲存空間已滿，這次沒有存檔';
const MSG_DENIED = '瀏覽器不允許這個網站儲存資料，這次沒有存檔';
const MSG_CONFLICT = '這一項剛在其他分頁重新評分，已保留那次的紀錄';

export function isValidUnitId(id) {
  return typeof id === 'string' && id.length <= MAX_ID_LENGTH && UNIT_ID_RE.test(id);
}

function isPlainObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

/** 複製物件的自有屬性，略過 __proto__，避免被備份檔污染。 */
function cleanObject(src) {
  const out = {};
  if (!isPlainObject(src)) return out;
  for (const key of Object.keys(src)) {
    if (key !== '__proto__') out[key] = src[key];
  }
  return out;
}

// ---------------------------------------------------------------------------
// localStorage 存取

function area() {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null;
  }
}

function readJson(key) {
  try {
    const text = area()?.getItem(key);
    return text == null ? null : JSON.parse(text);
  } catch {
    return null;
  }
}

function isQuotaError(err) {
  return Boolean(err) && (err.name === 'QuotaExceededError' || err.name === 'NS_ERROR_DOM_QUOTA_REACHED' ||
    err.code === 22 || err.code === 1014);
}

function writeFailure(err) {
  return new Error(isQuotaError(err) ? MSG_FULL : MSG_DENIED, { cause: err });
}

/** 依序寫入多個 key；中途失敗時，把已寫的還原（盡力而為），再丟出錯誤。 */
function writeAll(entries) {
  const storage = area();
  if (!storage) throw new Error(MSG_DENIED);
  const done = [];
  try {
    for (const [key, value] of entries) {
      const before = storage.getItem(key);
      storage.setItem(key, JSON.stringify(value));
      done.push([key, before]);
    }
  } catch (err) {
    for (const [key, before] of done.reverse()) {
      try {
        if (before === null) storage.removeItem(key);
        else storage.setItem(key, before);
      } catch { /* 還原失敗時無能為力 */ }
    }
    throw writeFailure(err);
  }
  for (const [key] of entries) emit(nameOfKey(key));
}

// ---------------------------------------------------------------------------
// 變更通知

const listeners = new Set();
let attached = null;

function nameOfKey(key) {
  return Object.keys(KEYS).find(name => KEYS[name] === key) ?? null;
}

function emit(name) {
  if (!name) return;
  for (const entry of [...listeners]) {
    try {
      entry.callback(name);
    } catch (err) {
      console.error(err);
    }
  }
}

function onStorageEvent(event) {
  if (event.storageArea && event.storageArea !== area()) return;
  if (event.key === null || event.key === undefined) {
    for (const name of Object.keys(KEYS)) emit(name);
  } else {
    emit(nameOfKey(event.key));
  }
}

function attach() {
  if (attached) return;
  const target = globalThis.window;
  if (!target || typeof target.addEventListener !== 'function') return;
  target.addEventListener('storage', onStorageEvent);
  attached = target;
}

function detach() {
  if (!attached || listeners.size) return;
  attached.removeEventListener?.('storage', onStorageEvent);
  attached = null;
}

/** 訂閱變更；callback(name)，name 為 'records' | 'settings' | 'ui'。回傳取消函式。 */
export function onStoreChange(callback) {
  const entry = { callback };
  listeners.add(entry);
  attach();
  return () => {
    listeners.delete(entry);
    detach();
  };
}

// ---------------------------------------------------------------------------
// 紀錄的驗證與正規化

function cleanText(value, max) {
  return typeof value === 'string' && value.trim() ? value.trim().slice(0, max) : null;
}

/** href 只接受站內路徑或 http(s) 網址，避免備份檔夾帶 javascript: 之類的連結。 */
function cleanHref(value) {
  const href = cleanText(value, MAX_HREF_LENGTH + 1);
  if (!href || href.length > MAX_HREF_LENGTH) return null;
  if (/[\s\x00-\x1f]/.test(href) || href.startsWith('//')) return null;
  if (/^[a-z][a-z0-9+.-]*:/i.test(href) && !/^https?:/i.test(href)) return null;
  return href;
}

function applyMeta(record, meta) {
  if (!isPlainObject(meta)) return;
  const title = cleanText(meta.title, MAX_TITLE_LENGTH);
  const href = cleanHref(meta.href);
  if (title) record.title = title;
  if (href) record.href = href;
}

function normalizeRating(raw) {
  if (!isPlainObject(raw) || !isValidDateString(raw.date) || !isValidScore(raw.score)) return null;
  const rating = { date: raw.date, score: raw.score };
  if (typeof raw.at === 'string' && !Number.isNaN(Date.parse(raw.at))) rating.at = raw.at;
  if (raw.auto === true) rating.auto = true;
  if (STAGES.has(raw.stage)) rating.stage = raw.stage;
  return rating;
}

/** → { record, skipped }；skipped 是被丟掉的無效評分數。沒有任何有效評分時 record 為 null。 */
function parseRecord(raw) {
  if (!isPlainObject(raw)) return { record: null, skipped: 0 };
  const source = Array.isArray(raw.ratings) ? raw.ratings : [];
  const ratings = source.map(normalizeRating).filter(Boolean);
  const skipped = source.length - ratings.length;
  if (!ratings.length) return { record: null, skipped };
  const last = ratings[ratings.length - 1];
  const record = {
    first_seen: isValidDateString(raw.first_seen) ? raw.first_seen : ratings[0].date,
    ratings,
    next_review: isValidDateString(raw.next_review) ? raw.next_review : nextReviewDate(last, ratings),
    is_mistake: isMistake(ratings)
  };
  applyMeta(record, raw);
  return { record, skipped };
}

/** 驗證並正規化一筆紀錄；無法使用時回 null。 */
export function normalizeRecord(raw) {
  return parseRecord(raw).record;
}

/** @returns {{records: Object, skipped: number}} 無效的 id、紀錄與評分各計入 skipped */
function sanitizeRecords(raw) {
  const records = {};
  let skipped = 0;
  for (const [id, value] of Object.entries(isPlainObject(raw) ? raw : {})) {
    const parsed = isValidUnitId(id) ? parseRecord(value) : { record: null, skipped: 0 };
    skipped += parsed.skipped;
    if (parsed.record) records[id] = parsed.record;
    else skipped++;
  }
  return { records, skipped };
}

function ratingKey(r) {
  return [r.date, r.score, r.at ?? '', r.auto === true, r.stage ?? ''].join('|');
}

/**
 * 合併同一單位的兩筆紀錄：評分取聯集；標題與連結以 a（目前的紀錄）為優先。
 * 有新增評分才重算排程，否則保留 a 的日期，「排進今天」的調整才不會因為匯入備份而消失。
 */
export function mergeRecords(a, b) {
  const seen = new Set();
  const ratings = [];
  for (const r of [...a.ratings, ...b.ratings]) {
    const key = ratingKey(r);
    if (seen.has(key)) continue;
    seen.add(key);
    ratings.push(r);
  }
  ratings.sort((x, y) => x.date.localeCompare(y.date) || (x.at ?? '').localeCompare(y.at ?? ''));
  const last = ratings[ratings.length - 1];
  const merged = {
    first_seen: [a.first_seen, b.first_seen].sort()[0],
    ratings,
    next_review: ratings.length === a.ratings.length ? a.next_review : nextReviewDate(last, ratings),
    is_mistake: isMistake(ratings)
  };
  applyMeta(merged, b);
  applyMeta(merged, a);
  return merged;
}

// ---------------------------------------------------------------------------
// 紀錄

function readRecords() {
  return sanitizeRecords(readJson(KEYS.records)).records;
}

function writeRecords(records) {
  writeAll([[KEYS.records, records]]);
}

export function getRecords() {
  return readRecords();
}

export function getRecord(id) {
  const records = readRecords();
  return Object.hasOwn(records, id) ? records[id] : null;
}

/**
 * 送出一次評分，更新 next_review 與 is_mistake。
 * `previous` 是寫入前紀錄的獨立複本（沒有則為 null），供復原使用。
 */
export function submitRating(id, { score, auto = false, stage = null } = {}, { title, href } = {}, now = new Date()) {
  if (!isValidUnitId(id)) throw new Error(`無效的單位 id：${id}`);
  if (!isValidScore(score)) throw new Error('評分必須是 1 到 5 的整數');
  const date = toDateString(now);
  const rating = { date, score, at: now.toISOString() };
  if (auto === true) rating.auto = true;
  if (STAGES.has(stage)) rating.stage = stage;

  const records = readRecords();
  const existing = Object.hasOwn(records, id) ? records[id] : null;
  const previous = existing ? structuredClone(existing) : null;
  const record = existing ?? { first_seen: date, ratings: [], next_review: null, is_mistake: false };
  applyMeta(record, { title, href });
  record.ratings.push(rating);
  record.next_review = nextReviewDate(rating, record.ratings);
  record.is_mistake = isMistake(record.ratings);
  records[id] = record;
  writeRecords(records);
  return { record, previous, rating };
}

/** 復原比對用的戳記：沒有紀錄為 null；最後一次評分沒有 at 時為空字串。 */
function recordStamp(record) {
  return record ? lastRating(record)?.at ?? '' : null;
}

/**
 * 把紀錄還原成 previous（null 代表刪除）。
 * 有給 expectedAt 時，目前紀錄最後一次評分的 at 必須相同（null 代表目前不得有紀錄），
 * 否則丟出 code 為 'CONFLICT' 的 Error，不改動儲存內容，避免舊的復原按鈕蓋掉其他分頁的評分。
 */
export function restoreRecord(id, previous, { expectedAt } = {}) {
  if (!isValidUnitId(id)) throw new Error(`無效的單位 id：${id}`);
  const records = readRecords();
  const current = Object.hasOwn(records, id) ? records[id] : null;
  if (expectedAt !== undefined && recordStamp(current) !== expectedAt) {
    const err = new Error(MSG_CONFLICT);
    err.code = 'CONFLICT';
    throw err;
  }
  const record = previous == null ? null : normalizeRecord(previous);
  if (record) records[id] = record;
  else delete records[id];
  writeRecords(records);
  return record;
}

/** 刪除一筆紀錄，回傳被刪除的紀錄（供復原）；不存在回 null。 */
export function deleteRecord(id) {
  const records = readRecords();
  if (!Object.hasOwn(records, id)) return null;
  const removed = records[id];
  delete records[id];
  writeRecords(records);
  return removed;
}

/** 排進今天複習：把 next_review 改成今天。 */
export function scheduleToday(id, now = new Date()) {
  const records = readRecords();
  if (!Object.hasOwn(records, id)) return null;
  records[id] = { ...records[id], next_review: toDateString(now) };
  writeRecords(records);
  return records[id];
}

/** 清除全部紀錄，回傳被清除的內容（供復原）。 */
export function clearRecords() {
  const removed = readRecords();
  writeRecords({});
  return removed;
}

/** 復原 clearRecords：與目前紀錄合併，清除後才新增的評分也會保留。 */
export function restoreRecords(removed) {
  const incoming = sanitizeRecords(removed).records;
  const merged = mergeInto(readRecords(), incoming);
  writeRecords(merged);
  return merged;
}

function mergeInto(current, incoming) {
  const out = { ...current };
  for (const [id, record] of Object.entries(incoming)) {
    out[id] = Object.hasOwn(out, id) ? mergeRecords(out[id], record) : record;
  }
  return out;
}

// ---------------------------------------------------------------------------
// 設定

export function normalizeSettings(raw) {
  const src = isPlainObject(raw) ? raw : {};
  const bool = (key) => (typeof src[key] === 'boolean' ? src[key] : true);
  const caps = {};
  for (const [seriesId, value] of Object.entries(isPlainObject(src.caps) ? src.caps : {})) {
    if (!SERIES_ID_RE.test(seriesId) || (typeof value !== 'number' && typeof value !== 'string')) continue;
    const cap = normalizeCap(typeof value === 'number' ? Math.min(Math.trunc(value), 1000) : value, null);
    if (cap !== null) caps[seriesId] = cap;
  }
  return {
    schema_version: SCHEMA_VERSION,
    caps,
    auto_score: bool('auto_score'),
    show_launcher: bool('show_launcher'),
    hide_tags: bool('hide_tags')
  };
}

export function getSettings() {
  return normalizeSettings(readJson(KEYS.settings));
}

/** 合併更新設定；caps 以系列為單位合併，值為 null 或無效時清除該系列的設定。 */
export function updateSettings(patch) {
  const current = getSettings();
  const source = cleanObject(patch);
  const next = normalizeSettings({
    ...current,
    ...source,
    caps: { ...current.caps, ...cleanObject(source.caps) }
  });
  writeAll([[KEYS.settings, next]]);
  return next;
}

/** 系列的每日上限：有設定用設定，否則題目系列 5、其他 20；範圍 1–200。 */
export function capFor(series, settings = getSettings()) {
  const caps = settings?.caps;
  const set = caps && Object.hasOwn(caps, series.id) ? caps[series.id] : undefined;
  return normalizeCap(set, defaultCap(series));
}

// ---------------------------------------------------------------------------
// 介面狀態（這台裝置專用，不匯出）

export function getUi() {
  return cleanObject(readJson(KEYS.ui));
}

export function updateUi(patch) {
  const next = { ...getUi(), ...cleanObject(patch) };
  writeAll([[KEYS.ui, next]]);
  return next;
}

// ---------------------------------------------------------------------------
// 備份

export function exportBackup(now = new Date()) {
  return {
    app: BACKUP_APP_ID,
    schema_version: SCHEMA_VERSION,
    exported_at: now.toISOString(),
    settings: getSettings(),
    records: readRecords()
  };
}

/**
 * 驗證備份內容，不寫入儲存。格式不對時丟出訊息可直接顯示的 Error。
 * 也接受尚未解析的 JSON 字串。
 */
export function parseBackup(data) {
  let body = data;
  if (typeof body === 'string') {
    try {
      body = JSON.parse(body);
    } catch {
      throw new Error('檔案不是有效的 JSON');
    }
  }
  if (!isPlainObject(body) || body.app !== BACKUP_APP_ID) throw new Error('檔案內容不是複習紀錄的備份格式');
  if (body.schema_version !== SCHEMA_VERSION) throw new Error(`不支援的備份版本：${body.schema_version ?? '未知'}`);
  if (!isPlainObject(body.records)) throw new Error('備份中的紀錄資料格式錯誤');

  const { records, skipped } = sanitizeRecords(body.records);
  let ratingCount = 0;
  for (const record of Object.values(records)) ratingCount += record.ratings.length;
  const exportedAt = typeof body.exported_at === 'string' && !Number.isNaN(Date.parse(body.exported_at))
    ? body.exported_at
    : null;
  return {
    records,
    settings: isPlainObject(body.settings) ? normalizeSettings(body.settings) : null,
    summary: { recordCount: Object.keys(records).length, ratingCount, skipped, exportedAt }
  };
}

/**
 * 套用 parseBackup 的結果。
 *   merge：評分取聯集、重算排程、保留目前設定
 *   replace：整批取代紀錄；備份有設定時連設定一起取代
 */
export function importBackup(parsed, { mode = 'merge' } = {}) {
  if (mode !== 'merge' && mode !== 'replace') throw new Error('匯入方式必須是 merge 或 replace');
  if (!isPlainObject(parsed) || !isPlainObject(parsed.records)) throw new Error('沒有可匯入的紀錄資料');
  const incoming = sanitizeRecords(parsed.records).records;
  const entries = [];
  let finalRecords;
  if (mode === 'replace') {
    finalRecords = incoming;
    entries.push([KEYS.records, finalRecords]);
    if (isPlainObject(parsed.settings)) entries.push([KEYS.settings, normalizeSettings(parsed.settings)]);
  } else {
    finalRecords = mergeInto(readRecords(), incoming);
    entries.push([KEYS.records, finalRecords]);
  }
  writeAll(entries);
  return { recordCount: Object.keys(finalRecords).length };
}
