from viz import *

X, K = [1, 2, 3, 2, 5, 2, 4, 4], 3
ANS = [0, 1, 1, 1, 2, 0]
OLD, NEW = [3, 1, 5, 2, 4], [1, 5, 2, 4, 4]  # 自訂例子：k = 5，離開 3、加入 4


def _inv(v):
    return sum(v[a] > v[b] for a in range(len(v)) for b in range(a + 1, len(v)))


def _query(v, t):
    """不大於 t 的元素個數，等於 BIT 的前綴和。"""
    return sum(u <= t for u in v)


class _Count:
    """BIT 記錄的出現次數：每個元素是一個方塊，疊在自己的數值上方。青色的底標出這一步要數的數值範圍。"""

    def __init__(self, s, x, base, m, w=42, h=30, gap=10, rows=2):
        self.s, self.x, self.base, self.w, self.h, self.gap, self.m, self.rows = s, x, base, w, h, gap, m, rows
        self.right = x + m * (w + gap) - gap
        self.band = s.rect(x - 5, base - rows * (h + 4) - 6, w + 10, rows * (h + 4) + 6, fill=C.TL, stroke='none', sw=0, rx=7, op=0)
        s.line(x - 10, base, self.right + 10, base, stroke=C.LINE2, sw=2)
        for v in range(1, m + 1):
            s.mono(self.cx(v), base + 16, v, fs=16, fill=C.INK3, fw=600)
        self.col = {v: [] for v in range(1, m + 1)}

    def cx(self, v):
        return self.x + (v - 1) * (self.w + self.gap) + self.w / 2

    def slot(self, v, k):
        return self.x + (v - 1) * (self.w + self.gap), self.base - (k + 1) * (self.h + 4)

    def add(self, v, style='soft'):
        c = self.s.cell(*self.slot(v, len(self.col[v])), self.w, self.h, v, style, fs=17, rx=5)
        self.col[v].append(c)
        return c

    def pop(self, v):
        return self.col[v].pop()

    def region(self, a, b):
        """標出數值 a 到 b；範圍是空的就隱藏。"""
        if a > b:
            self.band.hide()
            return
        l, r = self.cx(a) - self.w / 2 - 5, self.cx(b) + self.w / 2 + 5
        self.band.set(x=l, width=r - l).show()

    def paint(self, a=1, b=0):
        """數值 a 到 b 的方塊塗成青色，其餘紫色，回傳青色的個數。"""
        n = 0
        for v, cs in self.col.items():
            for c in cs:
                c.style('teal' if a <= v <= b else 'soft')
                n += a <= v <= b
        return n

    def frame(self, a, b, text, color=C.INK3):
        pad = self.gap / 2
        l, r = self.cx(a) - self.w / 2 - pad, self.cx(b) + self.w / 2 + pad
        top = self.base - self.rows * (self.h + 4) - 10
        self.s.rect(l, top, r - l, self.base - top + 30, fill='none', stroke=color, sw=2, dash='6 5', rx=8)
        self.s.mono((l + r) / 2, top - 14, text, fs=16, fw=700, fill=color)


def shift():
    s = Scene('柱高是數值，舊視窗 3 1 5 2 4 離開最左邊的 3，右邊比它矮的有 1 與 2；新視窗 1 5 2 4 4 在最右邊加入 4，左邊比它高的只有 5，中間 4 個元素不變')
    mid = OLD[1:]
    assert mid == NEW[:-1]
    U, w, gap, base = 22, 40, 10, 150
    less, more = sum(v < OLD[0] for v in mid), sum(v > NEW[-1] for v in mid)
    assert (_inv(OLD), less, more, _inv(NEW)) == (4, 2, 1, 3) and _inv(OLD) - less + more == _inv(NEW)
    for x0, vals, who, title, color, st in ((30, OLD, 0, '離開最左邊的 3', C.R, 'badfill'), (356, NEW, 4, '加入最右邊的 4', C.O, 'warmfill')):
        t = vals[who]
        cx = lambda i: x0 + i * (w + gap) + w / 2
        right = x0 + 5 * (w + gap) - gap
        s.line(x0 - 8, base, right + 8, base, stroke=C.LINE2, sw=2)
        for i, v in enumerate(vals):
            hit = i != who and (v < t if who == 0 else v > t)
            fill, stroke, _, sw = STYLES[st if i == who else 'teal' if hit else 'dim']
            s.rect(x0 + i * (w + gap), base - v * U, w, v * U, fill=fill, stroke=C.LINE2 if not hit and i != who else stroke, sw=sw, rx=3)
            s.mono(cx(i), base + 16, v, fs=17, fw=700, fill=color if i == who else C.T if hit else C.INK3)
        y = base - t * U
        a, b = (x0 + w + 3, right + 12) if who == 0 else (right - w - 3, x0 - 12)
        s.arrow(a, y, b, y, stroke=color, sw=2.2, dash='7 5')
        s.label((x0 + right) / 2, 14, title, fs=16, fw=700, fill=color)
        l, r = (cx(1), cx(4)) if who == 0 else (cx(0), cx(3))
        s.brace(l - w / 2, r + w / 2, base + 32, '留下的 4 個元素', fs=14)
        n = less if who == 0 else more
        s.label((x0 + right) / 2, base + 76, f'比 {t} {"矮" if who == 0 else "高"}的有 {n} 個，逆序對{"減" if who == 0 else "加"} {n}', fs=16, fw=700, fill=C.T)
    return s


def count():
    s = Scene('留下的 1 5 2 4 依數值排開：query(2) 等於 2，是比 3 小的個數；query(4) 等於 3，用 4 減去 3 得到比 4 大的個數 1')
    mid = OLD[1:]
    for x0, a, b, q, title, color in ((40, 1, 2, 2, '離開的 3：數比它小的', C.R), (390, 5, 5, 4, '加入的 4：數比它大的', C.O)):
        ch = _Count(s, x0, 176, 5, w=40, gap=20, rows=1)
        ch.region(a, b)
        for v in mid:
            ch.add(v)
        n = ch.paint(a, b)
        m = _query(mid, q)
        ch.frame(1, q, f'query({q}) = {m}')
        cx = (ch.x + ch.right) / 2
        s.label(cx, 84, title, fs=16, fw=700, fill=color)
        if q == 2:
            assert n == m == 2
            text = f'青色的有 {n} 個'
        else:
            assert n == len(mid) - m == 1
            text = f'青色的有 {len(mid)} − {m} = {n} 個'
        s.label(cx, 226, text, fs=16, fw=700, fill=C.T)
    return s


def order():
    s = Scene('i = 3 加入 2 時要數比 2 大的個數，正確答案是 1：刪除 1 之前 query(2) 是 2，刪除之後、加入之前是 1，加入 2 之後又變成 2')
    v = X[K]
    stages = [('刪除 1 之前', X[0:3], None), ('刪除 1 之後、加入 2 之前', X[1:3], None), ('加入 2 之後', X[1:4], v)]
    right = sum(u > v for u in X[1:3])
    assert right == 1
    res = []
    for k, (title, vals, new) in enumerate(stages):
        x0 = 30 + k * 236
        ch = _Count(s, x0, 176, 3, w=40, gap=20, rows=2)
        for j, u in enumerate(vals):
            c = ch.add(u, 'soft')
            if new == u and j == len(vals) - 1:
                c.style('warm')
            if k == 0 and j == 0:
                c.style('bad')
        q = _query(vals, v)
        ch.frame(1, v, f'query({v}) = {q}')
        cx = (ch.x + ch.right) / 2
        s.label(cx, 58, title, fs=15, fw=700, fill=C.INK)
        ok = K - 1 - q == right
        s.mono(cx - 14, 230, f'2 - {q} = {K - 1 - q}', fs=17, fw=700, fill=C.G if ok else C.R)
        s.mark(cx + 60, 230, ok, r=11)
        res.append(K - 1 - q)
    assert res == [0, 1, 0]
    return s


def run():
    s = Scene('範例 1 2 3 2 5 2 4 4、k = 3 的視窗逆序對：離開的元素扣掉比它小的個數，加入的元素加上比它大的個數，inv 依序是 0 1 1 1 2 0')
    n = len(X)
    AX, AY, SZ, GAP = 96, 50, 48, 10
    a = s.arr(AX, AY, X, size=SZ, gap=GAP, first=0, style='dim', fs=21, name='x')
    frame = a.frame(0, 0)
    frame.hide()

    def arc(p, q):
        x1, x2 = a.cx(p) + 6, a.cx(q) - 6
        h = 17 if q == p + 1 else 34
        e = s.path(f'M{num(x1)} {AY - 7} C{num(x1)} {AY - 7 - h} {num(x2)} {AY - 7 - h} {num(x2)} {AY - 7}', stroke=C.O, sw=2.6, cap='round', op=0)
        e.tight = True
        return e

    pairs = [(p, q) for p in range(n) for q in range(p + 1, min(n, p + K)) if X[p] > X[q]]
    arcs = {pq: arc(*pq) for pq in pairs}
    OY = AY + SZ + 26
    out = {i: s.cell(a.cx(i) - SZ / 2, OY, SZ, 34, '', 'ghost', fs=17) for i in range(K - 1, n)}
    s.label((a.cx(0) + a.cx(1)) / 2, OY + 17, '逆序對個數', fs=14, fill=C.MUTED)
    ch = _Count(s, 44, 292, 5, rows=2)
    s.label(ch.x - 10, 196, 'BIT 記錄的出現次數', fs=14, fill=C.MUTED, anchor='start')
    PX = 352
    l1 = s.label(PX, 204, '', fs=16, fill=C.T, anchor='start', fw=700, op=1)
    l2 = s.mono(PX, 232, '', fs=16, fill=C.T, anchor='start', fw=600, op=1)
    vi = s.var(PX, 262, 'inv', 0, w=56, h=38, fs=16, namew=44)
    l3 = s.mono(PX + 112, 281, '', fs=16, fill=C.INK3, anchor='start', fw=600, op=1)
    s.step('上排是範例的元素，k = 3，之後會以弧線連接每一個逆序對。下排是 BIT 記錄的出現次數：視窗內的每個元素是一個方塊，疊在自己的數值上方。`inv` 是逆序對個數。')
    inside, inv, ans = [], 0, []

    def style_cells():
        for i in range(n):
            a[i].style('soft' if i in inside else 'dim')

    def info(t1='', t2='', t3=''):
        for e, t in ((l1, t1), (l2, t2), (l3, t3)):
            if t:
                e.set(text=t).show()
            else:
                e.hide()

    def bigger(i):
        """加入 x[i] 之前，數出比它大的方塊。"""
        q = _query([X[j] for j in inside], X[i])
        c = ch.paint(X[i] + 1, 5)
        assert c == len(inside) - q
        ch.region(X[i] + 1, 5)
        return q, c

    def fly(i):
        """x[i] 從陣列落到自己的數值上方。"""
        c = ch.add(X[i], 'warm')
        x, y = c.x, c.y
        c.move(a.cx(i) - ch.w / 2, AY + (SZ - ch.h) / 2).hide()
        s.phase(30)
        c.show().move(x, y)

    # 第一個視窗
    for i in range(K):
        style_cells()
        a[i].style('warm')
        a.fit(frame, 0, i)
        q, c = bigger(i)
        s.phase(420)
        inv += c
        fly(i)
        inside.append(i)
        s.phase(520)
    assert inv == 0
    ch.region(1, 0)
    ch.paint()
    style_cells()
    out[K - 1].text(inv).style('ok')
    ans.append(inv)
    s.step('i = 0 到 2：1、2、3 依序加入，每次加入之前都沒有比它大的方塊，所以第一個視窗 `inv` = 0。')
    for i in range(K, n):
        # 離開
        j = i - K
        y = X[j]
        for e in arcs.values():
            e.set(stroke=C.INK3)
        for p, q_ in pairs:
            if p < j:
                arcs[p, q_].hide()
        inside.remove(j)
        style_cells()
        a[j].style('bad')
        ch.region(1, 0)
        ch.paint()
        ch.col[y][-1].style('bad')
        mine = [pq for pq in pairs if pq[0] == j]
        for pq in mine:
            arcs[pq].set(stroke=C.R)
        info()
        vi.set(style='soft')
        s.phase(620)
        ch.pop(y).hide()
        a.fit(frame, j + 1, i - 1)
        s.phase(420)
        rest = [X[t] for t in inside]
        c = _query(rest, y - 1)
        assert c == sum(u < y for u in rest) == len(mine)
        ch.region(1, y - 1)
        assert ch.paint(1, y - 1) == c
        info(f'比 {y} 小的有 {c} 個', f'query({y - 1}) = {c}')
        s.phase(620)
        old = inv
        inv -= c
        vi.set(inv, 'bad' if c else 'soft')
        info(f'比 {y} 小的有 {c} 個', f'query({y - 1}) = {c}', f'{old} - {c} = {inv}')
        head = f'i = {i}，離開：紅色的 {y} 從視窗與 BIT 移除。'
        if c == 0:
            why = f'剩下的 {rest[0]}、{rest[1]} 沒有比 {y} 小的元素，`inv` 不變。'
        else:
            why = f'剩下的 {rest[0]}、{rest[1]} 中，比 {y} 小的有 {c} 個，失去 {c} 條紅色弧線，`inv` = {old} - {c} = {inv}。'
        s.step(head + why)
        # 加入
        v = X[i]
        for pq in mine:
            arcs[pq].hide()
        style_cells()
        a[i].style('warm')
        a.fit(frame, j + 1, i)
        ch.region(1, 0)
        ch.paint()
        info()
        vi.set(style='soft')
        s.phase(420)
        q, c = bigger(i)
        new = [pq for pq in pairs if pq[1] == i]
        assert len(new) == c
        for pq in new:
            arcs[pq].set(stroke=C.O).show()
        t2 = f'(k - 1) - query({v}) = 2 - {q}'
        info(f'比 {v} 大的有 {c} 個', t2)
        s.phase(720)
        old = inv
        inv += c
        vi.set(inv, 'warm' if c else 'soft')
        info(f'比 {v} 大的有 {c} 個', t2, f'{old} + {c} = {inv}')
        fly(i)
        inside.append(i)
        assert inv == _inv(X[i - K + 1:i + 1])
        ans.append(inv)
        out[i].text(inv).style('ok')
        head = f'i = {i}，加入：橙色的 {v} 在最右邊。'
        if c == 0:
            why = f'剩下的 {rest[0]}、{rest[1]} 沒有比 {v} 大的元素，`inv` 仍是 {inv}。'
        else:
            why = f'剩下的 {rest[0]}、{rest[1]} 中，比 {v} 大的有 {c} 個，多出 {c} 條橙色弧線，`inv` = {old} + {c} = {inv}。'
        s.step(head + why)
    assert ans == ANS
    for e in arcs.values():
        e.hide()
    ch.region(1, 0)
    info()
    vi.hide()
    frame.hide()
    for cs in ch.col.values():
        for c in cs:
            c.style('soft')
    a.style(0, n - 1, 'dim')
    for c in out.values():
        c.style('okfill')
    s.step('六個視窗的逆序對個數依序是 0 1 1 1 2 0，與範例的輸出相同。')
    return s
