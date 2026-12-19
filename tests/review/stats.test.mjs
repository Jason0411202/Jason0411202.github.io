import { test } from 'node:test';
import assert from 'node:assert/strict';
import { weekdayIndex } from '../../review/js/dates.js';
import {
  averageScore,
  buildHeatmap,
  computeStreak,
  countMarked,
  countMistakes,
  countRatingsThisWeek,
  heatLevel,
  levelCounts,
  ratingCountsByDate
} from '../../review/js/stats.js';

const r = (date, score = 4) => ({ date, score });

test('ratingCountsByDate / countRatingsThisWeek', () => {
  const records = {
    a: { ratings: [r('2026-12-01'), r('2026-12-03')] },
    b: { ratings: [r('2026-12-03'), r('2026-11-20')] }
  };
  const counts = ratingCountsByDate(records);
  assert.equal(counts.get('2026-12-03'), 2);
  assert.equal(counts.get('2026-11-20'), 1);
  assert.equal(countRatingsThisWeek(records, '2026-12-03'), 3);
});

test('computeStreak: today without practice does not break it yet', () => {
  const p = days => ({ x: { ratings: days.map(d => r(d)) } });
  assert.equal(computeStreak(p(['2026-12-01', '2026-12-02', '2026-12-03']), '2026-12-03'), 3);
  assert.equal(computeStreak(p(['2026-12-01', '2026-12-02']), '2026-12-03'), 2);
  assert.equal(computeStreak(p(['2026-11-30', '2026-12-01']), '2026-12-03'), 0);
  assert.equal(computeStreak({}, '2026-12-03'), 0);
});

test('countMarked / countMistakes', () => {
  const records = {
    a: { ratings: [r('2026-12-01', 1), r('2026-12-02', 2)], is_mistake: true },
    b: { ratings: [r('2026-12-01')] },
    c: { ratings: [] }
  };
  assert.equal(countMarked(records), 2);
  assert.equal(countMistakes(records), 1);
});

test('heatLevel thresholds', () => {
  assert.deepEqual([0, 1, 2, 3, 4, 6, 7, 30].map(heatLevel), [0, 1, 2, 2, 3, 3, 4, 4]);
});

test('buildHeatmap: Sunday-first weeks ending with the current week', () => {
  const today = '2026-12-03';
  const { columns, total, activeDays } = buildHeatmap({ a: { ratings: [r(today), r(today), r('2026-11-29')] } }, today, 4);
  assert.equal(columns.length, 4);
  assert.ok(columns.every(col => col.length === 7));
  assert.equal(weekdayIndex(columns[0][0].date), 0);
  const last = columns[3];
  assert.equal(last[4].date, today);
  assert.equal(last[4].count, 2);
  assert.equal(last[4].future, false);
  assert.equal(last[5].future, true);
  assert.equal(last[0].date, '2026-11-29');
  assert.equal(total, 3);
  assert.equal(activeDays, 2);
});

const units = ['a/u1', 'a/u2', 'a/u3', 'a/u4', 'a/u5'].map(id => ({ id }));

test('levelCounts classifies by the latest rating of each unit', () => {
  const records = {
    'a/u1': { ratings: [r('2026-12-01', 5), r('2026-12-02', 1)] },
    'a/u2': { ratings: [r('2026-12-01', 2)] },
    'a/u3': { ratings: [r('2026-12-01', 3)] },
    'a/u4': { ratings: [r('2026-12-01', 4)] },
    'a/removed': { ratings: [r('2026-12-01', 5)] }
  };
  assert.deepEqual(levelCounts(units, records), { weak: 2, mid: 1, good: 1, none: 1, total: 5 });
  assert.deepEqual(levelCounts([], records), { weak: 0, mid: 0, good: 0, none: 0, total: 0 });
  assert.deepEqual(levelCounts(units, {}), { weak: 0, mid: 0, good: 0, none: 5, total: 5 });
});

test('averageScore: mean of the latest score over marked units, null when none', () => {
  assert.equal(averageScore(units, {}), null);
  const records = {
    'a/u1': { ratings: [r('2026-12-01', 5), r('2026-12-02', 1)] },
    'a/u2': { ratings: [r('2026-12-01', 4)] },
    'a/u3': { ratings: [] },
    'a/other': { ratings: [r('2026-12-01', 5)] }
  };
  assert.equal(averageScore(units, records), 2.5);
});
