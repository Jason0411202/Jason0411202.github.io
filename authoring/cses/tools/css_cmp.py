"""改了共用的 cses.css 之後，確認其他章節外觀不變：同一頁套用 HEAD 版與現在的版本，比對每題高度與行內程式碼寬度。
用法：python tools/css_cmp.py <輸出資料夾> <NN...>（需要 npm run dev；高度偶有差異時先重跑，可能只是字型載入較慢）"""
import glob, os, subprocess, sys
from playwright.sync_api import sync_playwright
from browser import launch
out, keys = sys.argv[1], sys.argv[2:]
os.makedirs(out, exist_ok=True)
L = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'lessons', 'cses')
OLD = subprocess.run(['git', '-C', os.path.dirname(os.path.dirname(L)), 'show', 'HEAD:lessons/cses/cses.css'],
                     capture_output=True, check=True).stdout.decode('utf-8')
JS = """() => { document.querySelectorAll('details').forEach(d => d.open = true);
  const o = {};
  document.querySelectorAll('section[id]').forEach(s => { o[s.id] = [Math.round(s.getBoundingClientRect().height),
    s.querySelectorAll('.cses-ideas2').length, s.querySelectorAll('.diagram-caption').length,
    Math.round([...s.querySelectorAll('.cses-ideas2 code')].reduce((a, c) => a + c.getBoundingClientRect().width, 0))]; });
  return [o, document.documentElement.scrollWidth - innerWidth]; }"""
with sync_playwright() as p:
    b = launch(p)
    for k in keys:
        f = os.path.basename(glob.glob(f'{L}/cses_{k}_*.html')[0])
        for width in (1300, 390):
            res = []
            for old in (True, False):
                pg = b.new_page(viewport={'width': width, 'height': 1000})
                if old:
                    pg.route('**/cses.css*', lambda r: r.fulfill(body=OLD, content_type='text/css'))
                pg.goto('http://127.0.0.1:4173/lessons/cses/' + f)
                pg.evaluate('() => document.fonts.ready')
                pg.wait_for_timeout(300)
                res.append(pg.evaluate(JS))
                if width == 1300:
                    c = pg.locator('.cses-ideas2 .diagram').first
                    if c.count():
                        c.screenshot(path=os.path.join(out, f'{k}_{"old" if old else "new"}.png'))
                pg.close()
            (a, oa), (n, on) = res
            diff = {i: (a[i][0], n[i][0]) for i in a if a[i][0] != n[i][0]}
            cw = {i: (a[i][3], n[i][3]) for i in a if a[i][3] != n[i][3]}
            print(f'{k} 寬{width}: {len(a)} 節，v2 區塊 {sum(v[1] for v in a.values())}，圖說 {sum(v[2] for v in a.values())}，'
                  f'高度不同 {len(diff)} 節 {dict(list(diff.items())[:4])}，行內程式碼寬度不同 {len(cw)} 節，溢出 {oa}/{on}')
    b.close()
