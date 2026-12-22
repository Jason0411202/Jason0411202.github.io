"""把技巧總覽轉成易讀的純文字：區塊、小標、段落、表格、程式片段，SVG 以 [SVG#k] 標號取代。

用法：python -I tools/ov_text.py <NN> [--v1]
  --v1  讀 _backup_v1/<章>/_overview.html（v1 原版，搬移清單的 SVG 標號以此為準）
  否則讀 src/<章>/_overview.html（目前版本）
SVG 標號 k 是該檔案中 <svg> 出現的順序（從 1 開始），tools/svg_extract.py 用同一套編號。
"""
import glob
import html
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def overview_path(nn, v1):
    base = os.path.join(W, '_backup_v1') if v1 else os.path.join(W, 'src')
    hits = glob.glob(os.path.join(base, f'{nn}_*', '_overview.html'))
    if len(hits) != 1:
        sys.exit(f'找不到第 {nn} 章的 _overview.html（{base}）')
    return hits[0]


def to_text(s):
    k = [0]

    def svg(m):
        k[0] += 1
        al = re.search(r'aria-label="([^"]*)"', m.group(0))
        return f'\n[SVG#{k[0]} aria="{al.group(1) if al else ""}"]\n'
    s = re.sub(r'<svg\b.*?</svg>', svg, s, flags=re.S)
    s = re.sub(r'<div class="diagram-caption">(.*?)</div>', r'[圖說：\1]', s, flags=re.S)
    s = re.sub(r'<div class="code-block-header">.*?</div>', '', s, flags=re.S)
    s = re.sub(r'<pre><code>(.*?)</code></pre>',
               lambda m: '\n```cpp\n' + re.sub(r'<[^>]+>', '', m.group(1)) + '\n```\n', s, flags=re.S)
    s = re.sub(r'<div class="cses-tech" id="([^"]*)">', r'\n======== 區塊 \1', s)
    s = re.sub(r'<h3>(.*?)</h3>', r'### \1', s)
    s = re.sub(r'<h4>(.*?)</h4>', r'#### \1', s)
    s = re.sub(r'<li>', '- ', s)
    s = re.sub(r'<tr>', '\n| ', s)
    s = re.sub(r'</t[dh]>', ' | ', s)
    s = re.sub(r'<div class="callout callout-(\w+)"><div class="callout-icon">.</div><div class="callout-body"><strong>(.*?)</strong>',
               r'[callout-\1：\2] ', s)
    s = re.sub(r'<p class="cses-related">', '[本章相關題目] ', s)
    s = re.sub(r'<sup>(.*?)</sup>', r'^\1', s)
    s = re.sub(r'<sub>(.*?)</sub>', r'_\1', s)
    s = re.sub(r'<code>(.*?)</code>', r'`\1`', s, flags=re.S)
    s = re.sub(r'<a href="#([^"]+)">(.*?)</a>', r'\2', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t]+\n', '\n', s)
    return re.sub(r'\n\s*\n+', '\n', s)


def main():
    nn = sys.argv[1]
    print(to_text(open(overview_path(nn, '--v1' in sys.argv), encoding='utf-8').read()))


if __name__ == '__main__':
    main()
