/* ============================================================
 * 複習系統 — 評分元件
 * 1–5 分按鈕列、送出按鈕，以及各頁共用的熟練度顯示（標籤、分段長條、進度文字）。
 * 文章頁面板與集中式複習頁使用同一套元件，操作才會一致。
 * ============================================================ */
import { LEVELS, SCORES, levelLabel, scoreDescription, scoreLabel } from './score.js';
import { countTrailingGoodStreak, lastRating, previewIntervals } from './scheduler.js';
import { daysBetween, formatMonthDay, relativeDay, todayDateString } from './dates.js';
import { escapeHtml } from './ui.js';

export class RatingControl {
  /**
   * @param {HTMLElement} host
   * @param {{onSubmit: (result: {score: number, auto: boolean}) => void}} options
   *   onSubmit 丟出的例外（例如無法寫入儲存空間）會顯示在按鈕下方。
   */
  constructor(host, { onSubmit }) {
    this.host = host;
    this.onSubmit = onSubmit;
    this.selected = null;
    this.suggested = null;
    this.history = [];
    this.kind = 'section';
    this.error = '';
    host.classList.add('rv-rating');
    host.innerHTML = `
      <div class="rv-scores" role="group" aria-label="熟練度 1 到 5 分">
        ${SCORES.map((n) => `
          <button type="button" class="rv-score rv-s${n}" data-score="${n}" aria-pressed="false">
            <span class="rv-score-num">${n}</span>
            <span class="rv-score-label">${scoreLabel(n)}</span>
            <span class="rv-score-next"></span>
          </button>`).join('')}
      </div>
      <button type="button" class="rv-btn rv-btn-primary rv-submit"></button>
      <p class="rv-note" role="status" hidden></p>`;
    this.submitButton = host.querySelector('.rv-submit');
    this.note = host.querySelector('.rv-note');
    host.addEventListener('click', (event) => {
      const button = event.target.closest('button');
      if (!button) return;
      if (button === this.submitButton) {
        this.submit();
        return;
      }
      const score = Number(button.dataset.score);
      this.select(this.selected === score ? null : score);
      // 焦點留在分數按鈕上時，按 Enter 會再點一次而取消選擇。
      if (this.selected) this.submitButton.focus({ preventScroll: true });
    });
    this.render();
  }

  /**
   * 換到另一個單位，或同一單位的紀錄有變動時呼叫。
   * @param {{kind: 'section'|'problem', history: Array, suggested?: number|null, selected?: number|null}} options
   *   suggested：沒選分數就送出時採用的推估分數；selected 省略時保留目前的選擇
   */
  update({ kind, history, suggested = null, selected = this.selected }) {
    this.kind = kind;
    this.history = history ?? [];
    this.suggested = suggested;
    this.selected = selected;
    this.error = '';
    this.render();
  }

  select(score) {
    this.selected = score;
    this.error = '';
    this.render();
  }

  submit() {
    const score = this.selected ?? this.suggested;
    if (!score) return;
    try {
      this.onSubmit({ score, auto: this.selected == null });
    } catch (err) {
      this.error = err?.message || String(err);
      this.render();
    }
  }

  /** 1–5 選分、Enter 送出已選的分數。回傳 true 代表按鍵已處理。 */
  handleKey(event) {
    if (event.ctrlKey || event.metaKey || event.altKey || event.isComposing) return false;
    if (/^[1-5]$/.test(event.key)) {
      this.select(Number(event.key));
      return true;
    }
    const onControl = event.target.closest?.('button, a, input, select, textarea, summary');
    if (event.key === 'Enter' && this.selected && !onControl) {
      this.submit();
      return true;
    }
    return false;
  }

  render() {
    const manual = previewIntervals(this.history);
    const automatic = previewIntervals(this.history, { auto: true });
    for (const button of this.host.querySelectorAll('[data-score]')) {
      const n = Number(button.dataset.score);
      button.setAttribute('aria-pressed', String(n === this.selected));
      button.classList.toggle('rv-suggested', this.selected == null && n === this.suggested);
      button.title = scoreDescription(n, this.kind);
      button.querySelector('.rv-score-next').textContent = `${manual[n]} 天`;
    }

    let label = '請先選擇分數';
    let note = '';
    if (this.selected) {
      label = `記錄「${scoreLabel(this.selected)}」，${manual[this.selected]} 天後複習`;
      note = scoreDescription(this.selected, this.kind);
    } else if (this.suggested) {
      label = `記錄（推估「${scoreLabel(this.suggested)}」，${automatic[this.suggested]} 天後複習）`;
      note = '未選分數時，依展開過的內容推估，間隔打 7 折。';
    }
    this.submitButton.textContent = label;
    this.submitButton.disabled = !(this.selected ?? this.suggested);
    this.note.textContent = this.error || note;
    this.note.hidden = !this.note.textContent;
    this.note.classList.toggle('rv-error', Boolean(this.error));
  }
}

/* ─────────── 文字 ─────────── */

/** 單位目前的狀態，例如「評分 2 次，上次「半會」，今天要複習」。 */
export function progressInfo(record, today = todayDateString()) {
  const last = lastRating(record);
  if (!last) return { text: '尚未標記', due: false };
  const parts = [`評分 ${record.ratings.length} 次`, `上次「${scoreLabel(last.score)}」`];
  const next = record.next_review;
  if (last.date !== today && (record.is_mistake || (next && next <= today))) {
    const late = next && next < today ? daysBetween(next, today) : 0;
    parts.push(late ? `已逾期 ${late} 天` : '今天要複習');
    return { text: parts.join('，'), due: true };
  }
  if (next) parts.push(`下次 ${formatMonthDay(next, { weekday: false })}`);
  return { text: parts.join('，'), due: false };
}

/** 送出評分後的說明。 */
export function doneInfo({ record, rating }, today = todayDateString()) {
  const streak = countTrailingGoodStreak(record.ratings);
  let note = '';
  if (record.is_mistake) note = '連續兩天評 2 分以下，已列入弱項，之後每天都會排入複習。';
  else if (rating.score >= 4 && streak >= 2) note = `連續 ${streak} 次達到 4 分以上，間隔已拉長。`;
  return {
    title: `已記錄「${scoreLabel(rating.score)}」${rating.auto ? '（推估）' : ''}`,
    next: `${formatMonthDay(record.next_review)}，${relativeDay(record.next_review, today)}`,
    note
  };
}

/* ─────────── 熟練度標示 ─────────── */

/** 分數標籤：色點加文字，不單靠顏色辨識。 */
export function scoreChip(score) {
  return `<span class="rv-chip rv-s${score}"><i></i>${escapeHtml(scoreLabel(score))}</span>`;
}

const levelText = (counts) =>
  [...LEVELS, 'none'].map((level) => `${levelLabel(level)} ${counts[level]}`).join('、');

/** 分段長條：各熟練度區間的數量。counts 是 stats.js 的 levelCounts 結果。 */
export function levelBar(counts) {
  const text = escapeHtml(levelText(counts));
  const parts = [...LEVELS, 'none']
    .filter((level) => counts[level] > 0)
    .map((level) => `<i class="rv-level-${level}" style="flex-grow:${counts[level]}"></i>`);
  return `<span class="rv-bar" role="img" aria-label="${text}" title="${text}">${parts.join('')}</span>`;
}

/** 分段長條的圖例，每個區塊放一次即可。 */
export function levelLegend() {
  return `<ul class="rv-legend">${[...LEVELS, 'none']
    .map((level) => `<li><i class="rv-level-${level}"></i>${levelLabel(level)}</li>`)
    .join('')}</ul>`;
}
