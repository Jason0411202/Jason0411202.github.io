from viz import *


def _coin(s, x, y, side, r=13):
    """side：'L' 左堆、'R' 右堆。"""
    g = s.g(x, y)
    fill, stroke = (C.VL, C.V) if side == 'L' else (C.TL, C.T)
    g.c = g.circle(0, 0, r, fill=fill, stroke=stroke, sw=1.8)
    g.label(0, 0, '左' if side == 'L' else '右', fs=13, fill=stroke, fw=700)
    return g


def moves():
    s = Scene('兩種拿法：左一右二與左二右一，都是左右各拿 1 枚，再從其中一邊多拿 1 枚')
    for k, (title, extra) in enumerate([('左一右二', 'R'), ('左二右一', 'L')]):
        y = 34 + k * 62
        s.label(20, y, title, fs=17, fw=700, anchor='start')
        _coin(s, 150, y, 'L', 16)
        s.mono(182, y, '+', fs=18)
        _coin(s, 214, y, 'R', 16)
        s.mono(262, y, '+', fs=18)
        c = _coin(s, 310, y, extra, 16)
        s.circle(310, y, 21, fill='none', stroke=C.O, sw=2.4)
        s.label(350, y, f'共 3 枚，多拿的 1 枚在{"右" if extra == "R" else "左"}邊', fs=15, anchor='start')
    s.brace(130, 234, 122, '兩種都有的 2 枚', fs=14)
    s.label(310, 142, '多拿的 1 枚', fs=14, fill=C.O, fw=500)
    return s


def split():
    a, b = 4, 5
    k = (a + b) // 3
    s = Scene('a = 4、b = 5 共 9 枚，固定 3 步：每一步先左右各拿 1 枚，再分配剩下的 3 枚')
    base = 196
    s.label(60, base + 28, '左堆', fs=15, fw=600, fill=C.V)
    s.label(130, base + 28, '右堆', fs=15, fw=600, fill=C.T)
    s.line(30, base + 12, 160, base + 12, stroke=C.LINE2, sw=2)
    bx = [230 + i * 150 for i in range(k)]
    name = []
    for i in range(k):
        s.rect(bx[i], 70, 128, 96, fill=C.PAPER, stroke=C.LINE2, sw=1.4, rx=10)
        s.label(bx[i] + 64, 52, f'第 {i + 1} 步', fs=15, fw=600)
        name.append(s.label(bx[i] + 64, 186, '', fs=16, fw=700))
    L = [_coin(s, 60, base - 4 - i * 31, 'L') for i in range(a)]
    R = [_coin(s, 130, base - 4 - i * 31, 'R') for i in range(b)]
    s.step(f'共 {a + b} 枚，每一步固定拿 3 枚，所以剛好是 {k} 步，每一步畫成一個框。')
    for i in range(k):
        L[a - 1 - i].move(bx[i] + 38, 98)
        R[b - 1 - i].move(bx[i] + 90, 98)
        s.phase(520)
    s.step('不論哪一種拿法，每一步都要從兩堆各拿 1 枚。先把這必拿的 2 枚放進每一個框。')
    s.step(f'左堆還有 {a} - {k} = {a - k} 枚，右堆還有 {b} - {k} = {b - k} 枚，合起來剛好 {k} 枚，每一步可以再分到 1 枚。')
    ex = [(L[0], 'L')] + [(R[1], 'R'), (R[0], 'R')]
    for i, (c, side) in enumerate(ex):
        c.move(bx[i] + 64, 138)
        s.phase(520)
    for i, (c, side) in enumerate(ex):
        name[i].set(text='左二右一' if side == 'L' else '左一右二', fill=C.V if side == 'L' else C.T)
    s.step('多拿左邊的那一步就是「左二右一」，共 1 次；多拿右邊的就是「左一右二」，共 2 次。兩堆同時拿光。')
    return s


def lattice():
    s = Scene('以左堆 a 為橫軸、右堆 b 為縱軸，從 (0, 0) 反向放回硬幣能走到的點，都在兩條直線之間而且總和是 3 的倍數')
    x0, y0, U, N = 60, 290, 43, 6
    P = lambda a, b: (x0 + a * U, y0 - b * U)
    cone = s.path('M{} {} L{} {} L{} {} L{} {} Z'.format(*[num(v) for p in ((0, 0), (3, 6), (6, 6), (6, 3)) for v in P(*p)]),
                  fill=C.GL, stroke='none', sw=0, op=0)
    s.arrow(*P(0, 0), *P(6.6, 0), stroke=C.LINE2)
    s.arrow(*P(0, 0), *P(0, 6.6), stroke=C.LINE2)
    s.label(P(6.6, 0)[0] + 12, y0, 'a', fs=15, fw=700, mono=True)
    s.label(x0, P(0, 6.6)[1] - 12, 'b', fs=15, fw=700, mono=True)
    for i in range(N + 1):
        s.mono(P(i, 0)[0], y0 + 16, i, fs=12, fill=C.MUTED)
        if i:
            s.mono(x0 - 14, P(0, i)[1], i, fs=12, fill=C.MUTED)
    diag = []
    for t, (p, q) in {3: ((0, 3), (3, 0)), 6: ((0, 6), (6, 0)), 9: ((3, 6), (6, 3))}.items():
        diag.append(s.line(*P(*p), *P(*q), stroke=C.O, sw=1.6, dash='5 4', op=0))
        diag.append(s.mono(P(*q)[0] + 10, P(*q)[1] - (14 if t < 9 else -8), f'a+b={t}', fs=13, fill=C.O, anchor='start', op=0))
    l1 = s.line(*P(0, 0), *P(3, 6), stroke=C.G, sw=2, op=0)
    l2 = s.line(*P(0, 0), *P(6, 3), stroke=C.G, sw=2, op=0)
    t1 = s.mono(P(3, 6)[0] - 6, P(3, 6)[1] - 14, 'b = 2a', fs=14, fill=C.G, fw=700, anchor='end', op=0)
    t2 = s.mono(P(6, 3)[0] + 10, P(6, 3)[1] - 14, 'a = 2b', fs=14, fill=C.G, fw=700, anchor='start', op=0)
    for a in range(N + 1):
        for b in range(N + 1):
            s.circle(*P(a, b), 2, fill=C.LINE2, stroke='none', sw=0)
    o = s.circle(*P(0, 0), 7, fill=C.V, stroke=C.WHITE, sw=1.5)
    def hop(p, q, col):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        return s.arrow(p[0] + ux * 8, p[1] + uy * 8, q[0] - ux * 9, q[1] - uy * 9, stroke=col, sw=1.8)

    demo = [s.circle(*P(3, 3), 6, fill=C.O, stroke=C.WHITE, sw=1.5), hop(P(3, 3), P(2, 1), C.T),
            s.circle(*P(2, 1), 6, fill=C.O, stroke=C.WHITE, sw=1.5), hop(P(2, 1), P(0, 0), C.V)]
    s.step('每個點是一種輸入，橫軸是左堆 a，縱軸是右堆 b。例如從 (3, 3) 先拿左一右二走到 (2, 1)，再拿左二右一走到 (0, 0)，就是拿光。')
    for e in demo:
        e.hide()
    s.step('反過來看比較容易：從 (0, 0) 出發，一步一步把硬幣放回去，能走到的點就是答案為 YES 的輸入。')
    layer = [(0, 0)]
    text = {1: '放回一步有兩種：左一右二（青色）往右 1、往上 2，走到 (1, 2)；左二右一（紫色）往右 2、往上 1，走到 (2, 1)。',
            2: '從這兩點各再走一步，可以走到 (2, 4)、(3, 3)、(4, 2)。',
            3: '再走一步，又多了 (3, 6)、(4, 5)、(5, 4)、(6, 3) 四個點。'}
    for d in range(1, 4):
        nxt = []
        for a, b in layer:
            for da, db, col in ((1, 2, C.T), (2, 1, C.V)):
                hop(P(a, b), P(a + da, b + db), col)
                if (a + da, b + db) not in nxt:
                    nxt.append((a + da, b + db))
        s.phase(450)
        for a, b in nxt:
            s.circle(*P(a, b), 6, fill=C.G, stroke=C.WHITE, sw=1.5)
        layer = nxt
        s.step(text[d])
    for e in diag:
        e.show()
    s.step('第一個條件：每一步都讓 a+b 增加 3，所以綠點全部落在 a+b = 3、6、9 這些斜線上。')
    cone.show(0.55)
    for e in (l1, l2, t1, t2):
        e.show()
    s.step('第二個條件：一直走左一右二，會沿著 b = 2a；一直走左二右一，會沿著 a = 2b。其他走法都夾在兩條線之間。')
    cases = [((2, 1), True, '範例 (2, 1)：總和 3 是 3 的倍數，也在兩條線之間，輸出 YES。'),
             ((2, 2), False, '範例 (2, 2)：在兩條線之間，但總和 4 不是 3 的倍數，不在任何一條斜線上，輸出 NO。'),
             ((3, 3), True, '範例 (3, 3)：兩個條件都成立，左一右二與左二右一各一次，輸出 YES。'),
             ((5, 1), False, '另取 (5, 1)：總和 6 是 3 的倍數，但 a = 5 大於 2b = 2，落在兩條線之外，輸出 NO。')]
    ring = s.circle(*P(2, 1), 13, fill='none', stroke=C.G, sw=3, op=0)
    for (a, b), ok, cap in cases:
        x, y = P(a, b)
        ring.set(op=1, cx=x, cy=y, stroke=C.G if ok else C.R)
        assert ok == ((a + b) % 3 == 0 and a <= 2 * b and b <= 2 * a)
        s.step(cap)
    return s
