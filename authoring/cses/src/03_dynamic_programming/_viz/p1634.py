from viz import *

X = 11
COINS = [1, 5, 7]
INF = 10 ** 9


def _rows():
    """rows[i][s]：加入前 i 種硬幣之後，湊出金額 s 最少需要的枚數，與 AC 程式相同。"""
    dp = [0] + [INF] * X
    rows = [dp[:]]
    for c in COINS:
        for s in range(c, X + 1):
            dp[s] = min(dp[s], dp[s - c] + 1)
        rows.append(dp[:])
    return rows


ROWS = _rows()
assert ROWS[-1][X] == 3


def _t(v):
    return '∞' if v >= INF else v


def _best(i, s):
    """只用前 i 種硬幣湊出金額 s 的一組最少枚數的硬幣，由大到小排列；湊不出來時回傳 None。"""
    if ROWS[i][s] >= INF:
        return None
    out = []
    while s:
        while ROWS[i - 1][s] == ROWS[i][s]:
            i -= 1
        out.append(COINS[i - 1])
        s -= COINS[i - 1]
    return sorted(out, reverse=True)


assert _best(3, X) == [5, 5, 1] and _best(2, 6) == [5, 1]


def _coins(g, x, y, parts, u, h=44, fs=18):
    """把一種湊法畫成長條，每一段是一枚硬幣，長度等於面額。parts 是 (面額, 樣式) 的清單。"""
    for c, style in parts:
        g.cell(x, y, c * u - 3, h, c, style, fs, 5)
        x += c * u


def greedy():
    """每次拿最大面額與最佳解的比較。"""
    pick, left = [], X
    while left:
        c = max(c for c in COINS if c <= left)
        pick.append(c)
        left -= c
    best = [5, 5, 1]
    assert pick == [7, 1, 1, 1, 1] and sum(best) == X and len(best) == ROWS[-1][X]
    s = Scene('總金額 11 的兩種湊法：每次拿最大的面額是 7、1、1、1、1 共 5 枚，最佳解是 5、5、1 共 3 枚')
    u, h, x0 = 38, 46, 120
    s.label(x0 - 14, h / 2, '每次拿最大的', fs=16, anchor='end', fw=700)
    _coins(s, x0, 0, [(c, 'bad') for c in pick], u, h)
    s.label(x0 + X * u + 18, h / 2, f'{len(pick)} 枚', fs=18, anchor='start', fw=700, fill=C.R)
    s.brace(x0 + 7 * u, x0 + X * u - 3, h + 8, '剩下 4，只能用四枚 1', color=C.R, fs=14)
    y = 104
    s.label(x0 - 14, y + h / 2, '最佳解', fs=16, anchor='end', fw=700)
    _coins(s, x0, y, [(c, 'ok') for c in best], u, h)
    s.label(x0 + X * u + 18, y + h / 2, f'{len(best)} 枚', fs=18, anchor='start', fw=700, fill=C.G)
    s.brace(x0, x0 + X * u - 3, y + h + 8, f'總金額 {X}', color=C.MUTED, fs=14)
    return s


def choice():
    """金額 11，加入面額 5 時的兩種情況。"""
    c, i = 5, 2
    no, rest = ROWS[i - 1][X], ROWS[i][X - c]
    assert no == 11 and rest == 2 and min(no, rest + 1) == ROWS[i][X] == 3
    s = Scene('湊出金額 11，加入面額 5 時的兩種情況：完全不用 5 需要 11 枚面額 1；至少用一枚 5 時，先放一枚 5，剩下的 6 最少需要 2 枚，合計 3 枚')
    u, h, x0 = 36, 46, 128
    s.label(x0 - 14, h / 2, '完全不用 5', fs=16, anchor='end', fw=700)
    _coins(s, x0, 0, [(1, 'soft')] * X, u, h, 16)
    s.label(x0 + X * u + 18, h / 2, f'{no} 枚', fs=17, anchor='start', fw=600)
    y = 82
    s.label(x0 - 14, y + h / 2, '至少用一枚 5', fs=16, anchor='end', fw=700)
    _coins(s, x0, y, [(5, 'soft'), (1, 'soft'), (5, 'warm')], u, h)
    s.label(x0 + X * u + 18, y + h / 2, f'{rest} + 1 = {rest + 1} 枚', fs=17, anchor='start', fw=700, fill=C.G)
    s.brace(x0, x0 + 6 * u - 3, y + h + 8, '剩下 6，最少 2 枚', color=C.V, fs=14, fw=600)
    s.brace(x0 + 6 * u, x0 + X * u - 3, y + h + 8, '先放一枚 5', color=C.O, fs=14, fw=600)
    return s


def _reuse(s, t, i, a, b, coin, color=C.O, style='warm', d1=0, d2=0):
    """從第 i 列第 a 格走到同一列第 b 格的箭頭，沿著格子下方的空隙繞過去，中間是一枚硬幣。
    d1、d2 是起點與終點離格子中心的水平距離。"""
    p, q = t[i, a], t[i, b]
    x1, x2 = p.cx + d1, q.cx + d2
    y1, y2 = p.y + p.h + 1, q.y + q.h + 3
    ym = p.y + p.h + t.gapy / 2
    g = s.g(0, 0)
    g.path(f'M{num(x1)} {num(y1)} V{num(ym)} H{num(x2)} V{num(y2)} M{num(x2 - 5)} {num(y2 + 7)} L{num(x2)} {num(y2)} L{num(x2 + 5)} {num(y2 + 7)}',
           stroke=color, sw=2.2, cap='round', join='round')
    g.cell((x1 + x2) / 2 - 11, ym - 11, 22, 22, coin, style, 14, 11)
    return g


def run():
    """逐列加入硬幣，最後往回走出 5、5、1。"""
    s = Scene('依序加入面額 1、5、7，每一格是湊出該金額最少需要的枚數，來源是正上方與同一列左邊的格子；右下角得到 3，往回走是 5、5、1')
    n = len(COINS)
    t = s.table(0, 0, [[''] * (X + 1) for _ in range(n + 1)], w=43, h=38, gap=7, gapy=36, first=(0, 0), style='ghost', fs=17,
                headfs=14, rows=['還沒有硬幣'] + [f'加入面額 {c}' for c in COINS], cols=list(range(X + 1)))
    s.label(t.x - 10, -4, '金額 s', fs=14, anchor='end', fill=C.MUTED)
    u, h = 25, 26
    x1, x2, ye = t.x, t.right - X * u + 3, t.bottom + 54
    no_t = s.label(x1, ye, '', fs=16, fw=700, fill=C.V, anchor='start')
    yes_t = s.label(x2, ye, '', fs=16, fw=700, fill=C.O, anchor='start')
    y0 = ye + 18

    def put(i, j):
        """填入第 i 列第 j 格：比上一列少的是綠色，放不下這種硬幣的是灰色。"""
        old, new = ROWS[i - 1][j], ROWS[i][j]
        t[i, j].text(_t(new)).style('dim' if j < COINS[i - 1] else 'ok' if new < old else 'plain')

    def detail(i, j):
        """第 i 列第 j 格的兩個來源與實際的湊法，停在算出結果的畫面。"""
        c = COINS[i - 1]
        old, left = ROWS[i - 1][j], ROWS[i][j - c]
        t[i - 1, j].style('soft')
        t[i, j - c].style('warm')
        t[i, j].style('on').text('?')
        out = [t.elbow((i - 1, j), (i, j), sw=2.2), _reuse(s, t, i, j - c, j, c)]
        no_t.set(text=f'不用面額 {c}：' + ('湊不出來' if old >= INF else f'{old} 枚'))
        yes_t.set(text=f'先放一枚 {c}：{left} + 1 = {left + 1} 枚')
        g, no = s.g(0, 0), _best(i - 1, j)
        assert (no is None) == (old >= INF) and (no is None or len(no) == old) and len(_best(i, j - c)) == left
        _coins(g, x1, y0, [(v, 'soft') for v in no or []], u, h, 15)
        _coins(g, x2, y0, [(v, 'plain') for v in _best(i, j - c)] + [(c, 'warm')], u, h, 15)
        out.append(g)
        s.phase(1200)
        assert ROWS[i][j] == min(old, left + 1)
        t[i, j].text(ROWS[i][j]).style('ok' if left + 1 < old else 'plain')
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
        """前面幾列都恢復成一般的樣子。"""
        for r in range(i):
            for j in range(X + 1):
                t[r, j].style('plain')

    def fill(i, lo, hi, ms=110):
        for j in range(lo, hi + 1):
            put(i, j)
            s.phase(ms)

    for j in range(X + 1):
        t[0, j].text(_t(ROWS[0][j])).style('plain')
    s.step('每一列多一種可以使用的硬幣，第 s 格是湊出金額 s 最少需要的枚數。還沒有硬幣時，金額 0 需要 0 枚；其他金額都湊不出來，以 ∞ 表示。')

    fill(1, 0, 0)
    ar = detail(1, 1)
    s.step('加入面額 1，先看金額 1。紫色是不用面額 1，沿用正上方的 ∞；橙色是先放一枚，剩下 0，由同一列第 0 格的 0 枚再加 1 枚，得到 1 枚。')
    clear(1, 1, ar)
    fill(1, 2, X)
    s.step('同一列由左往右計算，每一格都是左邊一格再加 1 枚。只有面額 1 時，金額 s 需要 s 枚。')

    settle(2)
    fill(2, 0, 4)
    ar = detail(2, 5)
    assert ROWS[2][5] == 1
    s.step('加入面額 5：金額不到 5 的灰色格子放不下一枚 5，沿用上一列的值。金額 5 只用面額 1 要五枚，先放一枚 5 只要 0 + 1 = 1 枚，取較少的 1。')
    clear(2, 5, ar)
    fill(2, 6, 10)
    ar = detail(2, 11)
    s.step('由左往右算到金額 11：先放一枚 5，剩下 6。同一列第 6 格的 2 枚是 5 + 1，已經用過一枚 5，再加一枚得到 3 枚，比不用面額 5 的 11 枚少。')
    clear(2, 11, ar)

    settle(3)
    fill(3, 0, 10)
    assert [j for j in range(X + 1) if ROWS[3][j] < ROWS[2][j]] == [7, 8, 9]
    s.step('加入面額 7，先算到金額 10。綠色的金額 7、8、9 放一枚 7 之後枚數變少，其他格子維持上一列的值。')
    ar = detail(3, 11)
    assert ROWS[3][4] + 1 == 5
    t[3, 11].style('okfill')
    s.step('金額 11：先放一枚 7，剩下 4 需要四枚 1，共 5 枚，就是貪心的湊法。不用面額 7 只要 3 枚，所以維持 3，這就是答案。')
    clear(3, 11, ar)

    # 往回走：每次走向得出最小值的那一格
    path, i, j = [], n, X
    while (i, j) != (0, 0):
        c = COINS[i - 1]
        if ROWS[i][j] == ROWS[i - 1][j]:
            path.append(('up', i, j))
            i -= 1
        else:
            path.append(('coin', i, j))
            j -= c
    assert [COINS[i - 1] for k, i, j in path if k == 'coin'] == [5, 5, 1]
    settle(n + 1)
    for r in range(n + 1):
        for q in range(X + 1):
            t[r, q].style('dim')
    t[n, X].style('okfill')
    s.phase(400)
    for kind, i, j in path:
        if kind == 'up':
            x, y1, y2 = t[i, j].cx + 9, t[i, j].y - 1, t[i - 1, j].y + t.h + 3
            s.arrow(x, y1, x, y2, stroke=C.G, sw=2.4)
            t[i - 1, j].style('ok')
        else:
            c = COINS[i - 1]
            _reuse(s, t, i, j, j - c, c, color=C.G, style='okfill', d1=-9, d2=9 if j > c else -9)
            t[i, j - c].style('ok')
        s.phase(520)
    no_t.set(text='拿出 5、5、1，共 3 枚', fill=C.G)
    _coins(s, x1, y0, [(v, 'ok') for v in _best(n, X)], u, h, 15)
    s.step('從右下角往回走，每次走向得出最小值的那一格。往上代表不再用這種硬幣，往左代表拿出一枚。一路拿出 5、5、1，就是 3 枚的湊法。')
    return s


def order():
    """加入面額 5 時，兩種更新方向讀到的值。"""
    c, now = 5, 10
    old = ROWS[1]
    up, down = old[:], old[:]
    for j in range(c, now + 1):
        up[j] = min(up[j], up[j - c] + 1)
    for j in range(X, now - 1, -1):
        down[j] = min(down[j], down[j - c] + 1)
    assert up[now] == 2 and down[now] == 6 and up[:now + 1] == ROWS[2][:now + 1]
    s = Scene('加入面額 5，更新金額 10 時讀取金額 5 的格子：由小到大更新讀到新值 1，得到 2 枚，也就是 5 + 5；由大到小更新讀到舊值 5，得到 6 枚，面額 5 只用了一次')
    for k, (name, a_, ok, note, expr) in enumerate((('s 由小到大', up, True, '新值，已經用過一枚 5', '1 + 1 = 2，也就是 5 + 5'),
                                                   ('s 由大到小', down, False, '舊值，五枚 1', '5 + 1 = 6，也就是五枚 1 加一枚 5'))):
        y = 34 + k * 132
        a = s.arr(104, y, [_t(v) for v in a_], size=40, gap=8, h=38, first=0, style='plain', fs=17)
        s.label(90, y + 19, name, fs=15, anchor='end', fw=600)
        col = C.G if ok else C.R
        for j in range(X + 1):
            if j > now if ok else j < now:
                a[j].style('dim')
        a[now].style('ok' if ok else 'bad')
        a[c].style('warm')
        s.path(f'M{num(a.cx(c))} {y - 3} V{y - 16} H{num(a.cx(now))} V{y - 4} m-4 -7 l4 7 l4 -7', stroke=col, sw=2, cap='round', join='round')
        s.label((a.cx(c) + a.cx(now)) / 2, y - 28, expr, fs=15, fw=700, fill=col)
        s.label(a.cx(c), y + 72, note, fs=14, fill=C.O)
        s.arrow(a.cx(8) if ok else a.cx(11), y + 72, a.cx(11) if ok else a.cx(8), y + 72, stroke=C.MUTED, sw=1.8)
    return s
