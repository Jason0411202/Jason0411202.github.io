/* ============================================================
 * CSES 題解系列 — 逐步動畫播放器
 * 純原生 JS，無依賴。定義 <cses-anim>，載入後自動接手頁面上（以及之後插入）的動畫。
 *
 * <cses-anim data-steps='[...]'>
 *   <svg>第一個畫面，會改變的元素帶有 data-k 編號</svg>
 *   <ol class="anim-caps"><li>每一步的說明</li>…</ol>
 * </cses-anim>
 *
 * data-steps 的第 i 項是第 i 步依序經過的畫面，每個畫面是 {編號: {屬性: 新的值}}，
 * 屬性 "#" 是文字內容，"~" 是這個畫面的過渡時間（毫秒）。數字與顏色以補間過渡，其餘直接替換。
 * 沒有 JavaScript 時顯示第一個畫面與全部說明。
 * ============================================================ */
(function () {
  'use strict';
  if (!window.customElements || customElements.get('cses-anim')) return;

  const PHASE_MS = 480;
  const BACK_MS = 220;
  const SPEEDS = [1, 1.5, 2, 0.5];
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const NUM = /-?\d+(?:\.\d+)?/g;

  /* ─────────── 補間 ─────────── */

  const rgb = (s) => (/^#[0-9a-f]{6}$/i.test(s) ? [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)) : null);

  /** 回傳 t（0 到 1）對應的屬性值；無法內插的值在開始時就換成新的。 */
  function mixer(from, to) {
    const a = rgb(from);
    const b = rgb(to);
    if (a && b) return (t) => `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(',')})`;
    const na = from.match(NUM);
    const nb = to.match(NUM);
    if (na && nb && na.length === nb.length && from.replace(NUM, '') === to.replace(NUM, '')) {
      return (t) => {
        let i = 0;
        return to.replace(NUM, () => {
          const v = +na[i] + (nb[i] - na[i]) * t;
          i += 1;
          return String(Math.round(v * 100) / 100);
        });
      };
    }
    return () => to;
  }

  function write(el, name, value) {
    if (name === '#') el.textContent = value;
    else el.setAttribute(name, value);
  }

  const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2);

  function button(cls, text, label) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = `anim-btn ${cls}`;
    b.textContent = text;
    b.setAttribute('aria-label', label);
    return b;
  }

  class CsesAnim extends HTMLElement {
    connectedCallback() {
      if (this.steps) return;
      this.setup();
    }

    disconnectedCallback() {
      if (this.steps) this.pause();
    }

    setup() {
      const svg = this.querySelector('svg');
      this.caps = [...this.querySelectorAll('.anim-caps > li')];
      try {
        this.steps = JSON.parse(this.dataset.steps);
      } catch (_) {
        return;
      }
      this.els = new Map([...svg.querySelectorAll('[data-k]')].map((el) => [el.dataset.k, el]));
      this.states = this.foldStates();
      this.at = 0;
      this.speed = 0;
      this.playing = false;
      this.buildBar();
      this.sync();
      this.addEventListener('keydown', (event) => this.onKey(event));
      new IntersectionObserver((entries) => {
        if (!entries[entries.length - 1].isIntersecting) this.pause();
      }).observe(this);
    }

    /** 每一步結束時所有元素的狀態，跳到任一步都直接套用，不必從頭重播。 */
    foldStates() {
      const now = {};
      for (const phases of this.steps) {
        for (const phase of phases) {
          for (const [k, attrs] of Object.entries(phase)) {
            if (k === '~') continue;
            const el = this.els.get(k);
            now[k] = now[k] || {};
            for (const name of Object.keys(attrs)) {
              if (!(name in now[k])) now[k][name] = name === '#' ? el.textContent : el.getAttribute(name);
            }
          }
        }
      }
      return this.steps.map((phases) => {
        for (const phase of phases) {
          for (const [k, attrs] of Object.entries(phase)) if (k !== '~') now[k] = { ...now[k], ...attrs };
        }
        return { ...now };
      });
    }

    buildBar() {
      const last = this.steps.length - 1;
      const bar = document.createElement('div');
      bar.className = 'anim-bar';
      this.prevBtn = button('anim-prev', '‹ 上一步', '上一步');
      this.playBtn = button('anim-play', '▶ 播放', '自動播放');
      this.nextBtn = button('anim-next', '下一步 ›', '下一步');
      this.range = document.createElement('input');
      this.range.type = 'range';
      this.range.min = 1;
      this.range.max = last + 1;
      this.range.className = 'anim-range';
      this.range.setAttribute('aria-label', '動畫進度');
      this.count = document.createElement('span');
      this.count.className = 'anim-count';
      this.speedBtn = button('anim-speed', '1×', '播放速度');
      bar.append(this.prevBtn, this.playBtn, this.nextBtn, this.range, this.count, this.speedBtn);
      this.append(bar);
      this.querySelector('.anim-caps').setAttribute('aria-live', 'polite');

      this.prevBtn.addEventListener('click', () => { this.pause(); this.go(this.at - 1); });
      this.nextBtn.addEventListener('click', () => { this.pause(); this.go(this.at + 1); });
      this.playBtn.addEventListener('click', () => { if (this.playing) this.pause(); else this.play(); });
      this.range.addEventListener('input', () => { this.pause(); this.go(this.range.value - 1); });
      this.speedBtn.addEventListener('click', () => {
        this.speed = (this.speed + 1) % SPEEDS.length;
        this.speedBtn.textContent = `${SPEEDS[this.speed]}×`;
      });
    }

    /** 焦點在播放器裡時的鍵盤操作；處理過的按鍵不再往外傳，避免觸發頁面自己的快捷鍵。 */
    onKey(event) {
      if (event.ctrlKey || event.altKey || event.metaKey || event.target === this.range) return;
      const to = { ArrowLeft: this.at - 1, ArrowRight: this.at + 1, Home: 0, End: this.steps.length - 1 }[event.key];
      if (to === undefined) return;
      event.preventDefault();
      event.stopPropagation();
      this.pause();
      this.go(to);
    }

    /* ─────────── 播放控制 ─────────── */

    play() {
      this.playing = true;
      if (this.at === this.steps.length - 1) this.go(0);
      this.sync();
      this.schedule();
    }

    pause() {
      if (!this.playing) return;
      this.playing = false;
      clearTimeout(this.timer);
      this.sync();
    }

    /** 等目前這一步的動畫結束，再留時間讀完說明，然後前進。 */
    schedule() {
      clearTimeout(this.timer);
      if (!this.playing || this.busy) return;
      if (this.at === this.steps.length - 1) {
        this.pause();
        return;
      }
      const length = this.caps[this.at].textContent.length;
      this.timer = setTimeout(() => this.go(this.at + 1), (900 + length * 100) / SPEEDS[this.speed]);
    }

    go(to) {
      const target = Math.max(0, Math.min(this.steps.length - 1, to));
      this.settle();
      if (target === this.at) return;
      const forward = target === this.at + 1;
      const from = this.at;
      this.at = target;
      this.sync();
      if (reduced.matches) {
        this.apply(this.states[target]);
        this.schedule();
      } else if (forward && this.steps[target].length) {
        this.run(this.steps[target], 0);
      } else {
        this.run([this.diff(this.states[from], this.states[target])], 0, BACK_MS);
      }
    }

    diff(a, b) {
      const out = {};
      for (const k of Object.keys(b)) {
        for (const [name, value] of Object.entries(b[k])) {
          if (a[k][name] !== value) (out[k] = out[k] || {})[name] = value;
        }
      }
      return out;
    }

    /** 依序播放一步裡的每個畫面。 */
    run(phases, index, ms) {
      this.busy = true;
      if (index === phases.length) {
        this.busy = false;
        this.schedule();
        return;
      }
      const phase = phases[index];
      const jobs = [];
      for (const [k, attrs] of Object.entries(phase)) {
        if (k === '~') continue;
        const el = this.els.get(k);
        for (const [name, value] of Object.entries(attrs)) {
          const now = name === '#' ? el.textContent : el.getAttribute(name);
          if (now !== value) jobs.push([el, name, name === '#' ? () => value : mixer(now, value), value]);
        }
      }
      const total = (ms || phase['~'] || PHASE_MS) / SPEEDS[this.speed];
      const start = performance.now();
      const tick = (time) => {
        const t = Math.min(1, Math.max(0, (time - start) / total));
        for (const [el, name, mix, value] of jobs) write(el, name, t === 1 ? value : mix(ease(t)));
        if (t < 1) this.frame = requestAnimationFrame(tick);
        else this.run(phases, index + 1, ms);
      };
      this.frame = requestAnimationFrame(tick);
    }

    /** 中斷進行中的動畫，直接停在目前這一步的結束狀態。 */
    settle() {
      clearTimeout(this.timer);
      if (!this.busy) return;
      cancelAnimationFrame(this.frame);
      this.busy = false;
      this.apply(this.states[this.at]);
    }

    apply(state) {
      for (const [k, attrs] of Object.entries(state)) {
        const el = this.els.get(k);
        for (const [name, value] of Object.entries(attrs)) write(el, name, value);
      }
    }

    sync() {
      const last = this.steps.length - 1;
      this.caps.forEach((li, i) => li.classList.toggle('on', i === this.at));
      this.prevBtn.disabled = this.at === 0;
      this.nextBtn.disabled = this.at === last;
      this.playBtn.textContent = this.playing ? '⏸ 暫停' : this.at === last ? '↻ 重播' : '▶ 播放';
      this.playBtn.setAttribute('aria-label', this.playing ? '暫停' : '自動播放');
      this.range.value = this.at + 1;
      this.range.style.setProperty('--p', `${(this.at / last) * 100}%`);
      this.count.textContent = `${this.at + 1} / ${last + 1}`;
    }
  }

  customElements.define('cses-anim', CsesAnim);

  /* ─────────── 窄螢幕的點圖放大（樣式在 cses.css 的 .cv-zoom） ─────────── */

  document.addEventListener('click', (event) => {
    const svg = event.target instanceof Element && event.target.closest('svg.cv');
    if (!svg || !window.matchMedia('(max-width: 720px)').matches) return;
    const box = svg.parentElement;
    const { left, width } = svg.getBoundingClientRect();
    const at = (event.clientX - left) / width;
    box.classList.toggle('cv-zoom');
    // 點到的位置留在畫面中間
    box.scrollLeft = at * box.scrollWidth - box.clientWidth / 2;
  });
})();
