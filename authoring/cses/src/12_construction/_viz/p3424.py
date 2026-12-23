"""3424 Distinct Sums Grid：第 i 列全部填 i，再交換對稱的兩格，把 2n 個和放到數線上檢查是否重複。"""
from collections import Counter

from viz import C, Scene

N = 5


def _build(n, skip=None, extra=False, upto=None):
    """第 1 列與第 1 行對稱交換 j = 2 … upto（跳過 skip），extra 是偶數時的額外交換。索引從 1 開始。"""
    a = [[i] * (n + 1) for i in range(n + 1)]
    for j in range(2, (upto or n) + 1):
        if j != skip:
            a[1][j], a[j][1] = a[j][1], a[1][j]
    if extra:
        a[n - 1][n], a[n][n - 1] = a[n][n - 1], a[n - 1][n]
    return a


def _sums(a):
    n = len(a) - 1
    return ([sum(a[i][1:]) for i in range(1, n + 1)], [sum(a[i][j] for i in range(1, n + 1)) for j in range(1, n + 1)])


def _solve(n):
    return _build(n, (n + 3) // 2 if n % 2 else n - 1, n % 2 == 0)


def _check():
    for n in range(4, 41):
        a = _solve(n)
        r, c = _sums(a)
        assert len(set(r + c)) == 2 * n
        assert Counter(v for row in a[1:] for v in row[1:]) == {v: n for v in range(1, n + 1)}
        r, c = _sums(_build(n))
        assert len(set(r + c)) < 2 * n            # 全部交換一定有重複
    assert _sums(_solve(5)) == ([12, 9, 13, 20, 21], [8, 16, 17, 15, 19])
    from itertools import combinations
    pool = [3, 4, 5, 7, 8, 9]
    assert [t for t in combinations(pool, 3) if sum(t) == 18] == [(3, 7, 8), (4, 5, 9)]


_check()


def three():
    s = Scene('n = 3 時六個和只能是 3 到 9 去掉 6，分成 3、7、8 與 4、5、9 兩組；和為 3 的那一列全是 1，每一行最多是 1 + 3 + 3 = 7，湊不出 9')
    x0, u = 20, 52
    for k, v in enumerate(range(3, 10)):
        st = 'dim' if v == 6 else 'soft' if v in (3, 7, 8) else 'teal'
        s.cell(x0 + k * u, 42, 44, 40, v, st, fs=19)
    s.label(x0 + 3 * u + 22, 26, '不使用', fs=13, fill=C.MUTED)
    s.label(x0, 112, '3 + 7 + 8 = 18', fs=16, fill=C.V, anchor='start', fw=700, mono=True)
    s.label(x0 + 200, 112, '4 + 5 + 9 = 18', fs=16, fill=C.T, anchor='start', fw=700, mono=True)
    s.label(x0, 146, '一組是列和，另一組是行和', fs=14, fill=C.INK3, anchor='start')
    gx, gy, w = 470, 14, 44
    for i in range(3):
        for j in range(3):
            s.cell(gx + j * (w + 5), gy + i * (w + 5), w, w, 1 if i == 0 else '?', 'on' if i == 0 else 'warm' if j == 1 else 'plain', fs=19)
    s.label(gx + 3 * (w + 5) + 8, gy + 22, '和為 3', fs=15, fill=C.V, anchor='start', fw=700)
    s.label(gx + 71, gy + 168, '每一行最多 1 + 3 + 3 = 7', fs=15, fill=C.O, fw=700)
    return s


class _Grid:
    def __init__(self, s, x, y, n, size=40, gap=4):
        self.n = n
        a = _build(n, upto=1)
        self.c = {(i, j): s.cell(x + (j - 1) * (size + gap), y + (i - 1) * (size + gap), size, size, a[i][j], 'plain', fs=18)
                  for i in range(1, n + 1) for j in range(1, n + 1)}
        w = n * (size + gap)
        for i in range(1, n + 1):
            s.mono(x - 14, y + (i - 1) * (size + gap) + size / 2, i, fs=13, fill=C.MUTED)
            s.mono(x + (i - 1) * (size + gap) + size / 2, y - 12, i, fs=13, fill=C.MUTED)
        self.r = [s.cell(x + w + 14, y + (i - 1) * (size + gap), size + 6, size, '', 'soft', fs=17) for i in range(1, n + 1)]
        self.d = [s.cell(x + (j - 1) * (size + gap), y + w + 14, size, size - 4, '', 'teal', fs=17) for j in range(1, n + 1)]
        s.label(x + w + 14 + size / 2 + 3, y - 12, '列和', fs=13, fill=C.V, fw=600)
        s.label(x - 14, y + w + 14 + size / 2 - 2, '行和', fs=13, fill=C.T, anchor='end', fw=600)
        self.show(a)

    def show(self, a, hot=(), dup=False):
        r, c = _sums(a)
        cnt = Counter(r + c)
        for (i, j), q in self.c.items():
            q.text(a[i][j]).style('warm' if (i, j) in hot else 'pale' if a[i][j] != i else 'plain')
        for q, v in zip(self.r, r):
            q.text(v).style('badfill' if dup and cnt[v] > 1 else 'soft')
        for q, v in zip(self.d, c):
            q.text(v).style('badfill' if dup and cnt[v] > 1 else 'teal')
        return r, c


def build():
    s = Scene('n = 5：第 i 列全部填 i，再逐一交換第 1 列第 j 行與第 j 列第 1 行；全部交換後 17 重複，取消 j = 4 的交換後十個和都不同')
    g = _Grid(s, 50, 24, N)
    X = 370
    head = s.label(X, 34, '', fs=16, fw=700, anchor='start')
    lines = [s.label(X, 74 + k * 34, '', fs=16, anchor='start', fill=(C.T, C.V, C.V, C.T)[k], fw=600) for k in range(4)]
    s.step('第 i 列全部填 i，每個數字恰好出現 5 次。五個列和互不相同，但每一行都恰好包含 1 到 5，五個行和都是 T = 15。')
    prev = _sums(_build(N, upto=1))

    def note(j, now):
        for t, (name, k, i) in zip(lines, ((f'第 {j} 行', 1, j), (f'第 {j} 列', 0, j), ('第 1 列', 0, 1), ('第 1 行', 1, 1))):
            t.set(text=f'{name}：{prev[k][i - 1]} → {now[k][i - 1]}')

    for j in range(2, N + 1):
        a = _build(N, upto=j)
        now = g.show(a, hot=((1, j), (j, 1)))
        head.set(text=f'交換第 1 列第 {j} 行與第 {j} 列第 1 行')
        note(j, now)
        assert now[1][j - 1] == 15 + j - 1 and now[0][j - 1] == (N - 1) * j + 1
        s.step({2: '交換橙色的兩格 1 與 2。它們只是互換位置，每個數字的出現次數不變。四個和跟著改變：第 2 行多 1、第 2 列少 1、第 1 列多 1、第 1 行少 1。',
                3: 'j = 3，交換 1 與 3。第 3 行多 2，變成 T + 2 = 17；第 3 列少 2，變成 13。',
                4: 'j = 4，交換 1 與 4。第 4 行多 3，變成 T + 3 = 18；第 4 列少 3，變成 17。',
                5: 'j = 5，交換 1 與 5。第 2 到第 5 行的和是 16、17、18、19，行和終於互不相同。'}[j])
        prev = now
    now = g.show(a, dup=True)
    head.set(text='全部交換之後', fill=C.R)
    for t in lines:
        t.set(text='')
    lines[0].set(text='第 4 列 = 第 3 行 = 17', fill=C.R)
    s.step('但第 4 列與第 3 行的和都是 17，十個和仍有重複。')
    a = _build(N, skip=4)
    now = g.show(a, hot=((1, 4), (4, 1)), dup=True)
    assert now == ([12, 9, 13, 20, 21], [8, 16, 17, 15, 19]) and a == _solve(5)
    head.set(text='取消 j = 4 的交換', fill=C.G)
    lines[0].set(fill=C.T)
    note(4, now)
    s.step('把 j = 4 的兩格換回來。第 4 列回到 20，第 4 行回到 15，第 1 列與第 1 行也跟著改變。十個和全部不同，這就是程式的輸出。')
    return s


class _Line:
    """數線：列和放在上方，行和放在下方，同一個位置代表相同的值。"""

    def __init__(self, s, x, y, lo, hi, u, n, h=28):
        self.x, self.y, self.lo, self.u, self.h = x, y, lo, u, h
        s.line(x - 10, y, x + (hi - lo + 1) * u + 10, y, stroke=C.LINE2, sw=2)
        self.t = {}
        for v in range(lo, hi + 1):
            s.line(self.at(v), y - 4, self.at(v), y + 4, stroke=C.LINE2, sw=1.6)
            self.t[v] = s.mono(self.at(v), y + 16, v, fs=12 if u < 34 else 13, fill=C.MUTED)
        w = u - 4
        self.r = [s.cell(0, 0, w, h, i, 'soft', fs=15) for i in range(1, n + 1)]
        self.c = [s.cell(0, 0, w, h, i, 'teal', fs=15) for i in range(1, n + 1)]
        s.label(x - 16, y - 12 - h / 2, '列和', fs=14, fill=C.V, anchor='end', fw=600)
        s.label(x - 16, y + 30 + h / 2, '行和', fs=14, fill=C.T, anchor='end', fw=600)

    def at(self, v):
        return self.x + (v - self.lo + 0.5) * self.u

    def place(self, r, c, hot=()):
        cnt = Counter(r + c)
        for boxes, vals, up, name in ((self.r, r, True, 'soft'), (self.c, c, False, 'teal')):
            seen = Counter()
            for i, (b, v) in enumerate(zip(boxes, vals), 1):
                k = seen[v]
                seen[v] += 1
                b.move(self.at(v) - b.w / 2, self.y - 12 - self.h - k * (self.h + 4) if up else self.y + 30 + k * (self.h + 4))
                b.style('badfill' if cnt[v] > 1 else 'warm' if (up, i) in hot else name)
        return cnt


def line():
    s = Scene('n = 5 的十個和放在數線上：全部交換時，列和每隔 4 有一個，行和佔滿連續四格，17 一定重複；不交換 j = 4 之後全部錯開')
    L = _Line(s, 64, 104, 5, 21, 38, N)
    r, c = _sums(_build(N))
    # 等差數列的間隔
    arcs = []
    for a, b in ((9, 13), (13, 17), (17, 21)):
        assert a in r and b in r and b - a == N - 1
        arcs.append(s.arrow(L.at(a) + 4, 58, L.at(b) - 4, 58, stroke=C.V, sw=2, bend=26, head=0, op=0))
        arcs.append(s.mono((L.at(a) + L.at(b)) / 2, 36, f'+{N - 1}', fs=13, fill=C.V, fw=700, op=0))
    br = s.brace(L.at(16) - 17, L.at(19) + 17, 172, '連續 4 個整數', color=C.T, fs=14)
    br.hide()
    L.place(r, c)
    s.step('把全部交換後的十個和放在數線上，方塊內的數字是列或行的編號。上下對齊代表和相同，第 4 列與第 3 行都在 17。')
    for q in arcs:
        q.show()
    br.show()
    s.step('第 2 到第 5 列的和每隔 n - 1 = 4 有一個，第 2 到第 5 行的和是連續 4 個整數。每隔 4 就有一個，必定會落進連續的 4 格，所以全部交換一定會重複。')
    for q in arcs:
        q.hide()
    br.hide()
    r2, c2 = _sums(_build(N, skip=4))
    hot = [(True, 1), (True, 4), (False, 1), (False, 4)]
    L.place(r2, c2, hot)
    s.step('不交換 j = 4，橙色的四個和改變位置：第 4 列移到 20，第 4 行移到 15，第 1 列移到 12，第 1 行移到 8。上下不再對齊，全部錯開。')
    return s


def even():
    n = 6
    s = Scene('n = 6 的十二個和：全部交換時 21 與 26 重複；不交換 j = 5 之後剩下 21 重複；再交換第 5 列第 6 行與第 6 列第 5 行，全部錯開')
    L = _Line(s, 52, 104, 6, 31, 25, n)
    r, c = _sums(_build(n))
    cnt = L.place(r, c)
    assert sorted(v for v in cnt if cnt[v] > 1) == [21, 26]
    s.step('n = 6、T = 21，先全部交換。第 1 列與第 4 列都是 21，第 5 列與第 6 行都是 26，有兩處重複。')
    r, c = _sums(_build(n, skip=5))
    cnt = L.place(r, c, [(True, 1), (True, 5), (False, 1), (False, 5)])
    assert [v for v in cnt if cnt[v] > 1] == [21]
    s.step('改成 j = n - 1 = 5 不交換。第 5 列移到 30，離開 26；第 1 列移到 17，離開 21。但第 5 行回到 21，又與第 4 列重複。')
    r, c = _sums(_solve(n))
    L.place(r, c, [(True, 5), (True, 6), (False, 5), (False, 6)])
    s.step('再交換第 5 列第 6 行的 5 與第 6 列第 5 行的 6。第 5 列與第 6 行各多 1，第 6 列與第 5 行各少 1，第 5 行移到 20，全部錯開。')
    return s
