#!/usr/bin/env python3
"""把 CSES 系列註冊到 repo 的 index.html（可重複執行，第二次起只更新內容）。

讀 chapters.json、tools/lesson_meta.json、build_summary.json（minutes）、published.json（分段上線）。
插入或更新：
  1. sidebar card「課程系列：CSES 題解」（放在「新增文章方式」之前）
  2. const COURSE_DATE_CSES（放在最後一個 COURSE_DATE_* 之後）
  3. const csesLessons = [...]（放在第一個 *Lessons 陣列之前）
  4. posts 陣列開頭的 ...csesLessons.map(...)
  5. seriesMeta 最後一項之後的 'CSES'
錨點只用 HEAD 與工作目錄都有的結構，因此同一套規則可套用在兩個版本。

用法：
  python -I tools/register_index.py [--dry]   更新工作目錄的 index.html
  python -I tools/register_index.py --stage   另外把「HEAD 版 index.html + CSES 註冊」寫入 git index，
                                               工作目錄中其他尚未 commit 的修改不會進入這次 commit
"""
import json
import os
import re
import subprocess
import sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
INDEX = os.path.join(REPO, 'index.html')
DATE = '2026-12-02'
GROUPS = ['入門題 / 排序與搜尋 / 動態規劃', '圖論 / 區間查詢 / 樹上演算法', '數學 / 字串 / 計算幾何',
          '滑動視窗 / 位元運算 / 構造題', '進階圖論 / 計數問題']


def js_str(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def load():
    CH = json.load(open(os.path.join(W, 'chapters.json'), encoding='utf-8'))
    META = json.load(open(os.path.join(W, 'tools', 'lesson_meta.json'), encoding='utf-8'))
    SUM = json.load(open(os.path.join(W, 'build_summary.json'), encoding='utf-8'))
    pub_path = os.path.join(W, 'published.json')
    if os.path.exists(pub_path):
        pub = json.load(open(pub_path, encoding='utf-8'))
        chapters, overviews = set(pub['chapters']), set(pub['overviews'])
    else:
        chapters = overviews = {c['nn'] for c in CH}
    return CH, META, SUM, chapters, overviews


def pieces():
    CH, META, SUM, chapters, overviews = load()
    pubs = [c for c in CH if c['nn'] in chapters]
    missing = [c['nn'] for c in pubs if c['nn'] not in SUM]
    if missing:
        sys.exit(f'build_summary.json 缺少第 {",".join(missing)} 堂，先跑 build.py')
    rows = []
    for c in pubs:
        m = META[c['nn']]
        fn = f"lessons/cses/cses_{c['nn']}_{c['slug']}.html"
        if not os.path.exists(os.path.join(REPO, fn.replace('/', os.sep))):
            sys.exit(f'找不到 {fn}')
        title = f"{m['short']}：{c['en']}"
        tags = ', '.join(js_str(t) for t in m['tags'])
        rows.append(f"  {{ n: '{c['nn']}', file: {js_str(fn)}, title: {js_str(title)}, "
                    f"desc: {js_str(m['index'])}, minutes: {SUM[c['nn']]['minutes']}, tags: [{tags}] }}")
    arr = 'const csesLessons = [\n' + ',\n'.join(rows) + '\n];\n'

    total_ch = len(CH)
    all_probs = sum(len(c['problems']) for c in CH)
    pub_probs = sum(len(c['problems']) for c in pubs)
    all_ov = all(c['nn'] in overviews for c in CH)
    if len(pubs) == total_ch:
        text = (f'CSES Problem Set {total_ch} 個章節、共 {all_probs} 題的繁體中文題解，一個章節一堂。'
                '每題附題目敘述、範例、可摺疊的解題思路與 AC 程式')
    else:
        text = (f'CSES Problem Set 的繁體中文題解，一個章節一堂。目前已上線 {len(pubs)} / {total_ch} 堂、'
                f'共 {pub_probs} 題，其餘章節完成後陸續上線。每題附題目敘述、範例、可摺疊的解題思路與 AC 程式')
    text += '，每堂最後整理該章的技巧總覽與模板速查。' if all_ov else '。'
    lines = [f'          <div>· {g}</div>\n' for g in GROUPS]
    if all_ov:
        lines.append('          <div>· 每堂附技巧總覽 + 模板速查</div>\n')
    card = (
        '      <div class="side-card">\n'
        '        <div class="side-title">課程系列：CSES 題解</div>\n'
        f'        <div class="side-text">{text}</div>\n'
        '        <div class="side-list">\n'
        + ''.join(lines) +
        '        </div>\n'
        '      </div>\n'
    )
    spread = (
        '  ...csesLessons.map((l) => ({\n'
        '    title: l.title,\n'
        '    desc: l.desc,\n'
        '    href: l.file,\n'
        '    date: COURSE_DATE_CSES,\n'
        '    minutes: l.minutes,\n'
        '    tags: l.tags,\n'
        "    category: 'CSES',\n"
        f'    series: `第 ${{l.n}} / {total_ch} 堂`\n'
        '  })),\n'
    )
    meta_line = "  'CSES':       { label: 'CSES 題解',    short: 'CSES',         accent: '#db2777' }"
    return card, arr, spread, meta_line, len(pubs), pub_probs


def register(s, card, arr, spread, meta_line):
    nl = '\r\n' if '\r\n' in s else '\n'
    if nl == '\r\n':
        s = s.replace('\r\n', '\n')

    # 1. sidebar card
    card_re = re.compile(r'      <div class="side-card">\n        <div class="side-title">課程系列：CSES 題解</div>\n[\s\S]*?\n      </div>\n')
    if card_re.search(s):
        s = card_re.sub(lambda _: card, s, count=1)
    else:
        anchor = '      <div class="side-card">\n        <div class="side-title">新增文章方式</div>'
        assert s.count(anchor) == 1, 'sidebar anchor'
        s = s.replace(anchor, card + '\n' + anchor, 1)

    # 2. date：放在最後一個 COURSE_DATE_* 之後
    if 'const COURSE_DATE_CSES' not in s:
        ms = list(re.finditer(r"const COURSE_DATE(?:_[A-Z_]+)? = '[^']*';\n", s))
        assert ms, 'date anchor'
        k = ms[-1].end()
        s = s[:k] + f"const COURSE_DATE_CSES = '{DATE}';\n" + s[k:]

    # 3. lesson array：放在第一個 *Lessons 陣列之前
    arr_re = re.compile(r'const csesLessons = \[\n[\s\S]*?\n\];\n')
    if arr_re.search(s):
        s = arr_re.sub(lambda _: arr, s, count=1)
    else:
        m = re.search(r'\nconst \w+Lessons = \[\n', s)
        assert m, 'lessons anchor'
        k = m.start() + 1
        s = s[:k] + arr + '\n' + s[k:]

    # 4. posts spread
    spread_re = re.compile(r'  \.\.\.csesLessons\.map\(\(l\) => \(\{\n[\s\S]*?\n  \}\)\),\n')
    if spread_re.search(s):
        s = spread_re.sub(lambda _: spread, s, count=1)
    else:
        anchor = 'const posts = [\n'
        assert s.count(anchor) == 1, 'posts anchor'
        s = s.replace(anchor, anchor + spread, 1)

    # 5. seriesMeta：接在最後一項之後
    if "'CSES':" not in s:
        i = s.index('const seriesMeta = {\n')
        j = s.index('\n};', i)
        assert s[j - 1] == '}', 'seriesMeta anchor'
        s = s[:j] + ',\n' + meta_line + s[j:]

    if nl == '\r\n':
        s = s.replace('\n', '\r\n')
    return s


def git(*args, data=None):
    r = subprocess.run(['git', *args], cwd=REPO, input=data, capture_output=True)
    if r.returncode:
        sys.exit(f'git {" ".join(args)} 失敗：{r.stderr.decode("utf-8", "replace")}')
    return r.stdout


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    dry = '--dry' in sys.argv
    stage = '--stage' in sys.argv
    card, arr, spread, meta_line, n_pub, n_probs = pieces()

    raw = open(INDEX, 'rb').read()
    s = raw.decode('utf-8')
    new = register(s, card, arr, spread, meta_line)
    if new == s:
        print('工作目錄 index.html 已是最新')
    elif dry:
        print('（dry）會更新工作目錄 index.html')
    else:
        with open(INDEX, 'w', encoding='utf-8', newline='') as f:
            f.write(new)
        print(f'工作目錄 index.html 已更新：{n_pub} 堂、{n_probs} 題')

    if stage:
        head = git('show', 'HEAD:index.html').decode('utf-8')
        staged = register(head, card, arr, spread, meta_line)
        if dry:
            print('（dry）會把 HEAD 版 + CSES 註冊寫入 git index')
            return
        sha = git('hash-object', '-w', '--stdin', data=staged.encode('utf-8')).decode().strip()
        git('update-index', '--cacheinfo', f'100644,{sha},index.html')
        print(f'git index 的 index.html 已設為 HEAD 版 + CSES 註冊（blob {sha[:10]}）')


if __name__ == '__main__':
    main()
