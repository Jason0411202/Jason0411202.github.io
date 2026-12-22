"""截取題目的解題思路整段。用法：python tools/page_shot.py <NN> <輸出資料夾> <寬度> <題號...>（需要 npm run dev，或以 CSES_BASE 指定網站）"""
import glob, os, sys
from playwright.sync_api import sync_playwright
from browser import launch
nn, out, width, ids = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
BASE = os.environ.get('CSES_BASE', 'http://127.0.0.1:4173/')
PAGE = os.path.basename(glob.glob(os.path.join(REPO, 'lessons', 'cses', f'cses_{nn}_*.html'))[0])
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = launch(p)
    pg = b.new_page(viewport={'width': width, 'height': 1000})
    pg.goto(BASE + 'lessons/cses/' + PAGE)
    pg.add_style_tag(content='html{scroll-behavior:auto!important}.sticky-nav,.reading-progress,[class*=rv-]{display:none!important}')
    for t in ids:
        pg.evaluate("id => { document.querySelector('#p' + id + ' details.cses-fold').open = true; }", t)
        pg.wait_for_timeout(350)
        pg.locator(f'#p{t} .cses-ideas2').screenshot(path=os.path.join(out, f'{t}_{width}.png'))
    b.close()
