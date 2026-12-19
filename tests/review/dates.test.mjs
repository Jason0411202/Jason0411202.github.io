import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  addDays,
  daysBetween,
  formatMonthDay,
  isValidDateString,
  msUntilNextLocalMidnight,
  relativeDay,
  todayDateString,
  toDateString,
  weekdayIndex,
  weekdayLabel
} from '../../review/js/dates.js';

test('regression: dates use the local calendar day, not UTC', () => {
  assert.equal(toDateString(new Date(2026, 11, 3, 23, 30)), '2026-12-03');
  assert.equal(toDateString(new Date(2026, 0, 1, 0, 5)), '2026-01-01');
  assert.equal(todayDateString(new Date(2026, 5, 9, 12)), '2026-06-09');
});

test('isValidDateString', () => {
  assert.equal(isValidDateString('2026-02-28'), true);
  assert.equal(isValidDateString('2026-02-30'), false);
  assert.equal(isValidDateString('2026-2-3'), false);
  assert.equal(isValidDateString(20260101), false);
});

test('addDays', () => {
  assert.equal(addDays('2026-04-26', 1), '2026-04-27');
  assert.equal(addDays('2026-04-26', 0), '2026-04-26');
  assert.equal(addDays('2026-12-30', 5), '2027-01-04');
  assert.equal(addDays('2026-03-01', -1), '2026-02-28');
});

test('daysBetween / weekday helpers', () => {
  assert.equal(daysBetween('2026-12-01', '2026-12-03'), 2);
  assert.equal(daysBetween('2026-12-03', '2026-12-01'), -2);
  assert.equal(daysBetween('2026-03-07', addDays('2026-03-07', 30)), 30);
  assert.equal(weekdayIndex('2026-12-03'), 4);
  assert.equal(weekdayLabel('2026-12-06'), '週日');
});

test('formatMonthDay', () => {
  assert.equal(formatMonthDay('2026-12-03'), '12/3（四）');
  assert.equal(formatMonthDay('2026-01-09', { weekday: false }), '1/9');
  assert.equal(formatMonthDay('nope'), '—');
});

test('relativeDay', () => {
  const today = '2026-12-03';
  assert.equal(relativeDay('2026-12-03', today), '今天');
  assert.equal(relativeDay('2026-12-04', today), '明天');
  assert.equal(relativeDay('2026-12-05', today), '後天');
  assert.equal(relativeDay('2026-12-10', today), '7 天後');
  assert.equal(relativeDay('2026-12-02', today), '昨天');
  assert.equal(relativeDay('2026-11-28', today), '5 天前');
  assert.equal(relativeDay('2026-11-28', today, { overdue: true }), '逾期 5 天');
  assert.equal(relativeDay('bad', today), '—');
});

test('msUntilNextLocalMidnight', () => {
  assert.equal(msUntilNextLocalMidnight(new Date(2026, 11, 3, 23, 59, 0), 5000), 65_000);
  assert.equal(msUntilNextLocalMidnight(new Date(2026, 11, 3, 0, 0, 0), 0), 24 * 3600_000);
});
