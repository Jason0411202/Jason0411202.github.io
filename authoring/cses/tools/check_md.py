"""md 原始檔的格式與風格檢查。

用法（WSL 或 Windows 皆可）：
  python3 check_md.py <md 檔或資料夾> [...]          檢查題解檔
  python3 check_md.py --tpl <_templates.md>          檢查模板檔
  加 --intro 代表 Introductory 轉移檔（程式碼沿用原版，略過註解口吻檢查）

輸出 ERROR / WARN；有任何 ERROR 時 exit code 為 1。交付前必須 0 ERROR。
WARN 需自行確認是否合理，不合理就修掉。
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mdparse import ParseError, parse_problem, parse_templates, read_text  # noqa: E402
import ideas_md  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CJK = r'[\u3400-\u4dbf\u4e00-\u9fff]'
FW_PUNCT = '，。、；：？！「」『』（）《》〈〉…—'

# 口語、戲劇化、人稱：一律 ERROR
BANNED = ['就好', '看一眼', '搬來搬去', '送進去', '踩坑', '長一個樣', '救火', '找戰犯', '抓狂', '開工',
          '拿回來', '在幹嘛', '幹嘛', '記得', '啦', '嘛', '而已', '就這樣', '超級', '非常', '你', '我們',
          '硬做', '硬搜', '有手就行', '爆', '搞', '秒殺', '很簡單', '超簡單', '沒什麼',
          '神奇', '偷懶', '反正', '欸', '喔', '呢', '吧', '囉', '耶', '哦', '卡常']
# 子字串誤判的例外：「而已知」「而已經」是「而」接「已知／已經」
BANNED_EXCEPT = {'而已': re.compile('而已(?![知經])')}


def has_banned(s, w):
    pat = BANNED_EXCEPT.get(w)
    return bool(pat.search(s)) if pat else w in s


# 需要人工確認的詞：WARN
SOFT = ['其實', '大概', '東西', '這邊', '那邊', '一個一個', 'OK', '我', '蠻', '直觀', '輕鬆']

TAG_GLOSSARY = None


def load_glossary():
    global TAG_GLOSSARY
    if TAG_GLOSSARY is None:
        p = os.path.join(WORK, 'tools', 'tags.json')
        TAG_GLOSSARY = set(json.load(open(p, encoding='utf-8'))) if os.path.exists(p) else set()
    return TAG_GLOSSARY


def strip_inline_code(s):
    return re.sub(r'`[^`]*`', lambda m: '\x00' * len(m.group(0)), s)


def prose_common(s, where, report, statement=False):
    """statement=True 代表題目敘述／測資範圍：單一字母變數可直接貼著中文。"""
    raw = s
    s = strip_inline_code(s)
    for w in BANNED:
        if has_banned(s, w):
            report('ERROR', where, f'口語或禁用詞「{w}」：{raw}')
    for w in SOFT:
        if w == '我' and '我們' in s:
            continue
        if w in s:
            report('WARN', where, f'請確認用詞「{w}」是否必要：{raw}')
    # 半形標點緊貼中文
    if re.search(CJK + r'[,:;!?]', s) or re.search(r'[,:;?]' + CJK, s) or re.search(CJK + r'!' + CJK, s):
        report('ERROR', where, f'中文旁邊用了半形標點（應改全形）：{raw}')
    # 括號裡補英文
    if re.search(r'（[A-Za-z][A-Za-z \-]*）', s):
        report('ERROR', where, f'不要在括號裡補英文：{raw}')
    if re.search(r'`', s.replace('\x00', '')):
        report('ERROR', where, f'反引號沒有成對：{raw}')


def check_idea_line(s, where, report):
    raw = s
    prose_common(s, where, report)
    t = strip_inline_code(s)
    if not raw.endswith('。'):
        report('ERROR', where, f'解題思路每一行都要用「。」結尾：{raw}')
    if '：' in t or '；' in t:
        report('ERROR', where, f'解題思路不用「：」帶出解釋，也不用「；」串句：{raw}')
    if re.match(r'^\s*([（(]?[0-9一二三四五六七八九十][）)]|[0-9]+\.|[①-⑩]|[-*+] )', raw):
        report('ERROR', where, f'解題思路不要寫編號或條列符號，一行就是一個想法：{raw}')
    if re.search(r'(?<![A-Za-z0-9_\x00\u0370-\u03ff])[（(][0-9一二三][）)]', t):  # 排除 O(1)、f(2)、π(5) 這類式子
        report('ERROR', where, f'不要寫行內編號（1）（2）（3）：{raw}')
    # 中英、數字、式子之間加半形空格（緊鄰全形標點時不加）
    tt = re.sub(r'\x00+', 'C', t)  # 行內 code 當成一般英數字
    if re.search(CJK + r'[A-Za-z0-9(\[]', tt) or re.search(r'[A-Za-z0-9)\]]' + CJK, tt):
        report('ERROR', where, f'中文與英文、數字、式子、行內 code 之間要加半形空格：{raw}')
    if len(raw) > 170:
        report('WARN', where, f'這一行偏長（{len(raw)} 字），確認是否只講一個想法：{raw[:40]}…')


# ───────────── 解題思路 v2（ideas_md.py、SPEC_v2.md） ─────────────
_V2 = _LINKS = None
FOLLOW_COLON = ('ul', 'ol', 'table', 'diagram', 'anim', 'code', 'figure')


def v2_context():
    global _V2, _LINKS
    if _V2 is None:
        _V2, _LINKS = ideas_md.v2_chapters(), ideas_md.Links()
    return _V2, _LINKS


def chapter_of(path):
    d = os.path.basename(os.path.dirname(os.path.abspath(path)))
    m = re.match(r'^(\d\d)_', d)
    return (m.group(1), d) if m else (None, None)


def link_label(body, links, nn):
    target, _, text = body.partition('|')
    if text:
        return text
    r = links.resolve(target.strip(), nn)
    return target if r is None else html.unescape(re.sub(r'<[^>]+>', '', r[1]))


def check_svg_file(name, chapter_dir, nn, where, report):
    p = os.path.join(ideas_md.svg_dir(chapter_dir), name + '.svg')
    if not os.path.exists(p):
        report('ERROR', where, f'找不到圖檔 _svg/{name}.svg')
        return
    s = open(p, encoding='utf-8').read().strip()
    if not s.startswith('<svg') or not s.endswith('</svg>') or s.count('<svg') != 1:
        report('ERROR', where, f'_svg/{name}.svg 必須剛好是一個 <svg>…</svg>')
    head = s[:s.find('>') + 1]
    if 'viewBox=' not in head or 'aria-label=' not in head:
        report('ERROR', where, f'_svg/{name}.svg 的 <svg> 要有 viewBox 與 aria-label')
    for i in re.findall(r'\bid="([^"]+)"', s):
        if not i.startswith(f'c{nn}-'):
            report('ERROR', where, f'_svg/{name}.svg 的 id 要以 c{nn}- 開頭：{i}')
    if re.search(r'<(script|style|foreignObject)\b', s):
        report('ERROR', where, f'_svg/{name}.svg 不可使用 script、style、foreignObject')


def check_ideas_v2(lines, where, report, nn, chapter_dir):
    _, links = v2_context()
    blocks, errs = ideas_md.parse(lines)
    for k, msg in errs:
        report('ERROR', f'{where} 第 {k} 行', msg)
    if not blocks:
        report('ERROR', where, '解題思路是空的')
        return
    if blocks[0]['t'] != 'p':
        report('WARN', where, '開頭先用一段文字點出這題的核心想法，再接小標')
    if sum(1 for b in blocks if b['t'] == 'callout' and b['kind'] == 'tip') > 1:
        report('ERROR', where, 'callout-tip 最多 1 個')
    for i, b in enumerate(blocks):
        nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        w = f'{where} 第 {b["line"]} 行'
        if b['t'] == 'h4' and (nxt is None or nxt['t'] == 'h4'):
            report('ERROR', w, f'小標「{b["text"]}」底下沒有內容')
        if b['t'] == 'p' and b['text'].endswith('：') and (nxt is None or nxt['t'] not in FOLLOW_COLON):
            report('WARN', w, '以「：」結尾的段落，後面應接列表、表格、圖或程式片段')
        if b['t'] == 'diagram':
            check_svg_file(b['name'], chapter_dir, nn, w, report)
    items = list(ideas_md.texts(blocks))
    for b in blocks:  # 動畫每一步的說明寫在 _anim/<名稱>.json，與內文套用相同的檢查
        if b['t'] == 'anim':
            d = ideas_md.load_anim(chapter_dir, b['name'])
            if d is None:
                report('ERROR', f'{where} 第 {b["line"]} 行', f'找不到動畫 _anim/{b["name"]}.json（先執行 make_viz.py）')
                continue
            items += [('step', c, f'{b["line"]}（{b["name"]} 第 {i} 步）') for i, c in enumerate(d['caps'], 1)]
    for kind, s, k in items:
        w = f'{where} 第 {k} 行'
        for m in re.finditer(r'\[\[([^\[\]]+)\]\]', s):
            if links.resolve(m.group(1).partition('|')[0].strip(), nn) is None:
                report('ERROR', w, f'找不到連結目標 [[{m.group(1)}]]（技巧總覽區塊 cNN-xxx 或題目 pNNNN）')
        plain = re.sub(r'\[\[([^\[\]]+)\]\]', lambda m: link_label(m.group(1), links, nn), s).replace('**', '')
        prose_common(plain, w, report)
        t = strip_inline_code(plain)
        if re.search(r'<[A-Za-z/!]', t):
            report('ERROR', w, f'不要直接寫 HTML 標籤：{s}')
        tt = re.sub(r'\x00+', 'C', t)
        if re.search(CJK + r'[A-Za-z0-9(\[]', tt) or re.search(r'[A-Za-z0-9)\]]' + CJK, tt):
            report('ERROR', w, f'中文與英文、數字、式子、行內 code 之間要加半形空格：{s}')
        if kind in ('p', 'callout') and not re.search(r'[。：？]$', plain):
            report('ERROR', w, f'段落要以「。」結尾（帶出列表、表格或圖時用「：」）：{s}')
        if kind == 'li' and not plain.endswith('。'):
            report('ERROR', w, f'列表項目要是完整的句子並以「。」結尾：{s}')
        if kind == 'step':
            if not plain.endswith('。'):
                report('ERROR', w, f'動畫每一步的說明要以「。」結尾：{s}')
            if len(plain) > 110:
                report('WARN', w, f'動畫這一步的說明偏長（{len(plain)} 字），考慮拆成兩步：{plain[:30]}…')
        if kind == 'anim-title' and re.search(r'[。，：；、]$', plain):
            report('ERROR', w, f'動畫標題結尾不加標點：{s}')
        if kind == 'caption' and not (plain.startswith('圖：') and plain.endswith('。')):
            report('ERROR', w, f'圖說寫成「圖：⋯⋯。」：{s}')
        if kind in ('h4', 'callout-title') and re.search(r'[。，：；、]$', plain):
            report('ERROR', w, f'標題結尾不加標點：{s}')
        if kind == 'h4' and len(plain) > 20:
            report('WARN', w, f'小標偏長（{len(plain)} 字）：{s}')
        if kind == 'p' and len(plain) > 260:
            report('WARN', w, f'段落偏長（{len(plain)} 字），考慮拆段或改用列表：{plain[:30]}…')
        if '關閉同步' in t or 'sync_with_stdio' in plain:
            report('WARN', w, '關同步已在每堂開頭的程式慣例說明，除非本題有特殊原因，不必逐題重複')


def code_tokens_outside(code):
    """回傳把字串、字元、註解換成空白後的程式碼（保留換行），以及每行的註解內容。"""
    out = []
    comments = {}
    i, n, line = 0, len(code), 0
    while i < n:
        c = code[i]
        if c == '\n':
            out.append(c)
            line += 1
            i += 1
        elif code.startswith('//', i):
            j = code.find('\n', i)
            if j == -1:
                j = n
            comments[line] = code[i:j]
            out.append(' ' * (j - i))
            i = j
        elif code.startswith('/*', i):
            j = code.find('*/', i + 2)
            j = n if j == -1 else j + 2
            seg = code[i:j]
            out.append(re.sub(r'[^\n]', ' ', seg))
            line += seg.count('\n')
            i = j
        elif c in '"\'':
            q = c
            j = i + 1
            while j < n and code[j] != q:
                if code[j] == '\\':
                    j += 1
                j += 1
            out.append(q + ' ' * (j - i - 1) + q)
            i = j + 1
        else:
            out.append(c)
            i += 1
    return ''.join(out), comments


def check_code(code, where, report, intro=False, ideas=None, template=False):
    lines = code.rstrip('\n').split('\n')
    bare, comments = code_tokens_outside(code)
    blines = bare.rstrip('\n').split('\n')
    if not template:
        if len(lines) < 3 or lines[0] != '#include <bits/stdc++.h>' or lines[1] != 'using namespace std;':
            report('ERROR', where, '前兩行必須是 #include <bits/stdc++.h> 與 using namespace std;')
    else:
        if any(ln.startswith('#include') or ln.startswith('using namespace') for ln in lines):
            report('ERROR', where, '模板是核心片段，不要放 #include / using namespace')
    if '\t' in code:
        report('ERROR', where, '程式碼不可有 tab，一律 4 個空格')
    if re.search(r'#\s*define\b', code):
        report('ERROR', where, '不要用巨集 #define')
    uses_llt = re.search(r'\bllt\b', bare) is not None
    tdef = 'typedef long long int llt;'
    has_tdef = tdef in code
    if not template:
        if uses_llt and (len(lines) < 3 or lines[2] != tdef):
            report('ERROR', where, f'用到 llt 時，第三行必須是 {tdef}')
        if has_tdef and len(re.findall(r'\bllt\b', bare)) < 2:
            report('ERROR', where, '宣告了 llt 但沒有用到，請移除 typedef')
    else:
        if has_tdef:
            report('ERROR', where, '模板片段不要自己宣告 llt（說明裡註明需要 typedef long long int llt; 即可）')
    for i, b in enumerate(blines):
        src = lines[i] if i < len(lines) else ''
        if src.startswith('typedef'):
            continue
        if re.search(r'\blong\s+long\b', b):
            report('ERROR', where, f'第 {i+1} 行：long long 一律寫 llt（只有 typedef 那行例外）')
        if '?' in b:
            report('ERROR', where, f'第 {i+1} 行：不要用三元運算子 ? :')
        if re.search(r'\bdo\s*\{', b) or re.match(r'^\s*do\s*$', b):
            report('ERROR', where, f'第 {i+1} 行：不要用 do while')
        if re.search(r'\b(cnt|mx|mn)\b', b):
            report('ERROR', where, f'第 {i+1} 行：計數用 counter、最大最小值用 Max、Min')
        if re.match(r'^\s*\{\s*$', b):
            report('ERROR', where, f'第 {i+1} 行：大括號要用 K&R 風格，不要獨立一行')
        lead = len(src) - len(src.lstrip(' '))
        if src.strip() and lead % 4 != 0:
            report('WARN', where, f'第 {i+1} 行：縮排不是 4 的倍數')
        if re.search(r'\b(scanf|printf|puts|getchar|putchar)\b', b):
            report('WARN', where, f'第 {i+1} 行：本系列一律用 cin / cout')
        if re.search(r'\b(int|llt|bool|char|double|float)\s+\w+\s*\[[^\]]*\]\s*[;={]', b):
            report('WARN', where, f'第 {i+1} 行：陣列盡量用 vector')
        if re.search(r'\bendl\b', b) is None and re.search(r"(\"|')\\n(\"|')", src) and not intro:
            pass
        # 行尾註解前面兩個空格
        if i in comments and src.strip() and not src.lstrip().startswith('//'):
            pre = src[:src.index(comments[i])]
            if not pre.endswith('  ') or pre.endswith('   '):
                report('ERROR', where, f'第 {i+1} 行：行尾註解前面要剛好兩個空格')
        if i in comments:
            cm = comments[i]
            if not cm.startswith('// ') and cm != '//':
                report('ERROR', where, f'第 {i+1} 行：註解寫成「// 內容」，// 後面要空一格')
            if not intro:
                body = cm[3:]
                prose_common(body, f'{where} 第 {i+1} 行註解', report)
                tb = strip_inline_code(body)
                if '；' in tb or '：' in tb:
                    report('ERROR', where, f'第 {i+1} 行：註解不用「：」帶出解釋，也不用「；」串句')
                if body.endswith('。'):
                    report('WARN', where, f'第 {i+1} 行：註解結尾不需要「。」')
    # endl 規則
    if re.search(r'"\\n"|\'\\n\'', code) and not intro:
        mentioned = ideas is not None and any('"\\n"' in s or "'\\n'" in s for s in ideas)
        if not mentioned and not template:
            report('ERROR', where, '換行一律用 endl；確實需要 "\\n" 時，解題思路要有一行寫出原因（該行需出現 "\\n"）')
        if template:
            report('ERROR', where, '模板換行一律用 endl')
    # 關同步：若有，必須是 main 的前兩行，不加註解
    if 'sync_with_stdio' in code:
        ok = False
        for i, ln in enumerate(lines):
            if ln.startswith('int main() {'):
                ok = (i + 2 < len(lines) and lines[i + 1] == '    ios::sync_with_stdio(false);'
                      and lines[i + 2] == '    cin.tie(nullptr);')
                break
        if not ok:
            report('ERROR', where, '關同步要寫在 main 最前面兩行：ios::sync_with_stdio(false); 與 cin.tie(nullptr);，不加註解')
    if not template:
        if not any(ln.startswith('int main() {') for ln in lines):
            report('ERROR', where, 'main 必須寫成 int main() {')
        tail = [ln for ln in lines if ln.strip()]
        if len(tail) >= 2 and tail[-1] == '}' and tail[-2].strip() == 'return 0;':
            report('ERROR', where, 'main 結尾不寫 return 0;')
    # 每個邏輯步驟上方要有註解：粗略檢查註解數量
    ncm = len(comments)
    nlines = len([ln for ln in lines if ln.strip()])
    if not intro and nlines > 15 and ncm < max(2, nlines // 12):
        report('WARN', where, f'註解偏少（{ncm} 則 / {nlines} 行），每個邏輯步驟上方應有一行註解')


def check_problem(path, report, intro=False, expect=None):
    try:
        text = read_text(path)
    except Exception as e:
        report('ERROR', path, f'讀檔失敗：{e}')
        return None
    try:
        p = parse_problem(text)
    except ParseError as e:
        report('ERROR', path, f'格式錯誤：{e}')
        return None
    base = os.path.basename(path)
    if expect and p['name'] != expect.get('name'):
        report('ERROR', base, f'題名必須與 CSES 一字不差：應為「{expect.get("name")}」，實際為「{p["name"]}」')
    if not 1 <= len(p['tags']) <= 2:
        report('ERROR', base, f'技術標籤要 1 到 2 個，目前 {len(p["tags"])} 個')
    gl = load_glossary()
    for t in p['tags']:
        if gl and t not in gl:
            report('WARN', base, f'標籤「{t}」不在 tools/tags.json 詞彙表，確認是否需要新增（回報時列出）')
    for k, ln in enumerate(p['statement']):
        if ln.startswith('```'):
            continue
        prose_common(ln, f'{base} 題目敘述', report, statement=True)
    for ln in p['ranges']:
        prose_common(ln, f'{base} 測資範圍', report, statement=True)
        if '≤' not in ln and '固定' not in ln and '<' not in ln and '=' not in ln:
            report('WARN', base, f'測資範圍「{ln}」沒有 ≤，確認寫法')
        if '<=' in ln:
            report('ERROR', base, f'測資範圍用 ≤，不用 <=：{ln}')
    for i, (si, so) in enumerate(p['samples']):
        for ln in (si + '\n' + so).split('\n'):
            if ln != ln.rstrip():
                report('ERROR', base, f'範例第 {i+1} 組有行尾空白')
                break
    nn, cdir = chapter_of(path)
    if nn in v2_context()[0]:
        check_ideas_v2(p['ideas_raw'], f'{base} 解題思路', report, nn, cdir)
    else:
        for ln in p['ideas']:
            check_idea_line(ln, f'{base} 解題思路', report)
        if len(p['ideas']) < 3 and not intro:
            report('WARN', base, '解題思路少於 3 行，確認是否把每一步都講清楚')
    check_code(p['code'], f'{base} AC 程式', report, intro=intro, ideas=p['ideas'])
    return p


def main(argv):
    intro = '--intro' in argv
    tpl = '--tpl' in argv
    args = [a for a in argv if not a.startswith('--')]
    chapters = json.load(open(os.path.join(WORK, 'chapters.json'), encoding='utf-8'))
    byid = {p['id']: p for c in chapters for p in c['problems']}
    errors = warns = 0

    def report(level, where, msg):
        nonlocal errors, warns
        if level == 'ERROR':
            errors += 1
        else:
            warns += 1
        print(f'{level}  {where}: {msg}')

    files = []
    for a in args:
        if os.path.isdir(a):
            for fn in sorted(os.listdir(a)):
                if fn.endswith('.md') and not fn.startswith('_'):
                    files.append(os.path.join(a, fn))
        else:
            files.append(a)
    for f in files:
        if tpl:
            try:
                items = parse_templates(read_text(f))
            except ParseError as e:
                report('ERROR', f, f'格式錯誤：{e}')
                continue
            for it in items:
                for ln in it['desc']:
                    prose_common(ln, f'模板「{it["name"]}」說明', report)
                check_code(it['code'], f'模板「{it["name"]}」', report, template=True)
            continue
        m = re.search(r'_(\d+)\.md$', os.path.basename(f))
        expect = byid.get(m.group(1)) if m else None
        if m is None:
            report('ERROR', f, '檔名必須是 <KK>_<題號>.md')
        check_problem(f, report, intro=intro, expect=expect)
    print(f'== {len(files)} 檔，{errors} ERROR，{warns} WARN')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
