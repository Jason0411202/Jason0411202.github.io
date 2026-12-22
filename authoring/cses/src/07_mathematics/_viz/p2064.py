from itertools import combinations

from viz import *

N, M = 6, 3
GOOD, BAD = '(()())', '()))(('      # 自訂的兩個序列，都有 3 個左括號與 3 個右括號
SWAP = str.maketrans('()', ')(')


def _heights(seq, h=0):
    out = [h]
    for c in seq:
        out.append(out[-1] + (1 if c == '(' else -1))
    return out


def _first(seq, h=0):
    """第一次走到 −1 的步數。"""
    return _heights(seq, h).index(-1)


def _flip(seq, h=0):
    k = _first(seq, h)
    return seq[:k] + seq[k:].translate(SWAP)


def _seqs(up):
    """長度 N、恰好有 up 個左括號的全部序列，依左括號的位置排列。"""
    return [''.join('(' if i in c else ')' for i in range(N)) for c in combinations(range(N), up)]


class _Plane:
    """折線圖：橫軸是第幾步，縱軸是高度。(x, y) 是起點，也就是高度 0。"""

    def __init__(self, s, x, y, ux, uy):
        self.s, self.x, self.y, self.ux, self.uy = s, x, y, ux, uy

    def at(self, i, h):
        return self.x + i * self.ux, self.y - h * self.uy

    def d(self, hs, i0=0):
        return 'M' + ' L'.join(f'{num(x)} {num(y)}' for x, y in (self.at(i0 + j, h) for j, h in enumerate(hs)))

    def line(self, hs, i0=0, color=C.INK3, sw=3.4, **kw):
        return self.s.path(self.d(hs, i0), stroke=color, sw=sw, cap='round', join='round', **kw)

    def level(self, h, n, name=None, color=C.LINE2, sw=1.8, dash=None, fs=15):
        (x1, y), (x2, _) = self.at(0, h), self.at(n, h)
        self.s.line(x1 - 8, y, x2 + 8, y, stroke=color, sw=sw, dash=dash)
        if name:
            self.s.mono(x1 - 18, y, name, fs=fs, fill=C.R if dash else C.MUTED, anchor='end', fw=600)

    def dot(self, i, h, r=7, color=C.R):
        x, y = self.at(i, h)
        return self.s.circle(x, y, r, fill=color, stroke=C.WHITE, sw=1.6)


def fold():
    s = Scene('左邊的 (()()) 畫成折線後始終不低於高度 0，合法；右邊的 ()))(( 在第 3 步走到高度負 1，不合法')
    for q, (seq, ok) in enumerate(((GOOD, True), (BAD, False))):
        p = _Plane(s, 54 + q * 384, 96, 44, 36)
        hs = _heights(seq)
        assert hs[-1] == 0 and (min(hs) >= 0) == ok
        s.label(p.x - 8, 0, '合法' if ok else '不合法', fs=17, fw=700, anchor='start', fill=C.G if ok else C.R)
        p.level(0, N, '0')
        p.level(-1, N, '−1', color=C.R, dash='6 5')
        color = C.G if ok else C.INK3
        p.line(hs, color=color)
        for i, c in enumerate(seq):
            x = p.at(i + 0.5, 0)[0]
            bad = not ok and i < 3
            s.cell(x - 18, 188, 36, 36, c, 'ok' if ok else 'bad' if bad else 'plain', fs=19)
        s.label(p.x - 18, 206, '序列', fs=14, anchor='end', fill=C.MUTED)
        if not ok:
            k = _first(seq)
            assert k == 3 and seq[:k].count('(') == 1 and seq[:k].count(')') == 2
            p.dot(k, -1)
            s.brace(p.x + 4, p.at(3, 0)[0] - 4, 230, color=C.R)
            s.label(p.x + 4, 250, '前 3 個字元有 1 個左括號、2 個右括號', fs=14, fill=C.R, anchor='start')
        else:
            s.label(p.x + 4, 250, '途中都不低於 0，最後回到 0', fs=14, fill=C.G, anchor='start')
    s.line(366, -8, 366, 260, stroke=C.LINE, dash='4 5')
    return s


def reflect():
    s = Scene('序列 ()))(( 在第 3 步第一次走到高度負 1，把之後的部分以這條線為軸上下翻轉，終點由 0 變成負 2；再翻轉一次就回到原本的序列')
    seq, k = BAD, _first(BAD)
    new = _flip(seq)
    h0, h1 = _heights(seq), _heights(new)
    assert k == 3 and h0[:k + 1] == h1[:k + 1] and _first(new) == k and _flip(new) == seq
    assert all(a + b == -2 for a, b in zip(h0[k:], h1[k:])) and h1[-1] == -2
    assert (new.count('('), new.count(')')) == (2, 4)
    p = _Plane(s, 92, 66, 66, 44)
    s.label(p.x - 18, -4, '高度', fs=14, anchor='end', fill=C.MUTED)
    p.level(1, N, '1', color=C.PAPER3, sw=1.4)
    p.level(0, N, '0')
    p.level(-1, N, '−1', color=C.R, dash='6 5', sw=2.2)
    p.level(-2, N, '−2', color=C.PAPER3, sw=1.4)
    faint = p.line(h0[k:], k, color=C.VM, sw=3, dash='3 7').hide()
    head = p.line(h0[:k + 1])
    tail = p.line(h0[k:], k)
    dot = p.dot(k, -1, r=8).hide()
    ex, ey = p.at(N, 0)
    end = s.g(ex, ey)
    end.c = end.circle(0, 0, 7, fill=C.INK3, stroke=C.WHITE, sw=1.6)
    end.t = end.label(16, 0, '終點 0', fs=15, anchor='start', fw=700, fill=C.INK3)

    def row(y, text, name, style='plain'):
        g = s.g(0, 0, op=1)
        g.label(p.x - 18, y + 18, name, fs=15, anchor='end', fw=600)
        g.cs = [g.cell(p.at(i + 0.5, 0)[0] - 25, y, 50, 36, c, style, fs=20) for i, c in enumerate(text)]
        g.label(ex + 16, y + 18, f'左括號 {text.count("(")}、右括號 {text.count(")")}', fs=15, anchor='start', fw=600)
        return g

    old = row(180, seq, '原本')
    mir = row(228, new, '翻轉後').hide()
    s.step('這是上一張圖不合法的序列。左右括號各有 3 個，所以折線從高度 0 出發，最後回到高度 0。紅色虛線是高度 −1。')
    dot.show()
    for c in old.cs[:k]:
        c.style('dim')
        c.t.set(fill=C.INK3)
    for c in old.cs[k:]:
        c.style('soft')
    tail.set(stroke=C.V)
    s.step('第 3 步第一次走到 −1，也就是紅點。紅點之前的部分不動，只處理紅點之後的紫色部分 `)((`。')
    faint.show()
    tail.set(stroke=C.T)
    s.phase(300)
    tail.set(d=p.d(h1[k:], k))
    end.move(y=p.at(N, -2)[1])
    end.c.set(fill=C.T)
    end.t.set(text='終點 −2', fill=C.T)
    s.phase(1000)
    mir.show()
    for c in mir.cs[:k]:
        c.style('dim')
        c.t.set(fill=C.INK3)
    for c in mir.cs[k:]:
        c.style('teal')
    s.step('以紅色虛線為軸，把紫色部分上下翻轉成青色。往上變成往下，往下變成往上，也就是左右括號互換，`)((` 變成 `())`。')
    for c in old.cs[k:]:
        c.style('pale')
    s.phase(300)
    for i, c in enumerate(mir.cs):
        c.style('warm' if new[i] == ')' else 'plain')
    s.step('紫色部分由 −1 回到 0，左括號多 1 個；翻轉後變成右括號多 1 個，終點是 −2。整個序列變成 2 個左括號、4 個右括號（橙色）。')
    old.show(0.25)
    faint.hide()
    for i, c in enumerate(mir.cs):
        c.style('plain')
    s.step('反過來看。只要有 2 個左括號、4 個右括號，終點就是 2 − 4 = −2。折線每步只移動一格，從 0 走到 −2 一定會先走到 −1。')
    for c in mir.cs[k:]:
        c.style('teal')
    s.phase(300)
    tail.set(d=p.d(h0[k:], k))
    end.move(y=ey)
    s.phase(1000)
    tail.set(stroke=C.V)
    end.c.set(fill=C.V)
    end.t.set(text='終點 0', fill=C.V)
    old.show(1)
    for c in old.cs[k:]:
        c.style('soft')
    s.step('紅點之前沒有改變，第一次走到 −1 的位置仍是第 3 步。把之後的部分再翻轉一次，就回到原本的序列，所以兩種序列一一對應。')
    return s


def count():
    s = Scene('3 個左括號與 3 個右括號的 20 種排法各畫成一條折線：15 條途中走到高度負 1，翻轉後恰好是 2 個左括號與 4 個右括號的全部 15 種排法，剩下 5 條合法')
    every, target = _seqs(M), _seqs(M - 1)
    good = [q for q in every if min(_heights(q)) >= 0]
    bad = sorted((q for q in every if min(_heights(q)) < 0), key=lambda q: target.index(_flip(q)))
    assert len(every) == 20 and [_flip(q) for q in bad] == target and len(target) == 15 and len(good) == 5
    PW, PH, GX, GY = 126, 98, 10, 10
    eq = [s.pill(66 + i * 230, -34, t, st, fs=16, w=w, h=32) for i, (t, st, w) in enumerate((
        (f'全部 C(6, 3) = {len(every)}', 'plain', 172), (f'不合法 C(6, 2) = {len(bad)}', 'bad', 190), (f'合法 {len(every)} − {len(bad)} = {len(good)}', 'okfill', 176)))]
    for i, e in enumerate(eq):
        e.move(20 + i * 246)
    signs = [s.mono(20 + 246 * i + (172, 190)[i] + (74, 56)[i] / 2, -34, t, fs=20, fw=700, fill=C.INK3) for i, t in enumerate('−=')]
    for q in eq[1:] + signs:
        q.hide()
    items = []
    for i, q in enumerate(bad + good):
        x, y = (i % 5) * (PW + GX), (i // 5) * (PH + GY)
        box = s.rect(x, y, PW, PH, fill=C.WHITE, stroke=C.LINE, sw=1.4, rx=8)
        p = _Plane(s, x + 15, y + 34, 16, 9.6)
        p.level(0, N, sw=1.3)
        hs = _heights(q)
        k = _first(q) if q in bad else N
        head = p.line(hs[:k + 1], sw=2.6)
        tail = p.line(hs[k:], k, sw=2.6) if k < N else None
        dot = p.dot(k, -1, r=4.5).hide() if q in bad else None
        t = s.mono(x + PW / 2, y + PH - 12, q, fs=16, fw=600)
        items.append((q, box, p, k, head, tail, dot, t))
    s.step('3 個左括號與 3 個右括號有 C(6, 3) = 20 種排法，每一格是其中一種的折線。灰線是高度 0，每條折線都從高度 0 出發，最後回到高度 0。')
    for q, box, p, k, head, tail, dot, t in items:
        if dot:
            box.set(fill='#fff7f7', stroke=C.RM)
            dot.show()
            if tail:
                tail.set(stroke=C.R)
    s.step('途中走到 −1 的折線不合法，紅點是第一次走到 −1 的位置。這些折線都要扣掉，但 n 很大時無法逐一檢查，必須直接算出有幾條。')
    for q, box, p, k, head, tail, dot, t in items:
        if dot:
            if tail:
                tail.set(d=p.d(_heights(_flip(q))[k:], k), stroke=C.T)
            t.set(text=_flip(q), fill=C.T)
    s.phase(1100)
    s.step('把每一條在紅點之後的部分上下翻轉（青色），終點全部由 0 變成 −2，序列都變成 2 個左括號與 4 個右括號。')
    for q, box, *_ in items:
        if q in bad:
            box.set(fill=C.TL, stroke=C.T)
    signs[0].show()
    eq[1].show()
    s.step('由上一個動畫的一一對應，翻轉後恰好是 2 個左括號與 4 個右括號的全部排法。這種排法有 C(6, 2) = 15 種，所以不合法的也是 15 條。')
    for q, box, p, k, head, tail, dot, t in items:
        if q in bad:
            box.set(fill=C.PAPER2, stroke=C.PAPER3)
            head.set(stroke=C.LINE2)
            if tail:
                tail.set(stroke=C.LINE2)
            dot.set(fill=C.RM)
            t.set(fill=C.FAINT)
        else:
            box.set(fill=C.GL, stroke=C.G)
            head.set(stroke=C.G)
            t.set(fill=C.G)
    signs[1].show()
    eq[2].show()
    s.step('扣掉之後剩下最後一列的 5 條，途中都不低於 0，就是題目列出的 5 種合法序列。20 − 15 = 5，與範例的輸出相同。')
    return s
