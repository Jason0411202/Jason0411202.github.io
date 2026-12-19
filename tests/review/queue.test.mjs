import { test } from 'node:test';
import assert from 'node:assert/strict';
import { addDays } from '../../review/js/dates.js';
import { buildQueue, nextUnits, recordsOf, seriesSummary } from '../../review/js/queue.js';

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
  assert.deepEqual(seriesSummary(A, records, TODAY), {
    total: 6,
    marked: 4,
    mistakes: 1,
    due: 2,
    reviewedToday: 1,
    next: { date: addDays(TODAY, 2), count: 1 }
  });
  assert.deepEqual(seriesSummary(C, {}, TODAY), {
    total: 4, marked: 0, mistakes: 0, due: 0, reviewedToday: 0, next: null
  });
});

test('seriesSummary: every due item counts, however many there are or were reviewed today', () => {
  const records = {};
  A.units.forEach((u, i) => { records[u.id] = i < 2 ? done(addDays(TODAY, 4)) : rec(YESTERDAY); });
  const summary = seriesSummary(A, records, TODAY);
  assert.equal(summary.due, 4);
  assert.equal(summary.reviewedToday, 2);
  const big = makeSeries('big', 40, 'problem');
  const bigRecords = {};
  big.units.forEach((u) => { bigRecords[u.id] = rec(YESTERDAY); });
  assert.equal(seriesSummary(big, bigRecords, TODAY).due, 40);
});

test('buildQueue today: every due item of every series, with no limit', () => {
  const records = {};
  for (const series of [A, B, C]) series.units.forEach((u, i) => { records[u.id] = rec(addDays(TODAY, -i)); });
  const many = makeSeries('big', 60, 'problem');
  many.units.forEach((u) => { records[u.id] = rec(YESTERDAY); });
  const queue = buildQueue('today', [A, B, C, many], records, { today: TODAY, random: seeded(1) });
  const expected = [...A.units, ...B.units, ...C.units, ...many.units].map(u => u.id);
  assert.deepEqual([...queue].sort(), expected.sort());
  assert.equal(queue.length, 6 + 6 + 4 + 60);
});

test('buildQueue today: reviews done today and records of removed units are excluded', () => {
  const records = {
    [A.units[0].id]: done(YESTERDAY),
    [A.units[1].id]: rec(YESTERDAY),
    'series_a/removed': rec(YESTERDAY)
  };
  assert.deepEqual(buildQueue('today', [A], records, { today: TODAY }), [A.units[1].id]);
});

test('buildQueue today: mistakes first, then older due dates, random only among equals', () => {
  const records = {};
  const mistakes = [A.units[0].id, A.units[1].id, B.units[0].id];
  mistakes.forEach((id, i) => { records[id] = rec(addDays(TODAY, 3 + i), { is_mistake: true }); });
  const oldest = [A.units[2].id, A.units[3].id, B.units[1].id, B.units[2].id];
  oldest.forEach((id) => { records[id] = rec(addDays(TODAY, -5)); });
  const middle = [A.units[4].id, B.units[3].id, C.units[0].id];
  middle.forEach((id) => { records[id] = rec(addDays(TODAY, -2)); });
  const newest = [A.units[5].id, B.units[4].id];
  newest.forEach((id) => { records[id] = rec(TODAY); });
  const groups = [mistakes, oldest, middle, newest];

  const orders = new Set();
  for (let seed = 1; seed <= 12; seed++) {
    const queue = buildQueue('today', [A, B, C], records, { today: TODAY, random: seeded(seed) });
    let from = 0;
    for (const group of groups) {
      assert.deepEqual(queue.slice(from, from + group.length).sort(), [...group].sort(), `seed ${seed}`);
      from += group.length;
    }
    assert.equal(queue.length, from);
    orders.add(queue.join());
  }
  assert.ok(orders.size > 1, 'ties are shuffled');
});

test('buildQueue today: equal urgency is shuffled across series, not kept in lesson order', () => {
  const records = {};
  [...A.units, ...B.units].forEach((u) => { records[u.id] = rec(YESTERDAY); });
  const firsts = new Set();
  const lessonOrder = [...A.units, ...B.units].map(u => u.id).join();
  let sameAsLessonOrder = 0;
  for (let seed = 1; seed <= 20; seed++) {
    const queue = buildQueue('today', [A, B], records, { today: TODAY, random: seeded(seed) });
    firsts.add(queue[0].split('/')[0]);
    if (queue.join() === lessonOrder) sameAsLessonOrder++;
  }
  assert.equal(firsts.size, 2, 'either series can come first');
  assert.equal(sameAsLessonOrder, 0);
});

test('buildQueue today: does not change the input and uses the injected random', () => {
  const records = { [A.units[0].id]: rec(YESTERDAY), [A.units[1].id]: rec(YESTERDAY), [A.units[2].id]: rec(YESTERDAY) };
  const snapshot = JSON.stringify(records);
  const one = buildQueue('today', [A], records, { today: TODAY, random: seeded(3) });
  const two = buildQueue('today', [A], records, { today: TODAY, random: seeded(3) });
  assert.deepEqual(one, two);
  assert.equal(JSON.stringify(records), snapshot);
});

test('buildQueue mistakes: every mistake across series, including those reviewed today', () => {
  const records = {
    [A.units[0].id]: rec(TODAY, { is_mistake: true }),
    [A.units[1].id]: rec(TODAY),
    [B.units[2].id]: rec(addDays(TODAY, 9), { is_mistake: true }),
    [C.units[0].id]: { ...done(addDays(TODAY, 1)), is_mistake: true },
    'series_a/removed': rec(TODAY, { is_mistake: true })
  };
  const queue = buildQueue('mistakes', [A, B, C], records, { today: TODAY, random: seeded(7) });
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
    buildQueue('ahead', [A, B, C], records, { today: TODAY }),
    [B.units[0].id, C.units[0].id, A.units[1].id, B.units[1].id, A.units[0].id]
  );
  assert.deepEqual(buildQueue('ahead', [A, B, C], records, { today: TODAY, limit: 2 }), [B.units[0].id, C.units[0].id]);
  assert.deepEqual(buildQueue('ahead', [A, B, C], records, { today: TODAY, limit: 0 }), []);
  const many = {};
  for (const series of [A, B]) series.units.forEach((u, i) => { many[u.id] = rec(addDays(TODAY, 1 + i)); });
  assert.equal(buildQueue('ahead', [A, B], many, { today: TODAY }).length, 10, 'default limit is 10');
});

test('buildQueue: unknown mode throws, empty input gives an empty queue', () => {
  assert.throws(() => buildQueue('nope', [A], {}), /未知的佇列模式/);
  assert.throws(() => buildQueue('extra', [A], {}), /未知的佇列模式/, 'the extra queue no longer exists');
  for (const mode of ['today', 'mistakes', 'ahead']) {
    assert.deepEqual(buildQueue(mode, [], {}, { today: TODAY }), []);
    assert.deepEqual(buildQueue(mode, [A, B], {}, { today: TODAY }), []);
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
