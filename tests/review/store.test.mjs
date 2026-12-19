import { test, beforeEach, after } from 'node:test';
import assert from 'node:assert/strict';
import * as store from '../../review/js/store.js';

// 最小的 localStorage 假物件
class FakeStorage {
  constructor() {
    this.map = new Map();
    this.failOn = null; // (key) => Error | undefined
  }
  getItem(key) { return this.map.has(key) ? this.map.get(key) : null; }
  setItem(key, value) {
    const err = this.failOn?.(key);
    if (err) throw err;
    this.map.set(key, String(value));
  }
  removeItem(key) { this.map.delete(key); }
  clear() { this.map.clear(); }
}

class FakeWindow {
  constructor() { this.handlers = new Set(); }
  addEventListener(type, fn) { if (type === 'storage') this.handlers.add(fn); }
  removeEventListener(type, fn) { if (type === 'storage') this.handlers.delete(fn); }
  dispatch(event) { for (const fn of [...this.handlers]) fn(event); }
}

const originals = {
  localStorage: Object.getOwnPropertyDescriptor(globalThis, 'localStorage'),
  window: Object.getOwnPropertyDescriptor(globalThis, 'window')
};
function install(name, value) {
  Object.defineProperty(globalThis, name, { value, configurable: true, writable: true });
}
function restore(name) {
  if (originals[name]) Object.defineProperty(globalThis, name, originals[name]);
  else delete globalThis[name];
}

let fake;
let fakeWindow;
beforeEach(() => {
  fake = new FakeStorage();
  fakeWindow = new FakeWindow();
  install('localStorage', fake);
  install('window', fakeWindow);
});
after(() => {
  restore('localStorage');
  restore('window');
});

const ID = 'system_design/metrics#latency-numbers';
const at = (day, hour = 10) => new Date(2026, 3, day, hour, 0, 0);

test('reads never throw when localStorage is missing or blocked', () => {
  delete globalThis.localStorage;
  assert.deepEqual(store.getRecords(), {});
  assert.equal(store.getRecord(ID), null);
  assert.deepEqual(store.getSettings(), { schema_version: 1, auto_score: true, show_launcher: true, hide_tags: true });
  assert.deepEqual(store.getUi(), {});
  Object.defineProperty(globalThis, 'localStorage', {
    configurable: true,
    get() { throw new DOMException('denied', 'SecurityError'); }
  });
  assert.deepEqual(store.getRecords(), {});
  assert.throws(() => store.submitRating(ID, { score: 3 }), /不允許這個網站儲存資料/);
});

test('corrupt JSON or wrong shape reads as empty', () => {
  fake.setItem('lesson-review:records', '{oops');
  assert.deepEqual(store.getRecords(), {});
  fake.setItem('lesson-review:records', '[1,2]');
  assert.deepEqual(store.getRecords(), {});
  fake.setItem('lesson-review:settings', '"x"');
  assert.equal(store.getSettings().auto_score, true);
});

test('submitRating creates, schedules and stores the record', () => {
  const { record, previous, rating } = store.submitRating(
    ID,
    { score: 4 },
    { title: 'Latency numbers', href: 'lessons/system_design/system_design_02_metrics.html#latency-numbers' },
    at(26)
  );
  assert.equal(previous, null);
  assert.deepEqual(rating, { date: '2026-04-26', score: 4, at: at(26).toISOString() });
  assert.equal(record.first_seen, '2026-04-26');
  assert.equal(record.next_review, '2026-05-04');
  assert.equal(record.is_mistake, false);
  assert.equal(record.title, 'Latency numbers');
  assert.match(record.href, /^lessons\//);
  assert.deepEqual(store.getRecord(ID), record);
});

test('submitRating stores auto and stage only when set', () => {
  const plain = store.submitRating('cses/1068', { score: 5 }, {}, at(1)).rating;
  assert.equal('auto' in plain, false);
  assert.equal('stage' in plain, false);
  const auto = store.submitRating('cses/1069', { score: 3, auto: true, stage: 'ideas' }, {}, at(1));
  assert.equal(auto.rating.auto, true);
  assert.equal(auto.rating.stage, 'ideas');
  assert.equal(auto.record.next_review, '2026-04-03', 'auto ratings get 70% of 4 days = 2 days');
  const bad = store.submitRating('cses/1070', { score: 3, stage: 'hack' }, {}, at(1)).rating;
  assert.equal('stage' in bad, false);
});

test('submitRating rejects bad ids and scores without writing', () => {
  for (const id of ['', 'bad', 'Upper/x', 'a/b c', '__proto__', `a/${'x'.repeat(200)}`, 5]) {
    assert.throws(() => store.submitRating(id, { score: 3 }), /無效的單位 id/, String(id));
  }
  for (const score of [0, 6, 2.5, '3', null, undefined]) {
    assert.throws(() => store.submitRating(ID, { score }), /評分/, String(score));
  }
  assert.equal(fake.getItem('lesson-review:records'), null);
});

test('ids may contain /, # and _', () => {
  for (const id of ['cses/1068', 'system_design/metrics#latency-numbers', 'lessons_a/b_c#d.e']) {
    assert.equal(store.isValidUnitId(id), true, id);
    store.submitRating(id, { score: 3 }, {}, at(2));
  }
  assert.equal(Object.keys(store.getRecords()).length, 3);
});

test('two low ratings on different days make a mistake; rerating the same day does not', () => {
  store.submitRating(ID, { score: 1 }, {}, at(1));
  assert.equal(store.submitRating(ID, { score: 2 }, {}, at(1, 12)).record.is_mistake, false);
  assert.equal(store.submitRating(ID, { score: 2 }, {}, at(2)).record.is_mistake, true);
  assert.equal(store.submitRating(ID, { score: 4 }, {}, at(3)).record.is_mistake, false);
});

test('streaks double the interval across days', () => {
  store.submitRating(ID, { score: 4 }, {}, at(1));
  const second = store.submitRating(ID, { score: 4 }, {}, at(9));
  assert.equal(second.record.next_review, '2026-04-25');
});

test('previous is an independent copy that later writes cannot change', () => {
  const first = store.submitRating(ID, { score: 3 }, { title: 'A' }, at(1));
  const second = store.submitRating(ID, { score: 5 }, { title: 'B' }, at(2));
  const snapshot = JSON.stringify(second.previous);
  assert.deepEqual(second.previous, first.record);
  store.submitRating(ID, { score: 1 }, {}, at(3));
  store.scheduleToday(ID, at(4));
  assert.equal(JSON.stringify(second.previous), snapshot);
  second.previous.ratings.push({ date: '2026-04-30', score: 5 });
  assert.equal(store.getRecord(ID).ratings.length, 3, 'mutating previous does not touch the store');
});

test('reading normalises: invalid ratings dropped, is_mistake recomputed, next_review filled', () => {
  fake.setItem('lesson-review:records', JSON.stringify({
    [ID]: {
      first_seen: 'garbage',
      ratings: [
        { date: '2026-04-01', score: 5, at: '2026-04-01T00:00:00.000Z', extra: 'x' },
        { date: '2026-04-02', score: 9 },
        { date: 'nope', score: 3 },
        { date: '2026-04-03', score: 1, auto: 'yes', stage: 'bogus' },
        'junk',
        { date: '2026-04-04', score: 2 }
      ],
      is_mistake: false,
      title: 7
    },
    'Bad Id': { ratings: [{ date: '2026-04-01', score: 3 }] },
    'a/empty': { ratings: [] },
    'a/notobj': 5
  }));
  const records = store.getRecords();
  assert.deepEqual(Object.keys(records), [ID]);
  const rec = records[ID];
  assert.equal(rec.first_seen, '2026-04-01');
  assert.deepEqual(rec.ratings.map(r => r.score), [5, 1, 2]);
  assert.deepEqual(Object.keys(rec.ratings[0]).sort(), ['at', 'date', 'score']);
  assert.equal('auto' in rec.ratings[1], false);
  assert.equal('stage' in rec.ratings[1], false);
  assert.equal(rec.is_mistake, true);
  assert.equal(rec.next_review, '2026-04-06');
  assert.equal('title' in rec, false);
});

test('a stored next_review is kept', () => {
  fake.setItem('lesson-review:records', JSON.stringify({
    'a/x': { first_seen: '2026-04-01', ratings: [{ date: '2026-04-01', score: 3 }], next_review: '2026-06-01' }
  }));
  assert.equal(store.getRecord('a/x').next_review, '2026-06-01');
});

test('__proto__ keys cannot pollute objects', () => {
  fake.setItem('lesson-review:records', '{"__proto__":{"polluted":true},"a/x":{"ratings":[{"date":"2026-04-01","score":3,"__proto__":{"p2":1}}],"__proto__x":1}}');
  fake.setItem('lesson-review:settings', '{"hide_tags":false,"__proto__":{"p4":1}}');
  fake.setItem('lesson-review:ui', '{"__proto__":{"p5":1},"panel":"open"}');
  store.getRecords();
  const settings = store.getSettings();
  const ui = store.updateUi(JSON.parse('{"__proto__":{"p6":1},"more":1}'));
  assert.equal(settings.hide_tags, false);
  assert.deepEqual(ui, { panel: 'open', more: 1 });
  const evil = JSON.parse('{"app":"lesson-review","schema_version":1,"records":{"__proto__":{"polluted":true},"a/y":{"ratings":[{"date":"2026-04-01","score":3}]}}}');
  store.importBackup(store.parseBackup(evil), { mode: 'merge' });
  for (const key of ['polluted', 'p2', 'p4', 'p5', 'p6']) {
    assert.equal({}[key], undefined, key);
    assert.equal(store.getRecords()[key], undefined, key);
  }
  assert.equal(Object.getPrototypeOf(store.getRecords()), Object.prototype);
  assert.deepEqual(Object.keys(store.getRecords()).sort(), ['a/x', 'a/y']);
});

test('restoreRecord undoes a rating and removes a brand-new record', () => {
  const first = store.submitRating(ID, { score: 3 }, {}, at(1));
  const second = store.submitRating(ID, { score: 5 }, {}, at(2));
  assert.deepEqual(store.restoreRecord(ID, second.previous), first.record);
  assert.deepEqual(store.getRecord(ID), first.record);
  assert.equal(store.restoreRecord(ID, first.previous), null);
  assert.equal(store.getRecord(ID), null);
});

test('restoreRecord with expectedAt: CONFLICT keeps the newer rating and leaves storage untouched', () => {
  const mine = store.submitRating(ID, { score: 4 }, {}, at(1, 9));
  const theirs = store.submitRating(ID, { score: 5 }, {}, at(1, 10));
  const before = fake.getItem('lesson-review:records');
  assert.throws(
    () => store.restoreRecord(ID, mine.previous, { expectedAt: mine.rating.at }),
    err => err.code === 'CONFLICT' && err.message === '這一項剛在其他分頁重新評分，已保留那次的紀錄'
  );
  assert.equal(fake.getItem('lesson-review:records'), before);
  assert.deepEqual(store.getRecord(ID), theirs.record);
  store.restoreRecord(ID, theirs.previous, { expectedAt: theirs.rating.at });
  assert.deepEqual(store.getRecord(ID), mine.record);
});

test('restoreRecord with expectedAt: null only works while no record exists', () => {
  const made = store.submitRating(ID, { score: 3 }, {}, at(1));
  const removed = store.deleteRecord(ID);
  assert.deepEqual(removed, made.record);
  store.submitRating(ID, { score: 2 }, {}, at(2));
  assert.throws(() => store.restoreRecord(ID, removed, { expectedAt: null }), err => err.code === 'CONFLICT');
  store.deleteRecord(ID);
  assert.deepEqual(store.restoreRecord(ID, removed, { expectedAt: null }), removed);
});

test('restoreRecord rejects invalid ids and treats unusable previous as delete', () => {
  assert.throws(() => store.restoreRecord('bad', null), /無效的單位 id/);
  store.submitRating(ID, { score: 3 }, {}, at(1));
  assert.equal(store.restoreRecord(ID, { ratings: [] }), null);
  assert.equal(store.getRecord(ID), null);
});

test('deleteRecord / scheduleToday', () => {
  store.submitRating(ID, { score: 5 }, {}, at(1));
  const updated = store.scheduleToday(ID, at(10));
  assert.equal(updated.next_review, '2026-04-10');
  assert.equal(store.getRecord(ID).next_review, '2026-04-10');
  assert.equal(store.scheduleToday('a/missing', at(10)), null);
  assert.equal(store.deleteRecord('a/missing'), null);
  assert.equal(store.deleteRecord(ID).ratings.length, 1);
  assert.deepEqual(store.getRecords(), {});
});

test('clearRecords / restoreRecords merges with anything rated in between', () => {
  store.submitRating('a/one', { score: 5 }, {}, at(1));
  store.submitRating('a/two', { score: 5 }, {}, at(1));
  const cleared = store.clearRecords();
  assert.deepEqual(Object.keys(cleared).sort(), ['a/one', 'a/two']);
  assert.deepEqual(store.getRecords(), {});
  store.submitRating('a/two', { score: 4 }, {}, at(2));
  const merged = store.restoreRecords(cleared);
  assert.deepEqual(Object.keys(merged).sort(), ['a/one', 'a/two']);
  assert.equal(merged['a/two'].ratings.length, 2);
  assert.deepEqual(store.getRecords(), merged);
});

test('settings: defaults, validation and merging', () => {
  assert.deepEqual(store.getSettings(), { schema_version: 1, auto_score: true, show_launcher: true, hide_tags: true });
  let s = store.updateSettings({ hide_tags: false });
  assert.equal(s.hide_tags, false);
  s = store.updateSettings({ auto_score: 'no', show_launcher: false });
  assert.equal(s.auto_score, true, 'a non-boolean falls back to the default');
  assert.equal(s.show_launcher, false);
  assert.equal(s.hide_tags, false, 'other settings are kept');
  assert.deepEqual(store.getSettings(), s);
});

test('settings: stored daily caps from an older version are ignored and dropped on the next save', () => {
  fake.setItem('lesson-review:settings', JSON.stringify({
    schema_version: 1, caps: { cses: 8, 'system-design': 'x', redis: 0 }, hide_tags: false, other: 1
  }));
  const loaded = store.getSettings();
  assert.deepEqual(loaded, { schema_version: 1, auto_score: true, show_launcher: true, hide_tags: false });
  assert.equal('caps' in loaded, false);
  assert.equal(typeof store.capFor, 'undefined');
  const saved = store.updateSettings({ auto_score: false, caps: { cses: 3 } });
  assert.deepEqual(saved, { schema_version: 1, auto_score: false, show_launcher: true, hide_tags: false });
  assert.deepEqual(JSON.parse(fake.getItem('lesson-review:settings')), saved);
});

test('settings: malformed caps never throw', () => {
  for (const caps of [null, 5, 'x', [], [1, 2], { '__proto__': 1 }, { cses: { a: 1 } }]) {
    fake.setItem('lesson-review:settings', JSON.stringify({ caps }));
    assert.deepEqual(store.getSettings(), { schema_version: 1, auto_score: true, show_launcher: true, hide_tags: true });
  }
});

test('ui state is a shallow merge', () => {
  store.updateUi({ panel: { open: true, x: 1 } });
  assert.deepEqual(store.updateUi({ last: 'a' }), { panel: { open: true, x: 1 }, last: 'a' });
  assert.deepEqual(store.updateUi({ panel: { open: false } }), { panel: { open: false }, last: 'a' });
  assert.deepEqual(store.getUi(), { panel: { open: false }, last: 'a' });
});

test('write failures: quota exceeded vs other errors', () => {
  const quota = new DOMException('full', 'QuotaExceededError');
  fake.failOn = () => quota;
  assert.throws(() => store.submitRating(ID, { score: 3 }), err => err.message === '瀏覽器的儲存空間已滿，這次沒有存檔' && err.cause === quota);
  assert.throws(() => store.updateSettings({ hide_tags: false }), /儲存空間已滿/);
  assert.throws(() => store.updateUi({ a: 1 }), /儲存空間已滿/);
  assert.throws(() => store.clearRecords(), /儲存空間已滿/);

  fake.failOn = () => Object.assign(new Error('x'), { name: 'NS_ERROR_DOM_QUOTA_REACHED' });
  assert.throws(() => store.submitRating(ID, { score: 3 }), /儲存空間已滿/);
  fake.failOn = () => Object.assign(new Error('x'), { code: 22 });
  assert.throws(() => store.submitRating(ID, { score: 3 }), /儲存空間已滿/);

  fake.failOn = () => new DOMException('denied', 'SecurityError');
  assert.throws(() => store.submitRating(ID, { score: 3 }), err => err.message === '瀏覽器不允許這個網站儲存資料，這次沒有存檔');
  fake.failOn = () => new TypeError('weird');
  assert.throws(() => store.updateSettings({}), /不允許這個網站儲存資料/);

  fake.failOn = null;
  assert.deepEqual(store.getRecords(), {}, 'nothing was stored by the failed writes');
});

test('a failed write does not notify listeners', () => {
  const seen = [];
  const off = store.onStoreChange(name => seen.push(name));
  fake.failOn = () => new DOMException('full', 'QuotaExceededError');
  assert.throws(() => store.submitRating(ID, { score: 3 }));
  off();
  assert.deepEqual(seen, []);
});

test('onStoreChange: same-tab writes notify directly, unsubscribe stops them', () => {
  const seen = [];
  const off = store.onStoreChange(name => seen.push(name));
  store.submitRating(ID, { score: 3 }, {}, at(1));
  store.updateSettings({ hide_tags: false });
  store.updateUi({ a: 1 });
  store.deleteRecord(ID);
  assert.deepEqual(seen, ['records', 'settings', 'ui', 'records']);
  off();
  store.submitRating(ID, { score: 3 }, {}, at(1));
  assert.equal(seen.length, 4);
  off(); // 重複取消不出錯
});

test('onStoreChange: a throwing listener does not block the others', () => {
  const a = [];
  const b = [];
  const offA = store.onStoreChange(() => { throw new Error('boom'); });
  const offB = store.onStoreChange(name => b.push(name));
  const offC = store.onStoreChange(name => a.push(name));
  const origError = console.error;
  console.error = () => {};
  try {
    store.updateUi({ x: 1 });
  } finally {
    console.error = origError;
  }
  offA();
  offB();
  offC();
  assert.deepEqual(a, ['ui']);
  assert.deepEqual(b, ['ui']);
});

test('onStoreChange: storage events from other tabs, and cleanup of the window listener', () => {
  const seen = [];
  const off = store.onStoreChange(name => seen.push(name));
  assert.equal(fakeWindow.handlers.size, 1);
  fakeWindow.dispatch({ key: 'lesson-review:records', storageArea: fake });
  fakeWindow.dispatch({ key: 'lesson-review:settings', storageArea: fake });
  fakeWindow.dispatch({ key: 'lesson-review:ui' });
  fakeWindow.dispatch({ key: 'something-else', storageArea: fake });
  fakeWindow.dispatch({ key: 'lesson-review:records', storageArea: new FakeStorage() });
  assert.deepEqual(seen, ['records', 'settings', 'ui']);
  fakeWindow.dispatch({ key: null, storageArea: fake });
  assert.deepEqual(seen.slice(3), ['records', 'settings', 'ui'], 'clear() notifies everything');
  off();
  assert.equal(fakeWindow.handlers.size, 0, 'the window listener is removed with the last subscriber');
  fakeWindow.dispatch({ key: 'lesson-review:records', storageArea: fake });
  assert.equal(seen.length, 6);
});

test('onStoreChange works without a window object', () => {
  delete globalThis.window;
  const seen = [];
  const off = store.onStoreChange(name => seen.push(name));
  store.updateUi({ a: 1 });
  off();
  assert.deepEqual(seen, ['ui']);
});

test('exportBackup / parseBackup round trip', () => {
  store.submitRating(ID, { score: 3 }, { title: 'T' }, at(1));
  store.submitRating('cses/1068', { score: 5, auto: true, stage: 'code' }, {}, at(2));
  store.updateSettings({ hide_tags: false });
  store.updateUi({ secret: 1 });
  const backup = JSON.parse(JSON.stringify(store.exportBackup(at(5))));
  assert.equal(backup.app, 'lesson-review');
  assert.equal(backup.schema_version, 1);
  assert.equal(backup.exported_at, at(5).toISOString());
  assert.equal('ui' in backup, false, 'ui state is not exported');
  const parsed = store.parseBackup(backup);
  assert.deepEqual(parsed.summary, { recordCount: 2, ratingCount: 2, skipped: 0, exportedAt: at(5).toISOString() });
  assert.deepEqual(parsed.records, store.getRecords());
  assert.equal(parsed.settings.hide_tags, false);
  assert.equal('caps' in backup.settings, false);
  assert.equal('caps' in parsed.settings, false);
  assert.deepEqual(store.parseBackup(JSON.stringify(backup)).records, parsed.records, 'accepts JSON text');
});

test('parseBackup: bad data gives displayable errors', () => {
  const ok = { app: 'lesson-review', schema_version: 1, records: {} };
  for (const bad of [null, undefined, 5, [], { app: 'other', schema_version: 1, records: {} }, {}]) {
    assert.throws(() => store.parseBackup(bad), /備份格式/, JSON.stringify(bad));
  }
  assert.throws(() => store.parseBackup('{not json'), /不是有效的 JSON/);
  assert.throws(() => store.parseBackup({ ...ok, schema_version: 99 }), /不支援的備份版本：99/);
  assert.throws(() => store.parseBackup({ ...ok, schema_version: undefined }), /不支援的備份版本：未知/);
  assert.throws(() => store.parseBackup({ ...ok, records: [] }), /紀錄資料格式錯誤/);
  assert.throws(() => store.parseBackup({ app: 'lesson-review', schema_version: 1 }), /紀錄資料格式錯誤/);
  assert.equal(fake.getItem('lesson-review:records'), null, 'parseBackup never writes');
});

test('parseBackup: skips invalid ids, records and ratings and counts them', () => {
  const parsed = store.parseBackup({
    app: 'lesson-review',
    schema_version: 1,
    exported_at: 'not a date',
    settings: 'nope',
    records: {
      'a/good': { ratings: [{ date: '2026-04-01', score: 4 }, { date: '2026-04-02', score: 0 }, { date: 'x', score: 3 }] },
      'Bad Id': { ratings: [{ date: '2026-04-01', score: 4 }] },
      'a/empty': { ratings: [] },
      'a/garbage': 'text'
    }
  });
  assert.deepEqual(Object.keys(parsed.records), ['a/good']);
  assert.equal(parsed.records['a/good'].ratings.length, 1);
  assert.deepEqual(parsed.summary, { recordCount: 1, ratingCount: 1, skipped: 5, exportedAt: null });
  assert.equal(parsed.settings, null);
});

test('importBackup merge: 沒有新評分時保留「排進今天」的日期，有新評分才重算', () => {
  store.submitRating(ID, { score: 5 }, {}, at(1));
  const backup = store.parseBackup(JSON.stringify(store.exportBackup()));
  store.scheduleToday(ID, at(3));
  store.importBackup(backup, { mode: 'merge' });
  assert.equal(store.getRecord(ID).next_review, '2026-04-03');

  backup.records[ID].ratings.push({ date: '2026-04-02', score: 4, at: '2026-04-02T04:00:00.000Z' });
  store.importBackup(backup, { mode: 'merge' });
  assert.equal(store.getRecord(ID).next_review, '2026-04-18', '第二天 4 分，8 天加倍');
});

test('importBackup merge: union of ratings, recomputed schedule, current settings kept', () => {
  store.submitRating(ID, { score: 2 }, { title: '本機標題' }, at(1));
  store.updateSettings({ auto_score: false });
  const parsed = store.parseBackup({
    app: 'lesson-review',
    schema_version: 1,
    settings: { caps: { cses: 3 }, auto_score: true, hide_tags: false },
    records: {
      [ID]: {
        first_seen: '2026-03-01',
        title: '備份標題',
        ratings: [
          { date: '2026-04-01', score: 2, at: at(1).toISOString() },
          { date: '2026-04-05', score: 5, at: at(5).toISOString() }
        ]
      },
      'a/new': { ratings: [{ date: '2026-04-02', score: 3 }] }
    }
  });
  const seen = [];
  const off = store.onStoreChange(name => seen.push(name));
  assert.deepEqual(store.importBackup(parsed, { mode: 'merge' }), { recordCount: 2 });
  off();
  assert.deepEqual(seen, ['records']);
  const merged = store.getRecord(ID);
  assert.equal(merged.ratings.length, 2, 'duplicate rating collapsed');
  assert.equal(merged.first_seen, '2026-03-01');
  assert.equal(merged.next_review, '2026-04-26');
  assert.equal(merged.title, '本機標題', 'current metadata wins');
  assert.equal(store.getSettings().auto_score, false, 'current settings kept');
  assert.equal(store.getSettings().hide_tags, true);
  store.importBackup(parsed, { mode: 'merge' });
  assert.deepEqual(store.getRecord(ID), merged, 'importing twice changes nothing');
});

test('importBackup replace: swaps records, and settings when the backup has them', () => {
  store.submitRating('a/old', { score: 3 }, {}, at(1));
  store.updateSettings({ hide_tags: false });
  const withSettings = store.parseBackup({
    app: 'lesson-review',
    schema_version: 1,
    settings: { caps: { cses: 3 }, show_launcher: false, hide_tags: true },
    records: { 'a/new': { ratings: [{ date: '2026-04-02', score: 3 }] } }
  });
  assert.deepEqual(store.importBackup(withSettings, { mode: 'replace' }), { recordCount: 1 });
  assert.deepEqual(Object.keys(store.getRecords()), ['a/new']);
  assert.equal(store.getSettings().hide_tags, true, 'settings replaced by the backup');
  assert.equal(store.getSettings().show_launcher, false);
  assert.equal('caps' in store.getSettings(), false);

  const noSettings = store.parseBackup({ app: 'lesson-review', schema_version: 1, records: {} });
  assert.deepEqual(store.importBackup(noSettings, { mode: 'replace' }), { recordCount: 0 });
  assert.deepEqual(store.getRecords(), {});
  assert.equal(store.getSettings().show_launcher, false, 'settings kept when the backup has none');
});

test('importBackup: bad mode or input throws; a failed second write rolls the first back', () => {
  const parsed = store.parseBackup({
    app: 'lesson-review',
    schema_version: 1,
    settings: { hide_tags: false },
    records: { 'a/new': { ratings: [{ date: '2026-04-02', score: 3 }] } }
  });
  assert.throws(() => store.importBackup(parsed, { mode: 'overwrite' }), /merge 或 replace/);
  assert.throws(() => store.importBackup(null), /沒有可匯入/);
  store.submitRating('a/old', { score: 3 }, {}, at(1));
  fake.failOn = (key) => (key === 'lesson-review:settings' ? new DOMException('full', 'QuotaExceededError') : undefined);
  assert.throws(() => store.importBackup(parsed, { mode: 'replace' }), /儲存空間已滿/);
  fake.failOn = null;
  assert.deepEqual(Object.keys(store.getRecords()), ['a/old'], 'records were rolled back');
});

test('href is limited to site paths and http(s) links', () => {
  const href = (value) => store.submitRating(ID, { score: 3 }, { href: value }, at(1)).record.href;
  assert.equal(href('javascript:alert(1)'), undefined);
  assert.equal(href('data:text/html,x'), undefined);
  assert.equal(href('//evil.example/x'), undefined);
  assert.equal(href('a b'), undefined);
  assert.equal(href('lessons/a/b.html#c'), 'lessons/a/b.html#c');
  assert.equal(href('https://example.com/x'), 'https://example.com/x');
  fake.setItem('lesson-review:records', JSON.stringify({
    'a/x': { ratings: [{ date: '2026-04-01', score: 3 }], href: 'javascript:alert(1)', title: ' ok ' }
  }));
  assert.equal(store.getRecord('a/x').href, undefined);
  assert.equal(store.getRecord('a/x').title, 'ok');
});

test('importing the module does not need localStorage or window', async () => {
  delete globalThis.localStorage;
  delete globalThis.window;
  const fresh = await import(`../../review/js/store.js?fresh=${Date.now()}`);
  assert.deepEqual(fresh.getRecords(), {});
  assert.doesNotThrow(() => fresh.onStoreChange(() => {})());
});
