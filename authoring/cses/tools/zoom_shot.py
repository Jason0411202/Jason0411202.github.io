"""手機寬度下，點圖放大前後的截圖與檢查。用法：python tools/zoom_shot.py <NN> <輸出資料夾> <題號...>"""
import glob, os, sys
from playwright.sync_api import sync_playwright
from browser import launch
nn, out, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(out, exist_ok=True)
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
BASE = os.environ.get('CSES_BASE', 'http://127.0.0.1:4173/')
PAGE = os.path.basename(glob.glob(os.path.join(REPO, 'lessons', 'cses', f'cses_{nn}_*.html'))[0])
with sync_playwright() as p:
    b = launch(p)
    c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg = c.new_page()
    pg.goto(BASE + 'lessons/cses/' + PAGE)
    pg.add_style_tag(content='html{scroll-behavior:auto!important}.sticky-nav,.reading-progress,[class*=rv-]{display:none!important}')
    for t in ids:
        pg.evaluate("id => { document.querySelector('#p' + id + ' details.cses-fold').open = true; }", t)
        pg.wait_for_timeout(300)
        box = pg.locator(f'#p{t} cses-anim').first
        box.scroll_into_view_if_needed()
        pg.wait_for_timeout(200)
        pg.locator(f'#p{t} .cses-ideas2').screenshot(path=os.path.join(out, f'{t}_fit.png'))
        svg = box.locator('svg.cv')
        r = svg.bounding_box()
        svg.tap(position={'x': r['width'] * 0.8, 'y': r['height'] * 0.5})
        pg.wait_for_timeout(150)
        st = box.locator('.anim-stage')
        print(t, '放大後：svg 寬', round(svg.bounding_box()['width']), '框寬', st.evaluate('e => e.clientWidth'), 'scrollLeft', st.evaluate('e => Math.round(e.scrollLeft)'), '頁面橫向溢出', pg.evaluate('document.documentElement.scrollWidth - innerWidth'))
        box.screenshot(path=os.path.join(out, f'{t}_zoom.png'))
        r = svg.bounding_box()
        svg.tap(position={'x': 200, 'y': r['height'] * 0.5})
        pg.wait_for_timeout(100)
        print(t, '縮回：svg 寬', round(svg.bounding_box()['width']))
    b.close()
