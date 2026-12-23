"""2228 Counting Sequences：扣掉缺少數字的序列時，同一個序列會被扣很多次，再逐步加回來。"""
from itertools import combinations, product
from math import comb

from viz import C, STYLES, Scene, num, sup

N, K = 6, 4


def _terms(n, k):
    return [(-1) ** i * comb(k, i) * (k - i) ** n for i in range(k + 1)]


assert sum(_terms(N, K)) == 1560 == sum(1 for q in product(range(K), repeat=N) if len(set(q)) == K)
assert _terms(N, K) == [4096, -2916, 384, -4, 0]
for _n in range(1, 6):
    for _k in range(1, _n + 1):
        assert sum(_terms(_n, _k)) == sum(1 for q in product(range(_k), repeat=_n) if len(set(q)) == _k)


class _Seq:
    """一個序列：上面是內容，下面是目前被算了幾次。"""

    def __init__(self, s, x, y, q, w=56, h=50):
        self.g = s.g(x, y)
        self.r = self.g.rect(0, 0, w, h, fill=C.WHITE, stroke=C.LINE, sw=1.4, rx=6)
        self.g.mono(w / 2, 15, ''.join(map(str, q)), fs=15, fill=C.INK3, fw=600)
        self.t = self.g.mono(w / 2, 36, '', fs=17, fill=C.INK, fw=700)
        self.q, self.n = q, 0

    def add(self, d):
        self.n += d
        self.show()

    def show(self):
        self.t.set(text=f'{self.n}' if self.n >= 0 else f'-{-self.n}', fill={0: C.MUTED, 1: C.INK}.get(self.n, C.R))

    def style(self, name):
        fill, stroke, _, sw = STYLES[name]
        self.r.set(fill=fill, stroke=stroke, sw=sw)


def times():
    """n = 3、k = 3 的 27 個序列，逐步記錄每個序列被算了幾次。"""
    n = k = 3
    seqs = list(product(range(1, k + 1), repeat=n))
    miss = lambda q: [v for v in range(1, k + 1) if v not in q]
    groups = [[q for q in seqs if len(miss(q)) == m] for m in range(3)]
    assert [len(g) for g in groups] == [6, 18, 3]
    s = Scene('n = 3、k = 3 的 27 個序列：先全部算一次，再扣掉缺 1、缺 2、缺 3 的序列，缺兩個數字的 111、222、333 被多扣一次，加回之後恰好只剩三個數字都出現的 6 個')
    W, H, G = 56, 50, 7
    items, x = [], 0
    for m, (g, cols, title) in enumerate(zip(groups, (2, 6, 1), ('三個數字都出現', '缺少 1 個數字', '缺少 2 個數字'))):
        # 缺少 1 個數字的序列依缺少的數字分成三列，缺少 2 個數字的依剩下的數字由小到大
        g = sorted(g, key=lambda q: (miss(q), q)) if m == 1 else g
        width = cols * (W + G) - G
        s.label(x + width / 2, 8, title, fs=15, fill=C.G if m == 0 else C.INK3, fw=700)
        for t, q in enumerate(g):
            items.append(_Seq(s, x + t % cols * (W + G), 28 + t // cols * (H + G), q))
        x += width + 40
    y = 28 + 3 * (H + G) + 34
    s.label(0, y, '每一格上面是序列，下面是它目前被算了幾次', fs=14, fill=C.MUTED, anchor='start')
    total = s.var(x - 40 - 60, y - 18, '總和', '', w=60, h=36, namew=44)
    expr = s.mono(x - 40 - 112, y, '', fs=16, fill=C.INK3, anchor='end', fw=600)

    def go(sub, sign, text, cap):
        for it in items:
            it.style('plain')
        hit = [it for it in items if set(sub) <= set(miss(it.q))]
        assert len(hit) == (k - len(sub)) ** n
        for it in hit:
            it.style('bad' if sign < 0 else 'ok' if sub else 'soft')
            it.add(sign)
        total.set(sum(it.n for it in items))
        expr.set(text=text)
        s.step(cap)
        return len(hit)

    go((), 1, '27', '每個位置各有 3 種填法，共 27 個序列，先全部算一次。目標是只留下最左邊的 6 個。')
    go((1,), -1, '27 - 8', '扣掉沒有出現 1 的序列：每個位置只剩 2 種填法，共 8 個（紅色），包含 222 與 333。')
    go((2,), -1, '27 - 8 - 8', '扣掉沒有出現 2 的 8 個。333 沒有 1 也沒有 2，已經被扣兩次，變成 -1。')
    go((3,), -1, '27 - 8 - 8 - 8', '扣掉沒有出現 3 的 8 個。中間的 18 個都是 0，最右邊的三個卻都變成 -1，扣得太多了。')
    for it in items:
        it.style('plain')
    for sub in combinations((1, 2, 3), 2):
        for it in items:
            if set(sub) <= set(miss(it.q)):
                it.style('ok')
                it.add(1)
    total.set(sum(it.n for it in items))
    expr.set(text='27 - 24 + 3')
    s.step('把「同時缺少兩個指定數字」的序列加回一次。選兩個數字有 3 種，各對應 1 個序列，三個 -1 都回到 0。')
    for it in items:
        it.style('ok' if it.n else 'dim')
    assert [it.n for it in items] == [1] * 6 + [0] * 21
    total.set(6, 'ok')
    expr.set(text='27 - 24 + 3 - 0')
    s.step('三個數字都缺少的序列不存在，再扣 0 個。最後只有三個數字都出現的 6 個序列各算一次，答案是 6。')
    return s


def run():
    """範例 n = 6、k = 4：逐項加減。"""
    terms = _terms(N, K)
    s = Scene('範例 n = 6、k = 4：依序加上 4096、扣掉 2916、加回 384、扣掉 4、最後加 0，累計變成 1560')
    s.label(0, 8, '指定不出現的數字', fs=14, fill=C.MUTED, anchor='start')
    dig = s.arr(0, 24, [1, 2, 3, 4], size=44, gap=6, fs=20, index=False, style='plain')
    cross = [s.path(f'M{num(c.x + 7)} {num(c.y + 37)} L{num(c.x + 37)} {num(c.y + 7)}', stroke=C.R, sw=3, cap='round', op=0) for c in dig]
    s.label(268, 8, '6 個位置各自能填的種類數', fs=14, fill=C.MUTED, anchor='start')
    pos = s.arr(268, 24, [''] * N, size=44, gap=6, fs=20, index=False, style='ghost')
    pw = s.mono(268 + N * 50 + 12, pos[1].cy, '', fs=18, fill=C.V, anchor='start', fw=700)
    y0, rowh = 128, 42
    heads = ((0, '不出現 i 個', 'start'), (268, '這一項', 'end'), (292, '累計', 'start'))
    for x, t, a in heads:
        s.label(x, y0 - 22, t, fs=14, fill=C.MUTED, anchor=a)
    unit = 300 / 4096
    rows, tot = [], 0
    for i, t in enumerate(terms):
        y = y0 + i * rowh + 14
        g = s.g(0, 0, op=0)
        g.mono(0, y, f'i = {i}', fs=16, fill=C.INK3, anchor='start', fw=600)
        g.mono(268, y, f'{"+" if t >= 0 else "-"} {comb(K, i)} × {(K - i) ** N}', fs=17, fill=C.G if t >= 0 else C.R, anchor='end', fw=700)
        tot += t
        bar = s.g(0, 0, op=0)
        bar.rect(292, y - 13, tot * unit, 26, fill=C.VL, stroke=C.V, sw=1.5, rx=4)
        bar.mono(662, y, tot, fs=17, fill=C.INK, anchor='end', fw=700)
        rows.append((g, bar))
    assert tot == 1560
    goal = s.line(292 + 1560 * unit, y0 - 6, 292 + 1560 * unit, y0 + 5 * rowh - 10, stroke=C.G, sw=2, dash='6 5', op=0)
    caps = ['i = 0：不限制任何數字，6 個位置各有 4 種填法，共 4^6 = 4096 個序列。',
            'i = 1：指定一個數字不出現，有 4 種選法，每個位置剩 3 種填法。扣掉 4 × 3^6 = 4 × 729 = 2916，剩 1180，扣得太多。',
            'i = 2：指定兩個數字不出現，有 6 種選法，每個位置剩 2 種填法。加回 6 × 2^6 = 6 × 64 = 384，變成 1564。',
            'i = 3：指定三個數字不出現，有 4 種選法，每個位置只能填剩下的那個數字。扣掉 4 × 1 = 4，變成 1560。',
            'i = 4：四個數字都不出現時沒有數字可填，是 1 × 0^6 = 0。最後的 1560（虛線）就是範例的答案。']
    s.step('要數長度 6、1 到 4 都至少出現一次的序列。依「指定幾個數字不出現」由少到多逐項加減，右下方的長條是目前的累計。')
    for i in range(K + 1):
        for j in range(K):
            out = j >= K - i
            dig[j + 1].style('bad' if out else 'plain')
            cross[j].set(op=1 if out else 0)
        for c in pos:
            c.text(K - i).style('soft' if K > i else 'dim')
        pw.set(text=f'{K - i}{sup(N)} = {(K - i) ** N}')
        rows[i][0].show()
        s.phase(700)
        rows[i][1].show()
        if i == K:
            goal.show()
        s.step(caps[i])
    return s
