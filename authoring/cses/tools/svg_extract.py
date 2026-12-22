"""從 v1 技巧總覽抽出第 k 張 SVG，存成 src/<章>/_svg/<名稱>.svg（搬到題目的解題思路使用）。

用法：python -I tools/svg_extract.py <NN> <k> <名稱>
k 與 tools/ov_text.py <NN> --v1 顯示的 [SVG#k] 相同。會印出原本的圖說，供改寫成題目語境的圖說時參考。
SVG 內容原樣複製，內部的 id 已經以 c<NN>- 開頭；之後若要修改圖中的標題文字，直接編輯 .svg 檔。
"""
import glob
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    nn, k, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    if not re.fullmatch(r'[a-z0-9][a-z0-9\-]*', name):
        sys.exit('名稱只用小寫英文、數字與連字號')
    src = glob.glob(os.path.join(W, '_backup_v1', f'{nn}_*', '_overview.html'))
    if len(src) != 1:
        sys.exit('找不到 v1 總覽')
    s = open(src[0], encoding='utf-8').read()
    svgs = re.findall(r'<svg\b.*?</svg>', s, flags=re.S)
    if not 1 <= k <= len(svgs):
        sys.exit(f'第 {nn} 章 v1 總覽只有 {len(svgs)} 張 SVG')
    svg = svgs[k - 1]
    after = s[s.index(svg) + len(svg):]
    cap = re.match(r'\s*<div class="diagram-caption">(.*?)</div>', after, flags=re.S)
    d = os.path.join(os.path.dirname(src[0]).replace('_backup_v1', 'src'), '_svg')
    os.makedirs(d, exist_ok=True)
    out = os.path.join(d, name + '.svg')
    if os.path.exists(out):
        sys.exit(f'{out} 已存在，換一個名稱或先確認是否重複搬移')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg.strip() + '\n')
    print(f'已寫入 _svg/{name}.svg')
    print('原圖說：' + (re.sub(r'<[^>]+>', '', cap.group(1)) if cap else '（無）'))


if __name__ == '__main__':
    main()
