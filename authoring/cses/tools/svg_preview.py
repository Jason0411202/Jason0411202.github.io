"""用無頭瀏覽器把 SVG 轉成 PNG，檢查圖的實際樣子（Read 工具可以直接看 PNG）。

用法：python -I tools/svg_preview.py <輸出.png> <svg 檔或題解 md> [...]
  給 .svg：畫出該圖。給題解 .md：畫出它的解題思路用到的所有圖，連同圖說。
寬度與網站相同（720px），字型使用網站的 Google Fonts。"""
import html
import os
import pathlib
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mdparse import parse_problem, read_text  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
from browser import launch  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def collect(arg):
    if arg.lower().endswith('.svg'):
        return [(open(arg, encoding='utf-8').read().strip(), os.path.basename(arg))]
    m = parse_problem(read_text(arg))
    d = os.path.join(os.path.dirname(os.path.abspath(arg)), '_svg')
    out = []
    for ln in m['ideas_raw']:
        mm = re.match(r'^!\[(.+)\]\(([A-Za-z0-9_\-]+)\)$', ln.strip())
        if mm:
            p = os.path.join(d, mm.group(2) + '.svg')
            svg = open(p, encoding='utf-8').read().strip() if os.path.exists(p) else f'<p>找不到 {p}</p>'
            out.append((svg, mm.group(1)))
    return out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    png, args = os.path.abspath(sys.argv[1]), sys.argv[2:]
    items = [it for a in args for it in collect(a)]
    if not items:
        sys.exit('沒有找到任何圖')
    height = 40
    blocks = []
    for svg, cap in items:
        vb = re.search(r'viewBox="\s*[\d.\-]+\s+[\d.\-]+\s+([\d.]+)\s+([\d.]+)', svg)
        h = 720 * float(vb.group(2)) / float(vb.group(1)) if vb else 400
        height += int(h) + 90
        blocks.append(f'<div class="d">{svg}<div class="c">{html.escape(cap)}</div></div>')
    page = ('<!DOCTYPE html><html><head><meta charset="utf-8">'
            '<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;700&family=Noto+Sans+TC:wght@400;700'
            '&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet"><style>'
            'body{margin:0;background:#f4f3ef;font-family:"Noto Sans TC",sans-serif}'
            '.d{width:720px;margin:12px 16px 20px;padding:12px 0;background:#fff;border:1px solid #d4d3cc}'
            'svg{width:720px;height:auto;display:block}.c{font:12px "JetBrains Mono",monospace;color:#6b6b7e;'
            'padding:8px 12px 0}</style></head><body>' + ''.join(blocks) + '</body></html>')
    tmp = tempfile.mkdtemp(prefix='svgprev_')
    try:
        page_path = os.path.join(tmp, 'page.html')
        with open(page_path, 'w', encoding='utf-8') as f:
            f.write(page)
        with sync_playwright() as p:
            b = launch(p)
            pg = b.new_page(viewport={'width': 760, 'height': min(height, 12000)})
            pg.goto(pathlib.Path(page_path).as_uri(), wait_until='load')
            pg.evaluate('() => document.fonts.ready')
            pg.screenshot(path=png, full_page=True)
            b.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not os.path.exists(png):
        sys.exit('截圖失敗')
    print(f'已輸出 {png}（{len(items)} 張圖），用 Read 工具開啟檢查')


if __name__ == '__main__':
    main()
