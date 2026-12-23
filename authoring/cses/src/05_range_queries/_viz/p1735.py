from viz import *

T0 = [2, 3, 1, 1, 5, 3]
OPS = [(3, 3, 5), (1, 2, 4, 2), (3, 3, 5), (2, 2, 4, 5), (3, 3, 5)]
OUT = [7, 11, 15]
OPS2 = [(2, 1, 6, 4), (1, 1, 3, 2), (3, 2, 3)]  # 自訂的操作，用來觀察下推


class _Seg:
    """與 AC 程式相同的遞迴線段樹。x 是直接逐一修改的陣列，用來核對每個節點。"""

    def __init__(self, x):
        self.n, self.x = len(x), [0] + list(x)
        self.rng, self.sum, self.set, self.add = {}, {}, {}, {}

        def build(v, l, r):
            self.rng[v], self.set[v], self.add[v] = (l, r), 0, 0
            if l == r:
                self.sum[v] = self.x[l]
                return
            m = (l + r) // 2
            build(2 * v, l, m)
            build(2 * v + 1, m + 1, r)
            self.sum[v] = self.sum[2 * v] + self.sum[2 * v + 1]

        build(1, 1, self.n)

    def apply(self, v, s, x):
        n = self.rng[v][1] - self.rng[v][0] + 1
        if s:
            self.sum[v], self.set[v], self.add[v] = s * n, s, 0
        self.sum[v] += x * n
        self.add[v] += x

    def push(self, v):
        if not self.set[v] and not self.add[v]:
            return False
        for u in (2 * v, 2 * v + 1):
            self.apply(u, self.set[v], self.add[v])
        self.set[v] = self.add[v] = 0
        return True

    def update(self, a, b, s, x):
        """依 AC 程式的順序逐一回報動作：visit、push、apply、pull。"""
        for i in range(a, b + 1):
            self.x[i] = (s or self.x[i]) + x

        def walk(v):
            l, r = self.rng[v]
            if b < l or r < a:
                return
            if a <= l and r <= b:
                self.apply(v, s, x)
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

    def tagged(self, v):
        return bool(self.set[v] or self.add[v])

    def stale(self, v):
        """祖先還有標記沒有下推，這個節點的總和就還是舊的。"""
        v //= 2
        while v:
            if self.tagged(v):
                return True
            v //= 2
        return False

    def check(self):
        """每個節點依序套用祖先的標記之後，總和必須與實際的陣列相同。"""
        for v, (l, r) in self.rng.items():
            tot, u = self.sum[v], v // 2
            while u:
                tot = (self.set[u] * (r - l + 1) if self.set[u] else tot) + self.add[u] * (r - l + 1)
                u //= 2
            assert tot == sum(self.x[l:r + 1])


def _check():
    for ops, want in ((OPS, OUT), (OPS2, [12])):
        t, out = _Seg(T0), []
        for op in ops:
            if op[0] == 3:
                list(t.query(op[1], op[2]))
                out.append(t.ans)
            else:
                list(t.update(op[1], op[2], *((0, op[3]) if op[0] == 1 else (op[3], 0))))
        assert out == want
    # 若 [1, 3] 加上 2 之前沒有先下推，較舊的 =4 之後才推下來，會蓋掉較新的 +2
    t = _Seg(T0)
    list(t.update(1, 6, 4, 0))
    t.apply(2, 0, 2)
    t.push(1)
    assert (t.sum[2], t.set[2], t.add[2]) == (12, 4, 0)


_check()


class _View:
    """線段樹的畫面：方塊中間是總和，下緣是標記，青色是設值、橙色是加值。"""

    def __init__(self, s, t, w=66, ops=()):
        self.s, self.t = s, t
        self.q = q = s.segtree(0, 0, t.n, w=w, h=60, gapy=14, tag='rng', vals=t.sum, fs=18)
        self.pill = {}
        for v in q:
            b = q[v]
            b.t.set(y=27)
            self.pill[v] = tuple(b.g.pill(b.w / 2, 47, '', st, fs=13, w=28, h=19, mono=True).hide() for st in ('tealfill', 'warmfill'))
        px = q.right + 26
        self.rows = []
        for i, op in enumerate(ops):
            c = s.cell(px, i * 40, 86, 32, ' '.join(map(str, op)), 'dim', 15)
            self.rows.append((c, s.mono(px + 96, i * 40 + 16, '', fs=17, fw=700, anchor='start', fill=C.G)))
        self.px = px

    def start(self, i):
        self.rows[i][0].style('on')
        if i:
            self.rows[i - 1][0].style('pale')

    def out(self, i, v):
        self.rows[i][1].set(text=v)

    def tags(self, v):
        """依目前的狀態顯示節點 v 的標記。"""
        a, b = self.pill[v]
        w, st, ad = self.q[v].w, self.t.set[v], self.t.add[v]
        d = 16 if st and ad else 0
        for p, on, text, x in ((a, st, f'={st}', w / 2 - d), (b, ad, f'+{ad}', w / 2 + d)):
            if on:
                p.text(text).move(x - p.w / 2)
                p.show()
            else:
                p.hide()

    def sync(self, only=None):
        for v in only or self.q:
            self.q[v].text(self.t.sum[v])
            self.tags(v)

    def paint(self, **kw):
        """kw 是 {樣式: 節點清單}，其餘的節點依是否更新顯示白色或灰色。"""
        for v in self.q:
            self.q[v].style('dim' if self.t.stale(v) else 'plain')
        for name, vs in kw.items():
            for v in vs:
                self.q[v].style(name)

    def fly(self, v, tag):
        """標記由節點 v 移到兩個子節點。tag 是下推之前的 (設值, 加值)。"""
        s, q = self.s, self.q
        moving = []
        k = [(st, x) for st, x in (('tealfill', f'={tag[0]}' if tag[0] else ''), ('warmfill', f'+{tag[1]}' if tag[1] else '')) if x]
        d = 16 if len(k) == 2 else 0
        for u in (2 * v, 2 * v + 1):
            for j, (st, x) in enumerate(k):
                off = (2 * j - 1) * d if d else 0
                p = s.pill(q[v].cx + off, q[v].y + 47, x, st, fs=13, w=28, h=19, mono=True).hide()
                moving.append((p, q[u].cx + off - 14, q[u].y + 47 - 9.5))
        s.phase(30)
        for p in self.pill[v]:
            p.hide()
        for p, x, y in moving:
            p.show()
        s.phase(30)
        for p, x, y in moving:
            p.move(x, y)
        s.phase(700)
        for p, x, y in moving:
            p.hide()


def compose():
    vals, ops = [1, 4, 2], [('+', 2), ('=', 5), ('+', 3), ('+', 1)]
    n = len(vals)
    s = Scene('三個數 1、4、2 依序加上 2、設為 5、加上 3、加上 1，最後等於先設成 5、再加上 4，三個數都是 9')
    U, base, w, gap = 17, 232, 60, 18
    X0 = 16
    s.label(0, 15, '修改', fs=14, fill=C.MUTED, anchor='start')
    chips, cut = [], []
    for i, (k, x) in enumerate(ops):
        cx = 42 + i * 72
        chips.append(s.cell(cx, 0, 58, 30, f'{k}{x}', 'dim', 16))
        cut.append(s.line(cx + 8, 15, cx + 50, 15, stroke=C.R, sw=2.2, op=0))
    s.line(X0 - 12, base, X0 + n * (w + gap) - gap + 12, base, stroke=C.LINE2, sw=2)
    xs = [X0 + i * (w + gap) for i in range(n)]
    old = [s.rect(x, base - v * U, w, v * U, fill=C.PAPER3, stroke=C.LINE2, sw=1.4, rx=3) for x, v in zip(xs, vals)]
    lay_s = [s.rect(x, base, w, 0, fill=C.TL, stroke=C.T, sw=1.6, rx=3, op=0) for x in xs]
    lay_a = [s.rect(x, base - v * U, w, 0, fill=C.OL, stroke=C.O, sw=1.6, rx=3, op=0) for x, v in zip(xs, vals)]
    top = [s.mono(x + w / 2, base - v * U - 14, v, fs=18, fw=700) for x, v in zip(xs, vals)]
    rx = X0 + n * (w + gap) + 4
    ls = s.label(rx, base, '', fs=15, fill=C.T, fw=600, anchor='start', op=0)
    la = s.label(rx, base, '', fs=15, fill=C.O, fw=600, anchor='start', op=0)
    vx = rx + 100
    v_set = s.var(vx, 78, 'setTag', 0, w=52, namew=72, style='idle')
    v_add = s.var(vx, 124, 'addTag', 0, w=52, namew=72, style='idle')
    v_sum = s.var(vx, 170, 'sum', sum(vals), w=52, namew=72, style='idle')

    cur, st, ad, tot = list(vals), 0, 0, sum(vals)
    s.step('一個節點負責三個數 1、4、2，柱高是數值，總和是 7。上方四次修改都涵蓋整段。`setTag` 是要先設成的值，0 代表沒有設值；`addTag` 是之後還要加上的值。')
    caps = []
    for i, (k, x) in enumerate(ops):
        if i:
            chips[i - 1].style('pale' if ops[i - 1][0] == '=' or st or i == 1 else 'dim')
        chips[i].style('on')
        for v in (v_set, v_add, v_sum):
            v.set(style='idle')
        if k == '=':
            s.phase(420)
            for r in old + lay_a:
                r.set(fill=C.RL, stroke=C.R)
            for j in range(i):
                chips[j].style('dim')
                cut[j].show()
            s.phase(700)
            for j in range(n):
                old[j].hide()
                lay_a[j].set(y=base - x * U, height=0, fill=C.OL, stroke=C.O).hide()
                lay_s[j].set(y=base - x * U, height=x * U).show()
            cur, st, ad, tot = [x] * n, x, 0, x * n
            v_set.set(st, 'teal')
            v_add.set(0, 'warm')
            v_sum.set(tot, 'soft')
            s.step_cap = f'設為 {x}：不論原本多高，三根柱子都換成青色的 {x}。先前的修改不再有影響，所以 `setTag` = {st}、`addTag` 歸零，總和是 {x} × {n} = {tot}。'
        else:
            s.phase(420)
            ad0, tot0 = ad, tot
            ad, tot = ad + x, tot + x * n
            cur = [c + x for c in cur]
            for j in range(n):
                lay_a[j].set(y=base - cur[j] * U, height=ad * U).show()
            v_add.set(ad, 'warm')
            v_sum.set(tot, 'soft')
            how = f'{ad0} + {x} = {ad}' if ad0 else f'{ad}'
            s.step_cap = f'加上 {x}：{"青色的 5 上面" if st and not ad0 else "橙色的部分" if ad0 else "三根柱子都"}{"再增加" if ad0 else "疊上橙色的"} {x}，`addTag` = {how}，總和 {tot0} + {x} × {n} = {tot}。'
        for j in range(n):
            top[j].set(text=cur[j], y=base - cur[j] * U - 14)
        assert cur == [(st or v) + ad for v in vals] and tot == sum(cur)
        s.step(s.step_cap)
    assert (st, ad, cur) == (5, 4, [9, 9, 9])
    chips[-1].style('pale')
    ls.set(text=f'先設成 {st}', y=base - st * U / 2).show()
    la.set(text=f'再加上 {ad}', y=base - (st + ad / 2) * U).show()
    v_set.set(style='teal')
    v_add.set(style='warm')
    v_sum.set(style='ok')
    s.step(f'四次修改只留下兩個數：先設成 {st}，再加上 {ad}，三個數都是 {st + ad}。劃掉的 +2 發生在設值之前，已經沒有作用；設值之後的 +3 與 +1 合成 {ad}。')
    return s


def _name(q, v):
    l, r = q.rng[v]
    return f'[{l}, {r}]'


def push():
    t = _Seg(T0)
    s = Scene('自訂的三筆操作：把 [1, 6] 設為 4、把 [1, 3] 加上 2、查詢 [2, 3]。標記停在完全落在範圍內的節點，需要進入子節點時才往下推')
    w = _View(s, t, ops=OPS2)
    q = w.q
    a = s.arr(0, q.low + 14, t.x[1:], size=66, gap=6, h=32, fs=17, index=False)
    s.label(q.right + 14, a[1].cy, '陣列實際的值', fs=14, fill=C.MUTED, anchor='start')

    def real(l, r):
        for i in range(1, t.n + 1):
            a[i].text(t.x[i]).style('warm' if l <= i <= r else 'idle')

    s.step('初始陣列與範例相同，右側是自訂的三筆操作。方塊中間是節點記錄的總和，最下排是陣列實際的值，用來比較節點有沒有跟上修改。')
    # 把 [1, 6] 設為 4
    w.start(0)
    q[1].style('bad')
    a.style(1, 6, 'bad')
    s.phase(700)
    ev = list(t.update(1, 6, 4, 0))
    assert ev == [('apply', 1)]
    real(1, 6)
    w.sync([1])
    w.paint(warm=[1])
    s.step(f'把 [1, 6] 設為 4：根節點完全落在範圍內，總和改成 4 × 6 = {t.sum[1]}，貼上標記 =4 就停止。底下的節點還沒有收到這次修改，以灰色表示。')
    # 把 [1, 3] 加上 2
    w.start(1)
    g = t.update(1, 3, 0, 2)
    tag = (t.set[1], t.add[1])
    assert next(g) == ('push', 1)
    for c in a:
        c.style('idle')
    w.paint(pale=[1])
    for u in (2, 3):
        q[u].style('dim')
    w.fly(1, tag)
    w.sync([1, 2, 3])
    w.paint(pale=[1], warm=[2, 3])
    s.step(f'把 [1, 3] 加上 2：根節點只有一部分落在範圍內，必須進入子節點，所以先把 =4 往下推。[1, 3] 與 [4, 6] 的總和都改成 4 × 3 = {t.sum[2]}，根節點的標記清空。')
    assert next(g) == ('apply', 2)
    real(1, 3)
    w.sync([2])
    w.paint(warm=[2])
    s.phase(700)
    assert list(g) == [('pull', 1)]
    w.sync([1])
    w.paint(warm=[1, 2])
    q.trail([2, 3], 'warm')
    s.step(f'[1, 3] 完全落在範圍內，總和加上 2 × 3 變成 {t.sum[2]}，標記變成 =4 與 +2，代表先設成 4、再加上 2。返回時重算根節點，{t.sum[2]} + {t.sum[3]} = {t.sum[1]}。')
    q.trail(q, 'idle')
    # 查詢 [2, 3]
    w.start(2)
    for c in a:
        c.style('idle')
    g = t.query(2, 3)
    assert next(g) == ('visit', 1)
    w.paint(pale=[1, 2])
    q.trail([2], 'on')
    tag = (t.set[2], t.add[2])
    assert next(g) == ('push', 2)
    w.fly(2, tag)
    w.sync([2, 4, 5])
    w.paint(pale=[1, 2], warm=[4, 5])
    s.step(f'查詢 [2, 3]：根節點沒有標記，直接往左。[1, 3] 只有一部分落在範圍內，先把 =4 與 +2 往下推。[1, 2] 變成 (4 + 2) × 2 = {t.sum[4]}，[3, 3] 變成 4 + 2 = {t.sum[5]}。')
    tag = (t.set[4], t.add[4])
    w.paint(pale=[1, 2, 4])
    q.trail([2, 4], 'on')
    assert next(g) == ('push', 4)
    w.fly(4, tag)
    w.sync([4, 8, 9])
    w.paint(pale=[1, 2, 4], warm=[8, 9])
    s.step(f'[1, 2] 也只有一部分落在範圍內，再把標記往下推，[1, 1] 與 [2, 2] 都變成 4 + 2 = {t.sum[8]}。')
    assert list(g) == [('take', 9), ('take', 5)]
    w.paint(pale=[1, 2, 4], on=[9, 5])
    q.trail([2, 4, 9, 5], 'on')
    a[2].style('ok')
    a[3].style('ok')
    w.out(2, t.ans)
    s.step(f'取用 [2, 2] 與 [3, 3]，總和 {t.sum[9]} + {t.sum[5]} = {t.ans}，與最下排的實際值相符。[4, 6] 的 =4 留在原處，底下的灰色節點這次用不到，不必更新。')
    return s


def run():
    t = _Seg(T0)
    s = Scene('範例的五筆操作：查詢 [3, 5] 得到 7，[2, 4] 加上 2 之後得到 11，[2, 4] 設為 5 之後得到 15')
    w = _View(s, t, ops=OPS)
    q = w.q
    s.step('方塊左上角是節點負責的區間，中間是這一段的總和，一開始都沒有標記。右側是五筆操作，依序處理。')
    k = 0
    for i, op in enumerate(OPS):
        w.start(i)
        q.trail(q, 'idle')
        if op[0] == 3:
            seen = list(t.query(op[1], op[2]))
            assert all(e != 'push' for e, _ in seen)
            take = [v for e, v in seen if e == 'take']
            assert take == [5, 6] == q.cover(3, 5)
            w.paint(pale=[v for e, v in seen if e == 'visit'], on=take)
            q.trail([v for _, v in seen], 'on')
            w.out(i, t.ans)
            assert t.ans == OUT[k]
            head = ['查詢 [3, 5]：由 [3, 3] 與 [4, 5] 兩個節點拼成', '再次查詢 [3, 5]：取用同樣兩個節點', '第三次查詢 [3, 5]：仍然取用同樣兩個節點'][k]
            s.step(f'{head}，總和 {t.sum[5]} + {t.sum[6]} = {t.ans}，輸出 {t.ans}。' + ('深紫色是取用的節點，淺紫色是經過的節點。' if k == 0 else ''))
            k += 1
            continue
        a, b, x = op[1:]
        old = {v: t.sum[v] for v in q}
        ev = list(t.update(a, b, *((0, x) if op[0] == 1 else (x, 0))))
        hit, up = [v for e, v in ev if e == 'apply'], [v for e, v in ev if e == 'pull']
        assert hit == [9, 5, 12] and up == [4, 2, 6, 3, 1] and all(e != 'push' for e, _ in ev)
        w.paint(pale=up)
        q.trail(up + hit, 'on')
        if op[0] == 2:
            for v in hit:
                q[v].style('bad')
                w.pill[v][1].style('badfill')
            s.phase(800)
        w.sync(hit)
        w.paint(pale=up, warm=hit)
        if op[0] == 1:
            s.step(f'把 [2, 4] 加上 {x}：完全落在範圍內的節點是 [2, 2]、[3, 3]、[4, 4]，總和各加上 {x}，並貼上橙色標記 +{x}。經過的祖先節點還沒有重算。')
        else:
            s.step(f'把 [2, 4] 設為 {x}：同樣是這三個節點，總和改成 {x}，貼上青色標記 ={x}。設值蓋掉先前的加值，所以原本的 +2 消失。')
        w.sync(up)
        w.paint(warm=up)
        q.trail(q, 'idle')
        q.trail([u for v in up for u in (2 * v, 2 * v + 1)], 'warm')
        f = lambda v: f'{_name(q, v)} 是 {t.sum[2 * v]} + {t.sum[2 * v + 1]} = {t.sum[v]}'
        s.step(f'返回時重算祖先的總和：{f(4)}，{f(2)}，{f(6)}，{f(3)}，根節點是 {t.sum[2]} + {t.sum[3]} = {t.sum[1]}。')
        assert old[1] != t.sum[1]
    assert k == 3
    return s
