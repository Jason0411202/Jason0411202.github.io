from itertools import combinations

from viz import *

X = [2, 1, 3]
Y = [20, 50, 20, 90, 50, 70]  # 自訂的例子


def _solve(xs):
    """dp、排名對應的數值，以及處理每個元素之前各排名的累計。"""
    vals = sorted(set(xs))
    acc, dp, log = [0] * (len(vals) + 1), [], []
    for x in xs:
        r = vals.index(x) + 1
        log.append((r, acc[1:]))
        dp.append(sum(acc[1:r]) + 1)
        acc[r] += dp[-1]
    subs = [c for k in range(1, len(xs) + 1) for c in combinations(range(len(xs)), k)
            if all(xs[a] < xs[b] for a, b in zip(c, c[1:]))]
    assert dp == [sum(c[-1] == i for c in subs) for i in range(len(xs))]
    return dp, vals, log, acc[1:], subs


DPX, VX, LOGX, ENDX, SUBX = _solve(X)
DPY, VY, LOGY, ENDY, SUBY = _solve(Y)
assert DPX == [1, 1, 3] and sum(DPX) == 5 and DPY == [1, 2, 1, 5, 3, 8] and sum(DPY) == 20


def groups():
    """範例的 5 個遞增子序列依最後一個元素分組。"""
    s = Scene('範例 2 1 3 的 5 個遞增子序列依最後一個元素分成三組：以 2 結尾的 1 個、以 1 結尾的 1 個、以 3 結尾的 3 個，其中兩個是把 3 接在 2 或 1 的後面')
    size, gap, dx, dy = 40, 6, 184, 58
    for e in range(3):
        x0 = e * dx
        s.label(x0 + 66, 0, f'以 {X[e]} 結尾', fs=16, fw=700)
        rows = sorted((c for c in SUBX if c[-1] == e), key=lambda c: (len(c), c))
        assert len(rows) == DPX[e]
        for q, c in enumerate(rows):
            y = 18 + q * dy
            for i, v in enumerate(X):
                s.cell(x0 + i * (size + gap), y, size, size, v, 'okfill' if i == e else 'ok' if i in c else 'dim', fs=18)
            if len(rows) > 1:
                text = f'只有 {X[e]}' if len(c) == 1 else f'接在以 {X[c[-2]]} 結尾的後面'
                s.label(x0 + 132 + 14, y + size / 2, text, fs=15, fill=C.INK3, anchor='start')
        s.mono(x0 + 66, 18 + 3 * dy + 10, f'dp[{e + 1}] = {DPX[e]}', fs=17, fw=700, fill=C.G)
    for k in (1, 2):
        s.line(k * dx - 26, -8, k * dx - 26, 18 + 3 * dy + 20, stroke=C.LINE, dash='4 5')
    return s


def split():
    """依位置排列時要加的散在各處，依數值排列之後集中在最前面。"""
    i = 5
    r, before = LOGY[i]
    x = Y[i]
    s = Scene('數值 70 的元素之前有 20、50、20、90、50，比 70 小的四個 dp 是 1、2、1、3；改放到依數值排列的格子之後，這四個 dp 集中在排名 1 與 2，總和是 2 + 5 = 7')
    w, gap, x0, base = 50, 24, 60, 116
    b = s.bars(x0, base, Y, unit=1.08, w=w, gap=gap, fs=16, index=False)
    y = base - x * 1.08
    s.label(x0 - 16, base - 90, '依位置排列', fs=15, fw=700, anchor='end')
    for k, v in enumerate(Y, 1):
        less = v < x
        name = 'soft' if k == i + 1 else 'ok' if less else 'dim'
        b[k].style(name)
        b[k].t.set(y=base - 11, fill=STYLES[name][2])
    s.line(x0 - 10, y, b.right + 18, y, stroke=C.V, sw=2.2, dash='7 5')
    s.mono(b.right + 24, y, f'x = {x}', fs=16, fw=700, fill=C.V, anchor='start')
    yd, h = base + 10, 32
    s.mono(x0 - 16, yd + h / 2, 'dp', fs=16, fill=C.MUTED, anchor='end')
    cw, cg, yr = 84, 16, base + 104
    rx = lambda q: x0 + 28 + (q - 1) * (cw + cg)
    for k, v in enumerate(Y, 1):
        less, q = v < x, VY.index(v) + 1
        name = 'soft' if k == i + 1 else 'ok' if less else 'dim'
        s.cell(b[k].x, yd, w, h, '?' if k == i + 1 else DPY[k - 1], name, fs=17)
        if k <= i:
            off = {(1, 1): -20, (3, 1): 20, (2, 2): -20, (5, 2): 20}.get((k, q), 0)
            s.arrow(b.cx(k), yd + h + 3, rx(q) + cw / 2 + off, yr - 5, stroke=C.G if less else C.LINE2, sw=2)
    s.label(x0 - 16, yr + 20, '依數值排列', fs=15, fw=700, anchor='end')
    for q, v in enumerate(VY, 1):
        c = s.cell(rx(q), yr, cw, 40, before[q - 1], 'ok' if q < r else 'soft' if q == r else 'dim', fs=19)
        s.mono(c.cx, yr + 55, v, fs=15, fill=C.INK3)
        s.mono(c.cx, yr + 77, q, fs=15, fill=C.MUTED)
    s.label(x0 - 16, yr + 55, '數值', fs=14, fill=C.INK3, anchor='end')
    s.label(x0 - 16, yr + 77, '排名', fs=14, fill=C.MUTED, anchor='end')
    part = before[:r - 1]
    assert sum(part) + 1 == DPY[i] == 8 and sum(d for v, d in zip(Y[:i], DPY) if v < x) == sum(part)
    s.brace(rx(1), rx(r - 1) + cw, yr + 92, f'比 {x} 小的總和：{" + ".join(map(str, part))} = {sum(part)}', fs=15, color=C.G, fw=600)
    s.label(rx(4) + cw + 20, yr + 20, f'dp = {sum(part)} + 1 = {DPY[i]}', fs=17, fw=700, fill=C.V, anchor='start')
    return s


class _Play:
    """上方是陣列與 dp，下方是依排名排列的累計。"""

    def __init__(self, s, xs, cw):
        self.s, self.xs = s, xs
        self.dp, self.vals, self.log, self.end, _ = _solve(xs)
        n, k = len(xs), len(self.vals)
        size, gap = 50, 10
        w1, w2 = n * (size + gap) - gap, k * (cw + 10) - 10
        x1, x2 = 90 + max(0, (w2 - w1) / 2), 90 + max(0, (w1 - w2) / 2)
        self.a = s.arr(x1, 0, xs, size=size, gap=gap, h=40, fs=18, style='plain', index=False)
        self.d = s.arr(x1, 48, [''] * n, size=size, gap=gap, h=40, fs=18, style='ghost', index=False)
        left = 78
        s.label(left, 20, '數值 x', fs=15, fill=C.INK3, anchor='end')
        s.mono(left, 68, 'dp', fs=16, fill=C.INK3, anchor='end')
        y = 150
        self.ptr = s.pointer(x2 + cw / 2, y - 5, 'x', up=False, fs=15).hide()
        self.c = s.arr(x2, y, [0] * k, size=cw, gap=10, h=44, fs=19, style='plain', index=False)
        s.label(left, y + 22, '累計', fs=15, fill=C.INK3, anchor='end')
        for q, v in enumerate(self.vals, 1):
            s.mono(self.c.cx(q), y + 60, v, fs=15, fill=C.INK3)
            s.mono(self.c.cx(q), y + 82, q, fs=15, fill=C.MUTED)
        s.label(left, y + 60, '數值', fs=14, fill=C.INK3, anchor='end')
        s.label(left, y + 82, '排名', fs=14, fill=C.MUTED, anchor='end')
        self.f = self.c.frame(1, 1, color=C.G, pad=5).hide()
        self.sum = s.label(90, y + 114, '', fs=17, fw=600, fill=C.G, anchor='start')
        self.leg = s.g(0, 0, op=1)
        self.leg.legend(90, y + 146, [('soft', '目前的元素'), ('ok', '比較小的數值'), ('warm', '加入 dp 的格子')], fs=14)
        self.plus = [s.mono(self.c.cx(q) + cw / 2 - 5, y + 9, '', fs=13, fw=700, fill=C.O, anchor='end') for q in range(1, k + 1)]

    def clear(self, i):
        """離開第 i 個元素。"""
        self.f.hide()
        self.sum.set(text='')
        self.ptr.hide()
        for t in self.plus:
            t.set(text='')
        for c in self.c:
            c.style('plain')
        if i:
            self.a[i].style('dim')
            self.d[i].style('ok')

    def query(self, i):
        """求出第 i 個元素的 dp。"""
        r, acc = self.log[i - 1]
        self.a[i].style('soft')
        self.c.point(self.ptr, r).show()
        self.ptr.t.set(text=f'x = {self.xs[i - 1]}')
        self.c[r].style('soft')
        self.s.phase(650)
        for q in range(1, r):
            self.c[q].style('ok')
        self.c.fit(self.f, 1, r - 1)
        part = acc[:r - 1]
        total = sum(part)
        assert total + 1 == self.dp[i - 1]
        text = '沒有更小的數值' if r == 1 else f'排名 1 到 {r - 1} 的總和：' * (r > 2) + f'排名 1 的總和：' * (r == 2) + (' + '.join(map(str, part)) + ' = ') * (r > 2) + str(total)
        self.sum.set(text=text + f'，dp = {total} + 1 = {total + 1}')
        self.s.phase(750)
        self.d[i].text(self.dp[i - 1]).style('okfill')

    def add(self, i):
        """把 dp 加到自己的排名。"""
        r, acc = self.log[i - 1]
        v = self.dp[i - 1]
        self.c[r].style('warm').text(acc[r - 1] + v)
        self.plus[r - 1].set(text=f'+{v}')


def run():
    s = Scene('範例 2 1 3 逐一處理：先加總排名比自己小的累計再加 1，得到 dp 為 1、1、3，再把 dp 加到自己的排名，總和是 5')
    p = _Play(s, X, 84)
    s.step('上方是陣列，`dp` 要填入以這個元素結尾的遞增子序列個數。下方依數值由小到大排列，每格累計這個數值目前所有的 `dp`，一開始都是 0。')
    q = {
        1: '第 1 個元素是 2，排名 2（紫色）。綠框是比 2 小的數值，累計是 0，代表前面沒有可以接的子序列。`dp` 只有單獨的 1 個。',
        2: '第 2 個元素是 1，排名 1，沒有更小的數值，`dp` 是 1。排名 2 的累計雖然是 1，但是數值 2 比 1 大，不能計入。',
        3: '第 3 個元素是 3，排名 3。比 3 小的數值累計是 1 + 1 = 2，再加上單獨的 1 個，`dp` 是 3。',
    }
    a = {
        1: '把 `dp` = 1 加到排名 2 的格子（橙色）。之後遇到比 2 大的元素，就會計入這 1 個。',
        2: '把 `dp` = 1 加到排名 1 的格子。',
        3: '把 `dp` = 3 加到排名 3 的格子。陣列處理完畢。',
    }
    for i in range(1, len(X) + 1):
        p.clear(i - 1)
        p.query(i)
        s.step(q[i])
        p.add(i)
        s.step(a[i])
    p.clear(len(X))
    assert [int(c.t.text) for c in p.c] == ENDX
    p.leg.hide()
    for c in p.d:
        c.style('okfill')
    p.sum.set(text='1 + 1 + 3 = 5')
    s.step('每個遞增子序列都有唯一的最後一個元素，恰好被計算一次。把三個 `dp` 相加，1 + 1 + 3 = 5，與範例的答案相同。')
    return s


def more():
    s = Scene('自訂的陣列 20 50 20 90 50 70 逐一處理：相同的數值與較大的數值都不在綠框內，dp 依序是 1、2、1、5、3、8，總和是 20')
    p = _Play(s, Y, 84)
    s.step('陣列有 6 個元素，相異的數值只有 4 種，由小到大的排名是 1 到 4。接下來每一步，綠框是比目前元素小的數值，橙色是加入 `dp` 的格子。')
    caps = {
        1: 'x = 20，排名 1，沒有更小的數值，`dp` = 1。排名 1 的累計由 0 變成 1。',
        2: 'x = 50，排名 2。綠框內是數值 20 的累計 1，所以 `dp` = 1 + 1 = 2，也就是 50 自己，以及 20 後面接 50。',
        3: '又是 20，排名 1。排名 1 的累計 1 來自相同的數值，不能接在後面，所以不在綠框內，`dp` = 1。兩個 20 的 `dp` 累計成 2。',
        4: 'x = 90，排名 4，比前面所有數值都大。綠框內是 2 + 2 + 0 = 4，`dp` = 5。70 尚未出現，累計是 0，不影響結果。',
        5: '又是 50，排名 2。綠框只有數值 20 的累計 2，相同的 50 與較大的 90 都不計入，`dp` = 3。排名 2 的累計由 2 變成 5。',
        6: 'x = 70，排名 3。綠框內是 2 + 5 = 7，90 在綠框外，`dp` = 8。',
    }
    for i in range(1, len(Y) + 1):
        p.clear(i - 1)
        p.query(i)
        s.phase(700)
        p.add(i)
        s.step(caps[i])
    p.clear(len(Y))
    assert [int(c.t.text) for c in p.c] == ENDY
    p.leg.hide()
    for c in p.d:
        c.style('okfill')
    p.sum.set(text=' + '.join(map(str, DPY)) + f' = {sum(DPY)}')
    s.step('全部處理完畢，6 個 `dp` 的總和是 20，這個陣列共有 20 個遞增子序列。')
    return s
