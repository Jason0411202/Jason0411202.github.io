"""截取技巧總覽的每一個區塊，畫面使用試建的 HTML。用法：python ov_shot.py <NN> <試建資料夾> <輸出資料夾> <寬度> [區塊 id…]"""
import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tools'))
from playwright.sync_api import sync_playwright
from browser import launch
nn, src, out, width = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
only = sys.argv[5:]
html = glob.glob(os.path.join(src, f'cses_{nn}_*.html'))[0]
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = launch(p)
    pg = b.new_page(viewport={'width': width, 'height': 1000})
    pg.route('**/' + os.path.basename(html), lambda r: r.fulfill(path=html, content_type='text/html; charset=utf-8'))
    pg.goto(os.environ.get('CSES_BASE', 'http://127.0.0.1:4173/') + 'lessons/cses/' + os.path.basename(html))
    pg.add_style_tag(content='html{scroll-behavior:auto!important}.sticky-nav,.reading-progress,[class*=rv-]{display:none!important}')
    pg.evaluate("() => document.querySelectorAll('details').forEach(d => d.open = true)")
    pg.wait_for_timeout(400)
    ids = only or pg.evaluate("() => [...document.querySelectorAll('.cses-tech')].map(e => e.id)")
    for t in ids:
        el = pg.locator(f'#{t}')
        el.screenshot(path=os.path.join(out, f'{t}_{width}.png'))
        bb = el.bounding_box()
        print(t, round(bb['width']), round(bb['height']))
    b.close()
