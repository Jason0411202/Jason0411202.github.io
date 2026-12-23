"""2429 Grid Completion：A、B 各是一個列與行的配對，用排容原理扣掉同一格放了兩種字母的情況。"""
from itertools import permutations
from math import comb, factorial

from viz import C, Scene

SAMPLE = ['.....', '..AB.', '.....', 'B....', '...A.']
G = ['A....', '.A...', '..B..', '.....', '.....']      # 自訂的例子，三種衝突格都有
PICK = {(1, 1): 1, (3, 3): 2, (4, 5): 3}                # 自訂例子中指定的衝突格與種類
VA, VB = C.V, C.T


def _cells(g, ch):
    return [(i + 1, j + 1) for i, r in enumerate(g) for j, c in enumerate(r) if c == ch]


def _free(g, ch):
    """還沒有字母 ch 的列與行。"""
    q = _cells(g, ch)
    n = len(g)
    return [i for i in range(1, n + 1) if i not in {r for r, _ in q}], [j for j in range(1, n + 1) if j not in {c for _, c in q}]


def _count(g):
    (ra, ca), (rb, cb) = _free(g, 'A'), _free(g, 'B')
    return dict(a=len(ra), b=len(rb), x=[q for q in _cells(g, 'A') if q[0] in rb and q[1] in cb],
                y=[q for q in _cells(g, 'B') if q[0] in ra and q[1] in ca],
                p=[i for i in ra if i in rb], q=[j for j in ca if j in cb])


def _terms(g):
    """與程式相同：每個 j 的 (F 的各項, G 的各項, 選法數, 這一項)。"""
    m = _count(g)
    a, b, x, y, p, q = m['a'], m['b'], len(m['x']), len(m['y']), len(m['p']), len(m['q'])
    out = []
    for j in range(min(p, q) + 1):
        F = [(-1) ** i * comb(x, i) * factorial(b - i - j) for i in range(x + 1)]
        K = [(-1) ** k * comb(y, k) * factorial(a - k - j) for k in range(y + 1)]
        w = comb(p, j) * comb(q, j) * factorial(j)
        out.append((F, K, w, (-1) ** j * w * sum(F) * sum(K)))
    return out


def _fills(g, ch):
    """字母 ch 的所有放法，每種是列到行的對應。"""
    rows, cols = _free(g, ch)
    base = dict(_cells(g, ch))
    return [{**base, **dict(zip(rows, w))} for w in permutations(cols)]


def _brute(g, force=()):
    """沒有衝突格的方法數；給 force 時改算指定的格子都是衝突格的方法數。"""
    A, B = _fills(g, 'A'), _fills(g, 'B')
    if force:
        return sum(all(a[r] == c and b[r] == c for r, c in force) for a in A for b in B)
    return sum(all(a[r] != b[r] for r in a) for a in A for b in B)


assert sum(t[3] for t in _terms(SAMPLE)) == 16 == _brute(SAMPLE) and [t[3] for t in _terms(SAMPLE)] == [24, -8, 0]
assert sum(t[3] for t in _terms(G)) == 44 == _brute(G) and _brute(G, PICK) == 2


class _Grid:
    def __init__(self, s, x, y, n, u):
        self.x, self.y, self.u, self.s = x, y, u, s
        self.c = {(i, j): s.cell(x + (j - 1) * u + 1.5, y + (i - 1) * u + 1.5, u - 3, u - 3, '', 'plain', fs=round(u * .5), rx=4)
                  for i in range(1, n + 1) for j in range(1, n + 1)}
        self.rows = [s.mono(x - 13, y + (i - .5) * u, i, fs=13, fill=C.MUTED) for i in range(1, n + 1)]
        self.cols = [s.mono(x + (i - .5) * u, y - 12, i, fs=13, fill=C.MUTED) for i in range(1, n + 1)]
        self.n = n

    def __getitem__(self, q):
        return self.c[q]

    def shade(self, rows, cols, style='dim'):
        """把這些列與行塗灰。"""
        for (i, j), c in self.c.items():
            if i in rows or j in cols:
                c.style(style)


FILL = {'A': 'on', 'B': 'tealfill'}


def _side(s, x, ch, forced, demo, title, note):
    """只看字母 ch：已有 ch 的列與行塗灰，剩下的列與行交會處可以放新的 ch。"""
    u = 40
    s.label(x + 2.5 * u, 6, title, fs=16, fw=700, fill=VA if ch == 'A' else VB)
    b = _Grid(s, x, 48, 5, u)
    have = _cells(G, ch) + list(forced)
    b.shade({r for r, _ in have}, {c for _, c in have})
    rows, cols = [r for r in range(1, 6) if r not in {q[0] for q in have}], [c for c in range(1, 6) if c not in {q[1] for q in have}]
    for q in _cells(G, ch):
        b[q].style(FILL[ch]).text(ch)
    for q in forced:
        b[q].style('bad').text(ch)
    for r in rows:
        for c in cols:
            b[r, c].style('pale' if ch == 'A' else 'teal')
    other = 'B' if ch == 'A' else 'A'
    for q in _cells(G, other):
        if q not in forced:
            b[q].text(other)
            b[q].t.set(fill='#b9b6ad', fw=400)
    for r, c in demo:
        assert r in rows and c in cols and (r, c) not in _cells(G, other)
        b[r, c].text(ch)
    assert sorted(r for r, _ in demo) == rows and sorted(c for _, c in demo) == cols
    s.label(x + 2.5 * u, 48 + 5 * u + 22, note(len(rows)), fs=15, fill=C.INK3, fw=600)
    return len(rows)


def perm():
    s = Scene('自訂的 5×5 方格：還沒有 A 的有 3 列 3 行，配對方式 3! = 6 種；還沒有 B 的有 4 列 4 行，配對方式 4! = 24 種')
    note = lambda m: f'{m} 列與 {m} 行一一配對：{m}! = {factorial(m)} 種'
    assert _side(s, 26, 'A', [], [(3, 4), (4, 3), (5, 5)], '只看 A', note) == 3 == _count(G)['a']
    assert _side(s, 326, 'B', [], [(1, 2), (2, 5), (4, 4), (5, 1)], '只看 B', note) == 4 == _count(G)['b']
    assert len(_fills(G, 'A')) == 6 and len(_fills(G, 'B')) == 24
    return s


def three():
    m = _count(G)
    assert m['x'] == [(1, 1), (2, 2)] and m['y'] == [(3, 3)] and m['p'] == [4, 5] == m['q']
    s = Scene('自訂的 5×5 方格中三種可能的衝突格：兩個已放的 A、一個已放的 B、第 4 與 5 列和第 4 與 5 行交會的四個空格')
    u = 46
    b = _Grid(s, 26, 30, 5, u)
    for q in m['x']:
        b[q].style('on').text('A')
    for q in m['y']:
        b[q].style('tealfill').text('B')
    for r in m['p']:
        for c in m['q']:
            b[r, c].style('warm')
    x = 26 + 5 * u + 40
    for k, (st, ch, t1, t2) in enumerate((('on', 'A', '第一種：已放的 A 再放上新的 B', f'x = {len(m["x"])} 格'),
                                          ('tealfill', 'B', '第二種：已放的 B 再放上新的 A', f'y = {len(m["y"])} 格'),
                                          ('warm', '', '第三種：空格同時放上新的 A 與新的 B', f'p = {len(m["p"])} 列、q = {len(m["q"])} 行'))):
        y = 34 + k * 78
        s.cell(x, y, 38, 38, ch, st, fs=19)
        s.label(x + 54, y + 8, t1, fs=16, fill=C.INK3, anchor='start', fw=600)
        s.label(x + 54, y + 34, t2, fs=16, fill={'on': VA, 'tealfill': VB, 'warm': C.O}[st], anchor='start', fw=700)
    return s


def rest():
    s = Scene('指定 (1, 1)、(3, 3)、(4, 5) 是衝突格之後：A 剩下 1 列 1 行，1! = 1 種；B 剩下 2 列 2 行，2! = 2 種')
    m = _count(G)
    note = lambda a, k, j: lambda r: f'剩 {a} - {k} - {j} = {r} 列 {r} 行：{r}! = {factorial(r)} 種'
    ka = [q for q, t in PICK.items() if t in (2, 3)]
    kb = [q for q, t in PICK.items() if t in (1, 3)]
    r1 = _side(s, 26, 'A', ka, [(5, 4)], 'A：第二、三種各用掉一組', note(m['a'], 1, 1))
    r2 = _side(s, 326, 'B', kb, [(2, 4), (5, 2)], 'B：第一、三種各用掉一組', note(m['b'], 1, 1))
    assert (r1, r2) == (1, 2) and factorial(r1) * factorial(r2) == _brute(G, PICK)
    return s


def split():
    F, K, w, t = _terms(G)[0]
    assert F == [24, -12, 2] and K == [6, -2] and sum(F) * sum(K) == 56 == t and w == 1
    s = Scene('j = 0 時 i 與 k 的六個乘積 144、-72、12、-48、24、-4 總和 56，等於 (24 - 12 + 2) × (6 - 2) = 14 × 4')
    X, Y, cw, ch = 150, 76, 84, 46
    s.label(X + 1.5 * cw, 6, 'B 的部分', fs=15, fill=VB, fw=700)
    s.label(56, Y + ch + 4, 'A 的部分', fs=15, fill=VA, fw=700)
    for i, v in enumerate(F):
        s.label(X + (i + .5) * cw, 32, f'i = {i}', fs=14, fill=C.MUTED)
        s.mono(X + (i + .5) * cw, 56, f'{v:+d}', fs=18, fill=VB, fw=700)
    for k, v in enumerate(K):
        y = Y + k * (ch + 4)
        s.mono(X - 26, y + ch / 2, f'{v:+d}', fs=18, fill=VA, fw=700)
        for i, f in enumerate(F):
            c = s.cell(X + i * cw + 2, y, cw - 4, ch, f'{f * v:+d}'.replace('+', ''), 'plain', fs=18)
            c.t.set(fill=C.R if f * v < 0 else C.INK)
    s.label(X - 66, Y + ch / 2, 'k = 0', fs=14, fill=C.MUTED)
    s.label(X - 66, Y + ch * 1.5 + 4, 'k = 1', fs=14, fill=C.MUTED)
    x = X + 3 * cw + 32
    s.label(x, 40, '逐格相加', fs=14, fill=C.MUTED, anchor='start')
    s.mono(x, 64, '144 - 72 + 12', fs=16, fill=C.INK3, anchor='start')
    s.mono(x, 88, '- 48 + 24 - 4 = 56', fs=16, fill=C.INK3, anchor='start')
    s.label(x, 124, '先各自加總，再相乘', fs=14, fill=C.MUTED, anchor='start')
    s.mono(x, 148, '14 × 4 = 56', fs=18, fill=C.G, anchor='start', fw=700)
    return s


def run():
    s = Scene('範例 5×5 方格：a = 3、b = 3、x = 0、y = 1、p = 2、q = 2，j = 0、1、2 的三項是 24、-8、0，答案 16')
    u, m = 40, _count(SAMPLE)
    n = 5
    b = _Grid(s, 26, 30, n, u)
    T = _terms(SAMPLE)
    X = 26 + n * u + 26
    names = 'abxypq'
    val = {}
    for k, c in enumerate(names):
        col = X + (k % 2) * 92
        val[c] = s.var(col + 18, 26 + (k // 2) * 40, c, '', w=42, h=32, style='idle')
    head = s.label(X + 200, 40, '', fs=15, fill=C.V, anchor='start', fw=700)
    ls = [s.label(X + 200, 66 + k * 24, '', fs=14, fill=C.INK3, anchor='start') for k in range(4)]
    Y = 172
    for t, dx, an in (('j', 12, 'middle'), ('選法', 58, 'middle'), ('F', 126, 'middle'), ('G', 206, 'middle'), ('這一項', 290, 'middle'), ('ans', 368, 'middle')):
        s.label(X + dx, Y, t, fs=13, fill=C.MUTED, anchor=an)
    tb = []
    for j in range(len(T)):
        y = Y + 24 + j * 34
        tb.append([s.mono(X + dx, y, '', fs=16, fw=600) for dx in (12, 58, 126, 206, 290, 368)])

    def note(a='', *rest, col=C.V):
        head.set(text=a, fill=col)
        for k, q in enumerate(ls):
            q.set(text=rest[k] if k < len(rest) else '')

    def base():
        for (i, j), c in b.c.items():
            ch = SAMPLE[i - 1][j - 1]
            c.text('' if ch == '.' else ch)
            c.style({'A': 'on', 'B': 'tealfill', '.': 'plain'}[ch])

    def only(rows, cols, style):
        """只留下指定的列與行，交會處著色。"""
        base()
        for (i, j), c in b.c.items():
            if SAMPLE[i - 1][j - 1] == '.':
                c.style(style if i in rows and j in cols else 'dim')

    def setv(c, v):
        for q in val.values():
            if q.st_ == 'on':
                q.set(q.v_, 'pale')
                q.st_ = 'pale'
        val[c].set(v, 'on')
        val[c].st_, val[c].v_ = 'on', v

    for q in val.values():
        q.st_, q.v_ = 'idle', ''
    base()
    note('先數出六個量', 'a、b：還沒有 A、B 的列數', 'x、y：第一、二種衝突格', 'p、q：兩種字母都沒有', '的列數與行數')
    s.step('範例的方格已經放好兩個 A（紫色）與兩個 B（青色）。先數出六個量，再計算每個 j 的一項。列與行從 1 開始編號。')
    (ra, ca), (rb, cb) = _free(SAMPLE, 'A'), _free(SAMPLE, 'B')
    only(ra, ca, 'pale')
    setv('a', 3)
    note('還沒有 A 的列與行', f'列：{"、".join(map(str, ra))}', f'行：{"、".join(map(str, ca))}', '新的 A 放在淺紫色格')
    s.step('第 2、5 列已經有 A，第 3、4 行也是。還沒有 A 的列是第 1、3、4 列，a = 3。')
    only(rb, cb, 'teal')
    setv('b', 3)
    note('還沒有 B 的列與行', f'列：{"、".join(map(str, rb))}', f'行：{"、".join(map(str, cb))}', '新的 B 放在淺青色格', col=C.T)
    s.step('第 2、4 列已經有 B，第 1、4 行也是。還沒有 B 的列是第 1、3、5 列，b = 3。')
    assert m['x'] == [] and m['y'] == [(4, 1)] and _cells(SAMPLE, 'A') == [(2, 3), (5, 4)]
    for q in _cells(SAMPLE, 'A'):
        b[q].style('badfill')
    setv('x', 0)
    note('A 能不能再放上 B', '(2, 3)：第 2 列已經有 B', '(5, 4)：第 4 行已經有 B', '兩個都不行，x = 0', col=C.R)
    s.step('第一種衝突格要在已放的 A 上再放 B。(2, 3) 的列與 (5, 4) 的行都已經有 B，都不可能，x = 0。')
    only(ra, ca, 'pale')
    b[2, 4].style('badfill')
    b[4, 1].style('okfill')
    setv('y', 1)
    note('B 能不能再放上 A', '(2, 4)：第 2 列已經有 A', '(4, 1)：列與行都沒有 A', '只有一個可以，y = 1', col=C.G)
    s.step('第二種衝突格要在已放的 B 上再放 A。(2, 4) 的列已經有 A，不可能；(4, 1) 的列與行都沒有 A，可以，y = 1。')
    only(m['p'], m['q'], 'warm')
    setv('p', 2)
    val['q'].set(2, 'on')
    val['q'].st_, val['q'].v_ = 'on', 2
    assert m['p'] == [1, 3] and m['q'] == [2, 5]
    note('兩種字母都沒有', '列：1、3', '行：2、5', '第三種衝突格在橙色格', col=C.O)
    s.step('第 1、3 列與第 2、5 行兩種字母都沒有，p = 2、q = 2。第三種衝突格只能出現在這些列與行的交會處。')
    ans = 0
    caps = ['j = 0：B 的部分 F = 3! = 6。A 的部分，(4, 1) 不指定時 3!，指定時 2! 要減去，G = 6 - 2 = 4。這一項 1 × 6 × 4 = 24。',
            'j = 1：從 2 列選 1 列、2 行選 1 行，共 4 種。F = 2! = 2，G = 2! - 1! = 1，4 × 2 × 1 = 8，j 是奇數，要減去。',
            'j = 2：2 列與 2 行全選再配對，共 2 種。F = 1! = 1，G = 1! - 0! = 0，這一項是 0。總和 24 - 8 + 0 = 16，與範例輸出相同。']
    for j, (F, K, w, t) in enumerate(T):
        ans += t
        if j:
            for q in tb[j - 1]:
                q.set(fill=C.INK3)
        else:
            base()
            for r in m['p']:
                for c in m['q']:
                    b[r, c].style('warm')
            b[4, 1].style('okfill')
            for q in val.values():
                q.set(q.v_, 'pale')
        cells = (j, w, sum(F), sum(K), f'{t:+d}' if t else '0', ans)
        for q, v, c in zip(tb[j], cells, (C.INK, C.O, C.T, C.V, C.R if t < 0 else C.G, C.INK)):
            q.set(text=v, fill=c)
        note(f'j = {j}', f'選法：C(2, {j}) × C(2, {j}) × {j}! = {w}', f'F = {3 - j}! = {sum(F)}', f'G = {3 - j}! - {2 - j}! = {sum(K)}', f'{w} × {sum(F)} × {sum(K)} = {abs(t)}')
        assert F == [factorial(3 - j)] and K == [factorial(3 - j), -factorial(2 - j)]
        if j == 2:
            tb[j][5].set(fill=C.G)
        s.step(caps[j])
    assert ans == 16
    return s
