"""在真正的頁面上驗證動畫播放器。需要先在 repo 執行 npm run dev。

用法：python tools/test_player.py <NN> [題號 ...] [--shots <資料夾>]
檢查（每一個動畫）：
- 逐步按「下一步」到底，每一步結束時的畫面與 Python 端產生的畫面逐屬性相同。
- 直接跳到任意一步、往回走，結果也相同。
- 說明文字與步數正確，頁面沒有任何 console 錯誤。
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_viz  # noqa: E402

BASE = os.environ.get('CSES_BASE', 'http://127.0.0.1:4173/')

# 比較目前的 DOM 與期望的 SVG：元素順序相同，逐一比較屬性與文字（data-k 與 opacity=1 不計）
COMPARE = """
(el, want) => {
  const doc = new DOMParser().parseFromString(want, 'image/svg+xml');
  const a = [el.querySelector('svg'), ...el.querySelectorAll('svg *')];
  const b = [doc.documentElement, ...doc.documentElement.querySelectorAll('*')];
  if (a.length !== b.length) return `元素數量不同：${a.length} 與 ${b.length}`;
  const attrs = (n) => {
    const o = {};
    for (const x of n.attributes) if (x.name !== 'data-k' && x.name !== 'xmlns' && !(x.name === 'opacity' && x.value === '1')) o[x.name] = x.value;
    return o;
  };
  for (let i = 0; i < a.length; i++) {
    const p = attrs(a[i]), q = attrs(b[i]);
    for (const k of new Set([...Object.keys(p), ...Object.keys(q)])) {
      if (p[k] !== q[k]) return `第 ${i} 個元素 <${a[i].tagName}> 的 ${k}：頁面 ${p[k]}，期望 ${q[k]}`;
    }
    if (!a[i].children.length && a[i].textContent !== b[i].textContent) return `第 ${i} 個元素的文字：頁面「${a[i].textContent}」，期望「${b[i].textContent}」`;
  }
  return '';
}
"""


def main():
    from playwright.sync_api import sync_playwright
    from browser import launch
    argv = sys.argv[1:]
    shots = None
    if '--shots' in argv:
        i = argv.index('--shots')
        shots = argv[i + 1]
        del argv[i:i + 2]
        os.makedirs(shots, exist_ok=True)
    nn, want = argv[0], set(argv[1:])
    src = glob.glob(os.path.join(make_viz.WORK, 'src', nn + '_*'))[0]
    scenes = {}
    for path in sorted(glob.glob(os.path.join(src, '_viz', 'p*.py'))):
        pid = os.path.basename(path)[1:-3]
        if want and pid not in want:
            continue
        for fn, f in make_viz.load(path):
            s = f()
            if s.animated:
                scenes[f'{pid}-{fn.replace("_", "-")}'] = s
    slug = os.path.basename(src)
    bad = 0
    with sync_playwright() as p:
        b = launch(p)
        page = b.new_page(viewport={'width': 1300, 'height': 1000})
        errors = []
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'favicon' not in (m.location or {}).get('url', '') else None)
        page.on('pageerror', lambda e: errors.append(f'例外：{e}'))
        # 時鐘調快 6 倍以縮短測試，補間的程式碼照常執行
        page.add_init_script('''{
          const now = performance.now.bind(performance), raf = requestAnimationFrame.bind(window);
          performance.now = () => now() * 6;
          window.requestAnimationFrame = (f) => raf((t) => f(t * 6));
        }''')
        page.goto(f'{BASE}lessons/cses/cses_{slug}.html')
        page.add_style_tag(content='html{scroll-behavior:auto!important}.sticky-nav,.reading-progress,.rv-ball,[class*=rv-]{display:none!important}')
        page.evaluate("document.querySelectorAll('details.cses-fold').forEach(d => d.open = true)")
        page.wait_for_timeout(400)
        found = page.locator('cses-anim')
        # 以標題對應名稱：頁面上的順序就是 md 引用的順序
        order = []
        for md in sorted(glob.glob(os.path.join(src, '[0-9][0-9]_*.md'))):
            order += re.findall(r'^!\[動畫：.+\]\(([\w-]+)\)$', open(md, encoding='utf-8').read(), re.M)
        if found.count() != len(order):
            print(f'頁面有 {found.count()} 個動畫，md 引用 {len(order)} 個')
            bad += 1
        for i, name in enumerate(order):
            if name not in scenes:
                continue
            s, el, probs = scenes[name], found.nth(i), []
            frames = s.frames()
            el.evaluate('el => { el.speed = 2; }')
            for k in range(len(frames)):
                if k:
                    el.locator('.anim-next').click()
                    el.evaluate('el => new Promise(r => { const f = () => el.busy ? requestAnimationFrame(f) : r(); f(); })')
                r = el.evaluate(COMPARE, frames[k])
                if r:
                    probs.append(f'第 {k + 1} 步：{r}')
                cap = el.locator('.anim-caps > li.on')
                if cap.count() != 1:
                    probs.append(f'第 {k + 1} 步顯示了 {cap.count()} 則說明')
            if el.locator('.anim-next').is_enabled():
                probs.append('走到最後一步時「下一步」仍可按')
            for k in (0, len(frames) // 2, len(frames) - 1, max(0, len(frames) - 2)):
                el.evaluate('(el, k) => { el.go(k); el.settle(); }', k)
                r = el.evaluate(COMPARE, frames[k])
                if r:
                    probs.append(f'跳到第 {k + 1} 步：{r}')
            if shots:
                el.evaluate('(el, k) => { el.go(k); el.settle(); }', min(2, len(frames) - 1))
                el.screenshot(path=os.path.join(shots, name + '.png'))
            bad += len(probs)
            print(f'{"OK " if not probs else "錯誤"} {name}：{len(frames)} 步')
            for x in probs[:6]:
                print('     ', x)
        b.close()
    for e in errors:
        print('console：', e)
    print(f'== {len(scenes)} 個動畫，{bad} 個問題，{len(errors)} 則 console 錯誤')
    return 1 if bad or errors else 0


if __name__ == '__main__':
    sys.exit(main())
