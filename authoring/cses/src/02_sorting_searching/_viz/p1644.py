from viz import *

X = [-1, 3, -2, 5, 3, -5, 2, 2]
A, B = 1, 2
P = [sum(X[:i]) for i in range(len(X) + 1)]


class _Peaks:
    """高低不同的點：第 i 個點的高度是 vals[i]，seg[i] 是第 i - 1 點到第 i 點的線段。below 是把數值寫在下方的點。"""

    def __init__(self, s, x0, y0, dx, U, vals, below=()):
        self.x0, self.y0, self.dx, self.U = x0, y0, dx, U
        self.seg = [None] + [s.line(self.x(i - 1), self.y(vals[i - 1]), self.x(i), self.y(vals[i]), stroke=C.LINE2, sw=1.6)
                             for i in range(1, len(vals))]
        self.dot = [s.circle(self.x(i), self.y(v), 8, stroke=C.LINE2, sw=1.6, fill=C.WHITE) for i, v in enumerate(vals)]
        self.txt = [s.mono(self.x(i), self.y(v) + (20 if i in below else -20), v, fs=16, fw=600) for i, v in enumerate(vals)]

    def x(self, i):
        return self.x0 + i * self.dx

    def y(self, v):
        return self.y0 - v * self.U

    def style(self, i, name):
        fill, stroke, tx, sw = STYLES[name]
        self.dot[i].set(fill=fill, stroke=stroke, sw=2 if name in ('soft', 'teal', 'ok', 'bad') else sw)
        self.txt[i].set(fill=stroke if tx == C.WHITE else tx)
        return self


def diff():
    r, l = 5, 3
    s = Scene('前綴和 p_0 到 p_8 畫成高低不同的點，r = 5 時可選的 l 是 3 與 4；p_3 比較低，與 p_5 的高度差是 8，就是中間夾著的 5 與 3 的總和')
    w = [i for i in range(len(P)) if r - B <= i <= r - A]
    assert w == [3, 4] and min(w, key=lambda i: P[i]) == l and P[r] - P[l] == 8 == sum(X[l:r])
    dx, x0, y0, U = 72, 50, 190, 18
    X_ = lambda i: x0 + i * dx
    s.rect(X_(w[0]) - 32, 8, X_(w[-1]) - X_(w[0]) + 64, 250, fill=C.VL, stroke=C.VM, sw=1.4, rx=10)
    s.label((X_(3) + X_(4)) / 2, -8, '可選的 l', fs=16, fill=C.V, fw=700)
    g = _Peaks(s, x0, y0, dx, U, P)
    for i in range(len(P)):
        g.style(i, 'okfill' if i == l else 'teal' if i in w else 'on' if i == r else 'dim' if i > r else 'plain')
        name = {l: f'l = {l}', r: f'r = {r}'}.get(i, i)
        s.mono(X_(i), 240, name, fs=16, fill=C.V if i == r else C.G if i == l else C.MUTED, fw=700 if i in (l, r) else 500)
    for i in range(r + 1, len(P)):
        g.seg[i].hide()
    s.label(X_(0) - 26, 240, '位置', fs=14, fill=C.MUTED, anchor='end')
    # 高度差：兩條虛線標出兩個點的高度
    ex = X_(r) + 34
    s.line(X_(l) + 10, g.y(P[l]), ex + 8, g.y(P[l]), stroke=C.G, sw=1.8, dash='5 4')
    s.line(X_(r) + 10, g.y(P[r]), ex + 8, g.y(P[r]), stroke=C.V, sw=1.8, dash='5 4')
    s.arrow(ex, g.y(P[l]) - 2, ex, g.y(P[r]) + 2, stroke=C.G, sw=2.6)
    s.mono(ex + 14, g.y(P[l]) - 14, f'p{sub(r)} - p{sub(l)} = {P[r] - P[l]}', fs=17, fill=C.G, anchor='start', fw=700)
    # 陣列：第 i 個數夾在位置 i - 1 與位置 i 之間
    y = 280
    s.label(X_(0) - 26, y + 20, '陣列', fs=14, fill=C.MUTED, anchor='end')
    for i, v in enumerate(X, 1):
        s.cell((X_(i - 1) + X_(i)) / 2 - 24, y, 48, 40, v, 'ok' if l < i <= r else 'dim', fs=18)
    s.brace(X_(l) + 12, X_(r) - 12, y + 48, f'r - l = {r - l} 個數，總和 {P[r] - P[l]}', color=C.G, fs=15, fw=600)
    return s


def drop():
    s = Scene('左邊的 u 比右邊的 v 高。視窗由左往右移時，u 一定先離開，所以只要視窗內有 u，就一定也有較低的 v')
    dx, x0 = 62, 60
    X_ = lambda i: x0 + i * dx
    u, v, hu, hv, base, U = 1, 3, 5, 2, 150, 20
    y = lambda h: base - h * U
    for i in range(7):
        s.line(X_(i), base - 4, X_(i), base + 4, stroke=C.LINE2, sw=1.6)
    s.line(X_(0) - 24, base, X_(6) + 24, base, stroke=C.LINE2, sw=2)
    rows = [186 + k * 42 for k in range(4)]
    for k, ry in enumerate(rows):
        assert (k <= u) == (u in range(k, k + 4)) and v in range(k, k + 4)
        s.cell(X_(k) - 24, ry, 3 * dx + 48, 32, '', 'pale', rx=9)
    for i, h, color, name in ((u, hu, C.R, 'u'), (v, hv, C.G, 'v')):
        s.line(X_(i), y(h), X_(i), rows[1 if i == u else 3] + 16, stroke=color, sw=1.6, dash='4 5')
        s.circle(X_(i), y(h), 9, fill=color, stroke=C.WHITE, sw=1.5)
        s.label(X_(i), y(h) - 23, name, fs=21, fill=color, fw=700)
    s.label(X_(u) + 18, y(hu), '比較高', fs=15, fill=C.R, anchor='start', fw=500)
    s.label(X_(v) + 18, y(hv), '比較低', fs=15, fill=C.G, anchor='start', fw=500)
    for k, ry in enumerate(rows):
        for i, color in ((u, C.R), (v, C.G)):
            if k <= i <= k + 3:
                s.circle(X_(i), ry + 16, 7, fill=color, stroke=C.WHITE, sw=1.5)
    tx = X_(6) + 46
    for a, b, t1, t2 in ((0, 1, 'u 與 v 都在視窗內', '最低的點不會是 u'), (2, 3, 'u 已經離開視窗', '不能再選 u')):
        ya, yb = rows[a] + 2, rows[b] + 30
        s.path(f'M{tx - 14} {ya} h8 V{yb} h-8', stroke=C.MUTED, sw=1.4, join='round')
        s.label(tx + 8, (ya + yb) / 2 - 11, t1, fs=15, anchor='start', fw=600)
        s.label(tx + 8, (ya + yb) / 2 + 12, t2, fs=14, anchor='start', fill=C.MUTED)
    s.arrow(X_(0) - 48, rows[0] + 6, X_(0) - 48, rows[3] + 26, stroke=C.V, sw=2)
    m = (rows[0] + rows[3] + 32) / 2
    s.label(X_(0) - 60, m - 10, '視窗', fs=15, fill=C.V, anchor='end', fw=600)
    s.label(X_(0) - 60, m + 11, '右移', fs=15, fill=C.V, anchor='end', fw=600)
    return s


def queue():
    vals, width = [2, 6, 3, 7, 4, 5], 5
    s = Scene('自訂的例子，視窗寬度 5：佇列內的點由左到右越來越高，最左邊的 2 離開視窗之後，下一個 3 就成為最低的點')
    dx, U, y0 = 50, 17, 158
    for q in range(2):
        x0 = 34 + q * 366
        lo, hi = q, q + width - 1
        keep = [i for i in range(lo, hi + 1) if all(vals[j] > vals[i] for j in range(i + 1, hi + 1))]
        assert vals[keep[0]] == min(vals[lo:hi + 1]) and [vals[i] for i in keep] == ([2, 3, 4], [3, 4, 5])[q]
        mid = x0 + (lo + hi) / 2 * dx
        s.label(mid, -14, ('目前的視窗', '視窗右移一格')[q], fs=16, fw=700)
        s.rect(x0 + lo * dx - 22, 4, (hi - lo) * dx + 44, y0 + 4, fill=C.VL, stroke=C.VM, sw=1.4, rx=10)
        g = _Peaks(s, x0, y0, dx, U, vals)
        for e in g.seg[1:]:
            e.hide()
        for a, b in zip(keep, keep[1:]):
            s.line(g.x(a) + 9, g.y(vals[a]), g.x(b) - 9, g.y(vals[b]), stroke=C.T, sw=2, dash='5 4')
        for i in range(len(vals)):
            g.style(i, 'okfill' if i == keep[0] else 'teal' if i in keep else 'ghost' if not lo <= i <= hi else 'dim')
        if q == 0:
            g.dot[5].hide()
            g.txt[5].hide()
        tray = s.tray(mid - 109, 200, 3, w=62, h=38, gap=8)
        for k, i in enumerate(keep):
            s.cell(*tray.slot(k), 62, 38, vals[i], 'okfill' if k == 0 else 'teal', fs=18)
        s.label(tray.x - 10, 226, '佇列', fs=14, fill=C.MUTED, anchor='end')
        s.label(tray.x + 38, 268, '前端', fs=15, fill=C.G, fw=600)
        s.label(tray.x + 178, 268, '尾端', fs=15, fill=C.MUTED)
        if q:
            s.arrow(x0 - 76, 90, x0 - 42, 90, stroke=C.V, sw=2.2)
    return s


def run():
    n = len(X)
    s = Scene('範例 a = 1、b = 2：視窗每次右移一格，單調佇列保存還可能成為最低點的 l，前端就是視窗內最低的點，最大的高度差是 8')
    dx, x0, y0, U = 64, 46, 166, 17
    X_ = lambda i: x0 + i * dx
    band = s.rect(X_(0) - 24, -4, 48, 246, fill=C.VL, stroke=C.VM, sw=1.4, rx=10)
    bt = s.label(X_(0), -18, '視窗', fs=15, fill=C.V, fw=700)
    g = _Peaks(s, x0, y0, dx, U, P, below=(1,))
    for i in range(n + 1):
        s.mono(X_(i), 228, i, fs=15, fill=C.MUTED)
    s.label(X_(0) - 28, 228, '位置', fs=13, fill=C.MUTED, anchor='end')
    pr = s.pointer(X_(1), 242, 'r', fs=17)
    y1 = 306
    tray = s.tray(56, y1, 3, w=84, h=38, gap=8)
    s.label(46, y1 + 26, '佇列', fs=14, fill=C.MUTED, anchor='end')
    s.label(tray.x + 49, y1 - 13, '前端', fs=14, fill=C.MUTED)
    s.label(tray.x + tray.width - 49, y1 - 13, '尾端', fs=14, fill=C.MUTED)
    eq = s.mono(X_(n) + 34, y1 + 2, '', fs=18, anchor='end', fw=600)
    va = s.var(X_(n) + 34 - 98, y1 + 26, 'ans', '', w=56, namew=42, style='idle')
    e1 = s.line(0, 0, 0, 0, stroke=C.G, sw=1.8, dash='5 4')
    e2 = s.line(0, 0, 0, 0, stroke=C.V, sw=1.8, dash='5 4')
    ar = s.arrow(0, 0, 0, 1, stroke=C.G, sw=2.8)
    at = s.mono(0, 0, '', fs=18, fill=C.G, anchor='start', fw=700)
    for e in (band, bt, pr, e1, e2, ar):
        e.hide()
    s.step('每個點的高度是前綴和。實心紫色是右端 r，綠色是可選的 l 之中最低的點，兩者的高度差就是最大的總和。佇列保存還可能成為最低點的 l，紅色代表移除。')
    dq, item, gone, ans, seen = [], {}, [], None, []
    paren = lambda v: f'({v})' if v < 0 else v

    def tidy():
        """清掉上一步的高度差，以及已經移除的候選。"""
        for e in (e1, e2, ar):
            e.hide()
        at.set(text='')
        eq.set(text='')
        va.set(style='idle')
        while gone:
            j = gone.pop()
            item[j].hide()
            g.style(j, 'dim')

    def remove(j):
        g.style(j, 'bad')
        item[j].style('bad')
        s.phase(560)
        item[j].move(y=y1 + 56)
        gone.append(j)
        s.phase(420)

    def measure(r):
        """量出 r 與佇列前端的高度差，回傳說明文字。"""
        nonlocal ans
        l = dq[0]
        g.style(l, 'okfill')
        item[l].style('okfill')
        d, ex, a, b = P[r] - P[l], X_(r) + 24, g.y(P[l]), g.y(P[r])
        e1.set(x1=X_(l) + 9, x2=ex + 6, y1=a, y2=a)
        e2.set(x1=X_(r) + 9, x2=ex + 6, y1=b, y2=b)
        k = 1 if b < a else -1
        ar.to(ex, a - 1.5 * k, ex, b + 1.5 * k)
        at.set(x=ex + 9, y=(a + b) / 2)
        s.phase(30)
        for e in (e1, e2, ar):
            e.show()
        at.set(text=d)
        eq.set(text=f'p{sub(r)} - p{sub(l)} = {d}')
        seen.append((r, l, d))
        cap = f'高度差 {P[r]} - {paren(P[l])} = {d}'
        if ans is None or d > ans:
            first, ans = ans is None, d
            va.set(ans, 'warm')
            return cap + (f'，`ans` 記下 {d}。' if first else f'，`ans` 更新為 {d}。')
        return cap + '，`ans` 不變。'

    for r in range(A, n + 1):
        new, lo = r - A, max(0, r - B)
        tidy()
        for i in range(n + 1):
            if i:
                g.seg[i].show(1 if i <= r else 0)
            if i < lo and i not in dq or i > r:
                g.style(i, 'dim')
        for i in dq:
            g.style(i, 'teal')
            item[i].style('teal')
        g.style(r, 'on')
        pr.move(X_(r)).show()
        band.set(x=X_(lo) - 24, width=(new - lo) * dx + 48).show()
        bt.set(x=(X_(lo) + X_(new)) / 2).show()
        g.style(new, 'soft')
        s.phase(620)
        popped = []
        while dq and P[dq[-1]] >= P[new]:                 # 尾端的點不比新的點低
            popped.append(dq.pop())
            remove(popped[-1])
        kept = dq[-1] if dq else None
        dq.append(new)
        x, y = tray.slot(len(dq) - 1)
        item[new] = s.cell(x + 70, y, 84, 38, f'p{sub(new)} = {P[new]}', 'soft', fs=16).hide()
        s.phase(30)
        item[new].show()
        item[new].move(x)
        s.phase(420)
        assert all(P[a] < P[b] for a, b in zip(dq, dq[1:]))
        old = [i for i in dq if i < r - B]
        assert len(old) <= 1
        head = f'r = {r}：視窗是 {lo} 和 {new}。' if lo < new else ''
        names = '、'.join(f'p_{j}' for j in popped)
        if kept is None and not popped:                   # r = 1
            s.step(f'r = {r}：紫底的視窗是可選的 l。l 不能小於 0，所以目前只有 {new}，放進佇列，前端 p_{new} 就是最低點。' + measure(r))
            continue
        if popped:
            cap = head + f'新的 p_{new} 比{"尾端的" if len(popped) == 1 else ""} {names} {"都" if len(popped) > 1 else ""}低，'
            cap += f'{names} {"依序" if len(popped) > 1 else ""}由尾端移除，再放入 {new}。'
            if kept is not None:
                cap += f'p_{kept} 比 p_{new} 更低，保留。'
            s.step(cap)
            tidy()
            if old:
                remove(dq.pop(0))
                item[dq[0]].move(tray.slot(0)[0])
                s.phase(420)
                s.step(f'前端的 {old[0]} 在視窗的左邊，不能再選，由前端移除。前端換成 p_{dq[0]}。' + measure(r))
            else:
                s.step(f'佇列只剩 {new}，前端 p_{dq[0]} 就是最低點。' + measure(r))
            continue
        cap = head + f'尾端的 p_{kept} 比新的 p_{new} 低，保留，{new} 排在後面。'
        if old:
            remove(dq.pop(0))
            for k, i in enumerate(dq):
                item[i].move(tray.slot(k)[0])
            s.phase(420)
            s.step(cap + f'前端的 {old[0]} 在視窗的左邊，由前端移除。')
            tidy()
            s.step(f'前端換成 p_{dq[0]}，就是目前的最低點。' + measure(r))
        else:
            s.step(cap + f'前端仍是 p_{dq[0]}。' + measure(r))
        assert dq[0] == min(range(lo, new + 1), key=lambda i: P[i])
    assert [t[2] for t in seen] == [-1, 3, 1, 5, 8, -2, 2, 4] and ans == 8
    r, l, d = max(seen, key=lambda t: t[2])
    assert (r, l) == (5, 3)
    tidy()
    for i in range(n + 1):
        g.style(i, 'okfill' if i in (l, r) else 'dim')
        if i:
            g.seg[i].show(1 if i <= r else 0)
    for i in dq:
        item[i].hide()
    band.hide()
    bt.hide()
    pr.move(X_(r))
    dq[:] = [l]
    item[l].style('okfill').move(*tray.slot(0))
    measure(r)
    item[l].hide()
    va.set(style='ok')
    s.step(f'r 處理到 {n} 為止。最大的高度差是 {d}，出現在 r = {r}、l = {l}，對應第 {l + 1}、{r} 個數 {X[l]} 與 {X[r - 1]}，與範例的輸出相同。')
    return s
