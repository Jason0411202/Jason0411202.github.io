from viz import *

X = [1, 2, -1, 3, 1, -5, 1, 4]
OPS = [(2, 2, 6), (1, 4, -2), (2, 2, 6), (2, 3, 4)]
OUT = [5, 2, 0]
F = ('sum', 'pref')


def _leaf(v):
    return (v, max(0, v))


def _combine(L, R):
    return (L[0] + R[0], max(L[1], L[0] + R[1]))


def _sums(a):
    """空前綴與每個位置的前綴和。"""
    out = [0]
    for v in a:
        out.append(out[-1] + v)
    return out


class _Seg:
    """與 AC 程式相同的遞迴線段樹，另外記下經過與取用的節點、合併的過程。"""

    def __init__(self, x):
        self.n, self.x, self.t = len(x), [0] + list(x), {}
        self._build(1, 1, self.n)

    def _build(self, v, l, r):
        if l == r:
            self.t[v] = _leaf(self.x[l])
            return
        m = (l + r) // 2
        self._build(2 * v, l, m)
        self._build(2 * v + 1, m + 1, r)
        self.t[v] = _combine(self.t[2 * v], self.t[2 * v + 1])

    def update(self, pos, val):
        """回傳重算的節點，由葉節點往上。"""
        path = []

        def walk(v, l, r):
            if l == r:
                self.x[l], self.t[v] = val, _leaf(val)
            else:
                m = (l + r) // 2
                walk(2 * v, l, m) if pos <= m else walk(2 * v + 1, m + 1, r)
                self.t[v] = _combine(self.t[2 * v], self.t[2 * v + 1])
            path.append(v)

        walk(1, 1, self.n)
        return path

    def query(self, a, b):
        """回傳 (答案, 經過的節點, 取用的節點, 合併)；合併的每一項是 (左段, 右段, 整段)，每段是 (l, r, 值)。"""
        seen, take, merges = [], [], []

        def walk(v, l, r):
            seen.append(v)
            if a <= l and r <= b:
                take.append(v)
                return l, r, self.t[v]
            m = (l + r) // 2
            if b <= m:
                return walk(2 * v, l, m)
            if a > m:
                return walk(2 * v + 1, m + 1, r)
            L = walk(2 * v, l, m)
            R = walk(2 * v + 1, m + 1, r)
            merges.append((L, R, (L[0], R[1], _combine(L[2], R[2]))))
            return merges[-1][2]

        res = walk(1, 1, self.n)
        assert res[2] == (sum(self.x[a:b + 1]), max(_sums(self.x[a:b + 1])))
        return res[2], seen, take, merges


def _check():
    t, out = _Seg(X), []
    for op, a, b in OPS:
        if op == 1:
            t.update(a, b)
        else:
            out.append(t.query(a, b)[0][1])
    assert out == OUT
    for a in range(1, 9):
        for b in range(a, 9):
            t.query(a, b)


_check()


def _curve(g, x0, step, base, U, sums, color, down=(), sw=2.6, r=5):
    """折線：每經過一個數就上升或下降那個數的大小。回傳各圓點與它的數字，down 是數字要寫在下方的圓點。"""
    pts = [(x0 + k * step, base - v * U) for k, v in enumerate(sums)]
    g.path('M' + ' L'.join(f'{num(x)} {num(y)}' for x, y in pts), stroke=color, sw=sw, join='round', cap='round')
    out = []
    for k, (x, y) in enumerate(pts):
        up = k not in down
        d = g.circle(x, y, r, fill=color, stroke=C.WHITE, sw=1.5)
        t = g.mono(x, y + (-16 if up else 17), sums[k], fs=16, fw=700, fill=color)
        out.append((d, t))
    return out


def curve():
    a, b = 2, 6
    v = X[a - 1:b]
    ps = _sums(v)
    assert ps == [0, 2, 1, 4, 5, 0] and max(ps) == OUT[0]
    top = ps.index(max(ps))
    s = Scene('區間 [2, 6] 的五個數 2、-1、3、1、-5，前綴和依序是 2、1、4、5、0，走完前四個數時最高，是 5')
    w, gap, U, base = 78, 6, 24, 150
    step = w + gap
    row = s.arr(gap / 2, base + 34, v, size=w, gap=gap, h=42, first=a, fs=19)
    s.label(-16, row[a].cy, '元素', fs=14, fill=C.MUTED, anchor='end')
    s.label(-16, base + 88, '位置', fs=13, fill=C.MUTED, anchor='end')
    s.line(-10, base, 5 * step + 10, base, stroke=C.LINE2, sw=1.6)
    s.label(-16, base, '高度 0', fs=13, fill=C.MUTED, anchor='end')
    for k in range(len(v) + 1):
        s.line(k * step, base - ps[k] * U, k * step, base + 28, stroke=C.LINE, sw=1.2, dash='3 5')
    dots = _curve(s, 0, step, base, U, ps, C.V)
    d, t = dots[top]
    d.set(fill=C.G, r=8)
    t.set(fill=C.G, y=base - ps[top] * U - 20)
    s.label(top * step + 18, base - ps[top] * U - 20, '最高點，最大前綴和', fs=14, fill=C.G, fw=600, anchor='start')
    s.label(0, base - 37, '空前綴', fs=13, fill=C.V)
    for i in range(a, a + top):
        row[i].style('ok')
    return s


def merge():
    L, R = [2, 1, -2], [1, 3, -5]
    vl, vr = (sum(L), max(_sums(L))), (sum(R), max(_sums(R)))
    vv = _combine(vl, vr)
    assert (vl, vr, vv) == ((1, 3), (-1, 4), (0, 5)) and vv == (sum(L + R), max(_sums(L + R)))
    s = Scene('左段 2、1、-2 與右段 1、3、-5 各畫成一條折線，右段整條上移左段的總和 1，接在左段後面，最高點是 1 + 4 = 5')
    w, gap, U, base, mid = 58, 6, 21, 130, 40
    step, cy = w + gap, 186
    s.line(-10, base, 6 * step + mid + 10, base, stroke=C.LINE2, sw=1.6)
    s.label(-16, base, '高度 0', fs=13, fill=C.MUTED, anchor='end')
    s.cells(gap / 2, cy, L, size=w, gap=gap, h=38, fs=18, style='pale')
    gc = s.g(3 * step + mid, 0)
    gc.cells(gap / 2, cy, R, size=w, gap=gap, h=38, fs=18, style='teal')
    s.label(1.5 * step, cy + 56, '左段 L', fs=14, fill=C.V, fw=600)
    gc.label(1.5 * step, cy + 56, '右段 R', fs=14, fill=C.T, fw=600)
    # 右段的折線先畫，左段終點的圓點才不會被蓋住
    gr = s.g(3 * step + mid, 0)
    right = _curve(gr, 0, step, base, U, _sums(R), C.T, down=(3,))
    left = _curve(s, 0, step, base, U, _sums(L), C.V)
    tl, tr = _sums(L).index(vl[1]), _sums(R).index(vr[1])
    for d, _ in (left[tl], right[tr]):
        d.set(r=8)
    lift = s.arrow(3 * step + mid / 2, base, 3 * step + mid / 2, base - vl[0] * U, stroke=C.O, sw=2.4, op=0)
    px = 6 * step + mid + 66
    tb = s.table(px, 30, [vl, vr, ['', '']], w=54, h=34, gap=5, cols=F, rows=['L', 'R', '整段'], fs=17, headfs=14)

    def paint(used=(), new=()):
        for i, (base_st, on_st) in {1: ('pale', 'on'), 2: ('teal', 'tealfill'), 3: ('plain', 'ok')}.items():
            for j in (1, 2):
                tb[i, j].style(on_st if (i, j) in used or (i, j) in new else base_st)

    paint()
    s.step('每段各畫成一條折線：從高度 0 出發，每經過一個數就上升或下降那個數的大小。大圓點是最高點，高度就是 `pref`；最後一個圓點的高度就是 `sum`。')
    paint(used={(1, 1)})
    lift.show()
    s.phase(700)
    gr.move(y=-vl[0] * U)
    for (_, t), v in zip(right, _sums(R)):
        t.set(text=v + vl[0])
    s.phase(900)
    lift.hide()
    gc.move(3 * step)
    gr.move(3 * step)
    right[0][1].hide()
    s.step(f'右段要接在左段後面。左段走完時的高度是 `L.sum` = {vl[0]}，所以右段的折線整條往上移 {vl[0]}，形狀不變，起點剛好接上左段的終點。')
    paint(used={(1, 1), (1, 2), (2, 2)}, new={(3, 2)})
    tb[3, 2].text(vv[1])
    right[tr][0].set(fill=C.G)
    right[tr][1].set(fill=C.G)
    s.step(f'整段的最高點只有兩種可能：左段的最高點 `L.pref` = {vl[1]}，或右段的最高點，上移之後是 `L.sum` + `R.pref` = {vl[0]} + {vr[1]} = {vl[0] + vr[1]}。取較大的 {vv[1]}。')
    right[tr][0].set(fill=C.T)
    right[tr][1].set(fill=C.T)
    paint(used={(1, 1), (2, 1)}, new={(3, 1), (3, 2)})
    tb[3, 1].text(vv[0])
    right[3][0].set(fill=C.G, r=8)
    right[3][1].set(fill=C.G)
    s.step(f'整段的終點就是右段的終點，上移之後是 `L.sum` + `R.sum` = {vl[0]} + ({vr[0]}) = {vv[0]}。整段的兩個值只靠兩段各自的兩個值就能算出。')
    return s


def _paint(b, name):
    """換方塊的樣式；深色底時欄位名稱改成白色。"""
    b.style(name)
    for k in b.g.kids:
        if k.tag == 'text' and k.text in F:
            k.set(fill=C.WHITE if name in DARK else C.MUTED)


def run():
    t = _Seg(X)
    s = Scene('範例的四筆操作：查詢 [2, 6] 得到 5、位置 4 改成 -2、再查詢 [2, 6] 得到 2、查詢 [3, 4] 得到 0')
    w, gap = 54, 6
    q = s.segtree(0, 0, 8, w=w, gap=gap, gapy=12, fields=F, fw=34, tag='rng', vals={v: t.t[v] if v < 8 else t.x[v - 7] for v in t.t})
    px = q.right + 26
    rows = []
    for i, op in enumerate(OPS):
        c = s.cell(px, i * 40, 78, 32, f'{op[0]} {op[1]} {op[2]}', 'dim', 15)
        rows.append((c, s.mono(px + 88, i * 40 + 16, '', fs=17, fw=700, anchor='start', fill=C.G)))
    br = {(a, b): q.brace(a, b, f'查詢 [{a}, {b}]', color=C.V, fw=600).hide() for a, b in ((2, 6), (3, 4))}
    y0, dy = q.low + 38, 68

    def block(k, l, r):
        return Block(s, q.cx(l) - w / 2, y0 + k * dy, (r - l + 1) * (w + gap) - gap, 58, '', 'plain', 17, 6, f'[{l},{r}]', fields=F, fw=34)

    A, B = block(0, 2, 4).hide(), block(1, 2, 6).hide()
    lab = [[s.label(0, y0 + k * dy + 21 + j * 17, x, fs=13, fill=C.MUTED, anchor='start', op=0) for j, x in enumerate(('第一次' if k == 0 else '第二次', '合併'))]
           for k in (0, 1)]

    def show(v):
        q[v].put(t.t[v]) if v < 8 else q[v].text(t.x[v - 7])

    def reset(i=None):
        for v in q:
            _paint(q[v], 'plain')
            for c in q[v].f.values():
                c.style('plain')
        q.trail(q, 'idle')
        for g in br.values():
            g.hide()
        for b in (A, B):
            b.hide()
        for u in lab[0] + lab[1]:
            u.hide()
        if i is not None:
            rows[i][0].style('on')
            if i:
                rows[i - 1][0].style('pale')

    def merged(k, m, last):
        b = (A, B)[k]
        b.put(m[2][2])
        _paint(b, 'warm')
        for c in b.f.values():
            c.style('warm')
        if last:
            b.f['pref'].style('okfill')
        b.show()
        for u in lab[k]:
            u.show()

    s.step('範例的 8 個數建成線段樹，左上角是負責的區間，右側是四筆操作。內部節點記錄 `sum` 與 `pref`；葉節點只寫出元素 v，`sum` 是 v，`pref` 是 v 與 0 的較大值。')
    # 第一筆：查詢 [2, 6]
    reset(0)
    ans, seen, take, ms = t.query(2, 6)
    assert [q.rng[v] for v in take] == [(2, 2), (3, 4), (5, 6)] and take == q.cover(2, 6)
    br[2, 6].show()
    for v in seen:
        _paint(q[v], 'on' if v in take else 'pale')
    q.trail(seen, 'on')
    s.step('查詢 [2, 6] 從根節點往下走，遇到完全落在範圍內的節點就直接取用。深紫色是取用的 [2, 2]、[3, 4]、[5, 6]，淺紫色是經過的節點。')
    m1, m2 = ms
    (L, R, res) = m1
    assert (L[:2], R[:2], res[:2]) == ((2, 2), (3, 4), (2, 4)) and (L[2], R[2], res[2]) == ((2, 2), (2, 2), (4, 4))
    merged(0, m1, False)
    s.step(f'先合併 [2, 2] 與 [3, 4]，得到下方橙色的 [2, 4]：`sum` = {L[2][0]} + {R[2][0]} = {res[2][0]}；`pref` 取 {L[2][1]} 與 {L[2][0]} + {R[2][1]} 的較大值 {res[2][1]}。')
    (L, R, res) = m2
    assert (L[:2], R[:2], res[:2]) == ((2, 4), (5, 6), (2, 6)) and res[2] == ans == (0, 5)
    _paint(A, 'pale')
    for c in A.f.values():
        c.style('plain')
    merged(1, m2, True)
    rows[0][1].set(text=ans[1])
    s.step(f'[2, 4] 再接上 [5, 6]，得到 [2, 6]：`sum` = {L[2][0]} + ({R[2][0]}) = {res[2][0]}；`pref` 取 {L[2][1]} 與 {L[2][0]} + {R[2][1]} 的較大值 {res[2][1]}，輸出 {ans[1]}。')
    # 第二筆：位置 4 改成 -2
    reset(1)
    path = t.update(4, -2)
    assert path == [11, 5, 2, 1]
    for v in path[1:]:
        _paint(q[v], 'pale')
    q.trail(path[:-1], 'on')
    _paint(q[11], 'bad')
    s.phase(700)
    show(11)
    _paint(q[11], 'warm')
    s.step('位置 4 改成 -2：從根節點走到葉節點 [4, 4]，把元素 3 換成 -2。它的 `sum` 變成 -2，`pref` 是 -2 與 0 的較大值 0。')
    _paint(q[11], 'pale')
    for v in path[1:]:
        show(v)
        _paint(q[v], 'warm')
        for c in q[v].f.values():
            c.style('warm')
    q.trail(path[:-1], 'warm')
    v5 = t.t[5]
    assert v5 == (-3, 0) and t.t[10] == (-1, 0) and t.t[11] == (-2, 0)
    s.step(f'沿著返回的路徑重新合併祖先節點 [3, 4]、[1, 4]、[1, 8]。以 [3, 4] 為例：`sum` = -1 + (-2) = {v5[0]}，`pref` 取 0 與 -1 + 0 的較大值 {v5[1]}。')
    # 第三筆：再查詢 [2, 6]
    reset(2)
    ans, seen, take, ms = t.query(2, 6)
    br[2, 6].show()
    for v in seen:
        _paint(q[v], 'on' if v in take else 'pale')
    q.trail(seen, 'on')
    merged(0, ms[0], False)
    _paint(A, 'pale')
    for c in A.f.values():
        c.style('plain')
    merged(1, ms[1], True)
    rows[2][1].set(text=ans[1])
    (l1, r1, a), b = [m[2] for m in ms[0]], ms[1][1][2]
    assert l1 == (2, 2) and r1 == (-3, 0) and a == (-1, 2) and b == (-4, 1) and ans == (-5, 2)
    s.step(f'再次查詢 [2, 6]。第一次合併：`sum` = {l1[0]} + ({r1[0]}) = {a[0]}，`pref` 取 {l1[1]} 與 {l1[0]} + {r1[1]} 的較大值 {a[1]}。'
           f'第二次合併：`pref` 取 {a[1]} 與 {a[0]} + {b[1]} 的較大值 {ans[1]}，輸出 {ans[1]}。')
    # 第四筆：查詢 [3, 4]
    reset(3)
    ans, seen, take, ms = t.query(3, 4)
    assert take == [5] and not ms and ans == (-3, 0)
    br[3, 4].show()
    for v in seen:
        _paint(q[v], 'on' if v in take else 'pale')
    q.trail(seen, 'on')
    q[5].f['pref'].style('okfill')
    rows[3][1].set(text=ans[1])
    s.step('查詢 [3, 4] 恰好是一個節點，不需要合併。前綴和是 -1 與 -3，都比 0 小，所以一個數都不選，`pref` = 0，輸出 0。')
    return s
