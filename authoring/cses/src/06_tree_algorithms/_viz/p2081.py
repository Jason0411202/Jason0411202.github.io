"""2081 Fixed-Length Paths II：架構與 2080 相同，配對的對象變成 counter 的一段範圍，以前綴和求總和。"""
import os
import sys

from viz import C, Scene, num, rooted, tree_pos

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2080 import EDGES, TREE, _add, _box, _Levels, _Tree  # noqa: E402  樹、cur 與 counter 的定義與畫法都與 2080 相同

K1, K2, OUT = 2, 3, 6  # 範例


class _Range:
    """pre、counter、cur 三列。pre 的第 i 格對齊 counter 第 i 格的左邊界，counter 上的虛線框是需要的範圍，
    紫色實線框是限制在 counter 之內的範圍。left 是第 0 格左邊預留幾格給負的距離。"""

    def __init__(self, s, x, y, n, m, left=0, w=40, gap=6, h=38):
        self.s, self.x, self.w, self.gap, self.h = s, x, w, gap, h
        self.yp, self.yc, self.yq = y, y + 62, y + 62 + 112
        self.fan = s.path(self._fan(0, 0, 0), fill=C.VL, stroke='none', sw=0)
        self.fan.hide()
        self.counter = [s.cell(self.left(i), self.yc, w, h, '', 'ghost', 17) for i in range(n)]
        self.cur = [s.cell(self.left(i), self.yq, w, h, '', 'ghost', 17) for i in range(m)]
        self.bar = [s.line(self.edge(i), self.yp + 28, self.edge(i), self.yc - 4, stroke=C.V, sw=2) for i in (0, 0)]
        self.pre = [s.cell(self.edge(i) - 17, self.yp, 34, 28, '', 'plain', 15) for i in range(n + 1)]
        self.idx = [s.mono(self.edge(i), self.yp - 10, i, fs=13, fill=C.MUTED) for i in range(n + 1)]
        for q in self.pre + self.bar + self.idx:
            q.hide()
        self.want = s.rect(self.left(0) - 4, self.yc - 5, w + 8, h + 10, fill='none', stroke=C.V, sw=1.8, rx=9, dash='5 4', op=0)
        self.got = s.rect(self.left(0) - 4, self.yc - 5, w + 8, h + 10, fill='none', stroke=C.V, sw=3, rx=9, op=0)
        for i in range(n):
            s.mono(self.cx(i), self.yc + h + 14, i, fs=13, fill=C.MUTED)
        for i in range(m):
            s.mono(self.cx(i), self.yq + h + 13, i, fs=13, fill=C.MUTED)
        xn = x - left * (w + gap) - 14
        s.mono(xn, self.yc + h / 2, 'counter', fs=15, fill=C.T, anchor='end', fw=700)
        s.mono(xn, self.yq + h / 2, 'cur', fs=15, fill=C.O, anchor='end', fw=700)
        self.name = s.mono(min(xn, self.edge(0) - 28), self.yp + 14, 'pre', fs=15, fill=C.V, anchor='end', fw=700)
        self.name.hide()

    def left(self, i):
        return self.x + i * (self.w + self.gap)

    def cx(self, i):
        return self.left(i) + self.w / 2

    def edge(self, i):
        """counter 第 i 格的左邊界。"""
        return self.left(i) - self.gap / 2

    def _fan(self, d, lo, hi):
        y1, y2 = self.yc + self.h + 24, self.yq - 3
        a, b = self.left(lo) - 4, self.left(hi) + self.w + 4
        return f'M{num(self.cx(d) - 6)} {num(y2)} L{num(a)} {num(y1)} L{num(b)} {num(y1)} L{num(self.cx(d) + 6)} {num(y2)} Z'

    def show(self, counter, at, changed=()):
        for q in (self.fan, self.want, self.got, *self.bar):
            q.hide()
        for q in self.pre:
            q.style('plain')
        for i, c in enumerate(self.counter):
            if i < len(counter):
                n = len(counter[i])
                c.text(n).style('warm' if i in changed else 'teal' if n else 'plain')
        for i, c in enumerate(self.cur):
            if at is None or i >= len(at):
                c.text('').style('ghost')
            elif i == 0:
                c.text(0).style('dim')
            else:
                c.text(len(at[i])).style('warm' if at[i] else 'plain')

    def sums(self, counter=None):
        """填入 counter 的前綴和；counter 是 None 時隱藏整列。"""
        val = [0]
        for r in counter or []:
            val.append(val[-1] + len(r))
        for i, (c, k) in enumerate(zip(self.pre, self.idx)):
            if counter and i < len(val):
                c.text(val[i]).style('plain')
                c.show()
                k.show()
            else:
                c.hide()
                k.hide()
        self.name.set(op=1 if counter else 0)
        return val

    def window(self, d, a, b, lo, hi, use=True):
        """cur[d] 需要距離 a 到 b，限制之後是 lo 到 hi；use=True 時標出兩端的 pre。"""
        self.want.set(x=self.left(a) - 4, width=self.left(b) + self.w + 4 - self.left(a) + 4, op=1)
        self.cur[d].style('warmfill')
        for c in self.pre:
            c.style('plain')
        if lo > hi:
            self.fan.hide()
            self.got.hide()
            return
        self.got.set(x=self.left(lo) - 4, width=self.left(hi) + self.w + 4 - self.left(lo) + 4, op=1)
        self.fan.set(d=self._fan(d, lo, hi))
        self.fan.show()
        for i in range(lo, hi + 1):
            self.counter[i].style('tealfill')
        if use:
            for q, i in zip(self.bar, (lo, hi + 1)):
                q.set(x1=self.edge(i), x2=self.edge(i))
                q.show()
                self.pre[i].style('soft')


def _ways(t, c, at, counter, d, lo, hi, k1, k2):
    """cur[d] 與 counter[lo..hi] 配對出的路徑，並確認每一條都經過 c 且長度在範圍內。"""
    old = [b for e in range(lo, hi + 1) for b in counter[e]]
    ways = [t.way(a, b) for a in at[d] for b in old]
    assert all(c in w and k1 <= len(w) - 1 <= k2 for w in ways)
    return old, ways


def window():
    t, c, k1, k2 = _Tree(TREE), 1, 2, 4
    s = Scene('節點 1 為重心、2 到 4 條邊：節點 3 的子樹中，距離 1、2、3、4 的節點分別配對 counter 的第 1 到 3、0 到 2、0 到 1、0 到 0 格')
    lv = _Levels(s, t, c, 34, 52, 54, 60)
    r = _Range(s, 456, 58, 5, 5, left=2)
    mid = r.cx(2) - 30
    eq1 = s.mono(mid, 306, '', fs=15, fw=700, fill=C.V)
    eq2 = s.mono(mid, 330, '', fs=15, fw=700, fill=C.O)
    av = s.var(mid - 76, 348, '累計', 0, w=54, h=34, namew=78, style='plain')
    first = t.collect(2, c, k2)
    counter = [[c]]
    _add(counter, first)
    old = [w for x in counter[1:] for w in x]
    at = t.collect(3, c, k2)
    now = [w for x in at for w in x]
    assert ([len(x) for x in counter], [len(x) for x in at]) == ([1, 1, 1, 2], [0, 1, 1, 2, 1]) and len(first) <= len(at)
    lv.paint(now, old)
    r.show(counter, at)
    s.step('與題目 2080 相同的樹，重心 c 是節點 1，這次要找 2 到 4 條邊的路徑。青色的節點 2 的子樹已經加入 `counter`，現在查詢橙色的節點 3 的子樹。')
    total, gain, m = 0, [], len(counter)

    def query(d, pre):
        nonlocal total
        a, b = k1 - d, k2 - d
        lo, hi = max(0, a), min(m - 1, b)
        ends, ways = _ways(t, c, at, counter, d, lo, hi, k1, k2)
        r.show(counter, at)
        lv.paint(now, old, (), (at[d], ends), ways)
        r.window(d, a, b, lo, hi, use=pre is not None)
        got = sum(len(counter[e]) for e in range(lo, hi + 1))
        if pre:
            assert pre[hi + 1] - pre[lo] == got and len(ways) == len(at[d]) * got
            eq1.set(text=f'pre[{hi + 1}] - pre[{lo}] = {pre[hi + 1]} - {pre[lo]} = {got}')
            eq2.set(text=f'cur[{d}] × {got} = {len(at[d])} × {got} = {len(ways)}')
            total += len(ways)
            gain.append(len(ways))
            av.set(total, 'warm')
        return a, b, lo, hi, got

    assert query(1, None) == (1, 3, 1, 3, 4)
    s.step('距離 1 的節點 3，需要距離 2 - 1 = 1 到 4 - 1 = 3 的節點，也就是紫框內的三格。框內的總和是 1 + 1 + 2 = 4，有 4 個節點可以配對。')
    pre = r.sums(counter)
    assert pre == [0, 1, 2, 3, 5]
    query(1, pre)
    s.step('先算出 `counter` 的前綴和：`pre[i]` 是第 i 格左邊所有格子的總和。框內的總和不必逐格相加，以右端的 5 減去左端的 1 得到 4，新增 1 × 4 = 4 條路徑。')
    av.set(style='plain')
    assert query(2, pre) == (0, 2, 0, 2, 3)
    s.step('距離 2 的節點 5，需要距離 0 到 2 的節點，紫框往左移一格。總和是 3 - 0 = 3，新增 1 × 3 = 3 條路徑。')
    av.set(style='plain')
    assert query(3, pre) == (-1, 1, 0, 1, 2)
    s.step('距離 3 的節點 8 與 9，需要距離 -1 到 1 的節點，也就是虛線框。距離不會是負數，所以左端改成 0。總和是 2 - 0 = 2，新增 2 × 2 = 4 條路徑。')
    av.set(style='plain')
    assert query(4, pre) == (-2, 0, 0, 0, 1)
    s.step('距離 4 的節點 10，需要距離 -2 到 0 的節點，限制之後只剩距離 0，也就是 c 自己。新增 1 × 1 = 1 條路徑。')
    assert total == sum(1 for a in now for b in old + [c] if k1 <= len(t.way(a, b)) - 1 <= k2) == 12 and gain == [4, 3, 4, 1]
    eq1.set(text='')
    eq2.set(text='')
    av.set(style='plain')
    r.show(counter, at)
    lv.paint(now, old)
    s.phase(400)
    _add(counter, at)
    lv.paint([], old + now)
    r.sums(None)
    r.show(counter, at, [d for d in range(1, len(at)) if at[d]])
    av.set(style='ok')
    s.step('這棵子樹共新增 4 + 3 + 4 + 1 = 12 條路徑。查詢結束後才把 `cur` 加進 `counter`；`counter` 的內容改變了，若還有下一棵子樹，就要重新計算 `pre`。')
    return s


def order():
    L = 5

    def cost(lens):
        """依序處理各子樹時，每次重算前綴和的長度。"""
        m, out = 1, []
        for x in lens:
            out.append(m)
            m = max(m, x + 1)
        return out

    plans = [('先處理長鏈', [L] + [1] * L), ('依深度由小到大', [1] * L + [L])]
    costs = [cost(p) for _, p in plans]
    assert costs == [[1, 6, 6, 6, 6, 6], [1, 2, 2, 2, 2, 2]] and [sum(q) for q in costs] == [31, 11]
    assert L <= (2 * L + 1) // 2  # c 確實是重心
    s = Scene('重心連著 5 個節點的長鏈與 5 片葉子：先處理長鏈時，前綴和總共重算 31 格；依深度由小到大處理時，總共重算 11 格')
    cx, cy = 196, 78
    pos = {0: (cx, cy)}
    for i in range(L):
        pos[1 + i] = (cx - 116, cy - 64 + 32 * i)
        pos[10 + i] = (cx + 66 * (i + 1), cy)
    edges = [(0, 1 + i) for i in range(L)] + [(0, 10)] + [(10 + i, 11 + i) for i in range(L - 1)]
    g = s.graph(pos, edges, r=13, fs=14, names={v: 'c' if v == 0 else '' for v in pos})
    g[0].style('on')
    s.label(cx - 144, cy, '5 片葉子', fs=15, fill=C.INK, anchor='end', fw=600)
    s.label(cx + 66 * 3, cy - 34, '長鏈，深度 5', fs=15, fill=C.INK, fw=600)
    u, dy = 26, 32
    for q, ((title, lens), row) in enumerate(zip(plans, costs)):
        x = 66 + 330 * q
        y0 = 214
        s.label(x + 78, y0 - 28, title, fs=16, fw=700)
        for i, (n, m) in enumerate(zip(lens, row)):
            y = y0 + dy * i
            s.label(x - 12, y + 12, '長鏈' if n > 1 else '葉子', fs=14, anchor='end', fill=C.INK if n > 1 else C.INK3, fw=700 if n > 1 else 400)
            for j in range(m):
                s.cell(x + j * u, y, u - 3, 24, '', 'pale' if m < 3 else 'bad', rx=4)
            s.label(x + m * u + 8, y + 12, f'{m} 格', fs=14, anchor='start', fill=C.INK3)
        s.label(x + 78, y0 + dy * 6 + 14, f'共重算 {sum(row)} 格', fs=16, fw=700, fill=C.G if q else C.R)
    s.line(312, 180, 312, 214 + dy * 6 + 26, stroke=C.LINE, dash='4 5')
    return s


def sizes():
    t, c = _Tree(TREE), 1
    s = Scene('刪除重心 1 之後剩下兩塊：以節點 2 為根的子樹有 4 個節點，以節點 3 為根的子樹有 5 個節點，正是 collect 已經求出的 sz')
    kids, _ = rooted(TREE)
    pos = tree_pos(kids, c, 80, 40, 116, 62)
    assert t.centroid(1) == c
    t.gone.add(c)
    blocks = [(v, t.size(v, c), t.block(v)) for v in t.adj[c]]
    assert [(v, n) for v, n, _ in blocks] == [(2, 4), (3, 5)] and all(n == len(b) for _, n, b in blocks)
    for _, _, b in blocks:
        _box(s, pos, b, r=46)
    g = s.graph(pos, TREE)
    g[c].style('dim')
    for v, n, b in blocks:
        g.edge(c, v).style('dim')
        for u in b:
            s.mono(pos[u][0] + 32, pos[u][1], t.sz[u], fs=17, fill=C.V if u == v else C.MUTED, fw=700 if u == v else 500)
        x = sum(pos[u][0] for u in (min(b, key=lambda w: pos[w][0]), max(b, key=lambda w: pos[w][0]))) / 2
        s.mono(x, max(pos[u][1] for u in b) + 68, f'decompose({v}, {n})', fs=16, fw=700, fill=C.V)
    return s


def run():
    t, k1, k2 = _Tree(EDGES), K1, K2
    c = t.centroid(1)
    assert c == 3
    subs = sorted(([v, t.collect(v, c, len(EDGES))] for v in t.adj[c]), key=lambda x: len(x[1]))
    assert [v for v, _ in subs] == [4, 5, 2] and [len(a) for _, a in subs] == [2, 2, 3]
    s = Scene('範例以節點 3 為重心、2 到 3 條邊：依序處理節點 4、5、2 的子樹，分別新增 0、1、5 條路徑，答案是 6')
    lv = _Levels(s, t, c, 56, 52, 80, 72)
    r = _Range(s, 420, 30, 3, 3, w=48, gap=8, h=42)
    mid = r.cx(1) - 20
    eq1 = s.mono(mid, 282, '', fs=15, fw=700, fill=C.V)
    eq2 = s.mono(mid, 306, '', fs=15, fw=700, fill=C.O)
    av = s.var(mid - 76, 324, '答案', 0, w=54, h=34, namew=78, style='plain')
    counter, total, old, gain, found = [[c]], 0, [], [], []
    lv.paint()
    r.show(counter, None)
    s.step('範例的重心 c 是節點 3，要找 `k1` = 2 到 `k2` = 3 條邊的路徑。三棵子樹依深度由小到大處理，順序是 4、5、2。')
    caps = {(4, 1): '節點 4 的距離是 1，需要距離 2 - 1 = 1 到 3 - 1 = 2 的節點，也就是虛線框。`counter` 目前只有距離 0，沒有可以配對的節點，新增 0 條。',
            (4, 'add'): '把節點 4 加進 `counter`，距離 1 有 1 個節點。',
            (5, 1): '節點 5 的距離也是 1，同樣需要距離 1 到 2。`counter` 最遠只到距離 1，所以右端改成 1，配對節點 4，新增 1 條路徑 4–3–5。',
            (5, 'add'): '把節點 5 加進 `counter`，距離 1 變成 2 個節點。下一棵子樹重新計算 `pre`。',
            (2, 1): '最後是較深的節點 2 的子樹。距離 1 的節點 2 需要距離 1 到 2，配對節點 4 與 5，新增 1 × 2 = 2 條路徑：2–3–4 與 2–3–5。',
            (2, 2): '距離 2 的節點 1 需要距離 0 到 1，配對節點 3、4、5，新增 1 × 3 = 3 條路徑：1–2–3、1–2–3–4、1–2–3–5。'}
    for v, at in subs:
        now = [w for x in at for w in x]
        lv.paint(now, old)
        r.show(counter, at)
        pre = r.sums(counter)
        s.phase(700)
        m = len(counter)
        for d in range(1, len(at)):
            a, b = k1 - d, k2 - d
            lo, hi = max(0, a), min(m - 1, b)
            ends, ways = _ways(t, c, at, counter, d, lo, hi, k1, k2) if lo <= hi else ([], [])
            r.show(counter, at)
            lv.paint(now, old, (), (at[d], ends), ways)
            r.window(d, a, b, lo, hi)
            if lo <= hi:
                got = pre[hi + 1] - pre[lo]
                assert len(ways) == len(at[d]) * got
                eq1.set(text=f'pre[{hi + 1}] - pre[{lo}] = {pre[hi + 1]} - {pre[lo]} = {got}')
                eq2.set(text=f'cur[{d}] × {got} = {len(at[d])} × {got} = {len(ways)}')
            total += len(ways)
            gain.append(len(ways))
            found += ways
            av.set(total, 'warm' if ways else 'plain')
            s.step(caps[v, d])
            av.set(style='plain')
        eq1.set(text='')
        eq2.set(text='')
        lv.paint(now, old)
        r.show(counter, at)
        s.phase(300)
        assert len(counter) <= len(at)
        _add(counter, at)
        old += now
        lv.paint([], old)
        r.sums(None)
        r.show(counter, at, [d for d in range(1, len(at)) if at[d]])
        if (v, 'add') in caps:
            s.step(caps[v, 'add'])
    assert total == OUT == t.count(k1, k2) and gain == [0, 1, 2, 3]
    t.gone.add(c)
    rest = [t.block(v) for v in t.adj[c]]
    assert rest == [[1, 2], [4], [5]] and all(len(b) <= k1 for b in rest)
    s.phase(500)
    lv.c = 0
    lv.paint([], [], [c])
    r.show(counter, None)
    av.set(style='ok')
    s.step('把節點 2 的子樹也加進 `counter`，再刪除節點 3，剩下 {1, 2}、{4}、{5} 三塊。每塊的節點數都不超過 `k1` = 2，直接結束。答案是 0 + 1 + 2 + 3 = 6。')
    return s
