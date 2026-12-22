from viz import *

A = [3, 1, 2, 7, 4]                         # 範例
N = len(A)
MINE = [2, 3, 1, 4, 5]                      # 自訂的例子，n 也是 5


def _prefix(a):
    p = [0]
    for v in a:
        p.append(p[-1] + v)
    return p


class _Lanes:
    """前綴和依餘數分列：第 i 個圓圈是 p_i，放在「p_i 除以 n 的餘數」那一列；相鄰兩個圓圈之間的格子是 a_i。
    左側是 counter，每種餘數一列。與 p1661.py 的畫法相同，只是高度改成餘數。"""

    def __init__(self, s, a, V=42, x0=152, dx=78, top=20, y0=122, r=17):
        self.s, self.a, self.p, self.V, self.x0, self.dx, self.y0, self.r = s, a, _prefix(a), V, x0, dx, y0, r
        n = self.n = len(a)
        self.bottom = self.y(0) + V / 2
        for m in range(n):
            s.rect(116, self.y(m) - V / 2 + 2, self.x(n) + 26 - 116, V - 4, fill=C.PAPER2, stroke='none', sw=0, rx=8)
        for i in range(n + 1):
            s.line(self.x(i), top, self.x(i), self.bottom, stroke=C.PAPER3, sw=1.4)
        self.pname = [s.mono(self.x(i), self.bottom + 14, f'p{sub(i)}', fs=15, fill=C.MUTED) for i in range(n + 1)]
        self.cell = {i: s.cell(self.x(i) - dx / 2 - 23, top, 46, 36, a[i - 1], 'idle', fs=18) for i in range(1, n + 1)}
        self.name = [s.mono(self.x(i) - dx / 2, top + 48, f'a{sub(i)}', fs=14, fill=C.MUTED) for i in range(1, n + 1)]
        s.mono(66, y0 - 50, 'counter', fs=15, fw=700)
        s.label(47, y0 - 31, '餘數', fs=13, fill=C.MUTED)
        s.label(91, y0 - 31, '個數', fs=13, fill=C.MUTED)
        self.key = {m: s.cell(24, self.y(m) - 14, 46, 28, m, 'black', fs=16, rx=5) for m in range(n)}
        self.num = {m: s.cell(73, self.y(m) - 14, 36, 28, 0, 'plain', fs=16, rx=5) for m in range(n)}

    def x(self, i):
        return self.x0 + i * self.dx

    def y(self, m):
        return self.y0 + (self.n - 1 - m) * self.V

    def rem(self, i):
        return self.p[i] % self.n

    def nodes(self):
        self.node = []
        for i, v in enumerate(self.p):
            g = self.s.g(self.x(i), self.y(self.rem(i)))
            g.c = g.circle(0, 0, self.r, fill=C.WHITE, stroke=C.LINE2, sw=1.8)
            g.t = g.mono(0, 0, v, fs=17, fw=700)
            self.node.append(g)
        return self.node

    def paint(self, i, name):
        fill, stroke, tx, _ = STYLES[name]
        self.node[i].c.set(fill=fill, stroke=stroke)
        self.node[i].t.set(fill=tx)


def chunk():
    p = _prefix(A)
    s = Scene('前綴和 13 切成餘數 3 與兩塊 5：減去同樣餘 3 的 3，剩下完整的兩塊 5；減去餘 1 的 6，剩下的 7 不是整塊')
    U, x0, h = 31, 104, 34
    y = 12
    for title, i, r, ok in (('餘數相同：右端對齊切點，剩下的都是整塊的 5', 1, 4, True), ('餘數不同：右端落在一塊的中間，剩下的不是整塊', 3, 4, False)):
        big, small, d = p[r], p[i], p[r] - p[i]
        assert (big % N == small % N) == ok == (d % N == 0)
        s.label(20, y, title, fs=16, fw=700, anchor='start', fill=C.G if ok else C.R)
        y += 24
        for name, v, yy in ((f'p{sub(r)} = {big}', big, y), (f'p{sub(i)} = {small}', small, y + h + 8)):
            s.mono(x0 - 12, yy + h / 2, name, fs=16, anchor='end', fw=600)
            at = 0
            for k, w in enumerate([v % N] + [N] * (v // N)):
                s.cell(x0 + at * U, yy, w * U, h, w, 'warm' if k == 0 else 'idle', fs=18, rx=3)
                at += w
        cut = x0 + small * U
        yb = y + 2 * (h + 8)
        s.line(cut, y - 6, cut, yb + h + 6, stroke=C.V, sw=2.4)
        s.label(x0 - 12, yb + h / 2, '相減', fs=15, anchor='end', fw=600)
        cuts = [c for c in range(big % N, big + 1, N) if c > small]
        at = small
        for c in cuts:
            full = c - at == N
            s.cell(x0 + at * U, yb, (c - at) * U, h, c - at, 'ok' if full else 'bad', fs=18, rx=3)
            at = c
        s.label(x0 + big * U + 16, yb + h / 2, f'{d}，{"可以" if ok else "不能"}被 5 整除', fs=16, fw=700, anchor='start', fill=C.G if ok else C.R)
        y = yb + h + 34
    return s


def pairs():
    s = Scene('自訂數列 2 3 1 4 5 的前綴和 0、5、10、15 都餘 0：依序加入時分別與之前的 0、1、2、3 個配對，共 6 對')
    q = _Lanes(s, MINE)
    q.nodes()
    group = [i for i in range(N + 1) if q.rem(i) == 0]
    assert group == [0, 2, 4, 5]
    for m in range(N):
        q.num[m].text(sum(q.rem(i) == m for i in range(N + 1)))
    q.key[0].style('ok')
    q.num[0].style('okfill')
    base = q.bottom + 30
    total = 0
    for k, i in enumerate(group):
        q.paint(i, ['black', 'tealfill', 'warmfill', 'on'][k])
        color = [C.MUTED, C.T, C.O, C.V][k]
        for j in group[:k]:
            a, b = q.x(j) + 5 * k - 8, q.x(i) - 9 + 5 * group.index(j)
            d = 12 + (b - a) * 0.2
            s.path(f'M{num(b)} {num(base)} C{num(b)} {num(base + d * 1.3)} {num(a)} {num(base + d * 1.3)} {num(a)} {num(base)}', stroke=color, sw=2.2, cap='round')
            total += 1
    y = base + 104
    s.label(24, y, '加入時配對', fs=15, anchor='start', fill=C.MUTED)
    for k, i in enumerate(group):
        s.mono(q.x(i), y, f'+{k}', fs=18, fw=700, fill=[C.MUTED, C.T, C.O, C.V][k])
    assert total == 6 == sum(sum(MINE[a:b]) % N == 0 for a in range(N) for b in range(a + 1, N + 1))
    return s


def negative():
    n, v = 5, -7
    c = int(math.fmod(v, n))
    assert c == -2 and (c + n) % n == 3 == v % n
    s = Scene('數線上的 -7：C++ 從 -5 往左數 2，得到 -2；要的餘數是從 -10 往右數 3，得到 3，兩者相差 5')
    ax = s.axis(40, 640, 120, -10, 5, ticks=[-10, -7, -5, 0, 5], fs=16)
    for k, b in enumerate((-10, -5, 0)):
        ax.bar(b, b + n, 96, '', 'pale' if k % 2 == 0 else 'idle', h=24, rx=0)
    for b in (-10, -5, 0, 5):
        s.line(ax.at(b), 90, ax.at(b), 126, stroke=C.INK3, sw=2)
    ax.dot(v, 108, r=9)
    ax.ticks[v].set(fill=C.V, fw=700)
    s.arrow(ax.at(-5), 66, ax.at(v) + 2, 66, stroke=C.R, sw=2.6, head=9)
    s.line(ax.at(-5), 56, ax.at(-5), 90, stroke=C.R, sw=1.8, dash='3 4')
    s.label(ax.at(-5) + 14, 66, 'C++ 的 -7 % 5：從 -5 往左 2，得到 -2', fs=16, fill=C.R, fw=600, anchor='start')
    s.arrow(ax.at(-10), 22, ax.at(v) - 2, 22, stroke=C.G, sw=2.6, head=9)
    s.line(ax.at(-10), 12, ax.at(-10), 90, stroke=C.G, sw=1.8, dash='3 4')
    s.line(ax.at(v), 12, ax.at(v), 96, stroke=C.LINE2, sw=1.6, dash='3 4')
    s.label(ax.at(v) + 14, 22, '要的餘數：從 -10 往右 3，得到 3', fs=16, fill=C.G, fw=600, anchor='start')
    y = 178
    for k, w in enumerate((v, 13)):
        yy = y + k * 56
        r1 = int(math.fmod(w, n))
        vals = [w, r1, r1 + n, (r1 + n) % n]
        assert vals[-1] == w % n
        for t, val in enumerate(vals):
            x = 60 + t * 152
            good = 0 <= val < n
            s.cell(x, yy, 72, 40, val, 'soft' if t == 0 else ('ok' if t == 3 else 'idle' if good else 'bad'), fs=19)
            if t < 3:
                s.arrow(x + 80, yy + 26, x + 144, yy + 26, stroke=C.INK3, sw=1.8)
                s.mono(x + 112, yy + 10, ('% 5', '+ 5', '% 5')[t], fs=15, fw=700, fill=C.INK3)
    return s


def run():
    s = Scene('範例 3 1 2 7 4、n 等於 5：前綴和依除以 5 的餘數分列，只有 3 與 13 落在同一列，中間的 1、2、7 總和是 10')
    q = _Lanes(s, A)
    va = s.var(24, 14, 'ans', 0, w=44, namew=42, style='idle')
    guide = s.line(0, 0, 0, 0, stroke=C.O, sw=2.4, dash='7 5', op=0)
    q.nodes()
    counter = [0] * N
    counter[0] = 1
    q.num[0].text(1).style('teal')
    for i in range(1, N + 1):
        q.node[i].hide()
    q.paint(0, 'teal')
    s.step('圓圈是前綴和，放在它除以 5 的餘數那一列，相鄰兩個圓圈之間的格子是陣列的數。`counter` 記錄每一列有幾個圓圈，一開始已經放入 p_0 = 0。')
    prefix = ans = 0
    pair = []
    for i, a in enumerate(A, 1):
        old = prefix
        prefix = ((prefix + a) % N + N) % N
        assert prefix == q.p[i] % N
        va.set(style='idle')
        for k in range(i):
            q.paint(k, 'teal')
        for m in range(N):
            q.key[m].style('black')
            q.num[m].style('plain')
        for k in range(1, N + 1):
            q.cell[k].style('idle')
        guide.hide()
        q.cell[i].style('soft')
        s.phase(260)
        y = q.y(prefix)
        q.node[i].show()
        q.paint(i, 'on')
        s.phase(420)
        guide.set(x1=q.x(i) - 18, x2=114, y1=y, y2=y)
        s.phase(30)
        guide.show()
        q.key[prefix].style('warm')
        s.phase(520)
        hits = [k for k in range(i) if q.p[k] % N == prefix]
        assert counter[prefix] == len(hits)
        ans += counter[prefix]
        cap = f'p_{i} = {q.p[i - 1]} + {a} = {q.p[i]}，除以 5 餘 {prefix}，放在第 {prefix} 列。'
        if hits:
            for k in hits:
                q.paint(k, 'okfill')
                pair.append((k, i))
                for t in range(k + 1, i + 1):
                    q.cell[t].style('ok')
            va.set(ans, 'warm')
            k = hits[0]
            assert sum(A[k:i]) % N == 0
            cap += f'這一列已經有 p_{k}，`ans` 加 {len(hits)}，對應綠色的 a_{k + 1} 到 a_{i}。'
        else:
            cap += '這一列原本沒有圓圈，`ans` 不變。'
        s.phase(620)
        counter[prefix] += 1
        q.num[prefix].text(counter[prefix]).style('soft')
        cap += f'最後 `counter[{prefix}]` 加一，變成 {counter[prefix]}。'
        s.step(cap)
    assert ans == 1 and pair == [(1, 4)] and [q.p[i] % N for i in range(N + 1)] == [0, 3, 4, 1, 3, 2]
    guide.hide()
    for i in range(N + 1):
        q.paint(i, 'okfill' if i in pair[0] else 'teal')
    for m in range(N):
        q.key[m].style('ok' if m == 3 else 'black')
        q.num[m].style('okfill' if m == 3 else 'plain')
    for k in range(1, N + 1):
        q.cell[k].style('ok' if pair[0][0] < k <= pair[0][1] else 'idle')
    va.set(style='ok')
    s.step('只有第 3 列有兩個圓圈，也就是 3 與 13。中間綠色的 1、2、7 總和是 10，可以被 5 整除，所以答案是 1。')
    return s
