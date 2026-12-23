from viz import *

T0 = [4, 2, 3, 1, 7]
OPS = [(2, 1, 5), (1, 1, 5), (2, 1, 5)]
OUT = [17, 32]
OPS2 = [(2, 2, 3), (1, 3, 5), (2, 1, 5)]  # 接在範例之後的自訂操作，用來觀察下推
PY = 51  # 標記的中心與方塊上緣的距離


class _Seg:
    """與 AC 程式相同的遞迴線段樹。x 是直接逐一修改的陣列，用來核對每個節點。"""

    def __init__(self, x):
        self.n, self.x = len(x), [0] + list(x)
        self.rng, self.sum, self.c, self.d, self.inc = {}, {}, {}, {}, {}

        def build(v, l, r):
            self.rng[v], self.c[v], self.d[v] = (l, r), 0, 0
            if l == r:
                self.sum[v] = self.x[l]
                return
            m = (l + r) // 2
            build(2 * v, l, m)
            build(2 * v + 1, m + 1, r)
            self.sum[v] = self.sum[2 * v] + self.sum[2 * v + 1]

        build(1, 1, self.n)

    def apply(self, v, c, d):
        l, r = self.rng[v]
        idx = (l + r) * (r - l + 1) // 2
        assert idx == sum(range(l, r + 1))
        self.inc[v] = c * idx + d * (r - l + 1)
        self.sum[v] += self.inc[v]
        self.c[v] += c
        self.d[v] += d

    def push(self, v):
        if not self.c[v] and not self.d[v]:
            return False
        for u in (2 * v, 2 * v + 1):
            self.apply(u, self.c[v], self.d[v])
        self.c[v] = self.d[v] = 0
        return True

    def update(self, a, b):
        """依 AC 程式的順序逐一回報動作：visit、push、apply、pull。"""
        for i in range(a, b + 1):
            self.x[i] += i - a + 1

        def walk(v):
            l, r = self.rng[v]
            if b < l or r < a:
                return
            if a <= l and r <= b:
                self.apply(v, 1, 1 - a)
                yield 'apply', v
                return
            yield ('push' if self.push(v) else 'visit'), v
            yield from walk(2 * v)
            yield from walk(2 * v + 1)
            self.sum[v] = self.sum[2 * v] + self.sum[2 * v + 1]
            yield 'pull', v

        yield from walk(1)
        self.check()

    def query(self, a, b):
        """依 AC 程式的順序逐一回報動作：visit、push、take；總和存在 self.ans。"""
        self.ans = 0

        def walk(v):
            l, r = self.rng[v]
            if b < l or r < a:
                return
            if a <= l and r <= b:
                self.ans += self.sum[v]
                yield 'take', v
                return
            yield ('push' if self.push(v) else 'visit'), v
            yield from walk(2 * v)
            yield from walk(2 * v + 1)

        yield from walk(1)
        assert self.ans == sum(self.x[a:b + 1])
        self.check()

    def tag(self, v):
        return f'{self.c[v]}i{self.d[v]:+d}' if self.c[v] or self.d[v] else ''

    def stale(self, v):
        """祖先還有標記沒有下推，這個節點的總和就還是舊的。"""
        v //= 2
        while v:
            if self.tag(v):
                return True
            v //= 2
        return False

    def check(self):
        """每個節點加上所有祖先的標記之後，總和必須與實際的陣列相同。"""
        for v, (l, r) in self.rng.items():
            tot, u = self.sum[v], v // 2
            while u:
                tot += self.c[u] * sum(range(l, r + 1)) + self.d[u] * (r - l + 1)
                u //= 2
            assert tot == sum(self.x[l:r + 1])


def _check():
    t, out = _Seg(T0), []
    for op, a, b in OPS + OPS2:
        if op == 2:
            list(t.query(a, b))
            out.append(t.ans)
        else:
            list(t.update(a, b))
    assert out == OUT + [10, 38]


_check()


class _View:
    """線段樹的畫面：方塊中間是總和，下緣是標記，右上角是這一步增加的量；樹的下方是陣列實際的值。"""

    def __init__(self, s, t, ops, w=78):
        self.s, self.t = s, t
        self.q = q = s.segtree(0, 0, t.n, w=w, h=66, gapy=12, tag='rng', vals=t.sum, fs=18)
        self.pill, self.inc = {}, {}
        for v in q:
            b = q[v]
            b.t.set(y=29)
            self.pill[v] = b.g.pill(b.w / 2, PY, '1i+0', 'tealfill', fs=13, w=48, h=20, mono=True).hide()
            self.inc[v] = b.g.mono(b.w - 7, 11, '', fs=13, fw=700, anchor='end', fill=C.O, op=0)
        y = q.low + 14
        self.add = [s.mono(q.cx(i), y + 6, '', fs=15, fw=700, fill=C.O, op=0) for i in range(1, t.n + 1)]
        self.a = s.arr(0, y + 20, t.x[1:], size=w, gap=6, h=34, fs=17, index=False)
        self.ladd = s.label(q.right + 14, y + 6, '這次的增加量', fs=14, fill=C.O, anchor='start', op=0)
        s.label(q.right + 14, self.a[1].cy, '陣列實際的值', fs=14, fill=C.MUTED, anchor='start')
        self.rows = []
        px = q.right + 26
        for i, op in enumerate(ops):
            c = s.cell(px, i * 40, 72, 32, ' '.join(map(str, op)), 'dim', 15)
            self.rows.append((c, s.mono(px + 82, i * 40 + 16, '', fs=17, fw=700, anchor='start', fill=C.G)))

    def start(self, i):
        self.rows[i][0].style('on')
        if i:
            self.rows[i - 1][0].style('pale')

    def out(self, i, v):
        self.rows[i][1].set(text=v)

    def sync(self, vs=None):
        for v in vs or self.q:
            self.q[v].text(self.t.sum[v])
            self.tags(v)

    def tags(self, v):
        x = self.t.tag(v)
        if x:
            self.pill[v].text(x)
            self.pill[v].show()
        else:
            self.pill[v].hide()

    def grow(self, vs=()):
        """在節點右上角寫出這一步增加的量。"""
        for v in self.q:
            if v in vs:
                self.inc[v].set(text=f'{self.t.inc[v]:+d}').show()
            else:
                self.inc[v].hide()

    def real(self, rng=None, style='warm'):
        """更新陣列實際的值；rng 是這次修改的範圍，標出每個位置的增加量。"""
        for i in range(1, self.t.n + 1):
            on = rng and rng[0] <= i <= rng[1]
            self.a[i].text(self.t.x[i]).style(style if on else 'idle')
            if on and style == 'warm':
                self.add[i - 1].set(text=f'+{i - rng[0] + 1}').show()
            else:
                self.add[i - 1].hide()
        (self.ladd.show if rng and style == 'warm' else self.ladd.hide)()

    def paint(self, **kw):
        for v in self.q:
            self.q[v].style('dim' if self.t.stale(v) else 'plain')
        for name, vs in kw.items():
            for v in vs:
                self.q[v].style(name)

    def fly(self, v, x):
        """內容為 x 的標記由節點 v 移到兩個子節點。"""
        s, q = self.s, self.q
        moving = []
        for u in (2 * v, 2 * v + 1):
            p = s.pill(q[v].cx, q[v].y + PY, x, 'tealfill', fs=13, w=48, h=20, mono=True).hide()
            moving.append((p, q[u].cx - 24, q[u].y + PY - 10))
        s.phase(30)
        self.pill[v].hide()
        for p, _, _ in moving:
            p.show()
        s.phase(30)
        for p, x, y in moving:
            p.move(x, y)
        s.phase(700)
        for p, _, _ in moving:
            p.hide()


    def send(self, i, x, vs):
        """第 i 筆修改的一次函數 x 由右側的操作移到節點 vs 的標記上。"""
        s, q, c = self.s, self.q, self.rows[i][0]
        moving = [(s.pill(c.x + c.w + 32, c.cy, x, 'warmfill', fs=13, w=48, h=20, mono=True).hide(), q[v]) for v in vs]
        s.phase(30)
        for p, _ in moving:
            p.show()
        s.phase(500)
        for p, b in moving:
            p.move(b.cx - 24, b.y + PY - 10)
        s.phase(700)
        for p, _ in moving:
            p.hide()


def stairs():
    a, b, n = 3, 5, 5
    s = Scene('修改 [3, 5] 時，位置 3、4、5 分別增加 1、2、3，等於高度為 i 的階梯扣掉下方的 2')
    u, w, gap, base = 28, 58, 8, 5 * 28 + 16
    cx = lambda i: (i - 1) * (w + gap) + w / 2
    for i in range(1, n + 1):
        x, on = (i - 1) * (w + gap), a <= i <= b
        low = min(i, a - 1)
        s.rect(x, base - low * u, w, low * u, fill=C.PAPER3 if on else C.PAPER2, stroke=C.LINE2 if on else C.LINE, sw=1.4, rx=3)
        if on:
            k = i - a + 1
            assert k == i + (1 - a)
            s.rect(x, base - i * u, w, k * u, fill=C.VL, stroke=C.V, sw=1.8, rx=3)
            s.mono(cx(i), base - (low + k / 2) * u, f'+{k}', fs=19, fw=700, fill=C.V)
        s.mono(cx(i), base + 18, i, fs=16, fw=700 if on else 500, fill=C.INK if on else C.FAINT)
    right = n * (w + gap) - gap
    y = base - (a - 1) * u
    s.line(-14, y, right + 14, y, stroke=C.O, sw=2, dash='7 5')
    s.label(-22, y, f'高度 {a - 1}', fs=15, fw=600, anchor='end', fill=C.O)
    s.line(-14, base, right + 14, base, stroke=C.LINE2, sw=1.6)
    s.label(-22, base + 18, '位置 i', fs=15, fill=C.MUTED, anchor='end')
    s.brace((a - 1) * (w + gap), right, base + 34, f'修改 [{a}, {b}]', color=C.V, fw=600)
    idx, cnt = sum(range(a, b + 1)), b - a + 1
    tot = idx + (1 - a) * cnt
    assert tot == sum(range(1, cnt + 1)) == 6
    tx = right + 44
    for k, (name, f, col) in enumerate((('整根柱子', f'{a} + {a + 1} + {b} = {idx}', C.INK), ('灰色部分', f'{a - 1} × {cnt} = {(a - 1) * cnt}', C.MUTED), ('紫色部分', f'{idx} - {(a - 1) * cnt} = {tot}', C.V))):
        yy = 44 + k * 40
        s.label(tx, yy, name, fs=15, anchor='start', fill=col, fw=600)
        s.mono(tx + 78, yy, f, fs=16, anchor='start', fill=col, fw=600)
    s.line(tx, 44 + 60, tx + 212, 44 + 60, stroke=C.LINE2)
    return s


def add():
    a, b = 3, 5
    f1, f2 = [i for i in range(a, b + 1)], [i - 2 for i in range(a, b + 1)]
    both = [p + q for p, q in zip(f1, f2)]
    assert both == [2 * i - 2 for i in range(a, b + 1)] == [4, 6, 8]
    s = Scene('位置 3、4、5 先增加 3、4、5，再增加 1、2、3，合計增加 4、6、8，等於 2i - 2')
    u, w, gap, base = 15, 46, 6, 8 * 15 + 22
    pw = 3 * w + 2 * gap
    for k, (rows, title, tag) in enumerate((((f1, None), '「1 1 5」的增加量', '1i+0'), ((None, f2), '「1 3 5」的增加量', '1i-2'), ((f1, f2), '兩次合計', '2i-2'))):
        x0 = k * (pw + 60)
        for j in range(3):
            y, x = base, x0 + j * (w + gap)
            for vals, fill, st in ((rows[0], C.VL, C.V), (rows[1], C.TL, C.T)):
                if vals:
                    s.rect(x, y - vals[j] * u, w, vals[j] * u, fill=fill, stroke=st, sw=1.6, rx=3)
                    y -= vals[j] * u
            v = (both if k == 2 else f1 if k == 0 else f2)[j]
            s.mono(x + w / 2, y - 13, f'+{v}', fs=17, fw=700, fill=(C.V, C.T, C.INK)[k])
            s.mono(x + w / 2, base + 16, a + j, fs=15, fill=C.MUTED)
        s.line(x0 - 6, base, x0 + pw + 6, base, stroke=C.LINE2, sw=1.6)
        s.label(x0 + pw / 2, base + 44, title, fs=15, fw=600, fill=(C.V, C.T, C.INK)[k])
        s.pill(x0 + pw / 2, base + 74, tag, ('on', 'tealfill', 'ok')[k], fs=16, w=72, h=28, mono=True)
        if k:
            s.label(x0 - 30, base - 40, '+=' [k - 1], fs=26, fw=600, fill=C.MUTED, mono=True)
    s.label(-14, base + 16, '位置 i', fs=14, fill=C.MUTED, anchor='end')
    return s


def _after_sample():
    t = _Seg(T0)
    for op, a, b in OPS:
        list(t.query(a, b) if op == 2 else t.update(a, b))
    return t


def run():
    t = _Seg(T0)
    s = Scene('範例的三筆操作：查詢 [1, 5] 得到 17；修改 [1, 5] 後總和增加 15，標記留在根節點；再次查詢得到 32')
    w = _View(s, t, OPS)
    s.step('方塊左上角是節點負責的區間，中間是這一段的總和；最下排是陣列實際的值，用來對照。右側是範例的三筆操作。')
    w.start(0)
    assert list(t.query(1, 5)) == [('take', 1)] and t.ans == OUT[0]
    w.paint(on=[1])
    w.out(0, t.ans)
    s.step(f'查詢 [1, 5]：根節點完全落在範圍內，直接取用總和，輸出 {t.ans}。')
    w.start(1)
    old = t.sum[1]
    w.paint()
    assert list(t.update(1, 5)) == [('apply', 1)]
    w.send(1, '1i+0', [1])
    w.sync([1])
    w.grow([1])
    w.real((1, 5))
    w.paint(warm=[1])
    s.step(f'修改 [1, 5]：位置 i 增加 i，整段共增加 1 + 2 + 3 + 4 + 5 = {t.inc[1]}。根節點變成 {old} + {t.inc[1]} = {t.sum[1]}，貼上標記 {t.tag(1)} 就停止；底下的節點還沒有更新，以灰色表示。')
    w.start(2)
    assert list(t.query(1, 5)) == [('take', 1)] and t.ans == OUT[1]
    w.grow()
    w.real()
    w.paint(on=[1])
    w.out(2, t.ans)
    s.step(f'再次查詢 [1, 5]：根節點的總和已經包含這次修改，直接取用，輸出 {t.ans}。過程中沒有進入子節點，所以標記一直留在根節點。')
    return s


def push():
    t = _after_sample()
    s = Scene('接在範例之後的三筆自訂操作：查詢 [2, 3] 使標記 1i+0 一路下推，得到 10；修改 [3, 5] 使標記合併成 2i-2；查詢 [1, 5] 得到 38')
    w = _View(s, t, OPS2)
    q = w.q
    w.sync()
    w.paint()
    s.step('接續範例結束時的狀態：根節點帶著標記 1i+0，灰色節點還沒有收到這次修改。右側是自訂的三筆操作。')
    # 查詢 [2, 3]
    w.start(0)
    w.paint(pale=[1])
    g, x = t.query(2, 3), t.tag(1)
    assert next(g) == ('push', 1)
    w.fly(1, x)
    w.sync([1, 2, 3])
    w.grow([2, 3])
    w.paint(pale=[1], warm=[2, 3])
    assert (t.inc[2], t.inc[3], t.sum[2], t.sum[3]) == (6, 9, 15, 17)
    s.step(f'查詢 [2, 3]：根節點只有一部分落在範圍內，先下推標記。兩個子節點收到相同的 1i+0，各自以自己的位置計算：[1, 3] 增加 1 + 2 + 3 = {t.inc[2]}，[4, 5] 增加 4 + 5 = {t.inc[3]}。')
    q.trail([2], 'on')
    w.grow()
    w.paint(pale=[1, 2])
    for u in (4, 5):
        q[u].style('dim')
    x = t.tag(2)
    assert next(g) == ('push', 2)
    w.fly(2, x)
    w.sync([2, 4, 5])
    w.grow([4, 5])
    w.paint(pale=[1, 2], warm=[4, 5])
    assert (t.inc[4], t.inc[5], t.sum[4], t.sum[5]) == (3, 3, 9, 6)
    s.step(f'[1, 3] 也只有一部分落在範圍內，再往下推。[1, 2] 增加 1 + 2 = {t.inc[4]}，總和變成 {t.sum[4]}；[3, 3] 增加 {t.inc[5]}，總和變成 {t.sum[5]}。')
    q.trail([2, 4], 'on')
    w.grow()
    w.paint(pale=[1, 2, 4])
    x = t.tag(4)
    assert next(g) == ('push', 4)
    w.fly(4, x)
    w.sync([4, 8, 9])
    w.grow([8, 9])
    w.paint(pale=[1, 2, 4], warm=[8, 9])
    assert (t.inc[8], t.inc[9], t.sum[8], t.sum[9]) == (1, 2, 5, 4)
    s.step(f'[1, 2] 同樣要往下推。[1, 1] 增加 1，總和變成 {t.sum[8]}；[2, 2] 增加 2，總和變成 {t.sum[9]}。')
    assert list(g) == [('take', 9), ('take', 5)] and t.ans == 10
    w.grow()
    q.trail([2, 4, 9, 5], 'on')
    w.paint(pale=[1, 2, 4], on=[9, 5])
    w.real((2, 3), 'ok')
    w.out(0, t.ans)
    s.step(f'取用 [2, 2] 與 [3, 3]，總和 {t.sum[9]} + {t.sum[5]} = {t.ans}，與最下排的實際值相符。這次用不到的 [1, 1] 與 [4, 5] 仍帶著標記，留在原處。')
    # 修改 [3, 5]
    q.trail(q, 'idle')
    w.start(1)
    old = dict(t.sum)
    ev = list(t.update(3, 5))
    assert ev == [('visit', 1), ('visit', 2), ('apply', 5), ('pull', 2), ('apply', 3), ('pull', 1)]
    q.trail([2, 5, 3], 'on')
    for v in q:
        q[v].style('pale' if v in (1, 2) else 'dim' if v in (6, 7) else 'plain')
    for c in w.a:
        c.style('idle')
    w.send(1, '1i-2', [5, 3])
    w.sync([5, 3])
    w.grow([5, 3])
    w.real((3, 5))
    w.paint(pale=[1, 2], warm=[5, 3])
    assert (t.inc[5], t.inc[3], t.tag(5), t.tag(3)) == (1, 5, '2i-2', '2i-2')
    s.step(f'修改 [3, 5]：增加量是 1i-2。[3, 3] 增加 3 - 2 = {t.inc[5]}；[4, 5] 增加 (4 + 5) - 2 × 2 = {t.inc[3]}，變成 {t.sum[3]}。兩個節點原有的 1i+0 加上 1i-2，標記合併成 {t.tag(3)}。')
    w.grow()
    w.sync([2, 1])
    for c in w.a:
        c.style('idle')
    for c in w.add + [w.ladd]:
        c.hide()
    w.paint(warm=[2, 1])
    q.trail(q, 'idle')
    q.trail([2, 3, 4, 5], 'warm')
    s.step(f'返回時重算祖先的總和：[1, 3] 是 {t.sum[4]} + {t.sum[5]} = {t.sum[2]}，根節點是 {t.sum[2]} + {t.sum[3]} = {t.sum[1]}。')
    # 查詢 [1, 5]
    q.trail(q, 'idle')
    w.start(2)
    assert list(t.query(1, 5)) == [('take', 1)] and t.ans == 38
    w.paint(on=[1])
    w.real((1, 5), 'ok')
    w.out(2, t.ans)
    s.step(f'查詢 [1, 5]：直接取用根節點，輸出 {t.ans}，與最下排實際值的總和 {" + ".join(map(str, t.x[1:]))} = {sum(t.x)} 相符。')
    return s
