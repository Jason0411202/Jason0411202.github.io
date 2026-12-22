from viz import *

N = 27


def _steps(n):
    """dp[0..n]：把 i 變成 0 最少需要的步數，與 AC 程式相同。"""
    dp = [0] * (n + 1)
    for i in range(1, n + 1):
        dp[i] = min(dp[i - d] + 1 for d in _digits(i) if d)
    return dp


def _digits(i):
    """由個位開始取出每一位數字。"""
    out = []
    while i:
        out.append(i % 10)
        i //= 10
    return out


DP = _steps(N)
assert DP[N] == 5 and DP[20] == 4 and DP[25] == 5


def _path(i):
    """從 i 走到 0 的一組最佳走法。"""
    out = [i]
    while i:
        i = min((i - d for d in _digits(i) if d), key=lambda j: DP[j])
        out.append(i)
    return out


def first():
    """27 的第一步有兩種選擇，剩下的部分是同樣的問題。"""
    s = Scene('把 27 變成 0：第一步減去 7 到 20，之後最少還要 4 步，共 5 步；第一步減去 2 到 25，之後最少還要 5 步，共 6 步')
    x0, x1 = 84, 578
    at = lambda v: x0 + v * (x1 - x0) / N
    for k, d in enumerate((7, 2)):
        y = 84 + k * 156
        j = N - d
        way = [N] + _path(j)
        rest = len(way) - 2
        assert rest == DP[j]
        best = rest + 1 == DP[N]
        s.label(x0 - 22, y - 30, f'先減 {d}', fs=16, anchor='end', fw=700)
        s.line(x0 - 10, y, x1 + 10, y, stroke=C.LINE2, sw=2)
        for q, (a, b) in enumerate(zip(way, way[1:])):
            color = C.O if q == 0 else C.V
            xa, xb = at(a) - 1, at(b) + 1
            h = 16 + (a - b) * 7
            s.path(f'M{num(xa)} {y - 5} Q{num((xa + xb) / 2)} {num(y - 5 - 2 * h * 0.72)} {num(xb)} {y - 5} m2 -8 l-2 8 l8 -3', stroke=color, sw=2.2, cap='round', join='round').tight = True
            s.mono((xa + xb) / 2, y - 5 - h * 0.72 - 11, f'−{a - b}', fs=15, fill=color, fw=700)
        for v in way:
            s.circle(at(v), y, 4, fill=C.WHITE, stroke=C.INK3, sw=1.8)
            s.mono(at(v), y + 17, v, fs=14, fill=C.INK)
        s.brace(at(0), at(j) - 3, y + 30, f'從 {j} 出發，最少還要 {DP[j]} 步', color=C.V, fs=14, fw=600)
        s.brace(at(j) + 3, at(N), y + 30, '第一步', color=C.O, fs=14, fw=600)
        s.label(x1 + 24, y - 30, f'1 + {rest} = {rest + 1} 步', fs=17, anchor='start', fw=700, fill=C.G if best else C.INK3)
    return s


def run():
    """0 到 27 每列十格，逐格計算最少步數，最後標出路徑。"""
    s = Scene('數字 0 到 27 每列十格，由小到大算出每個數字變成 0 的最少步數；27 減去 7 走到 20、減去 2 走到 25，較少的是 4 步，再加一步得到 5')
    W1, H1, GX, GY = 54, 48, 9, 52
    cell, tag = {}, {}
    for i in range(N + 1):
        x, y = (i % 10) * (W1 + GX), (i // 10) * (H1 + GY)
        cell[i] = s.cell(x, y, W1, H1, '', 'ghost', 20)
        cell[i].t.set(x=W1 / 2 + 3, y=H1 / 2 + 4)      # 讓出左上角給數字本身
        tag[i] = s.mono(x + 13, y + 11, i, fs=12, fill=C.MUTED)
    bottom = 2 * (H1 + GY) + H1
    a_t = s.label(0, bottom + 58, '', fs=16, fw=700, anchor='start')
    b_t = s.label(330, bottom + 58, '', fs=16, fw=700, anchor='start')

    def look(i, style):
        cell[i].style(style)
        tag[i].set(fill=C.WHITE if style in ('on', 'okfill') else C.MUTED)

    def put(i, style='plain'):
        cell[i].text(DP[i])
        look(i, style)

    def hop(i, d, color=C.V, style='soft', below=True, d1=0, d2=0, at=0.5):
        """從 i 走到 i − d 的箭頭：同一列時沿著下方或上方的空隙，否則往上繞到上一列。
        at 是減去的數字標在水平線上的位置，從左端算起的比例。"""
        p, q = cell[i], cell[i - d]
        same = i // 10 == (i - d) // 10
        x1, x2 = p.cx + d1, q.cx + d2
        if same and below:
            y1, ym, y2, k = p.y + H1 + 1, p.y + H1 + 17, q.y + H1 + 3, 1
        elif same:
            y1, ym, y2, k = p.y - 1, p.y - 17, q.y - 3, -1
        else:
            y1, ym, y2, k = p.y - 1, p.y - 17, q.y + H1 + 3, 1
        g = s.g(0, 0)
        g.line_ = g.path(f'M{num(x1)} {num(y1)} V{num(ym)} H{num(x2)} V{num(y2)} M{num(x2 - 5)} {num(y2 + 7 * k)} L{num(x2)} {num(y2)} L{num(x2 + 5)} {num(y2 + 7 * k)}',
                         stroke=color, sw=2.2, cap='round', join='round')
        g.chip = g.cell(min(x1, x2) + abs(x1 - x2) * at - 15, ym - 10, 30, 20, f'−{d}', style, 14, 10)
        return g

    def tone(g, color, style):
        g.line_.set(stroke=color)
        g.chip.style(style)

    def text(d, i):
        return f'減去 {d} 走到 {i - d}：{DP[i - d]} + 1 = {DP[i - d] + 1} 步'

    def settle(upto):
        for i in range(upto):
            look(i, 'plain')

    def compare(i, order):
        """比較 i 的每一種第一步，order 是 (減去的數字, 走下方)，第一項是較好的。"""
        put(i, 'on')
        cell[i].text('?')
        arrows = []
        for d, below in order:
            look(i - d, 'soft')
            arrows.append(hop(i, d, below=below))
        for t, (d, _) in zip((a_t, b_t), order):
            t.set(text=text(d, i), fill=C.V)
        s.phase(1200)
        win = order[0][0]
        assert DP[i] == DP[i - win] + 1 and all(DP[i - d] > DP[i - win] for d, _ in order[1:])
        put(i, 'okfill')
        look(i - win, 'ok')
        tone(arrows[0], C.G, 'ok')
        a_t.set(fill=C.G)
        for g, (d, _) in list(zip(arrows, order))[1:]:
            tone(g, C.FAINT, 'dim')
            look(i - d, 'dim')
            b_t.set(fill=C.MUTED)
        return arrows

    def clear(arrows):
        for g in arrows:
            g.hide()
        a_t.set(text='')
        b_t.set(text='')

    put(0)
    s.step('每一格左上角的小字是數字本身，中間要填入把它變成 0 最少需要的步數。0 已經是 0，填入 0。由小到大逐格計算，最後要算 27。')

    for i in range(1, 10):
        put(i, 'ok')
        s.phase(110)
    g = hop(9, 9, color=C.G, style='ok')
    s.step('1 到 9 只有一位數，減去自己就變成 0，都是 1 步。例如 9 減去 9 走到 0。')
    g.hide()
    settle(10)

    ar = compare(10, [(1, False)])
    s.step('10 的兩個數字是 1 與 0。減去 0 不會變小，不必考慮；減去 1 走到 9，9 還要 1 步，所以 10 需要 1 + 1 = 2 步。')
    clear(ar)
    settle(11)

    for i in range(11, 18):
        put(i, 'plain')
        s.phase(110)
    ar = compare(18, [(8, True), (1, False)])
    s.step('18 有兩種第一步。減去 8 走到 10，還要 2 步；減去 1 走到 17，還要 3 步。取較少的 2 步，加上這一步是 3 步。')
    clear(ar)
    settle(19)
    put(19)
    assert DP[11:20] == [3] * 9
    s.phase(300)

    ar = compare(20, [(2, False)])
    s.step('11 到 19 減去個位數字都走到 10，全部是 3 步。20 只能減去 2，走到 18，18 還要 3 步，所以 20 需要 4 步。')
    clear(ar)
    settle(21)

    ar = compare(21, [(2, False), (1, True)])
    s.step('21 減去 1 走到 20，還要 4 步；減去 2 走到 19，只要再 3 步。所以每一位數字都要試，取最少的那一個。')
    clear(ar)
    settle(22)

    for i in range(22, 27):
        put(i)
        s.phase(160)
    ar = compare(27, [(7, True), (2, False)])
    s.step('最後是 27。減去 7 走到 20，還要 4 步；減去 2 走到 25，還要 5 步。取較少的 4 步，加上這一步，答案是 5 步。')
    clear(ar)

    way = _path(N)
    assert way == [27, 20, 18, 10, 9, 0]
    for i in range(N + 1):
        look(i, 'dim')
    look(N, 'okfill')
    for a, b in zip(way, way[1:]):
        same = a // 10 == b // 10
        hop(a, a - b, color=C.G, style='ok', d1=-9 if same else 0, d2=0 if same else 9, at=0.4 if same else 0.6)
        look(b, 'ok')
        s.phase(480)
    a_t.set(text='27 → 20 → 18 → 10 → 9 → 0，共 5 步', fill=C.G)
    s.step('從 27 出發，每次都走步數較少的那一步，就得到一組最佳走法：27、20、18、10、9、0。每走一步，格子裡的步數正好少 1。')
    return s
