"""複習中心抽查：依序打開指定題目，確認圖與動畫都載入、可以操作、沒有錯誤。用法：python review_many.py <題號…>"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tools'))
from playwright.sync_api import sync_playwright
from browser import launch
BASE = os.environ.get('CSES_BASE', 'http://127.0.0.1:4173/')
ids = sys.argv[1:]
bad = []
with sync_playwright() as p:
    b = launch(p)
    for label, opts in (('desktop', dict(viewport={'width': 1300, 'height': 950})),
                        ('phone', dict(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2))):
        c = b.new_context(**opts); pg = c.new_page(); errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'favicon' not in (m.location or {}).get('url', '') else None)
        pg.goto(BASE + 'review/session.html?ids=' + ','.join('cses/' + i for i in ids))
        for k, i in enumerate(ids):
            pg.wait_for_function("a => document.querySelector('.rv-lesson section')?.dataset.anchor === a", arg='p' + i, timeout=20000)
            pg.keyboard.press('e'); pg.wait_for_timeout(200)
            f = pg.locator('.rv-lesson details.cses-fold').first
            if not f.evaluate('d => d.open'): pg.keyboard.press('h'); pg.wait_for_timeout(100)
            n = pg.locator('.rv-lesson cses-anim').count(); v = pg.locator('.rv-lesson figure').count()
            if n: pg.wait_for_function("!!customElements.get('cses-anim') && [...document.querySelectorAll('.rv-lesson cses-anim')].every(a => a.querySelector('.anim-bar'))", timeout=10000)
            for j in range(n):
                a = pg.locator('.rv-lesson cses-anim').nth(j); a.scroll_into_view_if_needed(); a.locator('.anim-next').click()
                t = a.locator('.anim-count').inner_text()
                if not t.startswith('2 /'): bad.append((label, i, j, t))
            wide = pg.evaluate('document.documentElement.scrollWidth > innerWidth')
            if not n or wide or errors: bad.append((label, i, n, 'wide' if wide else '', errors[:2]))
            print(label, i, n, '個動畫', '橫向捲軸' if wide else '', errors[:2] or '')
            errors.clear()
            pg.evaluate("document.activeElement.blur()")
            if k + 1 < len(ids): pg.keyboard.press('s')
        c.close()
    b.close()
print('==', len(bad), '個問題', bad)
