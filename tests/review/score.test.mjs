import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  LEVELS,
  SCORES,
  autoScore,
  levelLabel,
  scoreDescription,
  scoreLabel,
  scoreLevel,
  stageOf
} from '../../review/js/score.js';

test('autoScore: nothing expanded → 5, ideas → 3, code → 2 (code wins)', () => {
  assert.equal(autoScore({}), 5);
  assert.equal(autoScore({ ideas: false, code: false }), 5);
  assert.equal(autoScore({ ideas: true }), 3);
  assert.equal(autoScore({ code: true }), 2);
  assert.equal(autoScore({ ideas: true, code: true }), 2);
});

test('stageOf', () => {
  assert.equal(stageOf({}), null);
  assert.equal(stageOf({ ideas: true }), 'ideas');
  assert.equal(stageOf({ code: true }), 'code');
  assert.equal(stageOf({ ideas: true, code: true }), 'code');
});

test('scoreLabel maps 1-5 to labels and rejects everything else', () => {
  assert.deepEqual(SCORES.map(scoreLabel), ['不會', '看懂', '半會', '會', '熟練']);
  for (const bad of [0, 6, -1, 2.5, '3', null, undefined, NaN, 'length']) assert.equal(scoreLabel(bad), '');
});

test('scoreDescription differs by kind and covers every score', () => {
  assert.equal(scoreDescription(2, 'problem'), '自己想不出來，看完解答才懂');
  assert.equal(scoreDescription(2, 'section'), '看得懂內容，但說不出重點');
  assert.equal(scoreDescription(4, 'section'), '不看原文就能說出重點');
  for (const s of SCORES) {
    assert.ok(scoreDescription(s, 'problem').length > 0);
    assert.ok(scoreDescription(s, 'section').length > 0);
    assert.notEqual(scoreDescription(s, 'problem'), scoreDescription(s, 'section'));
  }
  assert.equal(scoreDescription(0, 'problem'), '');
  assert.equal(scoreDescription(9, 'section'), '');
});

test('scoreLevel: 1–2 weak, 3 mid, 4–5 good', () => {
  assert.deepEqual(SCORES.map(scoreLevel), ['weak', 'weak', 'mid', 'good', 'good']);
  assert.equal(scoreLevel(0), null);
  assert.equal(scoreLevel('4'), null);
});

test('levelLabel', () => {
  assert.deepEqual(LEVELS, ['weak', 'mid', 'good']);
  assert.deepEqual(LEVELS.map(levelLabel), ['1–2 分', '3 分', '4–5 分']);
  assert.equal(levelLabel('none'), '未標記');
  assert.equal(levelLabel('toString'), '');
});
