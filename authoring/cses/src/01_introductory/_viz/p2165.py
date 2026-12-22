from viz import *

DH = 22
ST = {1: 'teal', 2: 'soft', 3: 'warm', 4: 'warm'}


def _pegs(s, xs, base, h, half=88, names=True):
    for i, x in enumerate(xs):
        s.line(x, base, x, base - h, stroke=C.LINE2, sw=5, cap='round')
        s.line(x - half, base, x + half, base, stroke=C.INK3, sw=3, cap='round')
        if names:
            s.label(x, base + 18, f'{i + 1} 號柱', fs=14, fill=C.MUTED)


def _disk(s, x, y, w, text='', style='soft'):
    """(x, y) 是圓盤底部中央。"""
    g = s.g(x, y)
    g.k = g.cell(-w / 2, -DH, w, DH - 2, text, style, fs=13, rx=8)
    return g


def phases():
    xs, base = [110, 340, 570], 170
    s = Scene('把上面 n-1 個圓盤看成一包：先移到 2 號柱，最大的圓盤移到 3 號柱，再把整包移到 3 號柱')
    _pegs(s, xs, base, 112)
    big = _disk(s, xs[0], base - 2, 168, '最大的圓盤', 'warm')
    pack = s.g(xs[0], base - 2 - DH)
    for i, w in enumerate((130, 94, 58)):
        pack.cell(-w / 2, -DH * (i + 1), w, DH - 2, '', 'soft', rx=8)
    pack.rect(-74, -DH * 3 - 6, 148, DH * 3 + 8, fill='none', stroke=C.V, sw=1.8, dash='6 4', rx=10)
    pack.pill(0, -DH * 3 - 20, 'n-1 個圓盤', 'soft', fs=14)
    s.step('把上面 n-1 個圓盤看成一整包，最大的圓盤單獨處理。目標是全部移到 3 號柱。')

    def go(g, x, y, lift=-14):
        g.move(y=lift + (DH * 3 if g is pack else DH))
        s.phase(420)
        g.move(x)
        s.phase(520)
        g.move(y=y)

    go(pack, xs[1], base - 2, 14)
    s.step('階段一：把整包從 1 號柱移到 2 號柱。這是同一個問題，只是圓盤少一個，交給遞迴處理。')
    go(big, xs[2], base - 2, 20)
    s.step('階段二：最大的圓盤上面已經淨空，3 號柱也是空的，直接移過去，只需要一步。')
    go(pack, xs[2], base - 2 - DH, 14)
    s.step('階段三：把整包從 2 號柱移到 3 號柱，疊在最大的圓盤上。這又是一個少一個圓盤的問題。')
    return s


def why():
    s = Scene('移動最大的圓盤之前，其餘圓盤不能留在 1 號柱，也不能放在 3 號柱，只能全部疊在 2 號柱')
    base = 118
    for k, (title, pos, ok) in enumerate([('還有圓盤壓在上面', (0, 1), False), ('3 號柱已經有圓盤', (1, 2), False), ('全部在 2 號柱', (1, 1), True)]):
        x0 = 16 + k * 236
        xs = [x0 + 38, x0 + 108, x0 + 178]
        for x in xs:
            s.line(x, base, x, base - 74, stroke=C.LINE2, sw=4, cap='round')
            s.line(x - 32, base, x + 32, base, stroke=C.INK3, sw=2.4, cap='round')
        h = [0, 0, 0]
        for w, p, st in ((60, 0, 'warm'), (44, pos[1], 'soft'), (28, pos[0], 'soft')):
            s.rect(xs[p] - w / 2, base - 3 - (h[p] + 1) * 17, w, 15, rx=6, fill=C.OL if st == 'warm' else C.VL, stroke=C.O if st == 'warm' else C.V, sw=1.6)
            h[p] += 1
        s.arrow(xs[0], base - 82, xs[2], base - 82, stroke=C.G if ok else C.R, sw=2, bend=18)
        s.mark(xs[1], base - 100, ok, r=11)
        s.label(xs[1], base + 24, title, fs=15, fw=600, fill=C.G if ok else C.R)
    return s


def run():
    n = 3
    mv = []

    def hanoi(k, a, b, c, depth=0):
        if k == 0:
            return
        hanoi(k - 1, a, c, b, depth + 1)
        mv.append((k, a, b, depth))
        hanoi(k - 1, c, b, a, depth + 1)

    hanoi(n, 1, 3, 2)
    assert len(mv) == 7
    s = Scene('n = 3 的 7 步移動，與對應的遞迴呼叫樹')
    xs, base = [130, 350, 570], 116
    _pegs(s, xs, base, 84, half=80)
    st = {1: [3, 2, 1], 2: [], 3: []}
    disks = {d: _disk(s, xs[0], base - 2 - (n - d) * DH, 48 + (d - 1) * 40, d, ST[d]) for d in (3, 2, 1)}
    s.line(30, 152, 670, 152, stroke=C.LINE, dash='4 5')
    ty, dx = [182, 234, 286], 78
    X = lambda i: 100 + i * dx
    for d in range(3):
        s.label(24, ty[d], f'圓盤 {n - d}', fs=14, fill=C.MUTED, anchor='start')
    for i, (k, a, b, d) in enumerate(mv):
        if d:
            off = 2 ** (n - d - 1)
            par = next(j for j in (i - off, i + off) if 0 <= j < 7 and mv[j][3] == d - 1)
            s.line(X(i) + 30, ty[d] - 15, X(par) + 30, ty[d - 1] + 15, stroke=C.LINE2, sw=1.6)
    nodes = [s.cell(X(i), ty[d] - 15, 60, 30, f'{a}→{b}', 'idle', fs=15) for i, (k, a, b, d) in enumerate(mv)]
    s.step('下方是遞迴的呼叫樹，每個節點負責移動一個圓盤。先完成左邊的子樹，再移動自己，最後完成右邊的子樹，所以執行順序就是由左到右。')
    extra = {2: '階段一完成，上面 2 個圓盤都在 2 號柱。', 3: '這是階段二，最大的圓盤只移動這一次。', 6: '階段三完成，全部疊在 3 號柱。'}
    for i, (k, a, b, d) in enumerate(mv):
        if i:
            nodes[i - 1].style('ok')
        nodes[i].style('on')
        g = disks[k]
        g.move(y=24)
        s.phase(330)
        g.move(xs[b - 1])
        s.phase(420)
        st[a].remove(k)
        assert not st[b] or st[b][-1] > k
        g.move(y=base - 2 - len(st[b]) * DH)
        st[b].append(k)
        s.step(f'第 {i + 1} 步：圓盤 {k} 從 {a} 號柱移到 {b} 號柱。' + extra.get(i, ''))
    nodes[-1].style('ok')
    s.step('每個節點剛好輸出一步。由上到下是 1 + 2 + 4 = 7 個節點，所以 3 個圓盤需要 7 步，也就是 2^3-1 步。')
    return s
