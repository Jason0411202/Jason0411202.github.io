/**
 * 評分的文字與分級：1–5 分的名稱與說明、CSES 依展開內容推估分數、熟練度分級。
 */

export const SCORES = Object.freeze([1, 2, 3, 4, 5]);

const SCORE_LABELS = Object.freeze(['', '不會', '看懂', '半會', '會', '熟練']);

const DESCRIPTIONS = Object.freeze({
  problem: Object.freeze([
    '',
    '完全沒頭緒，看了解答仍不太懂',
    '自己想不出來，看完解答才懂',
    '有方向，需要解題思路才寫得出來',
    '不看提示就寫得出來',
    '很快寫出正確解，非常熟練'
  ]),
  section: Object.freeze([
    '',
    '讀完仍不太理解',
    '看得懂內容，但說不出重點',
    '說得出部分重點，細節需要對照原文',
    '不看原文就能說出重點',
    '能完整說明，並應用到實際情境'
  ])
});

export const LEVELS = Object.freeze(['weak', 'mid', 'good']);

const LEVEL_LABELS = Object.freeze({ weak: '1–2 分', mid: '3 分', good: '4–5 分', none: '未標記' });

const isScore = (score) => Number.isInteger(score) && score >= 1 && score <= 5;

export function scoreLabel(score) {
  return isScore(score) ? SCORE_LABELS[score] : '';
}

/** @param {'problem'|'section'} kind 其他值視為 section */
export function scoreDescription(score, kind = 'section') {
  if (!isScore(score)) return '';
  return (kind === 'problem' ? DESCRIPTIONS.problem : DESCRIPTIONS.section)[score];
}

/**
 * CSES 沒有選分時，依展開過的內容推估。偏向低估，讓項目早一點再出現。
 * @param {{ideas?: boolean, code?: boolean}} viewed
 */
export function autoScore({ ideas = false, code = false } = {}) {
  if (code) return 2;
  if (ideas) return 3;
  return 5;
}

/** 展開過的最深階段，供 Rating.stage 使用。 */
export function stageOf({ ideas = false, code = false } = {}) {
  if (code) return 'code';
  if (ideas) return 'ideas';
  return null;
}

/** 1–2 → weak，3 → mid，4–5 → good；無效值回 null。 */
export function scoreLevel(score) {
  if (!isScore(score)) return null;
  if (score <= 2) return 'weak';
  if (score === 3) return 'mid';
  return 'good';
}

export function levelLabel(level) {
  return Object.hasOwn(LEVEL_LABELS, level) ? LEVEL_LABELS[level] : '';
}
