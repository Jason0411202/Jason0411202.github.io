"""改寫前後的內容保留檢查。

用法：python -I tools/check_retention.py [--base <備份資料夾>] <題解 md> [...]
  --base 預設 _backup_v1；改寫成 v3 之前先把原文複製到 _backup_v2/<章>/，再用 --base _backup_v2 比對。
或：python -I tools/check_retention.py --overview <NN>
  v1 總覽有一部分內容已移到各題。列出 v1 總覽出現過、但在整堂現在的題目、圖與總覽都找不到的項目，依總覽小節分組。
比對備份中同一題的解題思路：舊版出現的行內 code 與數字（兩位數以上，或含次方），
若在新的解題思路、該題的圖與動畫、本章技巧總覽、第 01 堂技巧總覽都找不到，就列出來。
列出的項目不一定是錯誤（例如改寫後不再需要那個數字），但每一項都要確認是有意刪除，並在回報中說明。
標示「慣例」的項目屬於每堂開頭程式慣例已說明的內容（關同步、endl、llt 等），可以直接省略。
"""
import glob
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mdparse import parse_problem, read_text  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVENTION = {'ios::sync_with_stdio(false);', 'cin.tie(nullptr);', 'endl', '"\\n"', 'llt', 'long long',
              'typedef long long int llt;', 'while (t--)', 'while (q--)', 'main', 'int', 'cin', 'cout',
              'sync_with_stdio', 'cin.tie', '1LL *', '1LL'}
NUM = re.compile(r'\d+(?:\.\d+)?(?:·10\^\(?-?\d+\)?|×10\^\d+|\^\(?[\w\-+]+\)?)?|10\^\(?[\w\-+]+\)?')


def norm(s, is_html=False):
    """is_html=True 才去掉標籤並還原跳脫字元；md 文字與行內 code 裡的 < > 是 C++ 或數學式的一部分，不能當成標籤刪掉。"""
    if is_html:
        s = re.sub(r'<sup>(.*?)</sup>', r'^\1', s)
        s = re.sub(r'<sub>(.*?)</sub>', r'_\1', s)
        s = html.unescape(re.sub(r'<[^>]+>', '', s))
    return s.replace('`', '').replace(' ', '').replace('　', '')


def overview_text(chapter_dir):
    texts = []
    for d in (chapter_dir, '01_introductory'):
        p = os.path.join(W, 'src', d, '_overview.html')
        if os.path.exists(p):
            texts.append(norm(re.sub(r'<svg\b[\s\S]*?</svg>', ' ', open(p, encoding='utf-8').read()), is_html=True))
    return '\n'.join(texts)


def tokens(lines):
    code, nums = [], []
    for ln in lines:
        for c in re.findall(r'`([^`]+)`', ln):
            if c not in code:
                code.append(c)
        plain = re.sub(r'`[^`]*`', ' ', ln)
        for n in NUM.findall(plain):
            if (len(re.sub(r'\D', '', n)) >= 2 or '^' in n) and n not in nums:
                nums.append(n)
    return code, nums


def figure_text(chapter_dir, raw):
    """該題引用的靜態圖與動畫裡的文字，包含每一步的說明。"""
    out = []
    for name in re.findall(r'^!\[.*\]\(([\w-]+)\)\s*$', raw, re.M):
        for p in glob.glob(os.path.join(W, 'src', chapter_dir, '_*', name + '.*')):
            s = open(p, encoding='utf-8').read()
            if p.endswith('.json'):     # 動畫：逐步畫面與說明都是 JSON 裡的字串
                s = s.encode('utf-8').decode('unicode_escape', 'ignore') if '\\u' in s else s
            out.append(norm(s, is_html=True) + '\n' + norm(s))
    return '\n'.join(out)


def check_overview_moves(nn):
    d = os.path.basename(glob.glob(os.path.join(W, 'src', nn + '_*'))[0])
    now = [overview_text(d)]
    for f in sorted(glob.glob(os.path.join(W, 'src', d, '[0-9][0-9]_*.md'))):
        raw = '\n'.join(parse_problem(read_text(f))['ideas_raw'])
        now += [norm(raw), figure_text(d, raw)]
    now = '\n'.join(now)
    old = re.sub(r'<svg\b[\s\S]*?</svg>', ' ', open(os.path.join(W, '_backup_v1', d, '_overview.html'), encoding='utf-8').read())
    total = 0
    for part in re.split(r'(?=<h[34]\b)', old):
        head = norm(re.search(r'<h[34][^>]*>(.*?)</h[34]>', part, re.S).group(1), True) if part.startswith('<h') else '（開頭）'
        code = [html.unescape(re.sub(r'<[^>]+>', '', c)) for c in re.findall(r'<code[^>]*>(.*?)</code>', part, re.S)]
        cells = re.sub(r'</(?:td|th|li|p|h[34]|div)>', '|', part)      # 相鄰的儲存格分開，避免數字黏在一起
        plain = norm(re.sub(r'<pre[\s\S]*?</pre>|<code[^>]*>.*?</code>', '|', cells, flags=re.S), True)
        nums = [n for n in NUM.findall(plain) if len(re.sub(r'\D', '', n)) >= 2 or '^' in n]
        miss = [x for x in dict.fromkeys([c for c in code if '\n' not in c] + nums) if norm(x) not in now and x not in CONVENTION]
        total += len(miss)
        if miss:
            print(f'〈{head}〉' + '、'.join(miss))
    print(f'== 第 {nn} 堂 v1 總覽：{total} 項在目前的題目、圖與總覽都找不到')


def main():
    args = sys.argv[1:]
    if '--overview' in args:
        return check_overview_moves(args[args.index('--overview') + 1])
    base = '_backup_v1'
    if '--base' in args:
        i = args.index('--base')
        base = args[i + 1]
        del args[i:i + 2]
    files = [f for f in args if not os.path.basename(f).startswith('_')]
    total = 0
    for f in files:
        f = os.path.abspath(f)
        chapter_dir = os.path.basename(os.path.dirname(f))
        old = os.path.join(W, base, chapter_dir, os.path.basename(f))
        if not os.path.exists(old):
            print(f'{os.path.basename(f)}：找不到 {base} 的備份')
            continue
        m = parse_problem(read_text(old))
        v1 = m['ideas'] if base == '_backup_v1' else m['ideas_raw']
        raw = '\n'.join(parse_problem(read_text(f))['ideas_raw'])
        v2 = norm(raw) + '\n' + figure_text(chapter_dir, raw)
        ov = overview_text(chapter_dir)
        code, nums = tokens(v1)
        miss = []
        for c in code:
            k = norm(c)
            if k not in v2 and k not in ov:
                miss.append(f'`{c}`' + ('（慣例）' if c in CONVENTION else ''))
        for n in nums:
            k = norm(n)
            if k not in v2 and k not in ov:
                miss.append(n)
        total += len(miss)
        status = '全部保留' if not miss else '找不到：' + '、'.join(miss)
        print(f'{os.path.basename(f)}：{status}')
    print(f'== {len(files)} 檔，{total} 項需要確認')


if __name__ == '__main__':
    main()
