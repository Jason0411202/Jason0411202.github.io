import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  BASE_INTERVALS,
  MAX_INTERVAL_DAYS,
  addDays,
  countReviewedToday,
  countTrailingGoodStreak,
  dailyRatings,
  getAheadQueue,
  getDueIds,
  intervalFor,
  isDue,
  isMistake,
  nextReviewDate,
  nextUpcoming,
  previewIntervals,
  shuffle
} from '../../review/js/scheduler.js';

const TODAY = '2026-04-26';

test('addDays', () => {
  assert.equal(addDays('2026-04-26', 1), '2026-04-27');
  assert.equal(addDays('2026-04-30', 5), '2026-05-05');
  assert.equal(addDays('2026-12-30', 5), '2027-01-04');
});

test('base intervals: 1→1, 2→2, 3→4, 4→8, 5→21 days', () => {
  const expected = { 1: '2026-04-27', 2: '2026-04-28', 3: '2026-04-30', 4: '2026-05-04', 5: '2026-05-17' };
  for (const [score, date] of Object.entries(expected)) {
    const r = { date: TODAY, score: Number(score), auto: false };
    assert.equal(nextReviewDate(r, [r]), date, `score ${score}`);
  }
});

test('regression: score 5 is scheduled 21 days out, not 8', () => {
  const r = { date: TODAY, score: 5, auto: false };
  assert.equal(intervalFor(r, [r]), 21);
});

test('a streak of good scores doubles the interval', () => {
  const history = [
    { date: '2026-04-01', score: 4, auto: false },
    { date: '2026-04-09', score: 4, auto: false },
    { date: '2026-04-25', score: 4, auto: false }
  ];
  assert.equal(nextReviewDate(history[2], history), addDays('2026-04-25', 32));
  const five = [{ score: 4 }, { score: 5 }];
  assert.equal(intervalFor(five[1], five), 42);
});

test('intervals are capped at MAX_INTERVAL_DAYS', () => {
  const history = Array.from({ length: 20 }, (_, i) => ({ date: addDays('2026-01-01', i * 30), score: 5, auto: false }));
  const last = history[history.length - 1];
  assert.equal(MAX_INTERVAL_DAYS, 180);
  assert.equal(nextReviewDate(last, history), addDays(last.date, MAX_INTERVAL_DAYS));
});

test('auto-estimated ratings get 70% of the interval (min 1 day)', () => {
  const r = { date: TODAY, score: 3, auto: true };
  assert.equal(nextReviewDate(r, [r]), addDays(TODAY, Math.floor(BASE_INTERVALS[3] * 0.7)));
  const low = { date: TODAY, score: 1, auto: true };
  assert.equal(nextReviewDate(low, [low]), '2026-04-27');
});

test('invalid scores are treated as 1', () => {
  assert.equal(intervalFor({ score: 9 }, []), 1);
  assert.equal(intervalFor({}, []), 1);
});

test('previewIntervals shows what each score would schedule', () => {
  assert.deepEqual(previewIntervals([]), { 1: 1, 2: 2, 3: 4, 4: 8, 5: 21 });
  assert.deepEqual(previewIntervals([{ score: 4 }]), { 1: 1, 2: 2, 3: 4, 4: 16, 5: 42 });
  assert.deepEqual(previewIntervals([], { auto: true }), { 1: 1, 2: 1, 3: 2, 4: 5, 5: 14 });
});

test('rating the same record again on the same day counts once', () => {
  const day1 = { date: '2026-04-01', score: 4 };
  const twiceToday = [day1, { date: TODAY, score: 4 }, { date: TODAY, score: 4 }];
  assert.equal(dailyRatings(twiceToday).length, 2);
  assert.equal(countTrailingGoodStreak(twiceToday), 2);
  assert.equal(intervalFor(twiceToday[2], twiceToday), 16);
  const changedMind = [day1, { date: TODAY, score: 5 }, { date: TODAY, score: 2 }];
  assert.equal(countTrailingGoodStreak(changedMind), 0);
  assert.equal(isMistake([{ date: TODAY, score: 1 }, { date: TODAY, score: 2 }]), false);
  assert.equal(isMistake([{ date: '2026-04-25', score: 2 }, { date: TODAY, score: 1 }, { date: TODAY, score: 2 }]), true);
  assert.deepEqual(previewIntervals([day1, { date: TODAY, score: 4 }], { today: TODAY }), { 1: 1, 2: 2, 3: 4, 4: 16, 5: 42 });
});

test('countTrailingGoodStreak', () => {
  assert.equal(countTrailingGoodStreak([]), 0);
  assert.equal(countTrailingGoodStreak([{ score: 4 }]), 1);
  assert.equal(countTrailingGoodStreak([{ score: 4 }, { score: 5 }]), 2);
  assert.equal(countTrailingGoodStreak([{ score: 2 }, { score: 4 }, { score: 5 }]), 2);
  assert.equal(countTrailingGoodStreak([{ score: 5 }, { score: 3 }, { score: 4 }]), 1);
  assert.equal(countTrailingGoodStreak([{ score: 1 }, { score: 2 }]), 0);
});

test('isMistake: the last two scores are both ≤ 2', () => {
  assert.equal(isMistake([]), false);
  assert.equal(isMistake([{ score: 1 }]), false);
  assert.equal(isMistake([{ score: 1 }, { score: 1 }]), true);
  assert.equal(isMistake([{ score: 1 }, { score: 2 }]), true);
  assert.equal(isMistake([{ score: 5 }, { score: 1 }]), false);
  assert.equal(isMistake([{ score: 2 }, { score: 5 }]), false);
  assert.equal(isMistake([{ score: 5 }, { score: 1 }, { score: 2 }]), true);
});

test('isDue: scheduled today or earlier, or a mistake', () => {
  assert.equal(isDue({ next_review: TODAY, ratings: [] }, TODAY), true);
  assert.equal(isDue({ next_review: '2026-04-20', ratings: [] }, TODAY), true);
  assert.equal(isDue({ next_review: '2026-04-27', ratings: [] }, TODAY), false);
  assert.equal(isDue({ next_review: '2026-05-30', is_mistake: true, ratings: [] }, TODAY), true);
  assert.equal(isDue({ next_review: null, ratings: [] }, TODAY), false);
  assert.equal(isDue(null, TODAY), false);
});

test('regression: a record reviewed today is no longer due (mistakes included)', () => {
  const mistake = { next_review: '2026-04-27', is_mistake: true, ratings: [{ date: TODAY, score: 1 }] };
  assert.equal(isDue(mistake, TODAY), false);
  assert.deepEqual(getDueIds({ a: mistake }, TODAY), []);
  assert.equal(isDue(mistake, '2026-04-27'), true);
});

test('getDueIds: due records and mistakes, without duplicates', () => {
  const records = {
    a: { next_review: TODAY },
    b: { next_review: '2026-04-25' },
    c: { next_review: '2026-04-30' },
    d: { next_review: '2026-05-01', is_mistake: true },
    e: { next_review: TODAY, is_mistake: true }
  };
  assert.deepEqual([...getDueIds(records, TODAY)].sort(), ['a', 'b', 'd', 'e']);
  assert.deepEqual(getDueIds({}, TODAY), []);
});

test('getDueIds: mistakes first, then the most overdue, ties by id', () => {
  const records = {};
  for (let i = 0; i < 30; i++) records[`p${String(i).padStart(2, '0')}`] = { next_review: addDays(TODAY, -i) };
  records.mistake = { next_review: addDays(TODAY, 5), is_mistake: true };
  records.same = { next_review: addDays(TODAY, -29) };
  const due = getDueIds(records, TODAY);
  assert.equal(due.length, 32);
  assert.equal(due[0], 'mistake');
  assert.deepEqual(due.slice(1, 5), ['p29', 'same', 'p28', 'p27']);
});

test('countReviewedToday: reviews done today count, first-time marks do not', () => {
  const records = {};
  for (let i = 0; i < 25; i++) records[`due${i}`] = { next_review: addDays(TODAY, -1), ratings: [{ date: '2026-04-01', score: 3 }] };
  for (let i = 0; i < 4; i++) {
    records[`done${i}`] = { next_review: addDays(TODAY, 4), ratings: [{ date: '2026-04-01', score: 3 }, { date: TODAY, score: 3 }] };
  }
  for (let i = 0; i < 3; i++) records[`new${i}`] = { next_review: addDays(TODAY, 4), ratings: [{ date: TODAY, score: 3 }] };
  assert.equal(countReviewedToday(records, TODAY), 4);
  assert.equal(countReviewedToday(records, addDays(TODAY, 1)), 0);
  assert.equal(getDueIds(records, TODAY).length, 25, 'records handled today are no longer due');
});

test('getAheadQueue: upcoming, not-yet-due records, soonest first', () => {
  const records = {
    due: { next_review: TODAY },
    soon: { next_review: '2026-04-27' },
    later: { next_review: '2026-05-10' },
    later2: { next_review: '2026-05-01' },
    doneToday: { next_review: '2026-04-28', ratings: [{ date: TODAY, score: 4 }] },
    mistake: { next_review: '2026-04-29', is_mistake: true }
  };
  assert.deepEqual(getAheadQueue(records, 10, TODAY), ['soon', 'later2', 'later']);
  assert.deepEqual(getAheadQueue(records, 2, TODAY), ['soon', 'later2']);
});

test('nextUpcoming: the next day with reviews, mistakes count as tomorrow', () => {
  assert.equal(nextUpcoming({}, TODAY), null);
  assert.deepEqual(nextUpcoming({
    a: { next_review: '2026-04-29' },
    b: { next_review: '2026-04-29' },
    c: { next_review: '2026-05-03' },
    due: { next_review: TODAY }
  }, TODAY), { date: '2026-04-29', count: 2 });
  assert.deepEqual(nextUpcoming({
    a: { next_review: '2026-04-29' },
    m: { next_review: '2026-05-20', is_mistake: true, ratings: [{ date: TODAY, score: 1 }] }
  }, TODAY), { date: '2026-04-27', count: 1 });
});

test('shuffle returns a permutation and leaves the input alone', () => {
  const input = [1, 2, 3, 4, 5];
  const out = shuffle(input);
  assert.deepEqual([...out].sort(), [1, 2, 3, 4, 5]);
  assert.deepEqual(input, [1, 2, 3, 4, 5]);
});
