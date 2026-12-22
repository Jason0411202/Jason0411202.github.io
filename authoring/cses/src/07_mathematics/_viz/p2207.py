from viz import *

LIMIT = 1222
CASES, OUT = [6, 7, 8], ['first', 'second', 'first']


def _mex(vals):
    m = 0
    while m in vals:
        m += 1
    return m


def _grundy(n):
    """g[i] 是一堆 i 枚的 SG 值，與 AC 程式相同，a 從 1 枚舉到 a < i - a 不成立為止。"""
    g = [0] * (n + 1)
    for i in range(1, n + 1):
        g[i] = _mex({g[a] ^ g[i - a] for a in range(1, i) if a < i - a})
    return g


G = _grundy(LIMIT)


def _coins(p, x, y, n, r=9, step=21, fill=C.VL, stroke=C.V):
    """n 枚硬幣排成一列，(x, y) 是第一枚的圓心。"""
    for j in range(n):
        p.circle(x + j * step, y, r, fill=fill, stroke=stroke, sw=1.8)


def pair():
    s = Scene('3 枚與 3 枚兩堆單獨看都是必勝，合在一起卻是必敗；3 枚與 5 枚單獨看也都是必勝，合在一起仍然必勝')
    for q, (a, b) in enumerate(((3, 3), (3, 5))):
        x = 14 + q * 368
        ga, gb = G[a], G[b]
        assert ga and gb
        s.label(x + 160, 8, f'一堆 {a} 枚，一堆 {b} 枚', fs=15, fw=700)
        wa, wb = (154, 154) if a == b else (128, 180)
        xx = x
        for v, w in ((a, wa), (b, wb)):
            s.rect(xx, 30, w, 46, fill=C.PAPER, stroke=C.LINE2, sw=1.4, rx=9)
            _coins(s, xx + w / 2 - (v - 1) * 14, 53, v, r=11, step=28)
            s.pill(xx + w / 2, 98, '單獨看必勝', 'ok', fs=14, w=96, h=26)
            s.label(xx + w / 2, 130, f'SG 值 {G[v]}', fs=15, fill=C.INK3, fw=600)
            xx += w + 14
        t = ga ^ gb
        s.line(x, 150, x + 322, 150, stroke=C.LINE2, sw=1.6)
        s.label(x, 176, '合在一起', fs=15, anchor='start', fw=600)
        s.mono(x + 142, 176, f'{ga} XOR {gb} = {t}', fs=17, fw=700, fill=C.G if t else C.R)
        s.pill(x + 274, 176, '必勝' if t else '必敗', 'okfill' if t else 'badfill', fs=15, w=96, h=30)
        s.label(x, 212, ['先手分掉一堆，後手照樣分掉另一堆', '先手把 5 分成 2 與 3，留給後手左圖的局面'][q], fs=14, anchor='start', fill=C.INK3)
        if q:
            s.line(x - 23, 0, x - 23, 222, stroke=C.LINE, dash='4 5')
    assert G[2] == 0 and G[3] ^ G[2] ^ G[3] == 0
    return s


def run():
    s = Scene('由 1 枚到 8 枚依序計算 SG 值：列出每一種分法，把兩堆的 SG 值做 XOR，沒有出現的最小值就是這一堆的 SG 值，結果是 0 0 1 0 2 1 0 2')
    n = 8
    x0, y0 = 88, 24
    a = s.arr(x0, y0, [''] * n, size=48, gap=9, first=1, style='ghost', fs=21)
    s.label(x0 - 14, y0 + 24, 'SG 值', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, y0 + 60, '枚數', fs=13, fill=C.MUTED, anchor='end')
    rows, ry, rstep = [], 130, 42
    y1 = ry + 3 * rstep + 6
    pick = s.cells(x0, y1, [0, 1, 2, 3], size=48, gap=9, fs=21)
    help_ = [s.label(x0 - 14, y1 + 24, '候選', fs=14, fill=C.MUTED, anchor='end', op=1),
             s.label(pick[3].x + 66, y1 + 13, '橙格出現過的值劃掉，', fs=14, fill=C.MUTED, anchor='start', op=1),
             s.label(pick[3].x + 66, y1 + 35, '剩下的最小值就是 SG 值', fs=14, fill=C.MUTED, anchor='start', op=1)]
    cut = [s.line(c.x + 9, c.y + 39, c.x + 39, c.y + 9, stroke=C.MUTED, sw=2.4, cap='round', op=1).hide() for c in pick]

    def split(k, p, q):
        """第 k 種分法：左邊 p 枚，右邊 q 枚。"""
        y = ry + k * rstep
        g = s.g(0, 0, op=1)
        g.label(x0 - 14, y, f'{p} 與 {q}', fs=15, anchor='end', fw=600)
        _coins(g, x0 + 10, y, p)
        _coins(g, x0 + 10 + p * 21 + 20, y, q, fill=C.TL, stroke=C.T)
        return g, y

    bad, y = split(0, 1, 1)
    bad.g(0, 0).mark(x0 + 90, y, False, r=10)
    bad.label(x0 + 110, y, '兩堆數量相同，不能這樣分', fs=15, anchor='start', fill=C.R)
    for i in (1, 2):
        a[i].text(0).style('okfill')
    s.step('上排每一格是一堆的枚數，格子裡要填 SG 值，綠色是剛確定的值。紫色與青色是分出來的兩堆。1 枚無法再分，2 枚只能分成數量相同的兩堆，不合法，所以 SG 值都是 0。')
    g = [0, 0, 0]
    rows = [bad]
    for i in range(3, n + 1):
        for r in rows:
            r.hide()
        for c, l in zip(pick, cut):
            c.style('idle')
            l.hide()
        for j in range(1, i):
            a[j].style('idle')
        a[i].text('?').style('on')
        s.phase(420)
        rows, vals, ways = [], [], []
        for k, p in enumerate(v for v in range(1, i) if v < i - v):
            q = i - p
            r, y = split(k, p, q)
            r.hide()
            s.phase(30)
            r.show()
            a[p].style('soft')
            a[q].style('teal')
            s.phase(620)
            v = g[p] ^ g[q]
            t = r.g(0, 0, op=1)
            t.mono(330, y, g[p], fs=18, fw=700, fill=C.V)
            t.mono(365, y, 'XOR', fs=16, fill=C.MUTED)
            t.mono(400, y, g[q], fs=18, fw=700, fill=C.T)
            t.mono(426, y, '=', fs=16, fill=C.MUTED)
            t.cell(444, y - 17, 40, 34, v, 'warm', 18)
            t.hide()
            s.phase(30)
            t.show()
            s.phase(420)
            pick[v].style('dim')
            cut[v].show()
            s.phase(420)
            a[p].style('idle')
            a[q].style('idle')
            rows.append(r)
            vals.append(v)
            ways.append((p, q))
        m = _mex(vals)
        assert m == G[i] <= 3 and max(vals) <= 3
        g.append(m)
        pick[m].style('okfill')
        fly = s.cell(pick[m].x, pick[m].y, 48, 48, m, 'okfill', 21).hide()
        s.phase(320)
        fly.show()
        s.phase(30)
        fly.move(a[i].x, a[i].y)
        s.phase(620)
        a[i].text(m).style('okfill')
        fly.hide()
        gone = '、'.join(str(v) for v in sorted(set(vals)))
        if i == 3:
            cap = '3 枚：只能分成 1 與 2，兩堆的 SG 值都是 0，0 XOR 0 = 0。把 0 劃掉，剩下的最小值是 1。'
        elif i == 4:
            cap = '4 枚：只能分成 1 與 3，因為 2 與 2 數量相同。0 XOR 1 = 1，把 1 劃掉，剩下的最小值是 0。'
        elif i == 5:
            cap = f'5 枚：有兩種分法，XOR 分別是 {"、".join(map(str, vals))}。把 {gone} 劃掉，剩下的最小值是 {m}。'
        else:
            cap = f'{i} 枚：{len(ways)} 種分法的 XOR 依序是 {"、".join(map(str, vals))}。' + \
                  (f'0 沒有被劃掉，SG 值是 0，後手必勝。' if m == 0 else f'把 {gone} 劃掉，剩下的最小值是 {m}，不是 0，先手必勝。')
        s.step(cap)
    assert g[1:] == G[1:n + 1] == [0, 0, 1, 0, 2, 1, 0, 2]
    assert [('first' if g[v] else 'second') for v in CASES] == OUT
    for r in rows:
        r.hide()
    for c, l in zip(pick, cut):
        c.style('idle').hide()
        l.hide()
    for h in help_:
        h.hide()
    for j in range(1, n + 1):
        a[j].style('idle')
    for v in CASES:
        a[v].style('okfill' if g[v] else 'badfill')
        y = ry + (v - CASES[0]) * rstep
        s.label(x0 + 24, y, f'{v} 枚：SG 值 {g[v]}', fs=16, anchor='start', fw=600)
        s.pill(x0 + 236, y, '先手必勝' if g[v] else '後手必勝', 'ok' if g[v] else 'bad', fs=15, w=104, h=28)
        s.mono(x0 + 314, y, OUT[v - CASES[0]], fs=17, anchor='start', fw=700, fill=C.G if g[v] else C.R)
    s.step('範例的三筆測資是 6、7、8 枚，SG 值是 1、0、2。只有 7 枚是 0，由後手獲勝，輸出 `second`；另外兩筆輸出 `first`。')
    return s


def zeros():
    z = [n for n in range(1, LIMIT + 1) if G[n] == 0]
    assert len(z) == 41 and z[-1] == LIMIT and z[-2] == 932  # 1223 到 10^6 沒有 0，已另以離線程式確認
    s = Scene('1 到 1222 之間 SG 值為 0 的枚數共有 41 個，最大的是 1222；1223 到 10 的 6 次方之間完全沒有，都是先手必勝')
    ax = s.axis(40, 684, 96, 1, LIMIT, ticks=[1, 270, 566, 923, LIMIT], fs=15)
    for n in z:
        s.line(ax.at(n), 46, ax.at(n), 90, stroke=C.R, sw=2 if n < LIMIT else 3)
    groups = [(1, 53), (270, 392), (566, 685), (923, 932), (1222, 1222)]
    size = [sum(lo <= n <= hi for n in z) for lo, hi in groups]
    assert sum(size) == 41
    for (lo, hi), c in zip(groups, size):
        m = (ax.at(lo) + ax.at(hi)) / 2
        s.label(m if hi < LIMIT else m - 6, 30, f'{c} 個', fs=15, fill=C.R, fw=600)
    s.label(28, 4, '紅線是 SG 值為 0 的枚數，也就是後手必勝，共 41 個', fs=15, anchor='start', fill=C.INK3)
    # 題目的整個範圍
    y = 184
    total = 10 ** 6
    X = lambda v: 28 + v / total * 668
    s.path(f'M28 122 L28 {y} L{num(X(LIMIT) + 1.4)} {y} L696 122', fill=C.RL, stroke='none', sw=0, op=0.55)
    s.rect(28, y, 668, 40, fill=C.GL, stroke=C.G, sw=1.6)
    s.rect(28, y, X(LIMIT) - 28 + 1.4, 40, fill=C.R, stroke='none', sw=0)
    s.label(362, y + 20, '1223 以後沒有任何 0，全部是先手必勝', fs=16, fill=C.G, fw=700)
    s.label(28, y + 58, '最左邊的紅線代表 1 到 1222', fs=15, anchor='start', fill=C.R, fw=600)
    s.mono(696, y + 58, '10⁶', fs=16, anchor='end', fill=C.MUTED)
    return s
