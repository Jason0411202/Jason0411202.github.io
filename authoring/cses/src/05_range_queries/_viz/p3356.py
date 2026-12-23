import random
from bisect import bisect_left, insort

from viz import *

X = [3, 2, 7, 2, 8]
QS = [(2, 3, 5), (2, 2, 5), (1, 2, 9), (2, 2, 5)]
OUT = ['YES', 'NO', 'YES']
MINE = [2, 5, 2, 5, 2]  # 自訂的例子


class _Distinct:
    """與 AC 程式相同：每個值的位置由小到大存成一個集合，線段樹存放 p 的區間最大值。"""

    def __init__(self, x):
        self.x, self.sz, self.pos, self.log = [0] + list(x), 1, {}, []
        while self.sz < len(x):
            self.sz *= 2
        self.tree = [0] * (2 * self.sz)
        for i, v in enumerate(x, 1):
            self.insert(i, v)
        self.log.clear()

    def update(self, k, v):
        self.log.append((k, v))
        i = self.sz + k - 1
        self.tree[i] = v
        i //= 2
        while i >= 1:
            self.tree[i] = max(self.tree[2 * i], self.tree[2 * i + 1])
            i //= 2

    def query(self, l, r):
        l, r, res = l + self.sz - 1, r + self.sz - 1, 0
        while l <= r:
            if l % 2 == 1:
                res = max(res, self.tree[l])
                l += 1
            if r % 2 == 0:
                res = max(res, self.tree[r])
                r -= 1
            l, r = l // 2, r // 2
        return res

    def insert(self, k, v):
        c = self.pos.setdefault(v, [])
        insort(c, k)
        i = bisect_left(c, k)
        self.update(k, c[i - 1] if i else 0)
        if i + 1 < len(c):
            self.update(c[i + 1], k)

    def erase(self, k, v):
        c = self.pos[v]
        i = bisect_left(c, k)
        if i + 1 < len(c):
            self.update(c[i + 1], c[i - 1] if i else 0)
        c.pop(i)

    def change(self, k, u):
        """回傳這次修改做了幾次單點更新。"""
        self.log.clear()
        self.erase(k, self.x[k])
        self.x[k] = u
        self.insert(k, u)
        return len(self.log)

    @property
    def p(self):
        return [0] + self.tree[self.sz:self.sz + len(self.x) - 1]


def _prev(x):
    """逐一往前找最近的同值位置，x 從索引 1 開始。"""
    return [0] + [max((j for j in range(1, i) if x[j] == x[i]), default=0) for i in range(1, len(x))]


def _check():
    d, out = _Distinct(X), []
    for t, a, b in QS:
        if t == 1:
            assert d.change(a, b) == 2
        else:
            out.append('YES' if d.query(a, b) < a else 'NO')
        assert d.p == _prev(d.x)
    assert out == OUT
    rnd = random.Random(1)
    for _ in range(300):
        n = rnd.randint(1, 9)
        d = _Distinct([rnd.randint(1, 4) for _ in range(n)])
        for _ in range(12):
            assert d.change(rnd.randint(1, n), rnd.randint(1, 4)) <= 3
            assert d.p == _prev(d.x)
            a = rnd.randint(1, n)
            b = rnd.randint(a, n)
            assert (d.query(a, b) < a) == (len(set(d.x[a:b + 1])) == b - a + 1)


_check()


def _arc(s, q, i, j, up=True, color=C.INK3, sw=2):
    """由位置 i 指向前一個同值位置 j 的弧線，畫在陣列上方或下方。"""
    span = q.cx(i) - q.cx(j)
    k = 22 + span * 0.2
    y = q.y - 11 if up else q.low + 5
    return s.arrow(q.cx(i) - 6, y, q.cx(j) + 6, y, stroke=color, sw=sw, bend=-k if up else k, head=8, op=1)


def arc():
    d = _Distinct(MINE)
    p = d.p
    assert p[1:] == [0, 0, 1, 2, 3]
    s = Scene('陣列 [2, 5, 2, 5, 2] 的兩個查詢：[3, 4] 的弧線都落在左邊界以外，沒有重複；[2, 4] 有一條弧線落在區間內，值 5 出現兩次')
    n, size, gap = len(MINE), 48, 8
    W = n * (size + gap) - gap
    for k, (a, b) in enumerate(((3, 4), (2, 4))):
        x0 = 58 + k * (W + 60)
        q = s.arr(x0, 70, MINE, size=size, gap=gap, h=40, fs=19, style='dim')
        r = s.arr(x0, 178, p[1:], size=size, gap=gap, h=36, fs=18, style='dim', index=False)
        if k == 0:
            s.label(x0 - 14, q[1].cy, '陣列', fs=14, fill=C.MUTED, anchor='end')
            s.label(x0 - 14, q[1].cy + 33, '位置', fs=13, fill=C.MUTED, anchor='end')
            s.mono(x0 - 14, r[1].cy, 'p', fs=16, fill=C.INK3, anchor='end')
        m = d.query(a, b)
        ok = m < a
        assert ok == (k == 0) == (len(set(MINE[a - 1:b])) == b - a + 1)
        q.style(a, b, 'soft')
        r.style(a, b, 'pale')
        for i in range(1, n + 1):
            if not p[i]:
                continue
            inside = a <= i <= b
            color = C.LINE2 if not inside else C.G if p[i] < a else C.R
            _arc(s, q, i, p[i], up=MINE[i - 1] == 2, color=color, sw=2.4 if inside else 1.8)
            if inside and p[i] >= a:
                q[i].style('bad')
                q[p[i]].style('bad')
        r[p.index(m, a)].style('ok' if ok else 'bad')
        lx = q[a].x - gap / 2
        s.line(lx, 20, lx, 222, stroke=C.V, sw=2.2, dash='6 5')
        s.mono(lx, 9, f'a = {a}', fs=15, fill=C.V, fw=700)
        mid = x0 + W / 2
        s.label(mid, -18, f'查詢 [{a}, {b}]', fs=16, fill=C.V, fw=700)
        s.label(mid, 242, f'p 的最大值 {m} ' + (f'< {a}，沒有重複' if ok else f'≥ {a}，有重複'), fs=16, fill=C.G if ok else C.R, fw=700)
    return s


def update():
    d = _Distinct(MINE)
    k, u = 3, 5
    v = MINE[k - 1]
    n = len(MINE)
    s = Scene('陣列 [2, 5, 2, 5, 2] 的位置 3 由 2 改成 5：位置 3 從值 2 的集合移到值 5 的集合，只有 p_5、p_3、p_4 三個值改變')
    size, gap, x0 = 52, 10, 66
    q = s.arr(x0, 74, MINE, size=size, gap=gap, h=40, fs=19, style='plain')
    r = s.arr(x0, 190, d.p[1:], size=size, gap=gap, h=36, fs=18, style='plain', index=False)
    s.label(x0 - 14, q[1].cy, '陣列', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, q[1].cy + 33, '位置', fs=13, fill=C.MUTED, anchor='end')
    s.mono(x0 - 14, r[1].cy, 'p', fs=16, fill=C.INK3, anchor='end')
    base = lambda i: 'teal' if d.x[i] == u else 'plain'
    hue = lambda val: C.T if val == u else C.INK3
    tx = q.cx(n) + size / 2 + 44
    w, h = 42, 34
    tray = {v: s.tray(tx, 42, 3, w=w, h=h, title=f'值 {v} 的位置', fs=14), u: s.tray(tx, 146, 3, w=w, h=h, title=f'值 {u} 的位置', fs=14)}
    tok = {}
    for val, c in d.pos.items():
        for j, i in enumerate(c):
            tok[i] = s.cell(*tray[val].slot(j), w, h, i, 'plain', 17)
    # 所有會用到的弧線先建立好，(i, 前一個同值位置)
    arcs = {(i, j): _arc(s, q, i, j, up=up, color=hue(v if up else u)).hide()
            for i, j, up in ((3, 1, True), (5, 3, True), (5, 1, True), (4, 2, False), (3, 2, False), (4, 3, False))}

    def rest():
        """回到一般顏色，弧線與集合都和目前的狀態一致。"""
        for i in range(1, n + 1):
            q[i].text(d.x[i]).style(base(i))
            r[i].text(d.p[i]).style('plain')
            tok[i].style(base(i))
        for (i, j), e in arcs.items():
            e.set(stroke=hue(d.x[i]))
            e.show() if d.p[i] == j else e.hide()
        for val, c in d.pos.items():
            for j, i in enumerate(c):
                tok[i].move(*tray[val].slot(j))

    rest()
    assert d.pos == {2: [1, 3, 5], 5: [2, 4]}
    s.step('白色的值是 2，青色的值是 5。弧線由 i 指向前一個同值位置 p_i，數字寫在下排，沒有則為 0。右側把同值的位置由小到大排好，p_i 恰好是 i 的前一個元素。')
    q[k].style('on')
    tok[k].style('on')
    tok[5].style('soft')
    r[5].style('soft')
    s.step(f'位置 {k} 的值要由 {v} 改成 {u}，先把 {k} 從值 {v} 的位置 1、3、5 中移除。前一個元素是 {k} 的只有緊接在後的 5，所以移除 {k} 只會影響 p_5。')
    # 移除：下一個元素改接到前一個元素，再刪除 k
    arcs[5, 3].set(stroke=C.R)
    arcs[3, 1].set(stroke=C.R)
    r[5].style('bad')
    s.phase(700)
    d.log.clear()
    d.erase(k, v)
    assert d.log == [(5, 1)] and d.p[5] == 1 and d.pos[v] == [1, 5]
    arcs[5, 3].hide()
    arcs[3, 1].hide()
    r[k].style('dim')
    tok[k].move(tx + tray[v].width + 14, 94)
    tok[5].move(*tray[v].slot(1))
    s.phase(560)
    arcs[5, 1].set(stroke=C.O)
    arcs[5, 1].show()
    r[5].text(d.p[5]).style('warm')
    s.step(f'移除 {k} 之後，5 的前一個元素變成 1，所以 p_5 由 3 改成 1，弧線改接到位置 1。這是第一個改變的 p。p_{k} 暫時失效，以灰色標示，等加入新的集合時重新計算。')
    # 加入：值改成 u，k 接到前一個元素
    arcs[5, 1].set(stroke=C.INK3)
    r[5].style('plain')
    tok[5].style('plain')
    d.x[k] = u
    q[k].text(u).style('on')
    assert d.pos[u] == [2, 4]
    tok[4].move(*tray[u].slot(2))
    s.phase(420)
    tok[k].move(*tray[u].slot(1))
    s.phase(500)
    d.insert(k, u)
    assert d.log == [(5, 1), (3, 2), (4, 3)] and d.pos == {2: [1, 5], 5: [2, 3, 4]}
    tok[2].style('soft')
    arcs[3, 2].set(stroke=C.O)
    arcs[3, 2].show()
    r[k].text(d.p[k]).style('warm')
    s.step(f'位置 {k} 的值改成 {u}，把 {k} 放進值 {u} 的位置 2 與 4 之間。它的前一個元素是 2，所以 p_{k} 改成 2，弧線接到位置 2。這是第二個改變的 p。')
    # 加入：下一個元素改接到 k
    arcs[3, 2].set(stroke=C.T)
    r[k].style('plain')
    tok[2].style('teal')
    tok[4].style('soft')
    arcs[4, 2].set(stroke=C.R)
    r[4].style('bad')
    s.phase(700)
    arcs[4, 2].hide()
    arcs[4, 3].set(stroke=C.O)
    arcs[4, 3].show()
    r[4].text(d.p[4]).style('warm')
    s.step(f'緊接在 {k} 後面的是 4，它的前一個元素由 2 變成 {k}，所以 p_4 改成 {k}，弧線改接到位置 {k}。這是第三個改變的 p。')
    rest()
    assert d.p == _prev(d.x) and [i for i in range(1, n + 1) if d.p[i] != [0, 0, 0, 1, 2, 3][i]] == [3, 4, 5]
    for i in (3, 4, 5):
        r[i].style('ok')
    s.step('修改完成，綠色是改變過的三個 p：位置 3 自己，以及它在舊集合與新集合中的下一個元素 5 與 4。其他位置的前一個元素沒有改變，p 也就不變。')
    return s


def run():
    d = _Distinct(X)
    n = len(X)
    s = Scene('範例的四筆操作：查詢 [3, 5] 時弧線落在區間外，查詢 [2, 5] 時整條弧線在區間內，位置 2 改成 9 之後弧線消失')
    size, gap, x0 = 54, 10, 66
    q = s.arr(x0, 62, X, size=size, gap=gap, h=42, fs=19, style='plain')
    r = s.arr(x0, 146, d.p[1:], size=size, gap=gap, h=36, fs=18, style='plain', index=False)
    s.label(x0 - 14, q[1].cy, '陣列', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, q[1].cy + 34, '位置', fs=13, fill=C.MUTED, anchor='end')
    s.mono(x0 - 14, r[1].cy, 'p', fs=16, fill=C.INK3, anchor='end')
    link = _arc(s, q, 4, 2, sw=2.4)
    fq = q.frame(3, 5, color=C.V).hide()
    fr = r.frame(3, 5, color=C.V).hide()
    W = n * (size + gap) - gap
    res = s.cell(x0, 206, W, 34, '', 'ok', 16).hide()
    # 修改時顯示的兩個集合
    g = s.g(0, 0, op=1)
    w, h, ty = 36, 30, 212
    tr = {}
    for val, tx in ((2, x0 + 84), (9, x0 + 330)):
        tr[val] = g.tray(tx, ty, 2, w=w, h=h, pad=6)
        g.label(tx - 10, ty + 21, f'值 {val} 的位置', fs=14, fill=C.INK3, anchor='end')
    tok = {i: g.cell(*tr[2].slot(j), w, h, i, 'plain', 16) for j, i in enumerate(d.pos[2])}
    g.hide()
    px = x0 + W + 36
    s.label(px + 45, 26, '操作', fs=13, fill=C.MUTED)
    s.label(px + 122, 26, '輸出', fs=13, fill=C.MUTED)
    rows = []
    for i, op in enumerate(QS):
        c = s.cell(px, 42 + i * 40, 90, 32, ' '.join(map(str, op)), 'dim', 15)
        rows.append((c, s.mono(px + 122, 58 + i * 40, '', fs=17, fw=700, fill=C.G)))
    assert d.p[1:] == [0, 0, 0, 2, 0]
    s.step('位置 4 與位置 2 的值都是 2，弧線由 4 指向 2，所以 p_4 = 2。其他位置之前沒有同值的位置，p 都是 0。右側是四筆操作：`2 a b` 檢查區間，`1 k u` 修改一個值。')

    def ask(i):
        """框出查詢區間與 p 的最大值，回傳最大值。"""
        _, a, b = QS[i]
        q.style(1, n, 'plain')
        r.style(1, n, 'plain')
        if i:
            rows[i - 1][0].style('pale')
        rows[i][0].style('on')
        g.hide()
        res.hide()
        q.fit(fq, a, b)
        r.fit(fr, a, b)
        q.style(a, b, 'pale')
        r.style(a, b, 'pale')
        s.phase(450)
        m = d.query(a, b)
        assert m == max(d.p[a:b + 1])
        if m:
            r[d.p.index(m, a)].style('on')
            s.phase(450)
        ok = m < a
        rows[i][1].set(text='YES' if ok else 'NO', fill=C.G if ok else C.R)
        res.text(f'p 的最大值 {m} ' + (f'< {a}：沒有重複' if ok else f'≥ {a}：有重複')).style('ok' if ok else 'bad').show()
        assert ok == (len(set(d.x[a:b + 1])) == b - a + 1)
        return m, ok

    m, ok = ask(0)
    assert m == 2 and ok
    link.set(stroke=C.G)
    s.step('`2 3 5`：紫框內 p 的最大值是 2，小於 a = 3。綠色弧線落在紫框的左邊，代表位置 4 的前一個同值位置不在區間內，7、2、8 沒有重複，輸出 YES。')
    link.set(stroke=C.INK3)
    m, ok = ask(1)
    assert m == 2 and not ok
    link.set(stroke=C.R)
    q[2].style('bad')
    q[4].style('bad')
    s.step('`2 2 5`：p 的最大值仍是 2，但 a 變成 2，最大值不小於 a。紅色弧線的兩端都在紫框內，位置 2 與位置 4 的值都是 2，輸出 NO。')
    # 修改：移除
    _, k, u = QS[2]
    q.style(1, n, 'plain')
    r.style(1, n, 'plain')
    link.set(stroke=C.INK3)
    fq.hide()
    fr.hide()
    res.hide()
    rows[1][0].style('pale')
    rows[2][0].style('on')
    q[k].style('on')
    g.show()
    tok[k].style('on')
    s.phase(700)
    link.set(stroke=C.R)
    r[4].style('bad')
    s.phase(700)
    d.log.clear()
    d.erase(k, 2)
    assert d.log == [(4, 0)] and d.pos[2] == [4]
    link.hide()
    tok[k].move(tr[2].x + tr[2].width + 16, ty + 6)
    tok[4].move(*tr[2].slot(0))
    r[4].text(d.p[4]).style('warm')
    s.step('`1 2 9`：先把位置 2 從值 2 的位置 2、4 中移除。緊接在後的 4 失去前一個元素，所以 p_4 由 2 改成 0，弧線消失。')
    # 修改：加入
    r[4].style('plain')
    d.x[k] = u
    q[k].text(u)
    tok[k].move(*tr[9].slot(0))
    s.phase(560)
    d.insert(k, u)
    assert d.log == [(4, 0), (2, 0)] and d.pos[9] == [2] and d.p == _prev(d.x) == [0] * (n + 1)
    r[k].style('warm')
    s.step('再把位置 2 的值改成 9，放進值 9 的位置。它的前後都沒有元素，只需要把 p_2 設為 0。這筆修改共做 2 次單點更新。')
    m, ok = ask(3)
    assert m == 0 and ok
    s.step('再次查詢 `2 2 5`：紫框內的 p 全部是 0，最大值 0 小於 a = 2，沒有任何弧線落在區間內。9、7、2、8 沒有重複，輸出 YES。')
    return s
