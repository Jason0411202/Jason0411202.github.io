"""複習中心裡的動畫：載入、操作、鍵盤不誤觸評分、換卡後仍可用、手機點圖放大。"""
import os, sys
from playwright.sync_api import sync_playwright
from browser import launch
BASE = os.environ.get('CSES_BASE', 'http://127.0.0.1:4173/')
out = sys.argv[1]
bad = []
def ok(name, cond, extra=''):
    print(('OK   ' if cond else 'FAIL ') + name, extra)
    if not cond: bad.append(name)
with sync_playwright() as p:
    b = launch(p)
    for label, opts in (('desktop', dict(viewport={'width': 1300, 'height': 950})),
                        ('phone', dict(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2))):
        c = b.new_context(**opts)
        pg = c.new_page()
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'favicon' not in (m.location or {}).get('url', '') else None)
        pg.goto(BASE + 'review/session.html?ids=cses/1624,cses/1743,cses/1091')
        pg.wait_for_selector('.rv-lesson', timeout=20000)
        print('==', label)
        title = lambda: pg.locator('body').inner_text()[:0] or pg.evaluate("document.querySelector('.rv-lesson section').dataset.anchor")
        ok('第一張是 1624', title() == 'p1624', title())
        pg.keyboard.press('e')          # 顯示內容
        pg.wait_for_timeout(200)
        ideas = pg.locator('.rv-lesson details.cses-fold').first
        if not ideas.evaluate('d => d.open'):
            pg.keyboard.press('h')
        pg.wait_for_function("!!customElements.get('cses-anim')")
        an = pg.locator('.rv-lesson cses-anim').first
        an.scroll_into_view_if_needed()
        ok('播放器已接手', an.locator('.anim-bar').count() == 1)
        cnt = lambda: an.locator('.anim-count').inner_text()
        an.locator('.anim-next').click(); an.locator('.anim-next').click()
        ok('按兩次下一步', cnt() == '3 / 10', cnt())
        an.locator('.anim-next').focus()
        pg.keyboard.press('Enter'); ok('Enter 只換步', cnt() == '4 / 10' and title() == 'p1624', cnt())
        pg.keyboard.press('ArrowRight'); ok('方向鍵換步', cnt() == '5 / 10', cnt())
        pg.keyboard.press('ArrowLeft'); ok('方向鍵往回', cnt() == '4 / 10', cnt())
        pg.keyboard.press('4')
        an.locator('.anim-next').focus()
        pg.keyboard.press('Enter'); ok('選了分數後，焦點在播放器時 Enter 不送出', cnt() == '5 / 10' and title() == 'p1624', cnt())
        ok('沒有寫入紀錄', pg.evaluate("Object.keys(localStorage).every(k => !/1624/.test(localStorage[k]))"))
        pg.wait_for_timeout(600)
        an.screenshot(path=os.path.join(out, f'{label}_1624.png'))
        if label == 'phone':
            svg = an.locator('svg.cv'); w0 = svg.bounding_box()['width']
            svg.tap(position={'x': w0 * .8, 'y': 60}); pg.wait_for_timeout(100)
            w1 = svg.bounding_box()['width']; ok('點圖放大', w1 > w0 * 1.6, f'{w0:.0f} → {w1:.0f}')
            an.screenshot(path=os.path.join(out, f'{label}_1624_zoom.png'))
            ok('頁面沒有橫向捲軸', pg.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        pg.evaluate("document.activeElement.blur()")
        pg.keyboard.press('s')
        pg.wait_for_function("document.querySelector('.rv-lesson section')?.dataset.anchor === 'p1743'")
        pg.keyboard.press('e'); pg.wait_for_timeout(150)
        if not pg.locator('.rv-lesson details.cses-fold').first.evaluate('d => d.open'): pg.keyboard.press('h')
        a2 = pg.locator('.rv-lesson cses-anim').first
        a2.scroll_into_view_if_needed(); a2.locator('.anim-next').click()
        ok('第二張卡片的動畫可用', a2.locator('.anim-count').inner_text() == '2 / 12')
        ok('播放器只載入一次', pg.locator('script[data-rv-player]').count() == 1)
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(out, f'{label}_1743.png'))
        ok('沒有錯誤', not errors, errors[:3])
        c.close()
    b.close()
print('==', len(bad), '個問題')
sys.exit(bool(bad))
