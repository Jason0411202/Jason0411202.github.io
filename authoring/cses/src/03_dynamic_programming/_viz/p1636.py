from viz import *

X = 9
COINS = [2, 3, 5]


def _rows():
    """rows[i][s]：加入前 i 種硬幣之後，湊出金額 s 的方法數，與 AC 程式相同。"""
    dp = [1] + [0] * X
    rows = [dp[:]]
    for c in COINS:
        for s in range(c, X + 1):
            dp[s] += dp[s - c]
        rows.append(dp[:])
    return rows


ROWS = _rows()
assert ROWS[-1][X] == 3


def _seqs(x):
    """湊出金額 x 的所有硬幣順序。"""
    if x == 0:
        return [()]
    return [w + (c,) for c in COINS if c <= x for w in _seqs(x - c)]


def _sets(x, i):
    """只用前 i 種硬幣湊出金額 x 的方法，硬幣依加入的順序排列。"""
    if i == 0:
        return [()] if x == 0 else []
    c = COINS[i - 1]
    return [w + (c,) * k for k in range(x // c + 1) for w in _sets(x - k * c, i - 1)]


assert all(len(_sets(x, i)) == ROWS[i][x] for i in range(len(COINS) + 1) for x in range(X + 1))


def _bar(g, x, y, parts, u, h, fs):
    """把一種湊法畫成長條，每一段是一枚硬幣，長度等於面額。parts 是 (面額, 樣式) 的清單。"""
    for c, style in parts:
        g.cell(x, y, c * u - 3, h, c, style, fs, 5)
        x += c * u


def groups():
    """8 種順序依使用的硬幣歸成 3 組，每組只有依輸入順序的一種會被算到。"""
    s = Scene('湊出金額 9 的 8 種順序依使用的硬幣歸成三組：2、2、2、3 有 4 種順序，2、2、5 有 3 種，3、3、3 有 1 種；每組只有面額依輸入順序排列的一種會被算到，合計 3 種')
    u, h, y = 31, 26, 34
    right = X * u
    s.label(right / 2, 8, '硬幣的 8 種順序', fs=14, fill=C.MUTED)
    s.label(right + 30, 8, '使用的硬幣', fs=14, anchor='start', fill=C.MUTED)
    s.label(right + 252, 8, '本題的方法數', fs=14, fill=C.MUTED)
    total = 0
    kinds = {}
    for w in _seqs(X):
        kinds.setdefault(tuple(sorted(w)), []).append(w)
    assert sorted(kinds) == sorted(_sets(X, 3))
    for key in sorted(kinds, key=lambda w: -len(w)):
        ws = sorted(kinds[key])
        assert ws[0] == key          # 依輸入順序排列的一種
        top = y
        for w in ws:
            _bar(s, 0, y, [(c, 'ok' if w == key else 'dim') for c in w], u, h, 16)
            y += h + 6
        s.path(f'M{right + 8} {top + 1} h8 V{y - 7} h-8', stroke=C.LINE2, sw=1.6)
        mid = (top + y - 6) / 2
        s.mono(right + 30, mid, '、'.join(map(str, key)), fs=16, anchor='start', fill=C.INK3)
        s.label(right + 252, mid, f'{len(ws)} 種順序算 1 種' if len(ws) > 1 else '1 種', fs=16, fw=600)
        total += 1
        y += 14
    s.line(right + 180, y - 4, right + 324, y - 4, stroke=C.LINE2, sw=1.6)
    s.label(right + 252, y + 16, f'共 {total} 種', fs=17, fw=700, fill=C.G)
    assert total == ROWS[-1][X] and [len(kinds[k]) for k in ((2, 2, 5), (3, 3, 3), (2, 2, 2, 3))] == [3, 1, 4]
    return s


def _reuse(s, t, i, a, b, coin, color=C.O, style='warm'):
    """從第 i 列第 a 格走到同一列第 b 格的箭頭，沿著格子下方的空隙繞過去，中間是一枚硬幣。"""
    p, q = t[i, a], t[i, b]
    y1, y2 = p.y + p.h + 1, q.y + q.h + 3
    ym = p.y + p.h + t.gapy / 2
    g = s.g(0, 0)
    g.path(f'M{num(p.cx)} {num(y1)} V{num(ym)} H{num(q.cx)} V{num(y2)} M{num(q.cx - 5)} {num(y2 + 7)} L{num(q.cx)} {num(y2)} L{num(q.cx + 5)} {num(y2 + 7)}',
           stroke=color, sw=2.2, cap='round', join='round')
    g.cell((p.cx + q.cx) / 2 - 11, ym - 11, 22, 22, coin, style, 14, 11)
    return g


def run():
    """逐列加入硬幣，表格下方列出目前這一格的每一種湊法。"""
    n = len(COINS)
    s = Scene('依序加入面額 2、3、5，每一格是湊出該金額的方法數，等於正上方與同一列左邊的格子相加；表格下方列出實際的湊法，右下角得到 3')
    t = s.table(0, 0, [[''] * (X + 1) for _ in range(n + 1)], w=48, h=38, gap=8, gapy=36, first=(0, 0), style='ghost', fs=17,
                headfs=14, rows=['還沒有硬幣'] + [f'加入面額 {c}' for c in COINS], cols=list(range(X + 1)))
    s.label(t.x - 10, -4, '金額 s', fs=14, anchor='end', fill=C.MUTED)
    u, h = 28, 26
    x1, x2, ye = t.x, t.right - X * u + 3, t.bottom + 56
    no_t = s.label(x1, ye, '', fs=16, fw=700, fill=C.V, anchor='start')
    yes_t = s.label(x2, ye, '', fs=16, fw=700, fill=C.O, anchor='start')
    y0 = ye + 18

    def put(i, j):
        """填入第 i 列第 j 格：比上一列多的是綠色，放不下這種硬幣的是灰色。"""
        old, new = ROWS[i - 1][j], ROWS[i][j]
        t[i, j].text(new).style('dim' if j < COINS[i - 1] else 'ok' if new > old else 'plain')

    def detail(i, j):
        """第 i 列第 j 格的兩個來源與實際的湊法，停在相加完的畫面。"""
        c = COINS[i - 1]
        old, left = ROWS[i - 1][j], ROWS[i][j - c]
        no, yes = _sets(j, i - 1), [w + (c,) for w in _sets(j - c, i)]
        assert len(no) == old and len(yes) == left and sorted(no + yes) == sorted(_sets(j, i))
        t[i - 1, j].style('soft')
        t[i, j - c].style('warm')
        t[i, j].style('on').text('?')
        out = [t.elbow((i - 1, j), (i, j), sw=2.2), _reuse(s, t, i, j - c, j, c)]
        no_t.set(text=f'不用面額 {c}：{old} 種')
        yes_t.set(text=f'至少用一枚 {c}：{left} 種')
        g = s.g(0, 0)
        for x, ways, new in ((x1, no, False), (x2, yes, True)):
            for k, w in enumerate(ways):
                _bar(g, x, y0 + k * (h + 5), [(v, 'warm' if new and q == len(w) - 1 else 'pale' if not new else 'plain') for q, v in enumerate(w)], u, h, 15)
        out.append(g)
        s.phase(1200)
        t[i, j].text(ROWS[i][j]).style('ok' if left else 'plain')
        return out

    def clear(i, j, items):
        c = COINS[i - 1]
        for a in items:
            a.hide()
        no_t.set(text='')
        yes_t.set(text='')
        t[i - 1, j].style('plain')
        put(i, j - c)

    def settle(i):
        for r in range(i):
            for j in range(X + 1):
                t[r, j].style('plain')

    def fill(i, lo, hi, ms=130):
        for j in range(lo, hi + 1):
            put(i, j)
            s.phase(ms)

    for j in range(X + 1):
        t[0, j].text(ROWS[0][j]).style('plain')
    s.step('每一列多一種可以使用的硬幣，第 s 格是湊出金額 s 的方法數。還沒有硬幣時，只有金額 0 有 1 種方法，就是一枚都不用。')

    fill(1, 0, 1)
    it = detail(1, 2)
    s.step('加入面額 2，先看金額 2。不用面額 2 有正上方的 0 種；至少用一枚時，拿掉一枚之後剩下 0，有同一列第 0 格的 1 種。0 + 1 = 1 種。')
    clear(1, 2, it)
    fill(1, 3, X)
    s.step('由左往右算完這一列。灰色的格子放不下一枚 2，沿用上一列的值；綠色的格子多了新的方法。只用面額 2 時，只有偶數金額湊得出來。')

    settle(2)
    fill(2, 0, 5)
    it = detail(2, 6)
    s.step('加入面額 3，看金額 6。不用面額 3 有 1 種；拿掉一枚 3 之後剩下 3，同一列第 3 格的 1 種本身就用了一枚 3，加回去變成 3 + 3。合計 2 種。')
    clear(2, 6, it)
    fill(2, 7, 8)
    it = detail(2, X)
    s.step('繼續算到金額 9。不用面額 3 有 0 種；拿掉一枚 3 之後剩下 6，就是上一步算出的 2 種，每一種都加回一枚 3。合計 2 種。')
    clear(2, X, it)

    settle(3)
    fill(3, 0, 8)
    it = detail(3, X)
    s.step('加入面額 5，最後看金額 9。不用面額 5 有正上方的 2 種；拿掉一枚 5 之後剩下 4，有同一列第 4 格的 1 種。合計 3 種。')
    it[2].hide()
    ways = _sets(X, 3)
    g = s.g(0, 0)
    assert len(ways) == 3
    for (x, y), w in zip(((x1, y0), (x1, y0 + h + 5), (x2, y0)), ways):
        _bar(g, x, y, [(v, 'ok') for v in w], u, h, 15)
    clear(3, X, it[:2])
    settle(4)
    t[3, X].style('okfill')
    no_t.set(text='湊出 9 的 3 種方法', fill=C.G)
    s.step('右下角的 3 就是答案。每一種湊法的硬幣都依 2、3、5 的順序排列，所以 2+2+5 只出現一次，2+5+2 與 5+2+2 不會另外計入。')
    return s
