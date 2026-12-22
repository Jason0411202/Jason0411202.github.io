#!/usr/bin/env python3
"""檢查 build.py 產生的 lessons/cses/*.html。

用法：python -I tools/check_html.py [NN...]（不給就檢查全部已產生的堂）
檢查：標籤配對、id 重複、站內錨點、相對路徑檔案存在、每個 <section> 的 callout-tip 最多 1 個、
可見文字（不含 pre/code/svg）的口吻禁用詞、題數與 chapters.json 一致、每題都有 CSES 連結、
沒有「尚未 AC」區塊。有 ERROR 時 exit 1。
"""
import json
import os
import re
import sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_md import BANNED, has_banned  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = os.path.join(REPO, 'lessons', 'cses')
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr',
        'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'stop', 'use'}
SKIP_TEXT = {'pre', 'code', 'svg', 'script', 'style'}


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.ids, self.hrefs = [], [], [], []
        # callout-tip 的計數單位：每個 <section>，以及技巧總覽裡的每個 div.cses-tech（SPEC：每個技巧區塊最多 1 個）
        self.sections = []  # [名稱, callout-tip 數量, 開始時的 stack 深度]
        self.done_sections = []
        self.skip = 0
        self.text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            self.ids.append(a['id'])
        for k in ('href', 'src'):
            if a.get(k):
                self.hrefs.append(a[k])
        cls = (a.get('class') or '').split()
        if 'callout-tip' in cls and self.sections:
            self.sections[-1][1] += 1
        if tag in VOID:
            return
        if tag == 'section':
            self.sections.append(['section ' + a.get('id', '?'), 0, len(self.stack)])
        elif tag == 'div' and 'cses-tech' in cls:
            self.sections.append(['技巧區塊 ' + a.get('id', '?'), 0, len(self.stack)])
        if tag in SKIP_TEXT:
            self.skip += 1
        self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            self.ids.append(a['id'])
        for k in ('href', 'src'):
            if a.get(k):
                self.hrefs.append(a[k])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f'第 {self.getpos()[0]} 行：多出的 </{tag}>')
            return
        top, line = self.stack[-1]
        if top != tag:
            self.errors.append(f'第 {self.getpos()[0]} 行：</{tag}> 對到第 {line} 行的 <{top}>')
            # 嘗試往下找相同標籤，避免一個錯誤連鎖
            for i in range(len(self.stack) - 1, -1, -1):
                if self.stack[i][0] == tag:
                    del self.stack[i:]
                    break
            self.close_units()
            return
        self.stack.pop()
        if tag in SKIP_TEXT:
            self.skip -= 1
        self.close_units()

    def close_units(self):
        while self.sections and self.sections[-1][2] >= len(self.stack):
            self.done_sections.append(self.sections.pop())

    def handle_data(self, data):
        if not self.skip:
            self.text.append(data)


def check(path, chapter):
    err, warn = [], []
    s = open(path, encoding='utf-8').read()
    p = P()
    p.feed(s)
    p.close()
    err += p.errors
    for tag, line in p.stack:
        err.append(f'第 {line} 行的 <{tag}> 沒有關閉')
    seen = set()
    for i in p.ids:
        if i in seen:
            err.append(f'id 重複：{i}')
        seen.add(i)
    for h in p.hrefs:
        if h.startswith('#'):
            if h[1:] and h[1:] not in seen:
                err.append(f'錨點不存在：{h}')
        elif not re.match(r'^(https?:|mailto:|data:)', h):
            target = os.path.normpath(os.path.join(os.path.dirname(path), h.split('#')[0].split('?')[0]))
            if not os.path.exists(target):
                err.append(f'相對路徑不存在：{h}')
    for sid, n, _ in p.done_sections:
        if n > 1:
            err.append(f'{sid} 有 {n} 個 callout-tip')
    text = ''.join(p.text)
    for w in BANNED:
        if has_banned(text, w):
            i = text.index(w)
            err.append(f'禁用詞「{w}」：…{text[max(0, i - 20):i + 20].strip()}…')
    if '尚未 AC' in text:
        err.append('仍有「尚未 AC」區塊')
    want = [str(x['id']) for x in chapter['problems']]
    got = re.findall(r'<section id="p(\d+)" class="cses-problem">', s)
    if got != want:
        miss = [x for x in want if x not in got]
        err.append(f'題目與 chapters.json 不一致：缺 {miss}，順序相同={got == [x for x in want if x in got]}')
    for tid in got:
        if f'href="https://cses.fi/problemset/task/{tid}"' not in s:
            err.append(f'{tid} 缺 CSES 連結')
    if 'id="techniques"' not in s:
        warn.append('沒有技巧總覽')
    if 'id="templates"' not in s:
        warn.append('沒有模板速查')
    return err, warn


def main():
    CH = json.load(open(os.path.join(W, 'chapters.json'), encoding='utf-8'))
    want = set(sys.argv[1:])
    total_err = 0
    for c in CH:
        if want and c['nn'] not in want:
            continue
        path = os.path.join(OUT, f"cses_{c['nn']}_{c['slug']}.html")
        if not os.path.exists(path):
            print(f"{c['nn']}：尚未產生")
            continue
        err, warn = check(path, c)
        total_err += len(err)
        print(f"{c['nn']} {os.path.basename(path)}：{len(err)} ERROR，{len(warn)} WARN")
        for e in err[:30]:
            print('  ERROR', e)
        for w in warn:
            print('  WARN ', w)
    sys.exit(1 if total_err else 0)


if __name__ == '__main__':
    main()
