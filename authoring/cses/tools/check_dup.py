"""解題思路（v2）與技巧總覽的重複檢查，用來落實 SPEC_v2.md 第 1 節「每份推演只寫一次」。

用法：python -I tools/check_dup.py <NN>
檢查：
- 每題解題思路與每個總覽區塊的文字重疊：10 字片段的重疊比例、最長共同字串。
  比例 ≥ 20% 或共同字串 ≥ 40 字列為 WARN，由人工判斷是摘要還是重複推演。
- 同一張圖（SVG 內容或 aria-label 相同）在頁面上出現兩次以上：ERROR。
- src/<章>/_svg/ 裡沒有被任何題目用到的圖：WARN。
"""
import hashlib
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
import ideas_md  # noqa: E402
from mdparse import parse_problem, read_text  # noqa: E402

N = 10
RATIO, LCS = 0.20, 40


def norm(s):
    s = re.sub(r'<svg\b[\s\S]*?</svg>', ' ', s)
    s = re.sub(r'<pre\b[\s\S]*?</pre>', ' ', s)  # 程式片段不算敘述
    s = html.unescape(re.sub(r'<[^>]+>', '', s))
    return re.sub(r'[\s，。、：；「」（）()〈〉`*]+', '', s)


def grams(s):
    return {s[i:i + N] for i in range(len(s) - N + 1)}


def longest_common(a, b):
    """a、b 最長共同子字串的長度（二分搜長度，以集合比對）。"""
    lo, hi = 0, min(len(a), len(b))
    while lo < hi:
        mid = (lo + hi + 1) // 2
        sb = {b[i:i + mid] for i in range(len(b) - mid + 1)}
        if any(a[i:i + mid] in sb for i in range(len(a) - mid + 1)):
            lo = mid
        else:
            hi = mid - 1
    return lo


def main():
    nn = sys.argv[1]
    chap = [c for c in build.CH if c['nn'] == nn][0]
    links = ideas_md.Links()
    errs, warns = [], []
    probs, svgs, used = [], [], set()
    for p in chap['problems']:
        m = parse_problem(read_text(os.path.join(build.W, 'src', chap['dir'], f"{p['k']:02d}_{p['id']}.md")))
        rd = ideas_md.Renderer(nn, chap['dir'], links, build.math_fmt, build.code_block)
        out = rd.render(ideas_md.parse(m['ideas_raw'])[0])
        probs.append((p['id'], m['name'], norm(out)))
        used.update(rd.svgs)
        svgs += [(f"{m['name']}", s) for s in re.findall(r'<svg\b[\s\S]*?</svg>', out)]
    ov = open(os.path.join(build.W, 'src', chap['dir'], '_overview.html'), encoding='utf-8').read()
    ov_blocks = re.findall(r'<div class="cses-tech" id="([^"]+)">([\s\S]*?)(?=<div class="cses-tech" id=|\Z)', ov)
    svgs += [(f'總覽 {bid}', s) for bid, b in ov_blocks for s in re.findall(r'<svg\b[\s\S]*?</svg>', b)]
    blocks = [(bid, norm(re.sub(r'<p class="cses-related">[\s\S]*?</p>', '', b))) for bid, b in ov_blocks]

    seen_hash, seen_label = {}, {}
    for where, s in svgs:
        h = hashlib.sha1(s.encode('utf-8')).hexdigest()
        lab = re.search(r'aria-label="([^"]*)"', s)
        lab = lab.group(1) if lab else ''
        if h in seen_hash:
            errs.append(f'同一張圖出現兩次：{seen_hash[h]} 與 {where}')
        elif lab and lab in seen_label:
            errs.append(f'aria-label 相同的圖出現兩次：{seen_label[lab]} 與 {where}（{lab[:30]}…）')
        seen_hash.setdefault(h, where)
        seen_label.setdefault(lab, where)
    sd = ideas_md.svg_dir(chap['dir'])
    if os.path.isdir(sd):
        for fn in sorted(os.listdir(sd)):
            if fn.endswith('.svg') and fn[:-4] not in used:
                warns.append(f'_svg/{fn} 沒有被任何題目用到')

    rows = []
    for pid, name, t in probs:
        g = grams(t)
        best = (0.0, 0, '')
        for bid, bt in blocks:
            r = len(g & grams(bt)) / max(1, len(g))
            lc = longest_common(t, bt) if r > 0 else 0
            if (r, lc) > best[:2]:
                best = (r, lc, bid)
            if r >= RATIO or lc >= LCS:
                warns.append(f'{pid} {name} 與總覽 {bid}：重疊 {r:.0%}，最長共同字串 {lc} 字')
        rows.append((pid, name, len(t), best))
    print(f'{"題號":<6}{"題名":<30}{"字數":>6}  最接近的總覽區塊')
    for pid, name, ln, (r, lc, bid) in rows:
        print(f'{pid:<6}{name:<30}{ln:>6}  ' + (f'{bid}（重疊 {r:.0%}，共同字串 {lc} 字）' if bid else '—（與總覽沒有重疊）'))
    for e in errs:
        print('ERROR ', e)
    for w in warns:
        print('WARN  ', w)
    print(f'== {len(probs)} 題、{len(blocks)} 個總覽區塊、{len(svgs)} 張圖，{len(errs)} ERROR，{len(warns)} WARN')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
