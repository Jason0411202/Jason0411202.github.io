from fractions import Fraction
from itertools import product
from viz import *

N, K = 8, 10
DY, DX = (-1, 1, 0, 0), (0, 0, -1, 1)   # 上、下、左、右，與程式相同


def _nb(c, n=N):
    """從格子 c 走一步可以到達的格子。"""
    return [(c[0] + a, c[1] + b) for a, b in zip(DY, DX) if 0 <= c[0] + a < n and 0 <= c[1] + b < n]


def _move(p):
    """走一步：每一格的機率平均分給可以移動的方向。"""
    q = {}
    for c, v in p.items():
        for d in _nb(c):
            q[d] = q.get(d, 0) + v / len(_nb(c))
    return q


def _mix(a, b, t):
    """兩個顏色的內插，t 從 0 到 1。"""
    p, q = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return '#' + ''.join(f'{round(u + (v - u) * t):02x}' for u, v in zip(p, q))


def count():
    s = Scene('2×2 的小棋盤上 4 個機器人各走一步，共 16 種結果：依盤面數或依位置數，橙色的空格都是 16 個')
    cells = list(product(range(2), repeat=2))
    outs = list(product(*[_nb(c, 2) for c in cells]))
    assert len(outs) == 16 and all((0, 0) in o or (1, 1) in o for o in outs)
    w, gap, px, py = 26, 2, 76, 86
    s.label(14 + 2 * px - 11, 4, '16 種結果，下方是空格的個數', fs=15, fw=700)
    tot = 0
    for k, o in enumerate(outs):
        x, y = 14 + k % 4 * px, 24 + k // 4 * py
        empty = [c for c in cells if c not in o]
        tot += len(empty)
        for c in cells:
            cx, cy = x + c[1] * (w + gap), y + c[0] * (w + gap)
            hit = c in empty
            s.rect(cx, cy, w, w, fill=C.OM if hit else C.WHITE, stroke=C.O if hit else C.LINE2, sw=1.4, rx=3)
            m = o.count(c)
            for q in range(m):
                s.circle(cx + w / 2 + (q - (m - 1) / 2) * 10, cy + w / 2, 4, fill=C.INK3, stroke='none', sw=0)
        s.mono(x + w + gap / 2, y + 2 * w + gap + 13, len(empty), fs=16, fw=700, fill=C.O if empty else C.FAINT)
    assert tot == 16
    x0, big = 372, 76
    s.label(x0 + big + 3, 4, '每一格在幾種結果中是空的', fs=15, fw=700)
    for c in cells:
        k = sum(c not in o for o in outs)
        assert k == 4
        s.cell(x0 + c[1] * (big + 6), 34 + c[0] * (big + 6), big, big, f'{k}/16', 'warm', 19)
    yb = 24 + 4 * py + 8
    s.label(14 + 2 * px - 11, yb, '橙色格共 16 個，平均 16/16 = 1 個', fs=15, fw=600, fill=C.O)
    s.label(x0 + big + 3, 34 + 2 * big + 40, '橙色格同樣是', fs=15, fill=C.INK3)
    s.mono(x0 + big + 3, 34 + 2 * big + 66, '4 + 4 + 4 + 4 = 16 個', fs=16, fw=700, fill=C.O)
    s.label(x0 + big + 3, yb, '機率相加 4/16 × 4 = 1', fs=15, fw=600, fill=C.O)
    s.line(334, 0, 334, yb + 10, stroke=C.LINE, dash='4 5')
    return s


def walk():
    s = Scene('機器人從左上角出發走兩步：第一步的機率平分成兩個 1/2，第二步各平分成三個 1/6，相加後是兩格 1/3 與兩格 1/6')
    m, w, gap, x0, y0 = 3, 88, 4, 44, 34
    X, Y = lambda c: x0 + c * (w + gap), lambda r: y0 + r * (w + gap)
    board, deg = {}, {}
    for r, c in product(range(m), repeat=2):
        board[r, c] = s.cell(X(c), Y(r), w, w, '', 'idle', 24, 4)
        deg[r, c] = s.mono(X(c) + w - 12, Y(r) + 14, len(_nb((r, c))), fs=14, fill=C.MUTED)
    for q in range(m):
        s.mono(X(q) + w / 2, y0 - 16, q, fs=15, fill=C.MUTED)
        s.mono(x0 - 18, Y(q) + w / 2, q, fs=15, fill=C.MUTED)
        s.rect(X(m), Y(q), 18, w, fill=C.PAPER2, stroke=C.PAPER3, sw=1.2, rx=3)
        s.rect(X(q), Y(m), w, 18, fill=C.PAPER2, stroke=C.PAPER3, sw=1.2, rx=3)
    s.path(f'M{X(m) + 18} {y0 - 4} H{x0 - 4} V{Y(m) + 18}', stroke=C.INK3, sw=4, join='round')
    # 右側：目前分配的格子與整個棋盤
    rx = 396
    head = s.pill(rx, 48, '出發', 'pale', fs=15, w=96, h=30, anchor='start')
    line1 = s.label(rx, 90, '', fs=16, anchor='start', fw=600)
    line2 = s.mono(rx, 118, '', fs=17, anchor='start', fw=700, fill=C.O)
    mw = 17
    mini = {c: s.rect(rx + c[1] * mw, 152 + c[0] * mw, mw, mw, fill=C.WHITE, stroke=C.LINE2, sw=1) for c in product(range(N), repeat=2)}
    s.rect(rx - 1, 151, m * mw + 2, m * mw + 2, fill='none', stroke=C.INK3, sw=2.4, rx=2)
    s.label(rx + 8 * mw + 12, 152 + 1.5 * mw, '粗框是左圖', fs=14, anchor='start', fill=C.INK3)
    s.label(rx + 8 * mw + 12, 152 + 1.5 * mw + 20, '的範圍', fs=14, anchor='start', fill=C.INK3)

    def draw(p, style='soft'):
        for c in board:
            v = p.get(c, 0)
            board[c].text(str(v) if v else '').style(style if v else 'idle')
            deg[c].set(fill=C.MUTED)
        for c in mini:
            mini[c].set(fill=_mix(C.WHITE, C.V, min(1, float(p.get(c, 0)) * 1.4)))

    p = {(0, 0): Fraction(1)}
    draw(p)
    s.step('左圖是 8×8 棋盤的左上角，粗線是棋盤的邊。機器人從 (0, 0) 出發，位於這一格的機率是 1。每格右上角的小字是可以移動的方向數：角落 2、邊上 3、其餘 4。')

    def share(c, v):
        """把格子 c 的機率平均分給每個方向，回傳落在各格的標記。"""
        nb = _nb(c)
        each = v / len(nb)
        board[c].style('on')
        deg[c].set(fill=C.WHITE)
        line1.set(text=f'({c[0]}, {c[1]}) 有 {len(nb)} 個方向')
        line2.set(text=f'{v} ÷ {len(nb)} = {each}')
        x, y = X(c[1]) + w / 2, Y(c[0]) + w / 2
        out, arrows = [], []
        for d in nb:
            dy, dx = d[0] - c[0], d[1] - c[1]
            arrows.append(s.arrow(x + dx * 24, y + dy * 17, x + dx * (w / 2 - 4), y + dy * (w / 2 - 4), stroke=C.WHITE, sw=3, head=8).hide())
            t = s.cell(x - 22, y - 12, 44, 24, each, 'warm', 16, 12).hide()
            out.append((d, t, (X(d[1]) + w / 2 - dx * 21 - 22, Y(d[0]) + w / 2 - dy * 28 - 12)))
        s.phase(320)
        for a in arrows:
            a.show()
        for _, t, _ in out:
            t.show()
        s.phase(320)
        for _, t, (tx, ty) in out:
            t.move(tx, ty)
        s.phase(620)
        return [(d, t) for d, t, _ in out], arrows

    def merge(tokens, arrows, q):
        """收到的機率移到格子中央相加，成為新的位置機率。"""
        for a in arrows:
            a.hide()
        for d, t in tokens:
            t.move(X(d[1]) + w / 2 - 22, Y(d[0]) + w / 2 - 12)
        s.phase(520)
        for _, t in tokens:
            t.hide()
        draw(q, 'ok' if q is last else 'soft')

    head.text('走第 1 步')
    tok, arr = share((0, 0), p[0, 0])
    s.step('走第 1 步：(0, 0) 在角落，有 2 個方向，機率 1 平均分成兩份。橙色是下一格收到的機率，往右與往下各得 1/2。')
    p1 = _move(p)
    last = _move(p1)
    merge(tok, arr, p1)
    line1.set(text='')
    line2.set(text='')
    assert p1 == {(0, 1): Fraction(1, 2), (1, 0): Fraction(1, 2)}
    s.step('全部分完之後，收到的機率成為新的位置機率：(0, 1) 與 (1, 0) 各是 1/2，(0, 0) 變成 0，顯示成空白。')
    head.text('走第 2 步')
    t1, a1 = share((0, 1), p1[0, 1])
    s.step('走第 2 步時，先看 (0, 1)。這一格在邊上，有 3 個方向，1/2 平均分成三份 1/6，分給 (0, 0)、(0, 2) 與 (1, 1)。')
    for a in a1:
        a.hide()
    board[0, 1].style('soft')
    deg[0, 1].set(fill=C.MUTED)
    t2, a2 = share((1, 0), p1[1, 0])
    s.step('再看 (1, 0)，同樣有 3 個方向，三份 1/6 分給 (0, 0)、(2, 0) 與 (1, 1)。現在 (0, 0) 與 (1, 1) 都收到兩份。')
    merge(t1 + t2, a2, last)
    line1.set(text='')
    line2.set(text='')
    assert last == {(0, 0): Fraction(1, 3), (1, 1): Fraction(1, 3), (0, 2): Fraction(1, 6), (2, 0): Fraction(1, 6)} and sum(last.values()) == 1
    s.step('每一格把收到的機率相加：(0, 0) 與 (1, 1) 是 1/6 + 1/6 = 1/3，(0, 2) 與 (2, 0) 是 1/6。四格合計仍然是 1。')
    return s


def inplace():
    s = Scene('直接修改 p 的錯誤：處理完 (0, 0) 之後，(0, 1) 剛收到的 1/2 在同一步又被分配一次，機器人等於一步走了兩格')
    m, w, gap = 3, 50, 3
    p = {(0, 0): Fraction(1)}
    states = [dict(p)]
    for c in ((0, 0), (0, 1)):          # 依程式的走訪順序，直接在 p 上修改
        v = p.pop(c)
        for d in _nb(c):
            p[d] = p.get(d, 0) + v / len(_nb(c))
        states.append(dict(p))
    assert states[2] == {(0, 0): Fraction(1, 6), (0, 2): Fraction(1, 6), (1, 1): Fraction(1, 6), (1, 0): Fraction(1, 2)}
    titles = ['走第 1 步之前', '處理 (0, 0) 之後', '處理 (0, 1) 之後']
    notes = [('機率 1 在 (0, 0)', C.INK3), ('正確：走了一格', C.G), ('錯誤：同一步走了兩格', C.R)]
    size = m * (w + gap) - gap
    for k, st in enumerate(states):
        x, y = 20 + k * (size + 70), 34
        s.label(x + size / 2, y - 20, titles[k], fs=15, fw=700)
        for r, c in product(range(m), repeat=2):
            v = st.get((r, c), 0)
            style = 'idle' if not v else ('soft', 'ok', 'bad')[k]
            if k == 2 and (r, c) == (1, 0):
                style = 'ok'
            s.cell(x + c * (w + gap), y + r * (w + gap), w, w, str(v) if v else '', style, 18, 4)
        s.path(f'M{x + size + 6} {y - 4} H{x - 4} V{y + size + 6}', stroke=C.INK3, sw=3, join='round')
        s.label(x + size / 2, y + size + 24, notes[k][0], fs=15, fw=600, fill=notes[k][1])
        if k:
            s.arrow(x - 54, y + size / 2, x - 18, y + size / 2, stroke=C.INK3, sw=2.4, head=9)
    return s


class _Heat:
    """8×8 的熱度圖，格子顏色越深代表數值越大，數字的單位是 %。"""

    def __init__(self, s, x, y, title, color, full, w=35, gap=2):
        self.g = s.g(0, 0, op=1)
        self.color, self.full, self.x, self.y, self.w, self.gap = color, full, x, y, w, gap
        self.size = N * (w + gap) - gap
        self.title = self.g.label(x + self.size / 2, y - 56, title, fs=16, fw=700)
        self.sub = self.g.label(x + self.size / 2, y - 34, '', fs=14, fill=C.INK3)
        self.r, self.t = {}, {}
        for q in range(N):
            self.g.mono(x + q * (w + gap) + w / 2, y - 13, q, fs=13, fill=C.MUTED)
            self.g.mono(x - 12, y + q * (w + gap) + w / 2, q, fs=13, fill=C.MUTED)
        for r, c in product(range(N), repeat=2):
            a, b = x + c * (w + gap), y + r * (w + gap)
            self.r[r, c] = self.g.rect(a, b, w, w, fill=C.WHITE, stroke=C.LINE, sw=1, rx=3)
            self.t[r, c] = self.g.mono(a + w / 2, b + w / 2, '', fs=15, fw=600)

    def draw(self, p, color=None):
        for c in self.r:
            v = float(p.get(c, 0))
            t = min(1, v / self.full)
            self.r[c].set(fill=_mix(C.WHITE, color or self.color, t))
            self.t[c].set(text='' if v == 0 else '<1' if v < 0.005 else round(v * 100), fill=C.WHITE if t > 0.55 else C.INK)

    def frame(self, c, color):
        w, gap = self.w, self.gap
        return self.g.rect(self.x + c[1] * (w + gap) - 3, self.y + c[0] * (w + gap) - 3, w + 6, w + 6, fill='none', stroke=color, sw=3, rx=5, op=0)


def run():
    s = Scene('範例 k = 10：64 個機器人依序各走 10 步，把每一格沒有這個機器人的機率乘進右圖，全部處理完後 64 格相加是 23.120740')
    a = _Heat(s, 24, 74, '第 1 個機器人', C.V, 0.2)
    b = _Heat(s, 24 + a.size + 60, 74, '每一格沒有機器人的機率', C.T, 1)
    fa, fb = a.frame((0, 0), C.O), b.frame((0, 0), C.O)
    empty = {c: Fraction(1) for c in product(range(N), repeat=2)}
    a.sub.set(text='走 0 步')
    b.sub.set(text='已處理 0 個機器人')
    p = {(0, 0): Fraction(1)}
    a.draw(p)
    b.draw(empty)
    s.step('左圖是一個機器人位於每一格的機率 `p`，右圖是每一格沒有機器人的機率 `emptyProb`，單位都是 %，顏色越深數值越大。還沒處理任何機器人時，右圖都是 100。')
    for t in range(1, K + 1):
        p = _move(p)
        a.sub.set(text=f'走 {t} 步')
        a.draw(p)
        if t < K:
            s.phase(380)
    assert all((c[0] + c[1]) % 2 == 0 for c in p)
    s.step('第 1 個機器人從 (0, 0) 出發走 10 步，機率往外擴散。每走一步 y + x 就加 1 或減 1，奇偶一定改變，所以 10 步之後 y + x 為奇數的格子都是 0，顯示成空白。')
    pct = lambda v: round(float(v) * 100)

    def times(k, q):
        """把第 k 個機器人不在各格的機率乘進右圖。"""
        for c in empty:
            empty[c] *= 1 - q.get(c, 0)
        b.sub.set(text=f'已處理 {k} 個機器人')
        b.draw(empty)

    corner = (0, 0)
    fa.show()
    fb.show()
    s.phase(420)
    x = p[corner]
    times(1, p)
    assert pct(empty[corner]) == 100 - pct(x) == 90
    s.step(f'右圖的每一格乘上 1 − `p`，也就是這個機器人不在這一格的機率。看橙框的 (0, 0)：`p` 是 {pct(x)}%，右圖變成 100% × {100 - pct(x)}% = {pct(empty[corner])}%。')
    starts = list(product(range(N), repeat=2))
    dist = {}
    for k, c in enumerate(starts, 1):
        q = {c: Fraction(1)}
        for _ in range(K):
            q = _move(q)
        dist[k] = q

    def robot(k, ms=None, walk=False):
        a.title.set(text=f'第 {k} 個機器人')
        a.draw(dist[k])
        if walk:
            s.phase(ms)
        times(k, dist[k])

    fa.hide()
    fb.hide()
    robot(2, 520, True)
    s.phase(620)
    old = empty[corner]
    fa.show()
    fb.show()
    robot(3, 620, True)
    x = dist[3][corner]
    assert round(pct(old) * (100 - pct(x)) / 100) == pct(empty[corner]) == 84
    s.step(f'第 2、3 個機器人從 (0, 1) 與 (0, 2) 出發，同樣乘進右圖。看 (0, 0)：第 2 個走 10 步後不可能在這裡，機率不變；第 3 個在這裡的機率是 {pct(x)}%，所以 {pct(old)}% × {100 - pct(x)}% ≈ {pct(empty[corner])}%。')
    fa.hide()
    fb.hide()
    for k in range(4, 65):
        a.title.set(text=f'第 {k} 個機器人')
        times(k, dist[k])
        if k in (8, 16, 32, 48, 64):
            a.draw(dist[k])
            if k < 64:
                s.phase(520)
    fb.show()
    s.step(f'依序處理完 64 個機器人，右圖就是走 10 步之後每一格為空的機率。橙框的角落只有 2 格與它相鄰，走進來的機會最少，為空的機率最高，約 {pct(empty[corner])}%。')
    assert max(empty.values()) == empty[corner]
    came = {c: sum(q.get(c, 0) for q in dist.values()) for c in empty}
    assert min(came.values()) == came[corner]
    ans = f'{float(sum(empty.values())):.6f}'
    assert ans == '23.120740'
    fb.hide()
    a.g.show(0.25)
    b.draw(empty, C.G)
    b.title.set(text='每一格為空的機率')
    s.pill(b.x + b.size / 2, b.y + b.size + 28, f'64 格相加 = {ans}', 'okfill', fs=17, w=250, h=36, mono=False)
    s.step('空格數的期望值，就是把右圖 64 格的機率全部相加，得到 23.120740，與範例的輸出相同。')
    return s
