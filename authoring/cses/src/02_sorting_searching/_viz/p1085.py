from viz import *

X, K = [2, 4, 7, 3, 5], 3


def _greedy(x, limit):
    """AC 程式的 check：由左到右裝，裝不下就另開一段。"""
    seg = [[]]
    for v in x:
        if sum(seg[-1]) + v > limit:
            seg.append([])
        seg[-1].append(v)
    assert all(0 < sum(t) <= limit for t in seg) and [v for t in seg for v in t] == x
    return seg


class _Bins:
    """一排容器，方塊的高度是數值，由下往上疊，橙色虛線是高度上限。"""

    def __init__(self, s, x0, base, U, w=86, gap=30):
        self.s, self.x0, self.base, self.U, self.w, self.gap = s, x0, base, U, w, gap
        self.wall, self.name, self.total = [], [], []

    def x(self, k):
        return self.x0 + k * (self.w + self.gap)

    def open(self, k, limit, text='', fs=15):
        x, h, b = self.x(k), limit * self.U, self.base
        self.wall.append(self.s.path(f'M{num(x - 5)} {num(b - h)} V{num(b + 5)} H{num(x + self.w + 5)} V{num(b - h)}',
                                     stroke=C.INK3, sw=2.4, join='round'))
        self.name.append(self.s.label(x + self.w / 2, b + 24, text or f'第 {k + 1} 段', fs=fs, fill=C.MUTED, fw=500))
        self.total.append(self.s.label(x + self.w / 2, b + 47, '', fs=fs + 1, fw=700))
        return self

    def block(self, k, below, v, style='teal', fs=18):
        """第 k 個容器裡，底下已經有 below 時的方塊 v。"""
        return self.s.cell(self.x(k), self.base - (below + v) * self.U, self.w, v * self.U, v, style, fs=fs, rx=3)

    def limit(self, v, n, text):
        y = self.base - v * self.U
        g = self.s.g(0, y)
        g.line(self.x0 - 16, 0, self.x(n - 1) + self.w + 16, 0, stroke=C.O, sw=2.4, dash='7 5')
        g.t = g.label(self.x(n - 1) + self.w + 24, 0, text, fs=16, fill=C.O, anchor='start', fw=700)
        return g


def pack():
    S = 8
    seg = _greedy(X, S)
    assert seg == [[2, 4], [7], [3, 5]] and len(seg) <= K
    s = Scene('上限 8 的貪心判定：2 與 4 裝進第 1 段，7 放不下而換到第 2 段，3 放不下而換到第 3 段，3 與 5 恰好裝滿，共用 3 段')
    b = _Bins(s, 96, 262, 13)
    s.label(80, 21, '陣列', fs=15, fill=C.MUTED, anchor='end')
    top = s.cells(96, 0, X, size=44, gap=10, fs=18)
    b.limit(S, K, f'上限 S = {S}')
    b.open(0, S)
    s.step(f'判定上限 S = {S} 夠不夠用。每一段是一個容器，方塊的高度就是數值，疊起來不能超過橙色虛線。紫色是正在放的數，紅色代表裝不下，要換下一個容器。')
    k, now, blocks = 0, 0, []
    for i, v in enumerate(X):
        if i:
            top[i - 1].style('dim')
            blocks[-1].style('teal')
        top[i].style('on')
        c = s.cell(top[i].x, 0, 44, 44, v, 'soft', fs=18, rx=3).hide()
        s.phase(30)
        c.show()
        c.resize(b.w, v * b.U).move(b.x(k), b.base - (now + v) * b.U)
        blocks.append(c)
        s.phase(620)
        if now + v > S:
            c.style('bad')
            b.total[k].set(text=f'{now} + {v} = {now + v}', fill=C.R)
            s.step(f'把 {v} 疊上去，第 {k + 1} 段的總和會是 {now} + {v} = {now + v}，超出橙色虛線，裝不下。')
            b.total[k].set(text=f'總和 {now}', fill=C.INK)
            k, now = k + 1, 0
            b.open(k, S)
            s.phase(420)
            c.style('soft').move(b.x(k), b.base - v * b.U)
            now = v
            b.total[k].set(text=f'總和 {now}')
            s.step(f'換到第 {k + 1} 個容器，{v} 放在最底下。第 {k} 段到此為止，之後不會再放進任何數字。')
        else:
            old, now = now, now + v
            b.total[k].set(text=f'總和 {now}')
            if old == 0:
                s.step(f'把 {v} 放進第 {k + 1} 個容器，總和 {now}，沒有超過虛線。')
            else:
                s.step(f'把 {v} 疊上去，總和 {old} + {v} = {now}，{"恰好碰到虛線，沒有超過，裝得下" if now == S else "沒有超過虛線，裝得下"}。')
    top[-1].style('dim')
    for c in blocks:
        c.style('ok')
    assert k + 1 == len(seg) == 3
    s.pill(b.x(K - 1) + b.w + 24, 215, f'{k + 1} 段 ≤ k = {K}', 'okfill', fs=16, h=32, anchor='start')
    s.step(f'所有數字都裝完，用了 {k + 1} 個容器，也就是 {k + 1} 段，沒有超過 k = {K}，所以上限 {S} 可行。')
    return s


Y, SY = [3, 4, 2, 5, 1, 3, 6, 2], 10
GREEDY, OTHER = _greedy(Y, SY), [[3, 4], [2, 5, 1], [3, 6], [2]]


def _ends(seg):
    out, e = [], 0
    for t in seg:
        e += len(t)
        out.append(e)
    return out


def _strip(s, x0, y, dx, seg, style, first=0, h=46):
    """把每一段畫成一個連續的長條，數字對齊同一組直行。"""
    i = first
    for t in seg:
        s.cell(x0 + i * dx + 3, y, len(t) * dx - 6, h, '', style, rx=8)
        for v in t:
            tx = STYLES[style][2]
            s.mono(x0 + (i + 0.5) * dx, y + h / 2, v, fs=19, fw=600, fill=tx)
            i += 1


def ahead():
    assert [v for t in OTHER for v in t] == Y and all(sum(t) <= SY for t in OTHER)
    g, o = _ends(GREEDY), _ends(OTHER)
    assert len(GREEDY) == 3 and len(OTHER) == 4 and all(a >= b for a, b in zip(g, o))
    s = Scene('自訂的例子，上限 10：貪心的三段結束在第 3、6、8 個數，另一種合法切法的前三段結束在第 2、5、7 個數，還要第 4 段')
    x0, dx, y1, y2, h = 124, 58, 0, 120, 46
    E = lambda e: x0 + e * dx
    for y, name, seg, style in ((y1, '貪心', GREEDY, 'soft'), (y2, '另一種切法', OTHER, 'teal')):
        s.label(x0 - 14, y + h / 2, name, fs=16, fw=700, anchor='end')
        _strip(s, x0, y, dx, seg, style)
        s.label(E(8) + 16, y + h / 2, f'{len(seg)} 段', fs=17, fw=700, anchor='start')
    m = (y1 + h + y2) / 2
    for j in range(3):
        s.line(E(o[j]), y2 - 2, E(o[j]), m, stroke=C.T, sw=1.8, dash='4 4')
        s.line(E(g[j]), m, E(g[j]), y1 + h + 2, stroke=C.V, sw=1.8, dash='4 4')
        s.arrow(E(o[j]), m, E(g[j]) - 2, m, stroke=C.V, sw=2.6)
        s.label((E(o[j]) + E(g[j])) / 2 - 2, m - 15, f'第 {j + 1} 段', fs=15, fw=600)
    return s


def over():
    j = 1
    a, b = _ends(GREEDY)[j - 1], _ends(GREEDY)[j]              # 貪心第 2 段是第 a + 1 到第 b 個數
    c = _ends(OTHER)[j - 1]
    long_ = Y[c:b + 1]
    common = Y[a:b + 1]
    assert sum(common) > SY and sum(long_) >= sum(common) and c <= a and common == [5, 1, 3, 6] and long_ == [2, 5, 1, 3, 6]
    s = Scene('假設另一種切法的第 2 段越過貪心第 2 段的終點，它就包含 5、1、3 與貪心裝不下的 6，總和至少 15，超過上限 10')
    x0, dx, y1, y2, h = 124, 58, 0, 86, 46
    E = lambda e: x0 + e * dx
    s.rect(E(a) - 2, y1 - 12, (b + 1 - a) * dx + 4, y2 + h + 24 - y1, fill=C.OL, stroke=C.OM, sw=1.4, rx=12)
    s.label(x0 - 14, y1 + h / 2, '貪心', fs=16, fw=700, anchor='end')
    _strip(s, x0, y1, dx, GREEDY[:2], 'soft')
    s.cell(E(b) + 3, y1, dx - 6, h, Y[b], 'bad', fs=19, rx=8)
    s.label(E(b + 1) + 16, y1 + h / 2, '裝不下', fs=16, fill=C.R, fw=700, anchor='start')
    s.label(x0 - 14, y2 + h / 2, '假設走得更遠', fs=16, fw=700, anchor='end')
    _strip(s, x0, y2, dx, [OTHER[0]], 'teal')
    _strip(s, x0, y2, dx, [long_], 'bad', first=c)
    s.brace(E(a) + 3, E(b + 1) - 3, y2 + h + 18, ' + '.join(map(str, common)) + f' = {sum(common)}，超過上限 {SY}', fs=16,
            color=C.R, fw=700)
    return s


def split():
    S = 14
    seg = _greedy(X, S)
    assert seg == [[2, 4, 7], [3, 5]] and len(seg) < K
    cut = [[2, 4], [7], [3, 5]]
    assert len(cut) == K and all(sum(t) <= S for t in cut)
    s = Scene('上限 14 時貪心只用 2 段。把第 1 段在 4 與 7 之間切開，就得到 3 段，總和是 6、7、8，都沒有超過上限')
    U, base = 11, 176
    for x0, name, plan in ((78, f'貪心：{len(seg)} 段', seg), (404, f'切開之後：{K} 段', cut)):
        b = _Bins(s, x0, base, U, w=70, gap=26)
        for k, t in enumerate(plan):
            b.open(k, S)
            b.total[k].set(text=f'總和 {sum(t)}')
            now = 0
            for v in t:
                b.block(k, now, v, 'teal' if plan is seg or k == 2 else 'ok')
                now += v
        s.label((b.x(0) + b.x(len(plan) - 1) + b.w) / 2, -10, name, fs=16, fw=700)
        s.line(x0 - 16, base - S * U, b.x(len(plan) - 1) + b.w + 16, base - S * U, stroke=C.O, sw=2.4, dash='7 5')
        if plan is seg:
            yc = base - 6 * U
            s.line(b.x(0) - 16, yc, b.x(0) + b.w + 10, yc, stroke=C.R, sw=2.6, dash='6 4')
            s.label(b.x(0) - 22, yc, '切開', fs=16, fill=C.R, anchor='end', fw=700)
    s.label(319, base - S * U, f'S = {S}', fs=16, fill=C.O, fw=700)
    s.arrow(290, base - 60, 350, base - 60, stroke=C.V, sw=2.6)
    return s


def run():
    lo, hi = max(X), sum(X)
    L, H = lo, hi
    s = Scene('範例的二分搜：範圍由 7 到 21 依序縮成 7 到 14、7 到 10、7 到 8，最後 7 不可行，只剩 8')
    w, gap, x0, y0 = 38, 5, 30, 262
    cx = lambda v: x0 + (v - L) * (w + gap) + w / 2
    s.label(x0, 16, '陣列', fs=15, fill=C.MUTED, anchor='start')
    top = s.cells(x0 + 44, 0, X, size=32, gap=6, fs=16)
    s.label(x0 + 256, 16, f'k = {K}', fs=17, fw=700, anchor='start')
    why = s.g(0, 0)                                      # 第 1 步：上下界的理由
    for y, vals, text in ((72, [lo], f'最大的數單獨一段，上限至少要 {lo}'), (134, X, f'全部放在同一段，上限 {hi} 就夠用')):
        x = x0 + 16
        for v in vals:
            why.cell(x, y, v * 14, 36, v, 'teal', fs=17, rx=3)
            x += v * 14
        why.label(x + 16, y + 18, text, fs=16, anchor='start', fw=600)
    cells = {v: s.cell(cx(v) - w / 2, y0, w, w, v, 'idle', fs=16) for v in range(L, H + 1)}
    fr = s.rect(cx(lo) - w / 2 - 5, y0 - 5, cx(hi) - cx(lo) + w + 10, w + 10, fill='none', stroke=C.V, sw=2.6, rx=9)
    pl = s.pointer(cx(lo), y0 + w + 9, 'lo', fs=17)
    ph = s.pointer(cx(hi), y0 + w + 9, 'hi', fs=17)
    pm = s.pointer(cx(hi), y0 - 9, 'mid', up=False, color=C.O, fs=17).hide()
    tried = {}

    def show(limit, style):
        """畫出上限 limit 時貪心切出的各段。"""
        seg = _greedy(X, limit)
        U = 9
        g = s.g(0, 0)
        b = _Bins(g, x0 + 16, 184, U, w=66, gap=28)
        for k, t in enumerate(seg):
            b.open(k, limit, text=' ', fs=14)
            b.name[k].set(text=f'總和 {sum(t)}', fill=C.R if k >= K else C.INK, y=b.base + 23)
            now = 0
            for v in t:
                b.block(k, now, v, 'bad' if k >= K else style, fs=14)
                now += v
        b.limit(limit, len(seg), f'上限 {limit}')
        ok = len(seg) <= K
        g.pill(x0 + 470, 150, f'{len(seg)} 段 {"≤" if ok else ">"} {K}', 'ok' if ok else 'bad', fs=17, h=34, anchor='start')
        return g, seg

    s.step(f'下排是答案的候選。上限至少要容得下最大的數 {lo}，全部放在同一段時則需要 {hi}，所以答案在紫框的 {lo} 到 {hi} 之間。綠色代表可行，紅色代表不可行，灰色代表已經排除。')
    why.hide()
    old = None
    while lo < hi:
        mid = (lo + hi) // 2
        if old:
            old.hide()
        pm.move(cx(mid))
        pm.show()
        for v in cells:
            cells[v].style('dim' if not lo <= v <= hi else 'warm' if v == mid else 'idle')
        s.phase(520)
        old, seg = show(mid, 'teal')
        ok = len(seg) <= K
        tried[mid] = ok
        cells[mid].style('okfill' if ok else 'badfill')
        sums = '、'.join(str(sum(t)) for t in seg)
        half = f'`mid` = ({lo} + {hi}) / 2 = {mid}。' if (lo + hi) % 2 == 0 else f'`mid` 是 ({lo} + {hi}) / 2 捨去小數，等於 {mid}。'
        s.step(half + f'上限是 {mid} 時，貪心切成 {len(seg)} 段，總和是 {sums}。'
               + (f'沒有超過 {K} 段，{mid} 可行。' if ok else f'超過 {K} 段，{mid} 不可行。'))
        if ok:
            hi = mid
            ph.move(cx(hi))
        else:
            lo = mid + 1
            pl.move(cx(lo))
        fr.set(x=cx(lo) - w / 2 - 5, width=cx(hi) - cx(lo) + w + 10)
        for v in cells:
            if not lo <= v <= hi:
                cells[v].style('dim')
        if lo == hi:
            ph.move(cx(hi) + 15)
            pl.move(cx(lo) - 15)
        if ok:
            s.step(f'既然 {mid} 可行，更大的候選不會比 {mid} 好，全部排除。{mid} 本身仍可能是答案，所以 `hi` 移到 {mid}，不是 {mid - 1}。')
        else:
            s.step(f'既然 {mid} 不可行，答案一定比 {mid} 大，連同 {mid} 一起排除，`lo` 移到 {mid} + 1 = {lo}。')
    assert lo == hi == 8 and tried == {14: True, 10: True, 8: True, 7: False}
    old.hide()
    pm.hide()
    _, seg = show(lo, 'ok')
    assert [sum(t) for t in seg] == [6, 7, 8] and len(seg) == K
    cells[lo].style('okfill')
    s.step(f'`lo` 與 `hi` 都是 {lo}，只剩一個候選，答案就是 {lo}。對應的三段是 [2, 4]、[7]、[3, 5]，總和 6、7、8，最大的恰好是 {lo}。')
    return s
