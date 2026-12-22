"""技巧總覽 HTML 片段（src/<NN>_*/_overview.html）的檢查。

用法：python3 check_overview.py <章節編號，例如 05>
檢查：HTML 標籤配對、禁止 script/style、id 前綴、callout-tip 數量、站內題目連結、口吻禁用詞、
中文旁的半形標點、SVG 必備屬性。有 ERROR 時 exit 1。
"""
import glob
import json
import os
import re
import sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_md import BANNED, CJK, SOFT, has_banned  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon',
        'ellipse', 'stop', 'use'}


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.ids, self.hrefs = [], [], [], []
        self.tech_blocks, self.cur_tips, self.text = [], 0, []
        self.in_svg = 0
        self.in_code = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style', 'iframe'):
            self.errors.append(f'不可使用 <{tag}>')
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and 'href' in a:
            self.hrefs.append(a['href'])
        if 'style' in a and tag not in ('svg',) and not self.in_svg:
            self.errors.append(f'<{tag}> 不要用 style 屬性（樣式交給 CSS）')
        cls = a.get('class', '') or ''
        if tag == 'div' and 'cses-tech' in cls.split():
            if self.stack:
                self.errors.append('<div class="cses-tech"> 必須是最外層')
            self.tech_blocks.append({'id': a.get('id', ''), 'tips': 0, 'h3': 0})
        if 'callout-tip' in cls.split() and self.tech_blocks:
            self.tech_blocks[-1]['tips'] += 1
        if tag == 'h3' and self.tech_blocks:
            self.tech_blocks[-1]['h3'] += 1
        if tag in ('h1', 'h2'):
            self.errors.append(f'片段裡不要用 <{tag}>，技巧名稱用 <h3>，小標用 <h4>')
        if tag == 'svg':
            self.in_svg += 1
            if 'viewBox' not in a and 'viewbox' not in a:
                self.errors.append('<svg> 要有 viewBox')
            if 'aria-label' not in a:
                self.errors.append('<svg> 要有 aria-label 描述圖的內容')
        if tag in ('code', 'pre'):
            self.in_code += 1
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f'多出來的 </{tag}>')
            return
        if self.stack[-1] != tag:
            self.errors.append(f'標籤沒有配對：預期 </{self.stack[-1]}>，遇到 </{tag}>')
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                self.stack.pop()
            return
        self.stack.pop()
        if tag == 'svg':
            self.in_svg -= 1
        if tag in ('code', 'pre'):
            self.in_code -= 1

    def handle_data(self, data):
        if not self.in_svg and not self.in_code:
            self.text.append(data)


def main():
    nn = sys.argv[1]
    src = glob.glob(os.path.join(W, 'src', f'{nn}_*'))
    if not src:
        print('找不到章節資料夾'); return 1
    src = src[0]
    path = os.path.join(src, '_overview.html')
    if not os.path.exists(path):
        print(f'找不到 {path}'); return 1
    html = open(path, encoding='utf-8').read()
    chapters = json.load(open(os.path.join(W, 'chapters.json'), encoding='utf-8'))
    chap = [c for c in chapters if c['nn'] == nn][0]
    ids_in_chapter = {f"p{p['id']}" for p in chap['problems']}
    p = P()
    p.feed(html)
    p.close()
    err = list(p.errors)
    warn = []
    if p.stack:
        err.append(f'檔案結尾還有沒關閉的標籤：{p.stack}')
    if not p.tech_blocks:
        err.append('沒有任何 <div class="cses-tech" id="c' + nn + '-...">')
    for b in p.tech_blocks:
        if not b['id'].startswith(f'c{nn}-'):
            err.append(f'技巧區塊的 id 必須以 c{nn}- 開頭：{b["id"]!r}')
        if b['h3'] != 1:
            err.append(f'技巧區塊 {b["id"]} 必須剛好有一個 <h3>')
        if b['tips'] > 1:
            err.append(f'技巧區塊 {b["id"]} 有 {b["tips"]} 個 callout-tip，最多 1 個')
    seen = set()
    for i in p.ids:
        if not i.startswith(f'c{nn}-'):
            err.append(f'所有 id（含 SVG marker）都要以 c{nn}- 開頭：{i!r}')
        if i in seen:
            err.append(f'id 重複：{i!r}')
        seen.add(i)
    for h in p.hrefs:
        if h.startswith('#'):
            if h[1:] not in ids_in_chapter and h[1:] not in seen:
                err.append(f'站內連結 {h} 不是本章的題目（題目錨點是 #p<題號>）或本片段的 id')
        elif not h.startswith('https://'):
            err.append(f'外部連結要用 https://：{h}')
    text = ' '.join(p.text)
    for w in BANNED:
        if has_banned(text, w):
            err.append(f'口語或禁用詞「{w}」')
    for w in SOFT:
        if w in text and not (w == '我' and '我們' in text):
            warn.append(f'請確認用詞「{w}」')
    for m in re.finditer(CJK + r'[,:;!?]|[,:;?]' + CJK, text):
        err.append(f'中文旁邊用了半形標點：…{text[max(0, m.start()-12):m.end()+12]}…')
    for m in re.finditer(CJK + r'[A-Za-z0-9]|[A-Za-z0-9]' + CJK, text):
        warn.append(f'中英數之間可能少了空格：…{text[max(0, m.start()-10):m.end()+10]}…')
    for e in err:
        print('ERROR ', e)
    for w_ in warn[:40]:
        print('WARN  ', w_)
    if len(warn) > 40:
        print(f'WARN   ……另有 {len(warn) - 40} 則')
    nchar = len(re.sub(r'\s', '', text))
    print(f'== {len(p.tech_blocks)} 個技巧區塊，內文約 {nchar} 字，{len(err)} ERROR，{len(warn)} WARN')
    return 1 if err else 0


if __name__ == '__main__':
    sys.exit(main())
