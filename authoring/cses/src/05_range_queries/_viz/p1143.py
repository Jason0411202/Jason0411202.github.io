from viz import *

H, R, OUT = [3, 2, 4, 1, 5, 5, 2, 6], [4, 4, 7, 1, 1], [3, 5, 0, 1, 1]


class _Seg:
    """與 AC 程式相同的最大值線段樹。"""

    def __init__(self, h):
        self.sz = 1
        while self.sz < len(h):
            self.sz *= 2
        self.t = [0] * (2 * self.sz)
        self.t[self.sz:self.sz + len(h)] = h
        for v in range(self.sz - 1, 0, -1):
            self.t[v] = max(self.t[2 * v], self.t[2 * v + 1])

    def descend(self, r):
        """從根節點往下依序經過的節點，沒有旅館住得下時是空的清單。"""
        if self.t[1] < r:
            return []
        v, out = 1, [1]
        while v < self.sz:
            v = 2 * v if self.t[2 * v] >= r else 2 * v + 1
            out.append(v)
        return out

    def take(self, v, r):
        """葉節點 v 扣掉 r 再往上重算，回傳數值改變的節點。"""
        old = list(self.t)
        self.t[v] -= r
        v //= 2
        while v:
            self.t[v] = max(self.t[2 * v], self.t[2 * v + 1])
            v //= 2
        return [u for u in range(1, 2 * self.sz) if old[u] != self.t[u]]


def _check():
    t, h, out = _Seg(H), list(H), []
    for r in R:
        path = t.descend(r)
        want = next((i for i, v in enumerate(h, 1) if v >= r), 0)  # 逐一檢查得到的答案
        assert want == (path[-1] - t.sz + 1 if path else 0)
        out.append(want)
        if path:
            t.take(path[-1], r)
            h[want - 1] -= r
        assert t.t[t.sz:] == h
    assert out == OUT


_check()


def half():
    s = Scene('在根節點比較左半段最高的柱子與需要的 4 間房：左半段有柱子達到虛線就往左，全部低於虛線就往右', minw=700)
    r, U, W0, GAP, BASE = 4, 23, 28, 7, 196
    after = list(H)
    after[2] = 0
    for k, (h, title, note) in enumerate([
            (H, '左半段有柱子達到虛線，往左', '右半段的編號都比較大，不會是答案'),
            (after, '左半段全部低於虛線，往右', '整段最大的 6 一定來自右半段')]):
        L, M = max(h[:4]), max(h[4:])
        left = L >= r
        assert left == (k == 0) and max(h) >= r and (left or M >= r)
        b = s.bars(52 + k * 338, BASE, h, unit=U, w=W0, gap=GAP, fs=15)
        s.label((b.x + b.right) / 2, 16, title, fs=15, fw=700)
        for i in range(1, 9):
            go = (i <= 4) == left
            top = go and h[i - 1] == (L if left else M)
            b[i].style('on' if top else 'soft' if go else 'dim' if left else 'bad')
            if h[i - 1]:  # 數字寫在柱子裡，避免碰到虛線
                b[i].t.set(y=b[i].top + 12, fill=C.WHITE if top else STYLES[b[i].st][2])
        b.level(r)
        s.mono(b.x - 12, BASE - r * U - 13, f'r = {r}', fs=15, fill=C.O, anchor='start', fw=700)
        mid = (b.cx(4) + b.cx(5)) / 2
        s.line(mid, 40, mid, BASE + 22, stroke=C.LINE2, sw=1.6, dash='4 5')
        for a, c, name, best, go in ((1, 4, '左子節點', L, left), (5, 8, '右子節點', M, not left)):
            s.brace(b[a].x, b[c].x + W0, b.low + 2, f'{name}：{best}', color=C.V if go else C.MUTED if left else C.R, fs=14, fw=600)
        s.label((b.x + b.right) / 2, b.low + 48, note, fs=14, fill=C.INK3)
    s.label(40, BASE + 14, '旅館', fs=13, fill=C.MUTED, anchor='end')
    return s


def run():
    t = _Seg(H)
    s = Scene('五團依序分配：每一團從根節點往下走到編號最小、住得下的旅館，扣掉空房數之後往上重算最大值，輸出 3 5 0 1 1')
    q = s.segtree(44, 0, 8, w=54, vals={v: t.t[v] for v in range(1, 16)})
    s.label(34, q.bottom + 13, '旅館', fs=13, fill=C.MUTED, anchor='end')
    px = q.right + 26
    s.label(px + 37, 6, '旅行團', fs=13, fill=C.MUTED)
    s.label(px + 98, 6, '輸出', fs=13, fill=C.MUTED)
    rows = []
    for i, r in enumerate(R):
        c = s.cell(px, 20 + i * 36, 74, 29, f'r = {r}', 'dim', 15)
        rows.append((c, s.mono(px + 98, 20 + i * 36 + 14.5, '', fs=17, fw=700, fill=C.G)))
    s.step('葉節點 8 到 15 存放 8 間旅館的空房數，下方是旅館編號。每個內部節點是兩個子節點的較大值，也就是這段旅館中最大的空房數。右側是五團需要的房間數 r。')

    def begin(i):
        for v in q:
            q[v].style('plain')
        q.trail(q, 'idle')
        if i:
            rows[i - 1][0].style('pale')
        rows[i][0].style('on')

    def go(u, v, r, quick=False):
        """從節點 u 走到子節點 v，先比較左子節點。"""
        a = 2 * u
        q[a].style('soft')
        s.phase(300 if quick else 520)
        if v != a:
            q[a].style('bad')
            s.phase(300 if quick else 560)
        q[u].style('pale')
        q[v].style('on')
        q.trail([v], 'on')

    def update(v, r):
        """扣掉房間並往上重算，回傳 (改變的節點, 原本的值)。"""
        old = list(t.t)
        ch = t.take(v, r)
        for u in q:
            q[u].style('plain')
        for u in q.path(v - t.sz + 1):
            q[u].text(t.t[u]).style('warm' if u in ch else 'pale')
        return ch, old

    # 第一團：每一層一步
    r = R[0]
    path = t.descend(r)
    assert path == [1, 2, 5, 10]
    begin(0)
    q[1].style('on')
    s.step(f'第一團 r = {r}。根節點是 {t.t[1]}，也就是全部旅館中最大的空房數，不小於 {r}，代表至少有一間住得下。從根節點，也就是節點 1，開始往下走。')
    for u, v in zip(path, path[1:]):
        go(u, v, r)
        a, val = 2 * u, t.t[2 * u]
        l, h = q.rng[a]
        if v != a:
            s.step(f'在節點 {u} 比較左子節點 {a}：{val} 小於 {r}，標成紅色，旅館 {l} 與 {h} 都不夠。答案在右半段，往右走到節點 {v}。')
        elif v < t.sz:
            s.step(f'在節點 {u} 比較左子節點 {a}：{val} 不小於 {r}，旅館 {l} 到 {h} 之中有住得下的，往左走到節點 {v}。')
        else:
            rows[0][1].set(text=OUT[0])
            q[v].style('okfill')
            s.step(f'在節點 {u} 比較左子節點 {a}：{val} 不小於 {r}，往左走到葉節點 {v}。{v} - 8 + 1 = {v - 7}，它是旅館 {v - 7}，輸出 {v - 7}。')
    ch, old = update(path[-1], r)
    assert ch == [2, 5, 10] and [t.t[v] for v in (10, 5, 2, 1)] == [0, 1, 3, 6]
    s.step(f'旅館 3 的空房數扣掉 {r}，由 {old[10]} 變成 {t.t[10]}。再往上重算：節點 5 變成 {t.t[5]}，節點 2 變成 {t.t[2]}，根節點重算後仍是 {t.t[1]}。橙色是數值改變的節點。')
    # 第二團：一次走到底
    r = R[1]
    path = t.descend(r)
    assert path == [1, 3, 6, 12] and t.t[2] == 3 and t.t[6] == t.t[12] == 5
    begin(1)
    q[1].style('on')
    s.phase()
    for u, v in zip(path, path[1:]):
        go(u, v, r, True)
        s.phase(300)
    q[12].style('okfill')
    rows[1][1].set(text=OUT[1])
    s.step(f'第二團 r = {r}。左子節點 2 是 {t.t[2]}，小於 {r}，旅館 1 到 4 都不夠，往右走到節點 3。接著左子節點 6 與 12 都是 5，兩次都往左，停在旅館 5，輸出 5。')
    ch, old = update(12, r)
    assert ch == [12]
    s.step(f'旅館 5 的空房數扣掉 {r}，由 {old[12]} 變成 {t.t[12]}。往上重算時，節點 6 是 {t.t[12]} 與 {t.t[13]} 的較大值，仍是 {t.t[6]}，更上層的節點也都不變。')
    # 第三團：沒有旅館住得下
    r = R[2]
    assert t.descend(r) == [] and t.t[1] == 6
    begin(2)
    q[1].style('bad')
    rows[2][1].set(text=0)
    s.step(f'第三團 r = {r}。根節點的最大值 {t.t[1]} 小於 {r}，沒有任何旅館住得下，直接輸出 0，不需要往下走。')
    # 第四、第五團：連續往左
    for i in (3, 4):
        r = R[i]
        path = t.descend(r)
        assert path == [1, 2, 4, 8]
        begin(i)
        q[1].style('on')
        s.phase()
        for u, v in zip(path, path[1:]):
            go(u, v, r, True)
            s.phase(240)
        q[8].style('okfill')
        rows[i][1].set(text=OUT[i])
        if i == 3:
            s.step(f'第四團 r = {r}。左子節點 2、4、8 的最大值都不小於 {r}，每一層都往左，停在旅館 1，輸出 1。')
        else:
            s.phase(600)
        ch, old = update(8, r)
        if i == 3:
            assert ch == [2, 4, 8] and [t.t[v] for v in (8, 4, 2)] == [2, 2, 2]
            s.step(f'旅館 1 的空房數由 {old[8]} 變成 {t.t[8]}。節點 4 重算後是 {t.t[8]} 與 {t.t[9]} 的較大值 {t.t[4]}，節點 2 也變成 {t.t[2]}。')
        else:
            assert ch == [8] and t.t[8:16] == [1, 2, 0, 1, 1, 5, 2, 6]
            s.step(f'第五團 r = {r}，同樣每一層都往左，停在旅館 1，輸出 1，空房數由 {old[8]} 變成 {t.t[8]}。五團都處理完，輸出依序是 {" ".join(map(str, OUT))}。')
    return s
