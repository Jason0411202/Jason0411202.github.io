from viz import *

X, K = [1, 2, 3, 1, 1], 2


def _lefts(x, k):
    """每個右端點 r 的最小合法左端點，直接依定義檢查。"""
    return [next(l for l in range(r + 1) if len(set(x[l:r + 1])) <= k) for r in range(len(x))]


class _Counter:
    """map 的畫法：每一欄是一種值，下方的格子是值，上方的方塊數是它在視窗內的個數。
    格子是灰色代表這個值不在 map 中。"""

    def __init__(self, s, x, base, keys, w=52, gap=12, h=24):
        self.s, self.x, self.base, self.w, self.gap, self.h = s, x, base, w, gap, h
        self.keys = list(keys)
        self.right = x + len(self.keys) * (w + gap) - gap
        s.line(x - 8, base, self.right + 8, base, stroke=C.LINE2, sw=2)
        self.key = {v: s.cell(self.left(v), base + 7, w, 30, v, 'ghost', fs=17) for v in self.keys}
        self.zero = {v: s.mono(self.left(v) + w / 2, base - 14, '0', fs=17, fw=700, fill=C.R).hide() for v in self.keys}
        self.stack = {v: [] for v in self.keys}

    def left(self, v):
        return self.x + self.keys.index(v) * (self.w + self.gap)

    def slot(self, v, k):
        return self.left(v), self.base - (k + 1) * (self.h + 3)

    def new(self, v, x, y, style='teal'):
        """在 (x, y) 建立一個方塊，之後以 land() 移到自己的欄位。"""
        b = self.s.cell(x, y, self.w, self.h, '', style, fs=14, rx=5)
        self.stack[v].append(b)
        return b

    def land(self, v):
        self.stack[v][-1].move(*self.slot(v, len(self.stack[v]) - 1))

    def fill(self, v, n, style='teal'):
        for k in range(n):
            self.new(v, *self.slot(v, k), style=style)
        self.key[v].style('teal' if n else 'ghost')

    def size(self):
        return sum(1 for q in self.stack.values() if q)


def kinds():
    s = Scene('k = 2 時固定右端點 4，左端點由 4 往左移到 0：種類數依序是 1、1、2、3、3，只增不減，不超過 2 的有三個')
    r, l = len(X) - 1, _lefts(X, K)[-1]
    a = s.arr(96, 34, X, size=48, gap=8, first=0)
    a.pointer(r, 'r = 4', up=False)
    y0, p, h, cw, x1 = 122, 38, 28, 32, a.cx(r) + 62
    seen, prev = [], 0
    for q, i in enumerate(range(r, -1, -1)):
        if X[i] not in seen:
            seen.append(X[i])
        assert len(seen) == len(set(X[i:r + 1])) >= prev
        prev = len(seen)
        ok = prev <= K
        assert ok == (i >= l)
        y = y0 + q * p
        s.label(20, y + h / 2, f'左端點 {i}', fs=15, anchor='start', fill=C.G if ok else C.R, fw=500)
        u, v = a._span(i, r, 0)
        fill, stroke, tx, sw = STYLES['ok' if ok else 'bad']
        s.rect(u, y, v - u, h, fill=fill, stroke=stroke, sw=sw, rx=h / 2)
        for j in range(i, r + 1):
            s.mono(a.cx(j), y + h / 2, X[j], fs=16, fw=700, fill=tx)
        for j, w in enumerate(seen):
            s.cell(x1 + j * (cw + 8), y, cw, h, w, 'teal' if j < K else 'bad', fs=16)
    x2 = x1 + K * (cw + 8) - 4
    s.line(x2, y0 - 12, x2, y0 + 5 * p + 2, stroke=C.O, sw=2, dash='6 5')
    s.mono(x2, y0 - 24, 'k = 2', fs=15, fill=C.O, fw=700)
    s.label(x1 + 14, y0 - 24, '種類', fs=14, fill=C.MUTED)
    xb = x1 + 3 * (cw + 8) + 6
    for a1, b1, t1, t2, c in ((0, r - l, f'合法的有 {r - l + 1} 個', f'r - l + 1 = {r} - {l} + 1', C.G),
                              (r - l + 1, r, '超過 k 種', '', C.R)):
        ya, yb = y0 + a1 * p + 1, y0 + b1 * p + h - 1
        s.path(f'M{num(xb)} {num(ya)} h9 V{num(yb)} h-9', stroke=c, sw=1.8, join='round')
        m = (ya + yb) / 2
        s.label(xb + 20, m - (11 if t2 else 0), t1, fs=16, fill=c, anchor='start', fw=700)
        if t2:
            s.mono(xb + 20, m + 12, t2, fs=14, fill=c, anchor='start', fw=500)
    return s


def zero():
    v, k = [1, 1, 2, 3], 2
    s = Scene('自訂的例子 1 1 2 3，k = 2：加入 3 後有 3 種；移出第一個 1 之後還剩一個 1，仍是 3 種；再移出一個 1，個數歸零並刪除，才變成 2 種')
    titles = ['加入 3 之後', '移出索引 0 的 1', '移出索引 1 的 1']
    want = [3, 3, 2]
    for q in range(3):
        x = 16 + q * 244
        s.label(x + 92, 12, titles[q], fs=16, fw=700)
        a = s.arr(x, 34, v, size=40, gap=8, first=0, style='soft')
        a.style(0, q - 1, 'dim')
        if q:
            a[q - 1].style('bad')
        a.frame(q, 3)
        c = _Counter(s, x + 10, 184, [1, 2, 3], w=46, gap=12)
        for u in (1, 2, 3):
            c.fill(u, v[q:].count(u))
        if not c.stack[1]:
            c.zero[1].show()
            s.label(c.left(1) + 23, 184 - 38, '歸零，刪除', fs=14, fw=500, fill=C.R)
        n = c.size()
        assert n == want[q] == len(set(v[q:]))
        ok = n <= k
        s.label(x + 78, 250, f'{n} 種，' + ('不超過 k' if ok else '超過 k'), fs=16, fw=700, fill=C.G if ok else C.R)
        s.mark(x + 78 + tw(f'{n} 種，' + ('不超過 k' if ok else '超過 k'), 16) / 2 + 16, 250, ok, r=9)
        if q < 2:
            s.arrow(x + 200, 54, x + 228, 54, stroke=C.INK3, sw=2)
    return s


def run():
    n, vals = len(X), sorted(set(X))
    s = Scene('範例 k = 2、陣列 1 2 3 1 1 的滑動視窗：加入後超過 2 種就從左端移出，以各個右端點結尾的合法子陣列有 1、2、2、2、3 個，共 10 個')
    a = s.arr(60, 44, X, size=52, gap=8, first=0, name='x', style='dim')
    pl = a.pointer(0, 'l', color=C.T, dy=2)
    pr = a.pointer(0, 'r', up=False, dy=4).hide()
    f = a.frame(0, 0).hide()
    s.label(60, 178, '以每個 r 結尾的合法子陣列個數', fs=14, fill=C.MUTED, anchor='start')
    cnt = [s.cell(a.cx(i) - 26, 192, 52, 36, '', 'ghost', fs=18) for i in range(n)]
    va = s.var(60, 246, 'ans', 0, w=52, h=36, namew=0, style='idle')
    va.name.set(x=-12, y=18, anchor='end')
    c = _Counter(s, 440, 122, vals)
    s.label(432, 42, 'counter：每種值在視窗內的個數', fs=14, fill=C.MUTED, anchor='start')
    vs = s.var(440, 192, 'size()', 0, w=52, h=36, namew=64, style='idle')
    s.label(440 + 64 + 52 + 14, 210, f'上限 k = {K}', fs=15, fill=C.INK3, anchor='start', fw=500)
    s.step('紫框會是視窗 [l, r]。右邊每一欄是一種值，方塊數是它在視窗內的個數；沒有方塊時，下方的值是灰色，代表不在 `counter` 中。`size()` 是有方塊的欄數，不可以超過 k = 2。')
    want, l, ans = _lefts(X, K), 0, 0
    gone = None  # 上一步移出、暫時以紅色標示的位置與值

    def tidy():
        nonlocal gone
        for q in c.stack.values():
            for b in q:
                b.style('teal')
        for v in vals:
            c.zero[v].hide()
            c.key[v].style('teal' if c.stack[v] else 'ghost')
        if gone is not None:
            a[gone].style('dim')
            gone = None
        for q in cnt:
            if q.st == 'warm':
                q.style('idle')
        va.set(style='idle')
        vs.set(style='idle')

    def count(r):
        nonlocal ans
        got = r - l + 1
        assert l == want[r]
        cnt[r].style('warm').text(got)
        ans += got
        va.set(ans, 'warm')
        return got

    for r, v in enumerate(X):
        # 第一步：加入 x[r]
        tidy()
        a.point(pr, r).show()
        a[r].style('soft')
        a.fit(f, l, r)
        b = c.new(v, a.cx(r) - 26, a.y + 14, 'warm').hide()
        s.phase(420)
        b.show()
        c.land(v)
        s.phase(560)
        c.key[v].style('teal')
        m = c.size()
        assert m == len(set(X[l:r + 1]))
        vs.set(m, 'bad' if m > K else 'ok')
        many = len(c.stack[v])
        if m <= K:
            got = count(r)
            how = f'多了一種，共 {m} 種' if many == 1 else f'值 {v} 本來就在視窗內，仍是 {m} 種'
            s.step(f'r = {r}：加入 {v}，{how}，沒有超過 k，`l` 維持 {l}。以 r 結尾的有 {r} - {l} + 1 = {got} 個，`ans` 變成 {ans}。')
            continue
        s.step(f'r = {r}：加入 {v}，多了一種，`size()` 變成 {m}，超過 k = {K}。這個視窗不合法，必須從左端移出元素。')
        # 第二步：從左端移出，直到不超過 k 種
        for q in c.stack.values():
            for b in q:
                b.style('teal')
        while c.size() > K:
            w = X[l]
            a[l].style('bad')
            c.stack[w][-1].style('bad')
            s.phase(620)
            c.stack[w].pop().hide()
            gone = l
            l += 1
            a.point(pl, l)
            a.fit(f, l, r)
            assert not c.stack[w]
            c.zero[w].show()
            c.key[w].style('ghost')
        vs.set(c.size(), 'ok')
        s.phase(520)
        got = count(r)
        s.step(f'移出索引 {gone} 的 {w}，值 {w} 的個數歸零，從 `counter` 刪除，剩下 {c.size()} 種。`l` 移到 {l}，以 r 結尾的有 {r} - {l} + 1 = {got} 個，`ans` 變成 {ans}。')
    assert ans == 10 == sum(len(set(X[i:j + 1])) <= K for j in range(n) for i in range(j + 1))
    assert [int(q.t.text) for q in cnt] == [1, 2, 2, 2, 3]
    tidy()
    pl.hide()
    pr.hide()
    f.hide()
    a.style(0, n - 1, 'idle')
    for q in cnt:
        q.style('ok')
    va.set(style='ok')
    s.step('5 個右端點都處理完。每個合法的子陣列只在自己的右端點算過一次，答案是 1 + 2 + 2 + 2 + 3 = 10。')
    return s
