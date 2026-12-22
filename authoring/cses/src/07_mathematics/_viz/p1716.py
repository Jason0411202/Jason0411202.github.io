from itertools import combinations, product

from viz import *

KID = [(C.VL, C.V), (C.TL, C.T), (C.OL, C.O), (C.GL, C.G)]


def _split(slots):
    """隔板切開後每一段的蘋果數。"""
    return [len(p) for p in ''.join(slots).split('|')]


def _owner(slots):
    """每顆蘋果分給第幾個小孩（從 0 開始），也就是左邊有幾個隔板。"""
    return [slots[:i].count('|') for i, c in enumerate(slots) if c == '*']


def _apple(parent, x, y, r, kid=0):
    g = parent.g(x, y)
    g.c = g.circle(0, 0, r, fill=KID[kid][1], stroke=C.WHITE, sw=1.6)
    return g


def _bar(parent, x, y, h, sw=5):
    g = parent.g(x, y)
    g.line(0, -h / 2, 0, h / 2, stroke=C.INK, sw=sw, cap='round')
    return g


def _funnel(l, r, top, bot, L, R, y):
    """上方的段落 [l, r] 連到下方的框 [L, R]。"""
    p = [(l, top), (r, top), (r, bot), (R, y), (L, y), (l, bot)]
    return 'M' + ' L'.join(f'{num(a)} {num(b)}' for a, b in p) + ' Z'


def run():
    n, m = 3, 2
    total = n + m - 1
    ways = list(combinations(range(total), m))
    s = Scene('4 個位置中放 2 顆蘋果與 2 個隔板，隔板切出三段，依序是三個小孩分到的蘋果。6 種放法依序得到 [2,0,0]、[1,1,0]、[1,0,1]、[0,2,0]、[0,1,1]、[0,0,2]')
    x0, w, top, bot, ty = 20, 80, 26, 90, 142
    bw, bg = 96, 16
    cx = lambda i: x0 + i * w + w / 2
    right = x0 + total * w
    fun = [s.path('M0 0', fill=KID[k][0], stroke='none', sw=0) for k in range(n)]
    s.rect(x0, top, total * w, bot - top, fill='none', stroke=C.LINE2, sw=1.4, rx=6)
    for i in range(total):
        s.mono(cx(i), 12, i + 1, fs=14, fill=C.MUTED)
    box = []
    for k in range(n):
        X = x0 + k * (bw + bg)
        s.label(X + bw / 2, ty + 62, f'小孩 {k + 1}', fs=15, fill=KID[k][1], fw=600)
        c = s.cell(X, ty, bw, 46, '', 'plain', fs=20)
        c.r.set(stroke=KID[k][1], sw=1.8)
        box.append(c)
    apples = [_apple(s, 0, (top + bot) / 2, 15) for _ in range(m)]
    bars = [_bar(s, 0, (top + bot) / 2, 48) for _ in range(n - 1)]
    lx, lw, lh = 384, 300, 32
    for dx, name in ((12, '排列'), (126, '蘋果的位置'), (216, '分法')):
        s.label(lx + dx, 12, name, fs=14, fill=C.MUTED, anchor='start')
    rows, seen = [], []

    def place(way):
        slots = ['*' if i in way else '|' for i in range(total)]
        d = [i for i, c in enumerate(slots) if c == '|']
        for g, i, k in zip(apples, way, _owner(slots)):
            g.move(cx(i))
            g.c.set(fill=KID[k][1])
        for g, i in zip(bars, d):
            g.move(cx(i))
        edge = [x0] + [cx(i) for i in d] + [right]
        for k in range(n):
            X = x0 + k * (bw + bg)
            fun[k].set(d=_funnel(edge[k], edge[k + 1], top, bot, X, X + bw, ty))
        return slots

    def record(slots, way):
        x = _split(slots)
        assert [_owner(slots).count(k) for k in range(n)] == x
        assert len(x) == n and sum(x) == m and x not in seen
        for k in range(n):
            box[k].text(f'{x[k]} 顆')
        y = 26 + len(seen) * (lh + 4)
        g = s.g(lx, y)
        r = g.rect(0, 0, lw, lh, fill=C.VL, stroke=C.V, sw=1.6, rx=6)
        who = iter(_owner(slots))
        for i, c in enumerate(slots):
            _apple(g, 20 + i * 26, lh / 2, 8, next(who)) if c == '*' else _bar(g, 20 + i * 26, lh / 2, 20, 3.5)
        g.label(126, lh / 2, '、'.join(str(i + 1) for i in way), fs=16, anchor='start')
        g.mono(216, lh / 2, '[' + ','.join(map(str, x)) + ']', fs=17, anchor='start', fw=600)
        for q in rows:
            q.set(fill=C.PAPER, stroke=C.LINE, sw=1.2)
        rows.append(r)
        seen.append(x)
        return x

    slots = place(ways[0])
    s.step('4 個位置放 2 顆蘋果與 2 個隔板。圓點是蘋果，黑色直線是隔板。隔板把這一列切成 3 段，由左到右依序分給小孩 1、2、3，蘋果的顏色代表分給誰。')
    caps = ['小孩 1 那一段有 2 顆。兩個隔板之間沒有蘋果，最右邊的隔板之後也沒有蘋果，所以小孩 2 與小孩 3 分到 0 顆，記為 [2,0,0]。',
            '第 2 顆蘋果與第 1 個隔板交換位置。兩個隔板之間有 1 顆蘋果，分法是 [1,1,0]。',
            '第 2 顆蘋果與第 2 個隔板交換位置，落到最右邊的段落，兩個隔板又相鄰，分法是 [1,0,1]。',
            '隔板移到最左端與最右端，左右兩段都沒有蘋果，2 顆都在中間，分法是 [0,2,0]。',
            '第 2 顆蘋果與第 2 個隔板交換位置，中間與右邊的段落各有 1 顆，分法是 [0,1,1]。',
            '兩個隔板都在最左邊，前兩段沒有蘋果，2 顆都分給小孩 3，分法是 [0,0,2]。']
    for t, way in enumerate(ways):
        if t:
            slots = place(way)
            for b in box:
                b.text('')
        s.phase(750 if t else 200)
        x = record(slots, way)
        assert str(x).replace(' ', '') in caps[t]
        s.step(caps[t])
    assert sorted(seen) == sorted(list(x) for x in product(range(m + 1), repeat=n) if sum(x) == m)
    assert len(seen) == math.comb(total, m) == 6
    for q in rows:
        q.set(fill=C.GL, stroke=C.G, sw=1.6)
    s.step('從 4 個位置選 2 個放蘋果，共有 C(4, 2) = 6 種選法，已全部列出。6 種排列恰好得到 6 種不同的分法，與範例的輸出相同。')
    return s


def pair():
    slots = list('**||***|')
    x = _split(slots)
    n, m = len(x), sum(x)
    assert x == [2, 0, 3, 0] and len(slots) == n + m - 1 == 8
    s = Scene('5 顆蘋果分給 4 個小孩的例子：3 個隔板把 8 個位置切成 4 段，依序有 2、0、3、0 顆蘋果。相鄰的隔板之間與最後一個隔板之後都是 0 顆')
    x0, w, top, bot, ty, bw, bg = 92, 70, 58, 118, 176, 122, 24
    cx = lambda i: x0 + i * w + w / 2
    d = [i for i, c in enumerate(slots) if c == '|']
    edge = [x0] + [cx(i) for i in d] + [x0 + len(slots) * w]
    for k in range(n):
        X = x0 + k * (bw + bg)
        s.path(_funnel(edge[k], edge[k + 1], top, bot, X, X + bw, ty), fill=KID[k][0], stroke='none', sw=0)
        c = s.cell(X, ty, bw, 44, f'{x[k]} 顆', 'plain', fs=19)
        c.r.set(stroke=KID[k][1], sw=1.8)
        s.label(X + bw / 2, ty + 62, f'小孩 {k + 1}', fs=15, fill=KID[k][1], fw=600)
    s.rect(x0, top, len(slots) * w, bot - top, fill='none', stroke=C.LINE2, sw=1.4, rx=6)
    who = iter(_owner(slots))
    for i, c in enumerate(slots):
        s.mono(cx(i), 44, i + 1, fs=14, fill=C.MUTED)
        _apple(s, cx(i), (top + bot) / 2, 14, next(who)) if c == '*' else _bar(s, cx(i), (top + bot) / 2, 46)
    s.label((edge[1] + edge[2]) / 2, 14, '兩個隔板相鄰', fs=15, fill=C.T, fw=600)
    s.label(edge[4], 14, '隔板在最右端', fs=15, fill=C.G, fw=600, anchor='end')
    s.label(20, (top + bot) / 2, '排列', fs=17, fw=700, anchor='start')
    s.label(20, ty + 22, '分法', fs=17, fw=700, anchor='start')
    s.arrow(37, 104, 37, 182, stroke=C.INK3, sw=1.8)
    s.arrow(37, 182, 37, 104, stroke=C.INK3, sw=1.8)
    return s
