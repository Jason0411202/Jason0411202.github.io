from collections import Counter
from viz import *

A, X = [2, -1, 3, 5, -2], 7                 # 範例
MINE, MX = [1, 2, -2, 1, -1, 4], 4          # 自訂的例子


def _prefix(a):
    p = [0]
    for v in a:
        p.append(p[-1] + v)
    return p


class _Plot:
    """前綴和的高低圖：第 i 個圓圈是 p_i，高度就是它的值；相鄰兩個圓圈之間的格子是 a_i。
    左側是 counter，每一筆都畫在對應的高度上。"""

    def __init__(self, s, a, lo, hi, V, x0=152, dx=78, top=20, y0=112, r=14):
        self.s, self.a, self.p, self.lo, self.hi, self.V = s, a, _prefix(a), lo, hi, V
        self.x0, self.dx, self.y0, self.r = x0, dx, y0, r
        n = len(a)
        bottom = self.y(lo) + 16
        for i in range(n + 1):
            s.line(self.x(i), top, self.x(i), bottom, stroke=C.PAPER3, sw=1.4)
            s.mono(self.x(i), bottom + 14, f'p{sub(i)}', fs=15, fill=C.MUTED)
        self.cell = {i: s.cell(self.x(i) - dx / 2 - 23, top, 46, 36, a[i - 1], 'idle', fs=18) for i in range(1, n + 1)}
        self.name = [s.mono(self.x(i) - dx / 2, top + 48, f'a{sub(i)}', fs=14, fill=C.MUTED) for i in range(1, n + 1)]
        self.edge = [s.line(self.x(i - 1), self.y(self.p[i - 1]), self.x(i), self.y(self.p[i]), stroke=C.LINE2, sw=2) for i in range(1, n + 1)]

    def x(self, i):
        return self.x0 + i * self.dx

    def y(self, v):
        return self.y0 + (self.hi - v) * self.V

    def level(self, r, x):
        """從 p_r 往下 x 的高度畫一條往左的虛線，並以箭頭標出相差的 x。"""
        g = self.s.g(0, 0)
        yq = self.y(self.p[r] - x)
        g.line(self.x(r) + 14, yq, 116, yq, stroke=C.O, sw=2.4, dash='7 5')
        if x > 0:
            g.arrow(self.x(r), self.y(self.p[r]) + self.r + 1, self.x(r), yq - 2, stroke=C.O, sw=2.2)
            g.mono(self.x(r) + 12, (self.y(self.p[r]) + yq) / 2, f'x = {x}', fs=16, fill=C.O, fw=700, anchor='start')
        return g

    def nodes(self):
        """圓圈最後才畫，蓋在線的上面。"""
        out = []
        for i, v in enumerate(self.p):
            g = self.s.g(self.x(i), self.y(v))
            g.c = g.circle(0, 0, self.r, fill=C.WHITE, stroke=C.LINE2, sw=1.8)
            g.t = g.mono(0, 0, v, fs=16, fw=700)
            out.append(g)
        self.node = out
        return out

    def paint(self, i, name):
        fill, stroke, tx, _ = STYLES[name]
        self.node[i].c.set(fill=fill, stroke=stroke)
        self.node[i].t.set(fill=tx)

    def row(self, v, count):
        """counter 的一筆：前綴和的值與出現的次數，畫在高度 v。"""
        h = min(22, self.V - 2)
        k = self.s.cell(24, self.y(v) - h / 2, 46, h, v, 'black', fs=14, rx=4)
        c = self.s.cell(73, self.y(v) - h / 2, 36, h, count, 'plain', fs=14, rx=4)
        return k, c


def line():
    s = Scene('數列 1 2 -2 1 -1 4 要湊出 4：最後一個前綴和是 5，往下 4 的高度是 1，這個高度上有三個前綴和，對應三個總和為 4 的子陣列')
    r = len(MINE)
    q = _Plot(s, MINE, 0, 5, 34, dx=80)
    q.level(r, MX)
    q.nodes()
    q.paint(r, 'on')
    hits = [i for i in range(r) if q.p[i] == q.p[r] - MX]
    assert hits == [1, 3, 5] and all(sum(MINE[i:r]) == MX for i in hits)
    y = q.y(0) + 60
    for k, i in enumerate(hits):
        q.paint(i, 'okfill')
        a, b = q.x(i) + 4, q.x(r) - 4
        s.line(a, y + k * 32, b, y + k * 32, stroke=C.G, sw=2.4)
        for t in (a, b):
            s.line(t, y + k * 32 - 6, t, y + k * 32 + 6, stroke=C.G, sw=2.4)
        nums = MINE[i:r]
        expr = str(nums[0]) + ''.join(f' {"+" if v >= 0 else "-"} {abs(v)}' for v in nums[1:]) + (f' = {MX}' if len(nums) > 1 else '')
        s.mono(a - 12, y + k * 32, expr, fs=15, fill=C.G, fw=700, anchor='end')
    cnt = Counter(q.p[:r])
    s.mono(66, q.y(5) - 34, 'counter', fs=15, fw=700)
    s.label(47, q.y(5) - 14, '值', fs=13, fill=C.MUTED)
    s.label(91, q.y(5) - 14, '個數', fs=13, fill=C.MUTED)
    for v in sorted(cnt):
        k, c = q.row(v, cnt[v])
        if v == q.p[r] - MX:
            k.style('ok')
            c.style('okfill')
    return s


def zero():
    s = Scene('陣列 0 0 0、x 等於 0：先查詢再加入時每個位置分別算到 1、2、3 個，合計 6；先加入再查詢時連自己也算進去，變成 2、3、4 個，合計 9')
    n, dx, r0 = 3, 50, 16
    for k, (title, first_add) in enumerate((('先查詢，再加入', False), ('先加入，再查詢', True))):
        x0 = 30 + k * 366
        color = C.R if first_add else C.G
        s.label(x0 + 74, 12, title, fs=17, fw=700, fill=color)
        cnt, total = Counter({0: 1}), 0
        for r in range(1, n + 1):
            y = 66 + (r - 1) * 54
            if first_add:
                cnt[0] += 1
            got = cnt[0]
            total += got
            if not first_add:
                cnt[0] += 1
            s.line(x0 - 22, y, x0 + n * dx + 26, y, stroke=C.O, sw=2.2, dash='7 5')
            for i in range(r + 1):
                st = 'okfill' if i < r else 'badfill' if first_add else 'soft'
                fill, stroke, tx, _ = STYLES[st]
                s.circle(x0 + i * dx, y, r0, fill=fill, stroke=stroke, sw=2)
                s.mono(x0 + i * dx, y, f'p{sub(i)}', fs=14, fill=tx, fw=700)
            s.label(x0 + n * dx + 40, y, f'算到 {got} 個', fs=16, anchor='start', fw=600)
        assert total == (9 if first_add else 6)
        s.label(x0 + n * dx + 40, 66 + n * 54 - 14, f'合計 {total}', fs=18, anchor='start', fw=700, fill=color)
        s.mark(x0 + n * dx + 128, 66 + n * 54 - 14, not first_add, r=11)
        s.label(x0 - 18, 66 + n * 54 - 14, '紫色是自己，不算' if not first_add else '紅色是自己，多算了', fs=14, anchor='start', fill=C.V if not first_add else C.R, fw=600)
    s.line(364, 2, 364, 66 + n * 54, stroke=C.LINE, dash='4 5')
    return s


def run():
    n = len(A)
    p = _prefix(A)
    s = Scene('範例 2 -1 3 5 -2、x 等於 7：每個前綴和往下 7 的高度畫一條虛線，之前落在線上的前綴和個數就加進答案，最後答案是 2')
    lo = min(v - X for v in p[1:])
    q = _Plot(s, A, lo, max(p), 20)
    s.mono(66, 72, 'counter', fs=15, fw=700)
    s.label(47, 91, '值', fs=13, fill=C.MUTED)
    s.label(91, 91, '個數', fs=13, fill=C.MUTED)
    va = s.var(24, 14, 'ans', 0, w=44, namew=42, style='idle')
    lines = {r: q.level(r, X).hide() for r in range(1, n + 1)}
    none = s.label(66, 0, '沒有', fs=14, fill=C.R, fw=700).hide()
    q.nodes()
    rows = {}
    cnt = Counter({0: 1})
    rows[0] = q.row(0, 1)
    for r in range(1, n + 1):
        q.edge[r - 1].hide()
        q.node[r].hide()
    q.paint(0, 'teal')
    for c in rows[0]:
        c.style('teal')
    s.step('圓圈是前綴和，數值越大畫得越高，相鄰兩個圓圈之間的格子是陣列的數。左側的 `counter` 記錄每個值有幾個圓圈，一開始已經放入 p_0 = 0。')
    ans, pairs = 0, []
    for r in range(1, n + 1):
        va.set(style='idle')
        if r > 1:
            lines[r - 1].hide()
            none.hide()
        for i in range(r):
            q.paint(i, 'teal')
        for k, c in rows.values():
            k.style('black')
            c.style('plain')
        for i in range(1, n + 1):
            q.cell[i].style('idle')
        q.cell[r].style('soft')
        s.phase(260)
        q.edge[r - 1].show()
        q.node[r].show()
        q.paint(r, 'on')
        s.phase(420)
        lines[r].show()
        s.phase(520)
        want = p[r] - X
        got = cnt[want] if want in cnt else 0
        hits = [i for i in range(r) if p[i] == want]
        assert got == len(hits)
        cap = f'p_{r} = {p[r - 1]} {"+" if A[r - 1] >= 0 else "-"} {abs(A[r - 1])} = {p[r]}，虛線在高度 {p[r]} - {X} = {want}。'
        if got:
            for i in hits:
                q.paint(i, 'okfill')
                pairs.append((i, r))
                for k in range(i + 1, r + 1):
                    q.cell[k].style('ok')
            rows[want][0].style('ok')
            rows[want][1].style('okfill')
            ans += got
            va.set(ans, 'warm')
            i = hits[0]
            part = A[i:r]
            assert sum(part) == X
            cap += f'線上有 p_{i}，`ans` 加 {got}，對應綠色的 a_{i + 1} 到 a_{r}。'
        else:
            none.set(y=q.y(want)).show()
            cap += '線上沒有圓圈，`ans` 不變。'
        s.phase(620)
        cnt[p[r]] += 1
        if p[r] in rows:
            rows[p[r]][1].text(cnt[p[r]])
        else:
            rows[p[r]] = q.row(p[r], cnt[p[r]])
            for c in rows[p[r]]:
                c.hide()
            s.phase(30)
            for c in rows[p[r]]:
                c.show()
        rows[p[r]][0].style('on')
        rows[p[r]][1].style('soft')
        cap += f'最後把 {p[r]} 加入 `counter`。'
        s.step(cap)
    assert ans == 2 and pairs == [(1, 4), (0, 5)]
    lines[n].hide()
    for i in range(n + 1):
        q.paint(i, 'teal')
    for k, c in rows.values():
        k.style('black')
        c.style('plain')
    for i in range(1, n + 1):
        q.cell[i].style('idle')
        q.name[i - 1].hide()
    for k, (i, r) in enumerate(pairs):
        s.brace(q.x(i) + 4, q.x(r) - 4, 62 + k * 16, color=C.G, sw=2.4)
    va.set(style='ok')
    s.step('5 個數都處理完。總和為 7 的子陣列有兩個，就是綠色括號標出的 a_2 到 a_4 與 a_1 到 a_5，答案是 2。')
    return s
