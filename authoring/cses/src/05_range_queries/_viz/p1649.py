from viz import *

N, X = 8, [3, 2, 4, 5, 1, 1, 5, 3]
OPS = [(2, 1, 4), (2, 5, 6), (1, 2, 3), (2, 1, 4)]
INF = '∞'


class _Seg:
    """與 AC 程式相同的由下往上線段樹。"""

    def __init__(self, x):
        self.sz = 1
        while self.sz < len(x):
            self.sz *= 2
        self.t = [math.inf] * (2 * self.sz)
        self.t[self.sz:self.sz + len(x)] = x
        for v in range(self.sz - 1, 0, -1):
            self.t[v] = min(self.t[2 * v], self.t[2 * v + 1])

    def update(self, k, u):
        v = self.sz + k - 1
        self.t[v], out = u, [v]
        v //= 2
        while v:
            self.t[v] = min(self.t[2 * v], self.t[2 * v + 1])
            out.append(v)
            v //= 2
        return out

    def query(self, a, b):
        """回傳最小值，以及每一層 (a, b, 納入的節點)。"""
        a, b, m, log = a + self.sz - 1, b + self.sz - 1, math.inf, []
        while a <= b:
            take, a0, b0 = [], a, b
            if a % 2:
                m = min(m, self.t[a])
                take.append(a)
                a += 1
            if b % 2 == 0:
                m = min(m, self.t[b])
                take.append(b)
                b -= 1
            log.append((a0, b0, take, m, a // 2, b // 2))
            a, b = a // 2, b // 2
        return m, log


def _check():
    t, out = _Seg(X), []
    for op in OPS:
        if op[0] == 1:
            t.update(op[1], op[2])
        else:
            out.append(t.query(op[1], op[2])[0])
    assert out == [2, 1, 3]
    s = _Seg(X)
    assert all(s.query(a, b)[0] == min(X[a - 1:b]) for a in range(1, 9) for b in range(a, 9))


_check()


def _vals(t):
    return {v: INF if t.t[v] == math.inf else t.t[v] for v in range(1, 2 * t.sz)}


def layout():
    s = Scene('n = 5 時葉節點補到 8 個，多出的三個填入無限大，節點由上往下、由左到右編號 1 到 15')
    t = _Seg([3, 2, 4, 5, 1])
    assert t.sz == 8
    q = s.segtree(0, 0, 8, w=62, vals=_vals(t))
    for v in q:
        if q[v].t.text == INF:
            q[v].style('dim')
    for v in (13, 14, 15):
        q[v].style('ghost')
    q.brace(1, 5, '原本的 5 個數', color=C.INK3)
    q.brace(6, 8, '補上的葉節點', color=C.INK3)
    return s


def _tree(s, t, x=0, w=56):
    return s.segtree(x, 0, 8, w=w, vals=_vals(t))


def climb():
    t = _Seg(X)
    s = Scene('查詢 [2, 7]：a、b 從葉節點 9 與 14 出發，每一層納入落單的端點，再一起往上一層')
    q = _tree(s, t, x=40)
    m, log = t.query(2, 7)
    assert m == 1 and [v for r in log for v in r[2]] == [9, 14, 5, 6] and sorted(q.cover(2, 7)) == [5, 6, 9, 14]
    q.brace(2, 7, '查詢 [2, 7]', color=C.V, fw=600)
    px = q.right + 28
    mv = s.var(px, 0, 'Min', INF, w=50, namew=42)
    av = s.var(px, 48, 'a', '', w=50, namew=42)
    bv = s.var(px, 92, 'b', '', w=50, namew=42)

    def ends(a, b, sa='warm', sb='warm'):
        av.set(a)
        bv.set(b)
        q[a].style(sa)
        if b != a:
            q[b].style(sb)

    a, b = log[0][0], log[0][1]
    for v in range(a + 1, b):
        q[v].style('pale')
    ends(a, b)
    s.step(f'每個節點存放它負責的區間的最小值，左上角是節點編號。位置 2 與 7 的葉節點是 {a} 與 {b}，以橙色標示；兩者之間的淺紫色節點也都落在查詢區間內。')
    done = []
    for i, (a, b, take, mm, na, nb) in enumerate(log):
        if i:
            for v in range(a, b + 1):
                q[v].style('pale')
            ends(a, b)
            s.step(f'剩下的節點 {log[i - 1][0] + 1} 到 {log[i - 1][1] - 1} 兩兩成對，往上一層由父節點 {a} 到 {b} 代表，a、b 各除以 2。')
        for v in take:
            q[v].style('on')
        mv.set('∞' if mm == math.inf else mm, 'warm')
        outside = [q.rng[a // 2][0], q.rng[b // 2][1]]
        if i == 0:
            cap = (f'a = {a} 是奇數，也就是右子節點，父節點 {a // 2} 還包含位置 {outside[0]}，超出查詢區間，所以單獨納入 {t.t[a]}；'
                   f'b = {b} 是偶數，也就是左子節點，父節點 {b // 2} 還包含位置 {outside[1]}，同樣單獨納入 {t.t[b]}。`Min` = {mm}。')
        else:
            cap = (f'a = {a} 是奇數、b = {b} 是偶數，父節點 {a // 2} 與 {b // 2} 都會超出查詢區間，因此兩個都單獨納入，`Min` = {mm}。')
        s.step(cap)
        done += take
        for v in take:
            q[v].style('ok')
        for v in range(a, b + 1):
            if v not in take:
                q[v].style('plain')
    a, b = log[-1][4], log[-1][5]
    assert a > b
    av.set(a)
    bv.set(b)
    mv.set(style='ok')
    s.step(f'兩端各往中間移一格後，a = {log[-1][0] + 1}、b = {log[-1][1] - 1}，再除以 2 得到 a = {a} > b = {b}，結束。綠色的四個節點恰好拼成 [2, 7]，最小值是 {m}。')
    return s


def run():
    t = _Seg(X)
    s = Scene('範例的四筆操作：查詢 [1, 4]、查詢 [5, 6]、把位置 2 改成 3、再查詢 [1, 4]')
    q = _tree(s, t)
    px = q.right + 26
    rows = []
    for i, op in enumerate(OPS):
        c = s.cell(px, i * 40, 74, 32, f'{op[0]} {op[1]} {op[2]}', 'dim', 15)
        rows.append((c, s.mono(px + 84, i * 40 + 16, '', fs=17, fw=700, anchor='start', fill=C.G)))
    s.step('n = 8，葉節點 8 到 15 依序存放 8 個數，每個內部節點是兩個子節點的較小值。右側是四筆操作，依序處理。')
    for i, op in enumerate(OPS):
        q.style(q, 'plain')
        q.trail(q, 'idle')
        rows[i][0].style('on')
        if i:
            rows[i - 1][0].style('pale')
        if op[0] == 2:
            m, log = t.query(op[1], op[2])
            take = [v for r in log for v in r[2]]
            assert len(take) == 1
            v = take[0]
            pairs = [(a, b) for a, b, _, _, _, _ in log[:-1]]
            for a, b in pairs:
                assert a % 2 == 0 and b % 2 == 1
                for u in range(a, b + 1):
                    q[u].style('pale')
            q[v].style('on')
            rows[i][1].set(text=m)
            up = ''.join(f'，往上變成 {a}、{b}' for a, b in pairs[1:])
            s.step(f'{"再次查詢" if i == 3 else "查詢"} [{op[1]}, {op[2]}]：a、b 從 {pairs[0][0]}、{pairs[0][1]} 出發{up}，都是 a 偶、b 奇，不需要單獨納入。'
                   f'最後在節點 {v} 會合，{"b 是偶數" if v % 2 == 0 else "a 是奇數"}，納入 {t.t[v]}。它恰好負責 [{q.rng[v][0]}, {q.rng[v][1]}]，輸出 {m}。')
        else:
            k, u = op[1], op[2]
            old = list(t.t)
            path = t.update(k, u)
            assert path == [9, 4, 2, 1]
            for v in path:
                q[v].text(t.t[v]).style('warm')
            q.trail(path[:-1], 'warm')
            chg = '、'.join(f'{v}' for v in path[1:])
            s.step(f'位置 {k} 改成 {u}：先改葉節點 {path[0]}，再沿著父節點往上，依序重算節點 {chg}，它們變成 {t.t[4]}、{t.t[2]}、{t.t[1]}。其他節點都不包含位置 {k}，不需要改變。')
    return s
