import { test } from 'node:test';
import assert from 'node:assert/strict';
import { addDays } from '../../review/js/dates.js';
import { buildQueue, defaultCap, nextUnits, recordsOf, seriesSummary } from '../../review/js/queue.js';

const TODAY = '2026-04-26';
const YESTERDAY = addDays(TODAY, -1);

function makeSeries(id, count, kind = 'section') {
  const folder = id.replace(/-/g, '_');
  const units = Array.from({ length: count }, (_, i) => ({ id: `${folder}/u${i + 1}`, title: `${id} ${i + 1}`, order: i, kind }));
  return { id, kind, units };
}

// 評過一次、下次複習日為 next 的紀錄
const rec = (next, extra = {}) => ({
  first_seen: '2026-04-01',
  ratings: [{ date: '2026-04-01', score: 3, at: '2026-04-01T10:00:00.000Z' }],
  next_review: next,
  is_mistake: false,
  ...extra
});
// 今天已經複習過的紀錄
const done = (next) => rec(next, {
  ratings: [
    { date: '2026-04-01', score: 3, at: '2026-04-01T10:00:00.000Z' },
    { date: TODAY, score: 3, at: `${TODAY}T10:00:00.000Z` }
  ]
});
const stamped = (iso) => ({ ratings: [{ date: iso.slice(0, 10), score: 3, at: iso }] });
const seeded = (seed) => {
  let s = seed;
  return () => ((s = (s * 9301 + 49297) % 233280) / 233280);
};

const A = makeSeries('series-a', 6);
const B = makeSeries('series-b', 6);
const C = makeSeries('cses', 4, 'problem');

test('defaultCap: 5 for problem series, 20 otherwise', () => {
  assert.equal(defaultCap(C), 5);
  assert.equal(defaultCap(A), 20);
});

test('recordsOf keeps only records of units still in the series', () => {
  const records = { [A.units[0].id]: rec(TODAY), [B.units[0].id]: rec(TODAY), 'series_a/removed': rec(TODAY) };
  assert.deepEqual(Object.keys(recordsOf(A, records)), [A.units[0].id]);
  assert.deepEqual(recordsOf(A, {}), {});
  assert.deepEqual(recordsOf(A, null), {});
});

test('seriesSummary', () => {
  const records = {
    [A.units[0].id]: rec(YESTERDAY),
    [A.units[1].id]: rec(TODAY, { is_mistake: true }),
    [A.units[2].id]: done(addDays(TODAY, 3)),
    [A.units[3].id]: rec(addDays(TODAY, 5)),
    [A.units[4].id]: rec(addDays(TODAY, 2), { ratings: [] }),
    [B.units[0].id]: rec(YESTERDAY)
  };
  assert.deepEqual(seriesSummary(A, records, 2, TODAY), {
    total: 6,
    marked: 4,
    mistakes: 1,
    due: 2,
    queued: 1,
    reviewedToday: 1,
    cap: 2,
    next: { date: addDays(TODAY, 2), count: 1 }
  });
  assert.deepEqual(seriesSummary(C, {}, 5, TODAY), {
    total: 4, marked: 0, mistakes: 0, due: 0, queued: 0, reviewedToday: 0, cap: 5, next: null
  });
});

test('seriesSummary: queued never exceeds what is left of the cap', () => {
  const records = {};
  A.units.forEach(u => { records[u.id] = rec(YESTERDAY); });
  assert.equal(seriesSummary(A, records, 4, TODAY).queued, 4);
  assert.equal(seriesSummary(A, records, 100, TODAY).queued, 6);
  assert.equal(seriesSummary(A, records, 0, TODAY).cap, 20, 'invalid cap falls back to the series default');
  assert.equal(seriesSummary(C, records, 'x', TODAY).cap, 5);
});

test('buildQueue today: each series applies its own cap', () => {
  const records = {};
  for (const series of [A, B, C]) series.units.forEach((u, i) => { records[u.id] = rec(addDays(TODAY, -i)); });
  const queue = buildQueue('today', [A, B, C], records, { 'series-a': 2, 'series-b': 3, cses: 1 }, { today: TODAY, random: seeded(1) });
  assert.deepEqual([...queue].sort(), [
    A.units[5].id, A.units[4].id,
    B.units[5].id, B.units[4].id, B.units[3].id,
    C.units[3].id
  ].sort());
});

test('buildQueue today: reviews done in one series do not use up another series cap', () => {
  const records = {};
  A.units.slice(0, 3).forEach(u => { records[u.id] = done(addDays(TODAY, 4)); });
  A.units.slice(3).forEach(u => { records[u.id] = rec(YESTERDAY); });
  B.units.forEach(u => { records[u.id] = rec(YESTERDAY); });
  const queue = buildQueue('today', [A, B], records, { 'series-a': 3, 'series-b': 3 }, { today: TODAY, random: seeded(2) });
  assert.equal(queue.filter(id => id.startsWith('series_a/')).length, 0, 'series a used its cap up');
  assert.equal(queue.filter(id => id.startsWith('series_b/')).length, 3);
});

test('buildQueue today: missing caps use the series default; the merged list is shuffled', () => {
  const records = {};
  C.units.forEach(u => { records[u.id] = rec(YESTERDAY); });
  A.units.forEach(u => { records[u.id] = rec(YESTERDAY); });
  const order1 = buildQueue('today', [A, C], records, {}, { today: TODAY, random: seeded(4) });
  const order2 = buildQueue('today', [A, C], records, {}, { today: TODAY, random: seeded(5) });
  assert.equal(order1.filter(id => id.startsWith('cses/')).length, 4);
  assert.equal(order1.filter(id => id.startsWith('series_a/')).length, 6);
  assert.notDeepEqual(order1, order2);
  assert.deepEqual([...order1].sort(), [...order2].sort());
  const many = makeSeries('big', 12, 'problem');
  const manyRecords = {};
  many.units.forEach(u => { manyRecords[u.id] = rec(YESTERDAY); });
  assert.equal(buildQueue('today', [many], manyRecords, {}, { today: TODAY }).length, 5, 'problem default is 5');
});

test('buildQueue today: items already reviewed today and records of removed units are excluded', () => {
  const records = {
    [A.units[0].id]: done(YESTERDAY),
    [A.units[1].id]: rec(YESTERDAY),
    'series_a/removed': rec(YESTERDAY)
  };
  assert.deepEqual(buildQueue('today', [A], records, {}, { today: TODAY }), [A.units[1].id]);
});

test("buildQueue extra: due items beyond today's allowance, most urgent first, not shuffled", () => {
  const records = {};
  A.units.forEach((u, i) => { records[u.id] = rec(addDays(TODAY, -(i + 1))); });            // 逾期 1–6 天
  B.units.slice(0, 4).forEach((u, i) => { records[u.id] = rec(addDays(TODAY, -(i + 2))); }); // 逾期 2–5 天
  records[B.units[4].id] = rec(TODAY, { is_mistake: true });
  const caps = { 'series-a': 2, 'series-b': 2 };
  const noShuffle = () => { throw new Error('extra must not shuffle'); };
  const extra = buildQueue('extra', [A, B], records, caps, { today: TODAY, random: noShuffle });
  // A 的急迫度：u6、u5、u4、u3、u2、u1，今日取前 2 → 剩 u4、u3、u2、u1
  // B 的急迫度：u5（錯題）、u4（逾期 5）、u3（4）、u2（3）、u1（2），今日取前 2 → 剩 u3、u2、u1
  assert.deepEqual(extra, [
    A.units[3].id, B.units[2].id,   // 逾期 4 天（同日期依 id 排序）
    A.units[2].id, B.units[1].id,   // 3
    A.units[1].id, B.units[0].id,   // 2
    A.units[0].id                   // 1
  ]);
  const today = buildQueue('today', [A, B], records, caps, { today: TODAY, random: seeded(1) });
  assert.equal(today.length, 4);
  assert.equal(new Set([...today, ...extra]).size, today.length + extra.length, 'today and extra are disjoint');
  assert.equal(today.length + extra.length, 11, 'together they cover every due item');
});

test('buildQueue extra: grows as the allowance is used up, empty when it covers everything', () => {
  const records = { [A.units[0].id]: rec(YESTERDAY) };
  assert.deepEqual(buildQueue('extra', [A], records, { 'series-a': 5 }, { today: TODAY }), []);
  A.units.forEach(u => { records[u.id] = rec(YESTERDAY); });
  assert.equal(buildQueue('extra', [A], records, { 'series-a': 4 }, { today: TODAY }).length, 2);
  records[A.units[0].id] = done(addDays(TODAY, 4));
  records[A.units[1].id] = done(addDays(TODAY, 4));
  assert.equal(buildQueue('extra', [A], records, { 'series-a': 4 }, { today: TODAY }).length, 2, 'two reviews done: allowance 2 of 4 due left');
});

test('buildQueue mistakes: every mistake across series, including those reviewed today', () => {
  const records = {
    [A.units[0].id]: rec(TODAY, { is_mistake: true }),
    [A.units[1].id]: rec(TODAY),
    [B.units[2].id]: rec(addDays(TODAY, 9), { is_mistake: true }),
    [C.units[0].id]: { ...done(addDays(TODAY, 1)), is_mistake: true },
    'series_a/removed': rec(TODAY, { is_mistake: true })
  };
  const queue = buildQueue('mistakes', [A, B, C], records, {}, { today: TODAY, random: seeded(7) });
  assert.deepEqual([...queue].sort(), [A.units[0].id, B.units[2].id, C.units[0].id].sort());
});

test('buildQueue ahead: not-yet-due items by date across series, capped by limit', () => {
  const records = {
    [A.units[0].id]: rec(addDays(TODAY, 9)),
    [A.units[1].id]: rec(addDays(TODAY, 2)),
    [A.units[2].id]: rec(TODAY),                  // 已到期，不算
    [A.units[3].id]: done(addDays(TODAY, 1)),     // 今天已評，不算
    [B.units[0].id]: rec(addDays(TODAY, 1)),
    [B.units[1].id]: rec(addDays(TODAY, 5)),
    [C.units[0].id]: rec(addDays(TODAY, 2))
  };
  assert.deepEqual(
    buildQueue('ahead', [A, B, C], records, {}, { today: TODAY }),
    [B.units[0].id, C.units[0].id, A.units[1].id, B.units[1].id, A.units[0].id]
  );
  assert.deepEqual(buildQueue('ahead', [A, B, C], records, {}, { today: TODAY, limit: 2 }), [B.units[0].id, C.units[0].id]);
  assert.deepEqual(buildQueue('ahead', [A, B, C], records, {}, { today: TODAY, limit: 0 }), []);
  const many = {};
  for (const series of [A, B]) series.units.forEach((u, i) => { many[u.id] = rec(addDays(TODAY, 1 + i)); });
  assert.equal(buildQueue('ahead', [A, B], many, {}, { today: TODAY }).length, 10, 'default limit is 10');
});

test('buildQueue: unknown mode throws, empty input gives an empty queue', () => {
  assert.throws(() => buildQueue('nope', [A], {}, {}), /未知的佇列模式/);
  for (const mode of ['today', 'extra', 'mistakes', 'ahead']) {
    assert.deepEqual(buildQueue(mode, [], {}, {}, { today: TODAY }), []);
    assert.deepEqual(buildQueue(mode, [A, B], {}, {}, { today: TODAY }), []);
  }
});

test('nextUnits: the first unmarked unit after the most recently rated one', () => {
  const records = {
    [A.units[0].id]: rec(TODAY, stamped('2026-04-20T10:00:00.000Z')),
    [A.units[2].id]: rec(TODAY, stamped('2026-04-22T10:00:00.000Z')),
    [A.units[3].id]: rec(TODAY, stamped('2026-04-10T10:00:00.000Z'))
  };
  assert.deepEqual(nextUnits([A], records).map(u => u.id), [A.units[3 + 1].id]);
});

test('nextUnits: wraps to the start when everything after is marked', () => {
  const records = {
    [A.units[1].id]: rec(TODAY, stamped('2026-04-01T10:00:00.000Z')),
    [A.units[3].id]: rec(TODAY, stamped('2026-04-02T10:00:00.000Z')),
    [A.units[4].id]: rec(TODAY, stamped('2026-04-03T10:00:00.000Z')),
    [A.units[5].id]: rec(TODAY, stamped('2026-04-24T10:00:00.000Z'))
  };
  assert.deepEqual(nextUnits([A], records).map(u => u.id), [A.units[0].id]);
});

test('nextUnits: nothing when every unit is marked; series without records are skipped', () => {
  const records = {};
  A.units.forEach(u => { records[u.id] = rec(TODAY); });
  assert.deepEqual(nextUnits([A, B], records), []);
  assert.deepEqual(nextUnits([B], {}), []);
  assert.deepEqual(nextUnits([], records), []);
});

test('nextUnits: series ordered by most recent rating, one unit each, limited', () => {
  const D = makeSeries('series-d', 3);
  const records = {
    [A.units[0].id]: rec(TODAY, stamped('2026-04-10T10:00:00.000Z')),
    [B.units[0].id]: rec(TODAY, stamped('2026-04-25T10:00:00.000Z')),
    [C.units[1].id]: rec(TODAY, stamped('2026-04-20T10:00:00.000Z')),
    'series_a/removed': rec(TODAY, stamped('2026-04-26T10:00:00.000Z'))   // 不在目錄，不影響排序
  };
  assert.deepEqual(nextUnits([A, B, C, D], records).map(u => u.id), [B.units[1].id, C.units[2].id, A.units[1].id]);
  assert.deepEqual(nextUnits([A, B, C, D], records, 2).map(u => u.id), [B.units[1].id, C.units[2].id]);
  assert.equal(nextUnits([A, B, C, D], records, 10).length, 3, 'D has no records so it is not listed');
  assert.equal(nextUnits([A, B, C, D], records, 0).length, 0);
});
