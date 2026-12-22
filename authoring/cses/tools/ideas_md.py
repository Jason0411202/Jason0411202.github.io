"""解題思路 v2：結構化 markdown 的解析與 HTML 轉換。

哪些章節使用 v2 由 WORK/ideas_v2.json 的 chapters 決定，其餘章節沿用 v1（一行一句的條列）。
寫作規範見 WORK/SPEC_v2.md。

v2 語法（逐行判斷，空行分隔區塊，不可直接寫 HTML 標籤）：
  #### 小標                   → <h4>
  一般文字                    → <p>，一行一段
  - 項目                      → <ul>，連續的「- 」行
  1. 項目                     → <ol>，連續的編號行
  | 欄 | 欄 |                 → 表格：第一列是表頭，第二列是 |---|---| 分隔線；格內的 | 寫成 \\|
  > [!warn] 標題              → callout，種類為 tip／info／success／warn／danger，
  > 內容                      　之後以「> 」開頭的行是內容
  ![圖：說明。](名稱)           → 插入 src/<章>/_svg/<名稱>.svg，外層 div.diagram，下方是圖說
  ![動畫：標題](名稱)           → 插入 src/<章>/_anim/<名稱>.json 的逐步動畫（由 make_viz.py 產生）
  ```cpp ⋯ ```                 → 語法上色的程式片段
  ``` ⋯ ```                    → 等寬字的示意圖（pre.cses-figure）
行內：`code`、**粗體**、[[c01-io]] 或 [[c01-io|文字]] 連到技巧總覽、[[p1068]] 或 [[p1068|文字]] 連到題目，
上下標與 v1 相同（10^9、x_i、a_{i+1}）。
"""
import html
import json
import os
import re

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CALLOUT_ICON = {'tip': 'i', 'info': 'i', 'success': '✓', 'warn': '!', 'danger': '!'}
INLINE = re.compile(r'(`[^`]*`)|(\*\*.+?\*\*)|(\[\[[^\[\]]+\]\])')
SVG_NAME = r'[A-Za-z0-9][A-Za-z0-9_\-]*'


def v2_chapters():
    p = os.path.join(W, 'ideas_v2.json')
    if not os.path.exists(p):
        return set()
    return set(json.load(open(p, encoding='utf-8')).get('chapters', []))


def svg_dir(chapter_dir):
    return os.path.join(W, 'src', chapter_dir, '_svg')


def load_anim(chapter_dir, name):
    """讀取動畫資料；檔案不存在時回傳 None。"""
    p = os.path.join(W, 'src', chapter_dir, '_anim', name + '.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


class Links:
    """解析 [[cNN-xxx]]（技巧總覽區塊）與 [[pNNNN]]（題目）。"""

    def __init__(self):
        chapters = json.load(open(os.path.join(W, 'chapters.json'), encoding='utf-8'))
        self.file = {c['nn']: f"cses_{c['nn']}_{c['slug']}.html" for c in chapters}
        self.prob, self.tech = {}, {}
        for c in chapters:
            for p in c['problems']:
                self.prob['p' + p['id']] = (c['nn'], html.escape(p['name'], quote=False))
            ov = os.path.join(W, 'src', c['dir'], '_overview.html')
            if os.path.exists(ov):
                s = open(ov, encoding='utf-8').read()
                for m in re.finditer(r'<div class="cses-tech" id="([^"]+)">\s*<h3>(.*?)</h3>', s, re.S):
                    self.tech[m.group(1)] = (c['nn'], m.group(2).strip())

    def resolve(self, target, nn):
        """回傳 (href, 預設連結文字的 HTML)，找不到時回傳 None。"""
        hit = self.prob.get(target) or self.tech.get(target)
        if hit is None:
            return None
        cn, title = hit
        href = f'#{target}' if cn == nn else f'{self.file[cn]}#{target}'
        return href, title


def split_row(s):
    """把表格的一列切成儲存格；反引號裡的 | 與 \\| 不切。"""
    s = s.strip()
    inner = s[1:-1] if s.endswith('|') and len(s) >= 2 else s[1:]
    cells, cur, in_code, k = [], [], False, 0
    while k < len(inner):
        ch = inner[k]
        if ch == '\\' and k + 1 < len(inner) and inner[k + 1] == '|':
            cur.append('|')
            k += 2
            continue
        if ch == '`':
            in_code = not in_code
        if ch == '|' and not in_code:
            cells.append(''.join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        k += 1
    cells.append(''.join(cur).strip())
    return cells


def parse(lines):
    """把 解題思路 段落的原始行切成區塊。回傳 (blocks, errors)，errors 為 (行號, 訊息)，行號從 1 起算。"""
    blocks, errs = [], []
    i, n = 0, len(lines)

    def err(k, msg):
        errs.append((k + 1, msg))

    while i < n:
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
            continue
        start = i
        if ln.startswith('```'):
            lang = ln[3:].strip()
            body = []
            i += 1
            while i < n and lines[i].rstrip() != '```':
                body.append(lines[i].rstrip())
                i += 1
            if i >= n:
                err(start, '程式區塊缺少結尾的 ```')
            i += 1
            blocks.append({'t': 'code' if lang == 'cpp' else 'figure', 'body': body, 'line': start + 1})
            continue
        if ln.startswith('#'):
            if ln.startswith('#### ') and not ln.startswith('##### '):
                blocks.append({'t': 'h4', 'text': ln[5:].strip(), 'line': start + 1})
            else:
                err(start, f'小標只能寫成「#### 小標」：{ln}')
            i += 1
            continue
        if ln.startswith('- ') or ln.startswith('* ') or ln.startswith('+ '):
            items = []
            while i < n and re.match(r'^[-*+] ', lines[i]):
                if not lines[i].startswith('- '):
                    err(i, '項目符號一律用「- 」')
                items.append((i + 1, lines[i][2:].strip()))
                i += 1
            blocks.append({'t': 'ul', 'items': items, 'line': start + 1})
            continue
        if re.match(r'^\d+\. ', ln):
            items, want = [], 1
            while i < n and re.match(r'^\d+\. ', lines[i]):
                m = re.match(r'^(\d+)\. (.*)$', lines[i].rstrip())
                if int(m.group(1)) != want:
                    err(i, f'編號應為 {want}.')
                want += 1
                items.append((i + 1, m.group(2).strip()))
                i += 1
            blocks.append({'t': 'ol', 'items': items, 'line': start + 1})
            continue
        if ln.startswith('|'):
            rows = []
            while i < n and lines[i].startswith('|'):
                rows.append((i + 1, lines[i].rstrip()))
                i += 1
            if len(rows) < 3:
                err(start, '表格至少要有表頭、分隔線與一列資料')
                continue
            head = split_row(rows[0][1])
            sep = split_row(rows[1][1])
            if not all(re.fullmatch(r':?-{3,}:?', c) for c in sep):
                err(start + 1, '表格第二列必須是 |---|---| 分隔線')
            body = []
            for k, r in rows[2:]:
                cells = split_row(r)
                if len(cells) != len(head):
                    errs.append((k, f'這一列有 {len(cells)} 格，表頭有 {len(head)} 格'))
                body.append((k, cells))
            blocks.append({'t': 'table', 'head': head, 'rows': body, 'line': start + 1})
            continue
        if ln.startswith('>'):
            m = re.match(r'^> \[!(\w+)\] *(.*)$', ln)
            if not m or m.group(1) not in CALLOUT_ICON:
                err(start, 'callout 的第一行要寫成「> [!種類] 標題」，種類為 tip、info、success、warn、danger')
                kind, title = 'info', ln.lstrip('> ')
            else:
                kind, title = m.group(1), m.group(2).strip()
            i += 1
            body = []
            while i < n and lines[i].startswith('>'):
                t = lines[i].rstrip()
                if not t.startswith('> ') or not t[2:].strip():
                    err(i, 'callout 的內容行要寫成「> 內容」')
                body.append((i + 1, t[2:].strip()))
                i += 1
            if not title:
                err(start, 'callout 要有標題')
            if not body:
                err(start, 'callout 要有內容')
            blocks.append({'t': 'callout', 'kind': kind, 'title': title, 'body': body, 'line': start + 1})
            continue
        if ln.startswith('!['):
            m = re.match(r'^!\[(.+)\]\((' + SVG_NAME + r')\)$', ln)
            if not m:
                err(start, '圖要寫成「![圖：說明。](檔名)」，檔名不含 .svg')
            elif m.group(1).startswith('動畫：'):
                blocks.append({'t': 'anim', 'title': m.group(1)[3:].strip(), 'name': m.group(2), 'line': start + 1})
            else:
                blocks.append({'t': 'diagram', 'caption': m.group(1).strip(), 'name': m.group(2), 'line': start + 1})
            i += 1
            continue
        blocks.append({'t': 'p', 'text': ln.strip(), 'line': start + 1})
        i += 1
    return blocks, errs


def texts(blocks):
    """逐一列出需要做文字檢查的 (種類, 文字, 行號)。種類：p、h4、li、cell、caption、callout-title、callout。"""
    for b in blocks:
        t = b['t']
        if t in ('p', 'h4'):
            yield t, b['text'], b['line']
        elif t in ('ul', 'ol'):
            for k, s in b['items']:
                yield 'li', s, k
        elif t == 'table':
            for c in b['head']:
                yield 'cell', c, b['line']
            for k, cells in b['rows']:
                for c in cells:
                    yield 'cell', c, k
        elif t == 'diagram':
            yield 'caption', b['caption'], b['line']
        elif t == 'anim':
            yield 'anim-title', b['title'], b['line']
        elif t == 'callout':
            yield 'callout-title', b['title'], b['line']
            for k, s in b['body']:
                yield 'callout', s, k


class Renderer:
    """把區塊轉成 HTML。math_fmt 與 code_block 由 build.py 傳入，確保與 v1 的格式一致。"""

    def __init__(self, nn, chapter_dir, links, math_fmt, code_block):
        self.nn, self.dir, self.links = nn, chapter_dir, links
        self.math_fmt, self.code_block = math_fmt, code_block
        self.errors = []
        self.svgs = []   # 本題用到的圖
        self.anims = []  # 本題用到的動畫

    def inline(self, s):
        out, pos = [], 0
        for m in INLINE.finditer(s):
            out.append(self.math_fmt(s[pos:m.start()]))
            tok = m.group(0)
            if m.group(1):
                out.append('<code>' + html.escape(tok[1:-1], quote=False) + '</code>')
            elif m.group(2):
                out.append('<strong>' + self.inline(tok[2:-2]) + '</strong>')
            else:
                target, _, text = tok[2:-2].partition('|')
                r = self.links.resolve(target.strip(), self.nn)
                if r is None:
                    self.errors.append(f'找不到連結目標 [[{target}]]')
                    out.append(self.math_fmt(text or target))
                else:
                    href, title = r
                    label = self.inline(text) if text else title
                    out.append(f'<a class="inline-link" href="{href}">{label}</a>')
            pos = m.end()
        out.append(self.math_fmt(s[pos:]))
        return ''.join(out)

    def svg(self, name):
        p = os.path.join(svg_dir(self.dir), name + '.svg')
        if not os.path.exists(p):
            self.errors.append(f'找不到圖檔 _svg/{name}.svg')
            return ''
        self.svgs.append(name)
        return open(p, encoding='utf-8').read().strip()

    def anim(self, b):
        d = load_anim(self.dir, b['name'])
        if d is None:
            self.errors.append(f'找不到動畫 _anim/{b["name"]}.json')
            return ''
        self.anims.append(b['name'])
        # 資料放在屬性裡：複習中心會移除內容中的 <script>。跳脫 < > & 與單引號，屬性裡就不會出現 HTML 語法
        steps = json.dumps(d['steps'], ensure_ascii=False, separators=(',', ':'))
        for ch in "<>&'":
            steps = steps.replace(ch, f'\\u{ord(ch):04x}')
        caps = ''.join(f'<li>{self.inline(c)}</li>' for c in d['caps'])
        return (f"<cses-anim data-steps='{steps}'>\n"
                f'<div class="anim-title"><b>動畫</b><span>{self.inline(b["title"])}</span></div>\n'
                f'<div class="anim-stage">{d["svg"]}</div>\n'
                f'<ol class="anim-caps">{caps}</ol>\n</cses-anim>')

    def render(self, blocks):
        out = []
        for b in blocks:
            t = b['t']
            if t == 'h4':
                out.append(f'<h4>{self.inline(b["text"])}</h4>')
            elif t == 'p':
                out.append(f'<p>{self.inline(b["text"])}</p>')
            elif t in ('ul', 'ol'):
                items = ''.join(f'<li>{self.inline(s)}</li>' for _, s in b['items'])
                out.append(f'<{t}>{items}</{t}>')
            elif t == 'table':
                head = ''.join(f'<th>{self.inline(c)}</th>' for c in b['head'])
                rows = ''.join('<tr>' + ''.join(f'<td>{self.inline(c)}</td>' for c in cells) + '</tr>'
                               for _, cells in b['rows'])
                out.append(f'<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>')
            elif t == 'callout':
                body = '<br>'.join(self.inline(s) for _, s in b['body'])
                out.append(f'<div class="callout callout-{b["kind"]}"><div class="callout-icon">{CALLOUT_ICON[b["kind"]]}</div>'
                           f'<div class="callout-body"><strong>{self.inline(b["title"])}</strong>{body}</div></div>')
            elif t == 'diagram':
                out.append(f'<div class="diagram">\n{self.svg(b["name"])}\n'
                           f'<div class="diagram-caption">{self.inline(b["caption"])}</div>\n</div>')
            elif t == 'anim':
                out.append(self.anim(b))
            elif t == 'code':
                out.append(self.code_block('\n'.join(b['body'])))
            elif t == 'figure':
                out.append('<pre class="cses-figure">' + html.escape('\n'.join(b['body']), quote=False) + '</pre>')
        return '\n'.join(out)
