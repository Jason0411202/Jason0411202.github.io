"""md 原始檔 → lessons/cses/cses_<NN>_<slug>.html

用法：python -I build.py [章節編號 ...]   不給編號就全部重建
讀取：chapters.json、src/<dir>/*.md、_overview.html、_templates.md、_refs.md、
      statements/limits.json、status.json（CSES 判題結果）、tools/lesson_meta.json
"""
import html
import json
import math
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

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
# CSES_OUT 可把輸出改到其他資料夾（比對用），此時不更新 build_summary.json
OUT = os.environ.get('CSES_OUT') or os.path.join(REPO, 'lessons', 'cses')
WRITE_SUMMARY = not os.environ.get('CSES_OUT')
# 解題思路使用 v2 格式（段落、小標、圖表）的章節，見 ideas_md.py
V2 = ideas_md.v2_chapters()
_LINKS = None


def links():
    global _LINKS
    if _LINKS is None:
        _LINKS = ideas_md.Links()
    return _LINKS

CH = json.load(open(os.path.join(W, 'chapters.json'), encoding='utf-8'))
META = json.load(open(os.path.join(W, 'tools', 'lesson_meta.json'), encoding='utf-8'))
LIM = {}
if os.path.exists(os.path.join(W, 'statements', 'limits.json')):
    LIM = json.load(open(os.path.join(W, 'statements', 'limits.json'), encoding='utf-8'))
STATUS = {}
if os.path.exists(os.path.join(W, 'status.json')):
    STATUS = json.load(open(os.path.join(W, 'status.json'), encoding='utf-8'))
RATINGS = {}
if os.path.exists(os.path.join(W, 'ratings.json')):
    RATINGS = json.load(open(os.path.join(W, 'ratings.json'), encoding='utf-8'))


def cf_tier(r):
    if r < 1200:
        return 'cf-newbie', 'Newbie'
    if r < 1400:
        return 'cf-pupil', 'Pupil'
    if r < 1600:
        return 'cf-specialist', 'Specialist'
    if r < 1900:
        return 'cf-expert', 'Expert'
    if r < 2100:
        return 'cf-cm', 'Candidate Master'
    if r < 2300:
        return 'cf-master', 'Master'
    if r < 2400:
        return 'cf-im', 'International Master'
    if r < 2600:
        return 'cf-gm', 'Grandmaster'
    if r < 3000:
        return 'cf-igm', 'International Grandmaster'
    return 'cf-lgm', 'Legendary Grandmaster'

TOTAL = len(CH)
# 分段上線：published.json 的 chapters 列出已上線的章節（頁面只連到這些章節），
# overviews 列出總覽 agent 已完成、可以放上頁面的章節。沒有這個檔就視為全部上線
PUB_PATH = os.path.join(W, 'published.json')
if os.path.exists(PUB_PATH):
    _pub = json.load(open(PUB_PATH, encoding='utf-8'))
    PUBLISHED, PUB_OVERVIEW = set(_pub['chapters']), set(_pub['overviews'])
else:
    PUBLISHED = PUB_OVERVIEW = {c['nn'] for c in CH}


def fname(c):
    return f"cses_{c['nn']}_{c['slug']}.html"


# ───────────── 行內格式：反引號 code、上下標 ─────────────
def math_fmt(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'(?<=\S)\^\(([^()]*)\)', r'<sup>\1</sup>', s)
    s = re.sub(r'(?<=\S)\^\{([^{}]*)\}', r'<sup>\1</sup>', s)
    s = re.sub(r'(?<=\S)\^([A-Za-z0-9]+)', r'<sup>\1</sup>', s)
    s = re.sub(r'(?<![A-Za-z0-9_])([A-Za-z])_\{([^{}]*)\}', r'\1<sub>\2</sub>', s)
    s = re.sub(r'(?<![A-Za-z0-9_])([A-Za-z])_([A-Za-z0-9]+)(?![A-Za-z0-9_])', r'\1<sub>\2</sub>', s)
    return s


def fmt(s):
    parts = re.split(r'(`[^`]*`)', s)
    out = []
    for p in parts:
        if p.startswith('`') and p.endswith('`') and len(p) >= 2:
            out.append('<code>' + html.escape(p[1:-1], quote=False) + '</code>')
        else:
            out.append(math_fmt(p))
    return ''.join(out)


# ───────────── C++ 語法上色 ─────────────
KW = set('''alignas alignof and asm auto bool break case catch char class const constexpr continue decltype default
delete do double else enum explicit extern false float for friend goto if inline int long mutable namespace new
noexcept not nullptr operator or private protected public register return short signed sizeof static struct switch
template this throw true try typedef typename union unsigned using virtual void volatile while xor llt ullt
__int128'''.split())
NOFN = {'if', 'for', 'while', 'switch', 'return', 'sizeof', 'catch', 'alignof', 'decltype', 'noexcept'}
TOKEN = re.compile(r'''
  (?P<cm>//[^\n]*|/\*.*?\*/)
 |(?P<pp>^[ \t]*\#[^\n]*)
 |(?P<st>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')
 |(?P<num>\b(?:0[xX][0-9a-fA-F]+|\d+\.?\d*(?:[eE][+-]?\d+)?)(?:[uU]?[lL]{0,2}|[lL]{1,2}[uU]?)?\b)
 |(?P<id>[A-Za-z_]\w*)
 |(?P<other>\s+|.)
''', re.S | re.M | re.X)


def highlight(code):
    out = []
    toks = list(TOKEN.finditer(code))
    for i, m in enumerate(toks):
        kind = m.lastgroup
        t = m.group(0)
        e = html.escape(t, quote=False)
        if kind == 'cm':
            out.append(f'<span class="tk-cm">{e}</span>')
        elif kind == 'pp':
            mm = re.match(r'^([ \t]*#\s*\w+)(.*)$', t)
            if mm:
                out.append(f'<span class="tk-kw">{html.escape(mm.group(1), quote=False)}</span>'
                           f'<span class="tk-st">{html.escape(mm.group(2), quote=False)}</span>')
            else:
                out.append(f'<span class="tk-kw">{e}</span>')
        elif kind == 'st':
            out.append(f'<span class="tk-st">{e}</span>')
        elif kind == 'num':
            out.append(f'<span class="tk-num">{e}</span>')
        elif kind == 'id':
            if t in KW:
                out.append(f'<span class="tk-kw">{e}</span>')
            else:
                j = i + 1
                while j < len(toks) and toks[j].lastgroup == 'other' and toks[j].group(0).isspace() and '\n' not in toks[j].group(0):
                    j += 1
                if j < len(toks) and toks[j].group(0) == '(' and t not in NOFN:
                    out.append(f'<span class="tk-fn">{e}</span>')
                else:
                    out.append(e)
        else:
            out.append(e)
    return ''.join(out)


def code_block(code, lang='cpp'):
    return ('<div class="code-block">\n'
            f'  <div class="code-block-header"><span class="code-block-lang">{lang}</span>'
            '<button class="code-copy-btn" type="button">複製</button></div>\n'
            f'<pre><code>{highlight(code.rstrip(chr(10)))}</code></pre>\n'
            '</div>')


def highlight_plain_pre(s):
    """總覽裡尚未上色的 <pre><code> 片段補上語法上色，讓外觀與題目的程式一致。
    已含 tk- 上色標記、或內含其他 HTML 標籤的片段維持原樣。"""
    def repl(m):
        body = m.group(1)
        if 'class="tk-' in body or re.search(r'<[A-Za-z/!]', body):
            return m.group(0)
        return '<pre><code>' + highlight(html.unescape(body)) + '</code></pre>'
    return re.sub(r'<pre><code>([\s\S]*?)</code></pre>', repl, s)


# ───────────── 字數與閱讀時間 ─────────────
def count_chars(s):
    s = re.sub(r'<svg\b[\s\S]*?</svg>', ' ', s)  # 圖裡的標籤文字不算閱讀字數
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    cjk = len(re.findall(r'[\u3400-\u9fff]', s))
    words = len(re.findall(r'[A-Za-z0-9]+', s))
    return cjk + words * 2


# ───────────── 一題 ─────────────
def render_problem(c, p, meta):
    tid = p['id']
    lim = LIM.get(tid, {})
    st = STATUS.get(tid, {})
    tag_items = []
    rating = RATINGS.get(tid)
    if rating is not None:
        cf_cls, cf_name = cf_tier(rating)
        tag_items.append(
            f'<span class="cses-tag cses-cf {cf_cls}" '
            f'title="Codeforces 估計難度：{cf_name}">CF {rating}</span>'
        )
    for t in meta['tags']:
        tag_items.append(f'<span class="cses-tag">{html.escape(t)}</span>')
    tags = ''
    if tag_items:
        tags = (
            '<details class="cses-tags-fold">'
            '<summary>標籤</summary>'
            f'<span class="cses-tags">{"".join(tag_items)}</span>'
            '</details>'
        )
    limit = ''
    if lim.get('time'):
        limit = f'<span class="cses-limit">時限 {html.escape(lim["time"])} · 記憶體 {html.escape(lim.get("memory", ""))}</span>'
    # 題目敘述：每一行一段；``` 區塊顯示成等寬字
    body, fence = [], None
    for ln in meta['statement']:
        if ln.startswith('```'):
            if fence is None:
                fence = []
            else:
                body.append('<pre class="cses-figure">' + html.escape('\n'.join(fence), quote=False) + '</pre>')
                fence = None
            continue
        if fence is not None:
            fence.append(ln)
        elif ln.strip():
            body.append(f'<p>{fmt(ln.strip())}</p>')
    if fence is not None:
        body.append('<pre class="cses-figure">' + html.escape('\n'.join(fence), quote=False) + '</pre>')
    ranges = ''.join(f'<li>{fmt(r)}</li>' for r in meta['ranges'])
    samples = []
    multi = len(meta['samples']) > 1
    for k, (si, so) in enumerate(meta['samples'], 1):
        suf = f' {k}' if multi else ''
        samples.append(
            '<div class="cses-samples">'
            f'<div class="cses-sample"><div class="cses-sample-head">Input{suf}</div><pre>{html.escape(si, quote=False)}</pre></div>'
            f'<div class="cses-sample"><div class="cses-sample-head">Output{suf}</div><pre>{html.escape(so, quote=False)}</pre></div>'
            '</div>')
    if c['nn'] in V2:
        rd = ideas_md.Renderer(c['nn'], c['dir'], links(), math_fmt, code_block)
        blocks, perr = ideas_md.parse(meta['ideas_raw'])
        ideas = rd.render(blocks)
        for k, msg in perr:
            print(f'  ! {tid} 解題思路第 {k} 行：{msg}')
        for msg in rd.errors:
            print(f'  ! {tid} 解題思路：{msg}')
        mins = max(1, int(math.ceil(count_chars(ideas) / 450)))
        ideas_tag = ('動畫 · ' if rd.anims else '圖解 · ' if rd.svgs else '') + f'約 {mins} 分鐘'
        # 新版圖解的樣式只套用在 cses-visual，尚未改寫的章節不受影響
        visual = ' cses-visual' if '<cses-anim' in ideas or 'class="cv"' in ideas else ''
        ideas_body = f'<div class="collapse-body cses-ideas2{visual}">\n{ideas}\n        </div>'
    else:
        ideas = ''.join(f'<li>{fmt(s)}</li>' for s in meta['ideas'])
        ideas_tag = f"{len(meta['ideas'])} 個重點"
        ideas_body = f'<div class="collapse-body"><ul class="cses-ideas">{ideas}</ul></div>'
    pending = ''
    if st and st.get('verdict') != 'ACCEPTED':
        pending = ('<div class="callout callout-warn"><div class="callout-icon">!</div><div class="callout-body">'
                   '<strong>尚未 AC</strong>以下的解題思路與程式尚未通過 CSES 全部測資，內容僅供參考。</div></div>')
    eyebrow = f'第 {p["k"]:02d} 題'
    nlines = meta['code'].count('\n')
    h = f'''    <section id="p{tid}" class="cses-problem">
      <span class="section-eyebrow">{eyebrow}</span>
      <h2>{html.escape(meta['name'])}</h2>
      <div class="cses-meta">{tags}{limit}<a class="cses-link" href="https://cses.fi/problemset/task/{tid}" target="_blank" rel="noopener">CSES {tid} ↗</a></div>
      <h3>題目敘述</h3>
      {chr(10).join('      ' + b if i else b for i, b in enumerate(body))}
      <p class="cses-label">測資範圍</p>
      <ul class="cses-ranges">{ranges}</ul>
      <h3>範例測資</h3>
      {''.join(samples)}
      {pending}
      <details class="collapse cses-fold">
        <summary>解題思路 <span class="collapse-tag">{ideas_tag}</span></summary>
        {ideas_body}
      </details>
      <details class="collapse cses-fold">
        <summary>AC 程式 <span class="collapse-tag">C++ · {nlines} 行</span></summary>
        <div class="collapse-body">
{code_block(meta['code'])}
        </div>
      </details>
    </section>
'''
    chars = count_chars(''.join(body) + ranges + ideas)
    return h, chars, nlines


def render_templates(c, items):
    out = []
    for k, it in enumerate(items, 1):
        desc = ''.join(f'<p>{fmt(d)}</p>' for d in it['desc'])
        out.append(f'''      <div class="cses-tpl" id="c{c['nn']}-tpl-{k}">
        <h3>{html.escape(it['name'])}</h3>
        {desc}
{code_block(it['code'])}
      </div>''')
    return '\n'.join(out)


def render_refs(c):
    refs = [
        ('CSES Problem Set', 'https://cses.fi/problemset/', '本系列全部題目的出處，題目原文與線上判題'),
        ("Competitive Programmer's Handbook（Antti Laaksonen）", 'https://cses.fi/book/book.pdf', 'CSES 官方配套教材'),
    ]
    p = os.path.join(W, 'src', c['dir'], '_refs.md')
    if c['nn'] in PUB_OVERVIEW and os.path.exists(p):  # _refs.md 由總覽 agent 產生，隨總覽一起上線
        for ln in read_text(p).split('\n'):
            m = re.match(r'^- \[(.+?)\]\((https://[^)]+)\)\s*(?:—\s*(.*))?$', ln.strip())
            if m:
                refs.append((m.group(1), m.group(2), m.group(3) or ''))
    items = '\n'.join(
        f'        <li><div><a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(t)}</a>'
        f'{f"<span class=ref-meta>{html.escape(mt)}</span>" if mt else ""}</div></li>'
        for t, u, mt in refs)
    return f'''    <section class="references">
      <h2>參考資料</h2>
      <ul class="ref-list">
{items}
      </ul>
    </section>
'''


def io_note(nn):
    """v2 章節的閱讀方式補一段程式慣例，各題的解題思路因此不再逐題重複關同步與 endl 的說明。"""
    if nn not in V2:
        return ''
    href = '#c01-io' if nn == '01' else 'cses_01_introductory.html#c01-io'
    return ('<br>程式慣例：輸入或輸出量大的題目，在 <code>main</code> 開頭關閉同步；換行一律使用 <code>endl</code>，'
            '只有輸出量大到 flush 明顯拖慢時才改用 <code>"\\n"</code>，並在該題說明原因。'
            f'原理見技巧總覽〈<a class="inline-link" href="{href}">輸入輸出加速與多筆測資</a>〉，各題不再重複說明。')


def anim_note(probs_html):
    if '<cses-anim' not in ''.join(probs_html):
        return ''
    return ('<br>標示「動畫」的圖可以逐步操作：按「下一步」依自己的速度前進，按「播放」自動前進，也可以拖曳進度條回看。'
            '各圖的顏色意義一致：紫色是目前處理的部分，綠色是已確定或成立，紅色是衝突或不合法，橙色是新增或需要注意的量，灰色是尚未處理或已略過。')


def build(c):
    nn = c['nn']
    meta = META[nn]
    probs_html, toc, index = [], [], []
    chars = 0
    code_lines = 0
    missing = []
    for p in c['problems']:
        path = os.path.join(W, 'src', c['dir'], f"{p['k']:02d}_{p['id']}.md")
        if not os.path.exists(path):
            missing.append(p['id'])
            continue
        try:
            m = parse_problem(read_text(path))
        except ParseError as e:
            print(f'  ! {p["id"]} 解析失敗：{e}')
            missing.append(p['id'])
            continue
        h, ch_, nl = render_problem(c, p, m)
        probs_html.append(h)
        chars += ch_
        code_lines += nl
        toc.append(f'      <li><a class="toc-link" href="#p{p["id"]}">{p["k"]:02d} {html.escape(p["name"])}</a></li>')
        index.append(f'          <li><a href="#p{p["id"]}"><span class="num">{p["k"]:02d}</span><span>{html.escape(p["name"])}</span></a></li>')

    ov_path = os.path.join(W, 'src', c['dir'], '_overview.html')
    use_ov = nn in PUB_OVERVIEW
    overview = open(ov_path, encoding='utf-8').read().strip() if use_ov and os.path.exists(ov_path) else ''
    overview = highlight_plain_pre(overview)
    tp_path = os.path.join(W, 'src', c['dir'], '_templates.md')
    templates = ''
    if use_ov and os.path.exists(tp_path):
        try:
            templates = render_templates(c, parse_templates(read_text(tp_path)))
        except ParseError as e:
            print(f'  ! 模板解析失敗：{e}')
    chars += count_chars(overview) + count_chars(templates)
    minutes = max(5, int(math.ceil(chars / 450 + code_lines / 30)))

    tail_sections = []
    if overview:
        tail_sections.append(f'''    <section id="techniques" class="cses-techniques">
      <span class="section-eyebrow">技巧總覽</span>
      <h2>本章技巧總覽</h2>
{overview}
    </section>
''')
        toc.append('      <li><a class="toc-link" href="#techniques">技巧總覽</a></li>')
    if templates:
        tail_sections.append(f'''    <section id="templates" class="cses-templates">
      <span class="section-eyebrow">模板速查</span>
      <h2>本章模板速查</h2>
      <p>以下是本章反覆出現的實作，整理成可直接複製的核心片段。片段假設檔案開頭已有 <code>#include &lt;bits/stdc++.h&gt;</code>、<code>using namespace std;</code> 與 <code>typedef long long int llt;</code>。</p>
{templates}
    </section>
''')
        toc.append('      <li><a class="toc-link" href="#templates">模板速查</a></li>')
    if overview or templates:
        index.append('          <li class="cses-index-sep"></li>')
        if overview:
            index.append('          <li><a href="#techniques"><span class="num">◆</span><span>技巧總覽</span></a></li>')
        if templates:
            index.append('          <li><a href="#templates"><span class="num">◆</span><span>模板速查</span></a></li>')

    i = c['n']
    # 上一課／下一課連到前後最近的已上線章節
    prev_c = next((cc for cc in reversed(CH[:i - 1]) if cc['nn'] in PUBLISHED), None)
    next_c = next((cc for cc in CH[i:] if cc['nn'] in PUBLISHED), None)
    def navcard(cc, cls, eyebrow):
        if cc is None:
            return f'      <a class="lesson-nav-card {cls} disabled" href="#"><div class="lesson-nav-eyebrow">{eyebrow}</div><div class="lesson-nav-title">—</div></a>'
        return (f'      <a class="lesson-nav-card {cls}" href="{fname(cc)}">\n'
                f'        <div class="lesson-nav-eyebrow">{eyebrow}</div>\n'
                f'        <div class="lesson-nav-title">Lesson {cc["nn"]} · {META[cc["nn"]]["short"]}</div>\n      </a>')
    def series_item(cc):
        num = f'<span class="course-nav-num">{cc["nn"]}</span>'
        if cc['nn'] not in PUBLISHED:
            return (f'        <li><span class="course-nav-item soon">{num}'
                    f'<span>{META[cc["nn"]]["short"]}<small>整理中</small></span></span></li>')
        return (f'        <li><a class="course-nav-item{" current" if cc["nn"] == nn else ""}" href="{fname(cc)}">'
                f'{num}<span>{META[cc["nn"]]["short"]}</span></a></li>')
    series_nav = '\n'.join(series_item(cc) for cc in CH)
    desc_plain = re.sub(r'<[^>]+>', '', meta['desc'])
    if overview and templates:
        tail_note = '；本章用到的演算法與資料結構，整理在最後的「技巧總覽」與「模板速查」。'
    elif overview:
        tail_note = '；本章用到的演算法與資料結構，整理在最後的「技巧總覽」。'
    elif templates:
        tail_note = '；本章反覆出現的實作，整理在最後的「模板速查」。'
    else:
        tail_note = '。'
    reading = ('<div class="callout callout-info"><div class="callout-icon">i</div><div class="callout-body">'
               '<strong>閱讀方式</strong>'
               f'本堂收錄 CSES「{html.escape(c["en"])}」全部 {len(c["problems"])} 題，順序與 CSES 題目列表相同。'
               f'每題的「標籤」、「解題思路」與「AC 程式」預設摺疊，可先自行思考再展開對照{tail_note}'
               f'{io_note(nn)}{anim_note(probs_html)}</div></div>')
    # 有逐步動畫的章節才載入播放器
    player = '<script src="cses_player.js"></script>\n' if '<cses-anim' in ''.join(probs_html) else ''
    page = f'''<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Lesson {nn}｜{html.escape(c['zh'])}：{html.escape(c['en'])} — CSES 題解系列</title>
<meta name="description" content="{html.escape(desc_plain)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700;800&family=Noto+Sans+TC:wght@300;400;500;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../_shared.css">
<link rel="stylesheet" href="cses.css">
</head>
<body>
<div class="reading-progress"></div>

<header class="lesson-hero">
  <div class="hero-inner">
    <a class="hero-back" href="../../index.html">← 回到文章入口</a>
    <div class="hero-eyebrow">Lesson {nn} · CSES Problem Set</div>
    <h1 class="hero-title">{html.escape(c['zh'])}：<span>{html.escape(c['en'])}</span></h1>
    <p class="hero-desc">{meta['desc']}</p>
    <div class="hero-badges">
      <span class="hero-badge"><span class="dot"></span>第 {i} / {TOTAL} 堂</span>
      <span class="hero-badge"><span class="dot"></span>約 {minutes} 分鐘</span>
      <span class="hero-badge"><span class="dot"></span>{len(c['problems'])} 題</span>
    </div>
  </div>
</header>

<nav class="sticky-nav">
  <div class="sticky-nav-inner">
    <span class="toc-label">題目</span>
    <ul class="toc-list">
{chr(10).join(toc)}
    </ul>
  </div>
</nav>

<main class="lesson-main">
  <article class="lesson-article">

    {reading}

{''.join(probs_html)}
{''.join(tail_sections)}
{render_refs(c)}
    <nav class="lesson-nav" aria-label="上一課/下一課">
{navcard(prev_c, 'lesson-nav-prev', '← 上一課')}
{navcard(next_c, 'lesson-nav-next', '下一課 →')}
    </nav>

  </article>

  <aside class="lesson-aside">
    <div class="aside-card">
      <div class="aside-title">本堂題目 <span class="progress-pill">{len(c['problems'])} 題</span></div>
      <ul class="cses-index">
{chr(10).join(index)}
      </ul>
    </div>
    <div class="aside-card">
      <div class="aside-title">{TOTAL} 堂課程系列 <span class="progress-pill">{i} / {TOTAL}</span></div>
      <ul class="course-nav">
{series_nav}
      </ul>
    </div>
  </aside>
</main>

<footer class="lesson-footer">
  Jason 的 CSES 題解系列 · Lesson {nn}<br>
  題目出處：<a class="inline-link" href="https://cses.fi/problemset/" target="_blank" rel="noopener">CSES Problem Set</a>（Antti Laaksonen 等），題目敘述為中文翻譯整理，原題與判題以 CSES 網站為準
</footer>

<script src="../_shared.js"></script>
{player}</body>
</html>
'''
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, fname(c)), 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)
    return {'nn': nn, 'problems': len(probs_html), 'missing': missing, 'minutes': minutes,
            'overview': bool(overview), 'templates': bool(templates)}


def main():
    want = set(sys.argv[1:])
    res = []
    for c in CH:
        if want and c['nn'] not in want:
            continue
        r = build(c)
        res.append(r)
        print(f"{r['nn']} {fname(c)}：{r['problems']} 題，約 {r['minutes']} 分鐘，"
              f"總覽 {'有' if r['overview'] else '無'}，模板 {'有' if r['templates'] else '無'}"
              f"{'，缺 ' + ','.join(r['missing']) if r['missing'] else ''}")
    if not WRITE_SUMMARY:
        return
    sp = os.path.join(W, 'build_summary.json')
    summary = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
    summary.update({r['nn']: r for r in res})
    with open(sp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(sorted(summary.items())), f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
