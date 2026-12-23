from viz import *

X, P, OUT = [2, 6, 1, 4, 2], [3, 1, 3, 1, 1], [1, 2, 2, 6, 4]
N = len(X)


class _Seg:
    """與 AC 程式相同：每個節點存放區間內尚未移除的元素個數。"""

    def __init__(self, n):
        self.sz = 1
        while self.sz < n:
            self.sz *= 2
        self.t = [0] * (2 * self.sz)
        self.t[self.sz:self.sz + n] = [1] * n
        for v in range(self.sz - 1, 0, -1):
            self.t[v] = self.t[2 * v] + self.t[2 * v + 1]

    def find(self, p):
        """往下找第 p 個 1，回傳每一層的 (節點, 到達這個節點時的 p)。"""
        v, out = 1, [(1, p)]
        while v < self.sz:
            if self.t[2 * v] >= p:
                v = 2 * v
            else:
                p -= self.t[2 * v]
                v = 2 * v + 1
            out.append((v, p))
        return out

    def remove(self, v):
        """葉節點 v 與所有祖先的個數減一，回傳經過的節點。"""
        out = []
        while v >= 1:
            self.t[v] -= 1
            out.append(v)
            v //= 2
        return out


def _check():
    t, cur, out = _Seg(N), list(range(N)), []
    for p in P:
        path = t.find(p)
        assert all(1 <= k <= t.t[u] for u, k in path)  # p 不超過目前節點的個數
        v = path[-1][0]
        assert v - t.sz == cur[p - 1]  # 第 p 個 1 就是目前串列的第 p 個元素
        cur.pop(p - 1)
        out.append(X[v - t.sz])
        t.remove(v)
        assert t.t[t.sz:t.sz + N] == [int(i in cur) for i in range(N)]
    assert out == OUT and not cur


_check()


def run():
    s = Scene('範例的五次移除：上排的元素位置固定，移除只是把標記由 1 改成 0；標記為 1 的元素依序排成下排目前的串列')
    size, gap, x0, y2 = 52, 10, 104, 152
    a = s.arr(x0, 0, X, size=size, gap=gap, h=40, fs=19, style='plain', index=False)
    m = s.arr(x0, 46, [1] * N, size=size, gap=gap, h=30, fs=16, style='pale')
    for y, text in ((20, '元素'), (61, '標記'), (88, '位置'), (y2 + 20, '目前的串列'), (y2 + 52, '第幾個')):
        s.label(x0 - 14, y, text, fs=14, fill=C.MUTED, anchor='end')
    line = {i: s.line(a.cx(i), 100, a.cx(i), y2 - 5, stroke=C.LINE2, sw=1.8) for i in range(1, N + 1)}
    item = {i: s.cell(a[i].x, y2, size, 40, X[i - 1], 'plain', 19) for i in range(1, N + 1)}
    idx = [s.mono(a.cx(k), y2 + 52, k, fs=13, fill=C.MUTED, op=1) for k in range(1, N + 1)]
    empty = s.label(a[1].x, y2 + 20, '已經清空', fs=15, fill=C.MUTED, anchor='start').hide()
    px = a.cx(N) + size / 2 + 40
    s.label(px + 37, 2, '每次的 p', fs=13, fill=C.MUTED)
    s.label(px + 98, 2, '輸出', fs=13, fill=C.MUTED)
    rows = []
    for i, p in enumerate(P):
        c = s.cell(px, 16 + i * 38, 74, 30, f'p = {p}', 'dim', 15)
        rows.append((c, s.mono(px + 98, 31 + i * 38, '', fs=17, fw=700, fill=C.G)))
    s.step('上排的 5 個元素固定在原位，標記 1 代表還在。標記為 1 的元素依原本的順序排好，就是下排目前的串列，灰線連接同一個元素。右側是五次移除的 p。')
    t, cur = _Seg(N), list(range(1, N + 1))

    def pick(k):
        """標出第 k 次要移除的元素，回傳它的位置。"""
        for i in range(1, N + 1):
            on = i in cur
            a[i].style('plain' if on else 'dim')
            m[i].style('pale' if on else 'dim')
        if k:
            rows[k - 1][0].style('pale')
        rows[k][0].style('on')
        i = t.find(P[k])[-1][0] - t.sz + 1
        assert cur[P[k] - 1] == i
        s.phase(380)
        a[i].style('on')
        m[i].style('on')
        item[i].style('on')
        line[i].set(stroke=C.V, sw=3)
        return i

    def drop(k, i):
        """標記改成 0，串列中後面的元素往前補位。"""
        m[i].text(0).style('bad')
        a[i].style('bad')
        item[i].hide()
        line[i].hide()
        rows[k][1].set(text=X[i - 1])
        t.remove(t.sz + i - 1)
        cur.remove(i)
        s.phase(520)
        for q, j in enumerate(cur, 1):
            item[j].move(a[q].x)
            line[j].set(x2=a.cx(q))
        idx[len(cur)].hide()
        if not cur:
            empty.show()

    num_ = '一二三四五'
    for k, p in enumerate(P):
        i = pick(k)
        head = f'第{num_[k]}次移除，p = {p}。'
        if k == 0:
            s.step(head + f'由左往右數標記，第 {p} 個 1 在紫色的位置 {i}。沿著紫線往下，正是串列的第 {p} 個元素，它的值是 {X[i - 1]}。')
            drop(k, i)
            s.step(f'輸出 {X[i - 1]}，把位置 {i} 的標記改成 0，標成紅色。上排的元素都沒有移動；下排的串列少了一個元素，後面的 4 與 2 往前補位。')
            assert cur == [1, 2, 4, 5]
            continue
        s.phase(700)
        drop(k, i)
        left = '、'.join(str(X[j - 1]) for j in cur)
        tail = {1: f'串列剩下 {left}。', 2: f'位置 1 與 3 的標記是 0，不會被數到。串列剩下 {left}。', 3: f'串列只剩下 {left}。',
                4: f'標記全部變成 0，輸出依序是 {" ".join(map(str, OUT))}。'}[k]
        s.step(head + f'第 {p} 個 1 在位置 {i}，輸出 {X[i - 1]}，標記改成 0。{tail}')
    return s


def find():
    t = _Seg(N)
    for p in P[:2]:
        t.remove(t.find(p)[-1][0])
    assert t.t[8:] == [0, 1, 0, 1, 1, 0, 0, 0]
    s = Scene('第三次移除要找第 3 個 1：左半段只有 2 個 1，扣掉之後到右半段找第 1 個 1，最後停在位置 5')
    x0, w, gap = 44, 54, 6
    q = s.segtree(x0, 0, 8, w=w, gap=gap, vals={v: t.t[v] for v in range(1, 16)})
    base = {v: 'ghost' if v in (13, 14, 15) else 'dim' if v == 7 else 'plain' for v in q}
    for v in q:
        q[v].style(base[v])
    a = s.arr(x0, q.low + 6, X, size=w, gap=gap, h=34, fs=17, index=False)
    for i in (1, 3):
        a[i].style('dim')
    s.label(x0 - 12, q[8].cy, '標記', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 12, q.bottom + 13, '位置', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 12, a[1].cy, '元素', fs=14, fill=C.MUTED, anchor='end')
    by = a.y + 34 + 8
    span = lambda l, r: (q.cx(l) - w / 2, q.cx(r) + w / 2)
    text = lambda l, r, p: f'在 [{l}, {r}] 找第 {p} 個 1' if l < r else f'位置 {l}'
    br = s.brace(*span(1, 8), by, text(1, 8, 3), color=C.V, fs=15, fw=600)

    def frame(v, p):
        l, r = q.rng[v]
        x1, x2 = span(l, r)
        br.p.set(d=f'M{num(x1)} {num(by)} v8 H{num(x2)} v-8')
        br.t.set(text=text(l, r, p), x=(x1 + x2) / 2)

    px = q.right + 26
    vv = s.var(px, 0, 'v', 1, w=54, namew=26)
    pv = s.var(px, 46, 'p', 3, w=54, namew=26)
    q[1].style('on')
    s.step('前兩次移除之後，標記是 0 1 0 1 1，每個節點是區間內 1 的個數。第三次移除要找第 3 個 1，從節點 1 開始，p = 3。下方的括號標出目標所在的範圍。')
    path = t.find(P[2])
    assert path == [(1, 3), (3, 1), (6, 1), (12, 1)]
    for (u, p), (v, np) in zip(path, path[1:]):
        k = 2 * u
        pv.set(style='soft')
        q[k].style('soft')
        s.phase(560)
        if v != k:
            q[k].style('bad')
            s.phase(620)
            pv.set(np, 'warm')
            s.phase(420)
        q[u].style('pale')
        q[v].style('on' if v < 8 else 'okfill')
        q.trail([v], 'on')
        vv.set(v)
        frame(v, np)
        if v != k:
            s.step(f'在節點 {u} 比較左子節點 {k}：只有 {t.t[k]} 個 1，小於 p = {p}，標成紅色。它們都排在目標前面，所以 p 扣掉 {t.t[k]}，變成 {np}，往右走到節點 {v}。')
        elif v < 8:
            s.step(f'在節點 {u} 比較左子節點 {k}：有 {t.t[k]} 個 1，不小於 p = {p}，第 {p} 個 1 就在左半段，往左走到節點 {v}，p 不變。')
        else:
            a[5].style('ok')
            s.step(f'在節點 {u} 比較左子節點 {k}：有 {t.t[k]} 個 1，不小於 p = {p}，往左走到葉節點 {v}。它是位置 {v} - 8 + 1 = {v - 7}，輸出這個位置的元素 {X[v - 8]}。')
    old = list(t.t)
    ch = t.remove(path[-1][0])
    assert ch == [12, 6, 3, 1] and t.t[8:13] == [0, 1, 0, 1, 0]
    for v in q:
        q[v].style(base[v])
    pv.hide()
    for v in ch:
        vv.set(v)
        q[v].text(t.t[v]).style('warm')
        s.phase(420)
    vv.set(0)
    a[5].style('dim')
    br.hide()
    assert [old[v] for v in ch] == [1, 1, 1, 3] and [t.t[v] for v in ch] == [0, 0, 0, 2]
    s.step('移除位置 5：從葉節點 12 開始，v 每次除以 2 往父節點走，節點 12、6、3、1 的個數各減一，以橙色標示；v 變成 0 時結束。其他節點都不包含位置 5，不需要改變。')
    return s
