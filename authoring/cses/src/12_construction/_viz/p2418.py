"""2418 Grid Path Construction：著色與切割推出無解的條件；有解時切成兩塊或剝下邊條，遞迴接起來。"""
from viz import C, Scene

GRAY = C.PAPER3
S0, T0 = (0, 2), (2, 5)                     # 範例最後一筆，座標從 0 開始
SAMPLE = 'RRRRDDDLLLLLLUUURDDRURDRURD'      # 範例輸出
OUT = 'RRRRDLLLLLULDDDRURDRURDRRUL'         # AC 程式的輸出


def _ok(h, w, sy, sx, ty, tx):
    """與程式的 ok 相同。"""
    if (sy, sx) == (ty, tx):
        return h * w == 1
    if h == 1 or w == 1:
        return {(sy, sx), (ty, tx)} == {(0, 0), (h - 1, w - 1)}
    cs, ct = (sy + sx) % 2, (ty + tx) % 2
    if h * w % 2 == 0 and cs == ct:
        return False
    if h * w % 2 == 1 and (cs or ct):
        return False
    if h == 2 and sx == tx and 0 < sx < w - 1:
        return False
    if w == 2 and sy == ty and 0 < sy < h - 1:
        return False
    (py, px), (qy, qx) = ((sy, sx), (ty, tx)) if cs else ((ty, tx), (sy, sx))
    if h == 3 and w % 2 == 0 and (px < qx - 1 or (py == 1 and px < qx)):
        return False
    if w == 3 and h % 2 == 0 and (py < qy - 1 or (px == 1 and py < qy)):
        return False
    return True


def _in(r, c):
    return r[0] <= c[0] < r[0] + r[2] and r[1] <= c[1] < r[1] + r[3]


def _okin(r, s, t):
    return _ok(r[2], r[3], s[0] - r[0], s[1] - r[1], t[0] - r[0], t[1] - r[1])


def _solve(r, s, t, log, depth=0):
    """與程式的 solve 相同，r 是 (y, x, h, w)；log 記錄每次的拆法。"""
    y, x, h, w = r
    if h * w == 1:
        return [s]
    for horiz in (True, False):
        for k in range(1, h if horiz else w):
            if horiz:
                a, b, ea, eb = (y, x, k, w), (y + k, x, h - k, w), y + k - 1, y + k
            else:
                a, b, ea, eb = (y, x, h, k), (y, x + k, h, w - k), x + k - 1, x + k
            if _in(a, s) == _in(a, t):
                continue
            if _in(b, s):
                a, b, ea, eb = b, a, eb, ea
            for z in range(x, x + w) if horiz else range(y, y + h):
                u, v = ((ea, z), (eb, z)) if horiz else ((z, ea), (z, eb))
                if _okin(a, s, u) and _okin(b, v, t):
                    log.append((depth, 'cut', r, a, b, u, v))
                    return _solve(a, s, u, log, depth + 1) + _solve(b, v, t, log, depth + 1)
    for d in (2, 3):
        cand = []
        if d < h:
            cand += [((y, x, d, w), (y + d, x, h - d, w), -1, 0), ((y + h - d, x, d, w), (y, x, h - d, w), 1, 0)]
        if d < w:
            cand += [((y, x, h, d), (y, x + d, h, w - d), 0, -1), ((y, x + w - d, h, d), (y, x, h, w - d), 0, 1)]
        for st, rest, dy, dx in cand:
            if _in(st, s) or _in(st, t) or st[2] * st[3] % 2 or not _okin(rest, s, t):
                continue
            path = _solve(rest, s, t, [])
            for j in range(len(path) - 1):
                u, v = (path[j][0] + dy, path[j][1] + dx), (path[j + 1][0] + dy, path[j + 1][1] + dx)
                if _in(st, u) and _in(st, v) and _okin(st, u, v):
                    log.append((depth, 'strip', r, st, rest, u, v, path, j))
                    return path[:j + 1] + _solve(st, u, v, []) + path[j + 1:]
    raise AssertionError


def _dirs(p):
    return ''.join({(1, 0): 'D', (-1, 0): 'U', (0, 1): 'R', (0, -1): 'L'}[b[0] - a[0], b[1] - a[1]] for a, b in zip(p, p[1:]))


def _cells(s, moves):
    out = [s]
    for ch in moves:
        dy, dx = {'D': (1, 0), 'U': (-1, 0), 'R': (0, 1), 'L': (0, -1)}[ch]
        out.append((out[-1][0] + dy, out[-1][1] + dx))
    return out


def _full(p, h, w):
    return sorted(p) == [(i, j) for i in range(h) for j in range(w)]


def _check():
    assert _dirs(_solve((0, 0, 4, 7), S0, T0, [])) == OUT and _full(_cells(S0, SAMPLE), 4, 7) and _cells(S0, SAMPLE)[-1] == T0
    for h in range(1, 5):
        for w in range(1, 6):
            for a in range(h * w):
                for b in range(h * w):
                    s, t = divmod(a, w), divmod(b, w)
                    if a != b and _ok(h, w, *s, *t):
                        p = _solve((0, 0, h, w), s, t, [])
                        assert _full(p, h, w) and p[0] == s and p[-1] == t
                        _dirs(p)


_check()


class _Board:
    """西洋棋盤著色的方格，列與行的編號寫在左側與上方。"""

    def __init__(self, s, x, y, h, w, u, heads=True, gray=True):
        self.s, self.x, self.y, self.h, self.w, self.u = s, x, y, h, w, u
        for i in range(h):
            for j in range(w):
                s.rect(x + j * u, y + i * u, u, u, fill=GRAY if gray and (i + j) % 2 else C.WHITE, stroke=C.LINE2, sw=1)
        if heads:
            for i in range(h):
                s.mono(x - 13, y + (i + .5) * u, i, fs=13, fill=C.MUTED)
            for j in range(w):
                s.mono(x + (j + .5) * u, y - 12, j, fs=13, fill=C.MUTED)

    def at(self, c):
        return self.x + (c[1] + .5) * self.u, self.y + (c[0] + .5) * self.u

    def end(self, c, name, style='on', r=None):
        """端點：圓圈與名稱。"""
        r = r or self.u * .34
        x, y = self.at(c)
        return self.s.cell(x - r, y - r, 2 * r, 2 * r, name, style, fs=17, rx=r)

    def zone(self, r, fill='none', stroke=C.V, sw=3, op=1, pad=0, dash=None):
        y, x, h, w = r
        return self.s.rect(self.x + x * self.u - pad, self.y + y * self.u - pad, w * self.u + 2 * pad, h * self.u + 2 * pad,
                           fill=fill, stroke=stroke, sw=sw, op=op, rx=4, dash=dash)

    def walk(self, cells, color=C.V, sw=3.4, head=9):
        """依序經過 cells 中心的折線，最後一段是箭頭。"""
        g = self.s.g(0, 0, op=1)
        p = [self.at(c) for c in cells]
        if len(p) > 2:
            g.path('M' + ' L'.join(f'{a} {b}' for a, b in p[:-1]), stroke=color, sw=sw, join='round')
        (x1, y1), (x2, y2) = p[-2], p[-1]
        g.arrow(x1, y1, x2, y2, stroke=color, sw=sw, head=head)
        return g

    def hop(self, a, b, color=C.O, sw=3.2, k=.3):
        """跨越切線的一步，箭頭兩端縮在格子內。"""
        (x1, y1), (x2, y2) = self.at(a), self.at(b)
        dx, dy = (x2 - x1) * k, (y2 - y1) * k
        return self.s.arrow(x1 + dx, y1 + dy, x2 - dx, y2 - dy, stroke=color, sw=sw, head=8, op=1)


def color():
    s = Scene('西洋棋盤著色：4×7 共 28 格，路徑第 1 格是白色、第 28 格是灰色；3×5 共 15 格，白色 8 格、灰色 7 格，路徑兩端都是白色')
    p = _cells(S0, SAMPLE)
    q = _solve((0, 0, 3, 5), (0, 0), (0, 2), [])
    assert _full(q, 3, 5) and all((a + b + k) % 2 == 0 for k, (a, b) in enumerate(q))
    assert sum((i + j) % 2 == 0 for i in range(3) for j in range(5)) == 8
    for path, h, w, x, u, title in ((p, 4, 7, 26, 46, '4 × 7 = 28 格，偶數'), (q, 3, 5, 430, 46, '3 × 5 = 15 格，奇數')):
        b = _Board(s, x, 44, h, w, u)
        s.label(x + w * u / 2, 6, title, fs=16, fw=700, fill=C.INK3)
        for k, c in enumerate(path, 1):
            cx, cy = b.at(c)
            if k in (1, len(path)):
                s.cell(cx - 17, cy - 17, 34, 34, k, 'on', fs=16, rx=17)
            else:
                s.mono(cx, cy, k, fs=16, fill=C.INK3)
        s.label(x + w * u / 2, 44 + 4 * u + 24, '兩端一白一灰' if h == 4 else '白 8 格、灰 7 格，兩端都是白色', fs=15, fill=C.V, fw=700)
    return s


def narrow():
    s = Scene('1×5 由中間格出發，走進右段後走不到左段；2×5 兩端同在中間的一行，走進左側後走不到右側；2×2 兩端在最左邊一行，路徑 RDL 合法')
    u = 40
    b = _Board(s, 16, 64, 1, 5, u, heads=False, gray=False)
    s.label(16 + 2.5 * u, 8, '一列：起點在中間', fs=16, fw=700, fill=C.INK3)
    b.zone((0, 0, 1, 2), fill=C.RL, stroke=C.R, sw=2)
    b.walk([(0, 2), (0, 3), (0, 4)])
    b.end((0, 2), 's')
    s.label(16 + u, 64 + u + 20, '走不到', fs=15, fill=C.R, fw=700)
    b = _Board(s, 262, 44, 2, 5, u, heads=False, gray=False)
    s.label(262 + 2.5 * u, 8, '兩列：兩端同在中間的一行', fs=16, fw=700, fill=C.INK3)
    b.zone((0, 3, 2, 2), fill=C.RL, stroke=C.R, sw=2)
    b.walk([(0, 2), (0, 1), (0, 0), (1, 0), (1, 1), (1, 2)])
    b.end((0, 2), 's')
    b.end((1, 2), 't', 'wall')
    s.label(262 + 4 * u, 44 + 2 * u + 20, '走不到', fs=15, fill=C.R, fw=700)
    x3 = 556
    b = _Board(s, x3, 44, 2, 2, u, heads=False, gray=False)
    s.label(x3 + u, 8, '兩端在最旁邊的一行', fs=16, fw=700, fill=C.INK3)
    b.walk([(0, 0), (0, 1), (1, 1), (1, 0)], color=C.G)
    b.end((0, 0), 's')
    b.end((1, 0), 't', 'wall')
    s.label(x3 + u, 44 + 2 * u + 20, 'RDL', fs=16, fill=C.G, fw=700, mono=True)
    return s


def _three(aria, p, q):
    """3×6 的方格、切線、三條跨越的邊與右側的說明。"""
    s = Scene(aria)
    u = 56
    b = _Board(s, 30, 30, 3, 6, u)
    c = p[1]
    X = 30 + (c + 1) * u
    line = s.line(X, 14, X, 30 + 3 * u + 14, stroke=C.O, sw=2.8, dash='8 5', op=1)
    left = b.zone((0, 0, 3, c + 1), fill=C.VL, stroke=C.V, sw=2.6, op=0).set(op=0)
    hops = [s.line(X - u * .22, 30 + (i + .5) * u, X + u * .22, 30 + (i + .5) * u, stroke=C.O, sw=3.4, op=1) for i in range(3)]
    tx = 30 + 6 * u + 34
    head = s.label(tx, 46, '', fs=17, fw=700, fill=C.V, anchor='start')
    ls = [s.label(tx, 82 + k * 28, '', fs=15, fill=C.INK3, anchor='start') for k in range(4)]

    def note(a, *rest, col=C.V):
        head.set(text=a, fill=col)
        for k, q_ in enumerate(ls):
            q_.set(text=rest[k] if k < len(rest) else '')
    return s, b, line, hops, note


def middle():
    p, q = (1, 2), (0, 4)
    assert not _ok(3, 6, *p, *q) and (p[0] + p[1]) % 2 == 1 and (q[0] + q[1]) % 2 == 0
    s, b, line, hops, note = _three('3×6 方格，p 在中間列第 2 行、q 在右邊：在 p 的右邊切開，跨越 1 次或 3 次都與左側的格數矛盾', p, q)
    tint = b.zone((0, 0, 3, 3), fill=C.VM, stroke=C.V, sw=2.6, op=1).set(op=0)
    pe, qe = b.end(p, 'p', 'on'), b.end(q, 'q', 'wall')
    nums = [s.label(30 + 3 * b.u + 20, 30 + (i + .5) * b.u - 14, '', fs=15, fill=C.O, fw=700, mono=True) for i in range(3)]
    marks = [b.end((0, 2), '起', 'warm', 15), b.end((2, 2), '終', 'warm', 15)]
    for m in marks:
        m.hide()
    note('在 p 的右邊切開', '左側 3 × 3 = 9 格', '只有 3 條邊通往右側', '跨越奇數次：1 次或 3 次')
    s.step('白色是顏色 0，灰色是顏色 1，p 是灰色的一端。路徑由左側的 p 走到右側的 q，跨越切線的次數是奇數，只能是 1 次或 3 次。')
    note('跨越 1 次', '從 p 一次走完左側 9 格', '9 是奇數，兩端都要是白色', 'p 是灰色，矛盾', col=C.R)
    tint.set(op=.32)
    pe.style('badfill')
    s.step('只跨越 1 次時，要從 p 開始走完左側 9 格才能離開。格數是奇數的路徑，兩端都必須是白色，但 p 是灰色，不可能。')
    tint.set(op=0)
    pe.style('on')
    nums[1].set(text='1')
    note('跨越 3 次', '三條邊各用一次', '包含 p 右邊那一條', '第一步就離開左側')
    s.step('跨越 3 次時，三條邊都會用到，包含 p 右邊那一條。p 是路徑的第一格，只連接一個鄰居，所以第一步就跨到右側，左側還剩 8 格。')
    nums[0].set(text='2')
    nums[2].set(text='3')
    for m in marks:
        m.show()
    note('跨越 3 次', '回到左側後，要走完其餘 8 格', '起點與終點都是白色', '格數要是奇數，8 是偶數，矛盾', col=C.R)
    s.step('其餘 8 格要在回到左側之後一次走完，起點與終點是第 2 行的另外兩格。兩格都是白色，格數必須是奇數，但 8 是偶數，不可能。')
    return s


def side():
    p, q = (0, 1), (0, 4)
    assert not _ok(3, 6, *p, *q) and _ok(3, 6, *p, 0, 2)
    s, b, line, hops, note = _three('3×6 方格，p 在最上列第 1 行、q 在更右邊：跨越 3 次矛盾，跨越 1 次時一定由中間列進入右側，又變成 p 在中間列的情況', p, q)
    tint = b.zone((0, 0, 3, 2), fill=C.VM, stroke=C.V, sw=2.6, op=1).set(op=0)
    tint2 = b.zone((0, 2, 3, 4), fill='none', stroke=C.T, sw=3.4, op=1).set(op=0)
    good = [(0, 1), (0, 0), (1, 0), (2, 0), (2, 1), (1, 1)]
    w1 = b.walk(good).hide()
    whole = _solve((0, 0, 3, 6), p, (0, 2), [])
    assert _full(whole, 3, 6) and whole[:6] == good and whole[6] == (1, 2)
    w2 = b.walk(whole, color=C.G).hide()
    pe, qe = b.end(p, 'p', 'on'), b.end(q, 'q', 'wall')
    marks = [b.end((1, 1), '起', 'warm', 15), b.end((2, 1), '終', 'warm', 15)]
    for m in marks:
        m.hide()
    ent = b.end((1, 2), 'p\u2032', 'tealfill')
    ent.hide()
    note('在 p 的右邊切開', '左側 3 × 2 = 6 格', '跨越 1 次或 3 次')
    s.step('p = (0, 1) 是灰色的一端，在最上列；q = (0, 4) 在右邊。同樣在 p 的右邊切開，左側有 6 格。')
    for m in marks:
        m.show()
    note('跨越 3 次', '第一步就由 p 離開左側', '其餘 5 格的兩端一白一灰', '格數要是偶數，5 是奇數，矛盾', col=C.R)
    s.step('跨越 3 次時，同理第一步就由 p 離開左側。其餘 5 格由第 1 行的另外兩格當起點與終點，兩格一白一灰，格數必須是偶數，不可能。')
    for m in marks:
        m.hide()
    tint.set(op=.32)
    w1.show()
    note('跨越 1 次', '走完左側 6 格，偶數', 'p 是灰色，離開的格子是白色', '第 1 行只有中間格是白色')
    s.step('所以只跨越 1 次。左側 6 格是偶數，離開的格子與 p 不同色，是白色。第 1 行只有中間格是白色，路徑一定由中間列離開。')
    tint.set(op=0)
    tint2.set(op=1)
    hops[0].hide()
    hops[2].hide()
    ent.show()
    note('進入右側的 p′ = (1, 2)', '灰色，而且在中間列', '青框仍是三列、偶數行', '就是前一個動畫的情況', col=C.T)
    s.step('路徑由中間列進入右側的 (1, 2)，稱為 p′。青框是三列、偶數行的方格，p′ 是灰色又在中間列，套用前一個動畫的結論，q 不能在 p′ 的右邊。')
    tint2.set(op=0)
    line.hide()
    hops[1].hide()
    w1.hide()
    ent.hide()
    qe.move(*[v - b.u * .34 for v in b.at((0, 2))])
    w2.show()
    note('q 只能在下一行', '例如 q = (0, 2)', '這時確實有解', col=C.G)
    s.step('因此 q 只能與 p′ 在同一行，也就是 p 的下一行。例如 q = (0, 2) 時確實有解，綠線是其中一條路徑。')
    return s


def split():
    log = []
    path = _solve((0, 0, 4, 7), S0, T0, log)
    assert [e[1] for e in log if e[0] == 0] == ['cut'] and log[0][3:] == ((0, 0, 2, 7), (2, 0, 2, 7), (1, 0), (2, 0))
    s = Scene('範例 4×7：以水平切線切成上下兩塊，上半塊再切三次，下半塊以同樣的方式遞迴，最後接成一條經過 28 格的路徑')
    b = _Board(s, 30, 30, 4, 7, 54)
    tx = 30 + 7 * 54 + 32
    head = s.label(tx, 44, '', fs=17, fw=700, fill=C.V, anchor='start')
    ls = [s.label(tx, 80 + k * 28, '', fs=15, fill=C.INK3, anchor='start') for k in range(4)]

    def note(a, *rest, col=C.V):
        head.set(text=a, fill=col)
        for k, q in enumerate(ls):
            q.set(text=rest[k] if k < len(rest) else '')

    n_up = 14
    up, low = path[:n_up], path[n_up:]
    assert all(c[0] < 2 for c in up) and all(c[0] >= 2 for c in low)
    wu, wl = b.walk(up).hide(), b.walk(low).hide()
    full = b.walk(path, color=C.G).hide()
    row = b.zone((0, 0, 1, 7), fill=C.RL, stroke=C.R, sw=2.6).set(op=0)
    zs = [b.zone(r, stroke=col, sw=3.4, pad=-3) for r, col in (((0, 0, 2, 7), C.V), ((2, 0, 2, 7), C.T))]
    for z in zs:
        z.set(op=0)
    cur = b.zone((0, 1, 2, 6), stroke=C.V, sw=3.4, pad=-3)
    cur.set(op=0)
    hops = [b.hop(e[5], e[6]) for e in log[:4]]
    assert [(e[5], e[6]) for e in log[:4]] == [((1, 0), (2, 0)), ((0, 1), (0, 0)), ((1, 2), (1, 1)), ((0, 6), (1, 6))]
    for h in hops:
        h.hide()
    es, et = b.end(S0, 's', 'on'), b.end(T0, 't', 'wall')
    note('s = (0, 2)、t = (2, 5)', '28 格是偶數', 's 白色、t 灰色，不同色', '符合所有條件，有解')
    s.step('範例最後一筆換成從 0 開始的座標，由 s = (0, 2) 走到 t = (2, 5)。所有條件都符合，所以有解，接下來找出切法。')
    row.set(op=.6)
    note('切在第 0 列下方？', '上面一塊只有一列', 's 不在頭尾，無解', '換下一條切線', col=C.R)
    s.step('先試水平切線，由上往下。切在第 0 列下方時，上面一塊只有一列，s 不在頭尾，`okIn` 回報無解，換下一條。')
    row.set(op=0)
    for z in zs:
        z.set(op=1)
    hops[0].show()
    note('切在第 1 列下方', '跨越的一步 (1, 0) → (2, 0)', '上塊：s 到 (1, 0) 有解', '下塊：(2, 0) 到 t 有解')
    s.step('切在第 1 列下方，分成兩塊 2×7。由左往右枚舉跨越的一步，第一個 (1, 0) → (2, 0) 就讓上下兩塊都有解，採用這個切法。')
    zs[1].set(op=.25)
    zs[0].set(op=.25)
    cur.set(op=1)
    hops[1].show()
    note('遞迴處理上面一塊', '由 s 走到 (1, 0)', '切在第 0 行右方', '跨越 (0, 1) → (0, 0)')
    s.step('上面一塊要由 s 走到 (1, 0)。水平切線不可行，改用垂直切線，切在第 0 行的右方，先走完紫框，再跨到 (0, 0)。')
    cur.set(x=b.x + 2 * b.u + 3, width=5 * b.u - 6)
    hops[2].show()
    s.phase(700)
    hops[3].show()
    note('紫框再切兩次', '切在第 1 行右方', '再切成上下兩列', '每一列由一頭走到另一頭')
    s.step('上一步的 2×6 紫框再切一次，跨越 (1, 2) → (1, 1)，剩下現在的 2×5 紫框。它再切成上下兩列，由 s 往右走到底，往下一格，再往左走回來。')
    cur.set(op=0)
    for h in hops[1:]:
        h.hide()
    wu.show()
    zs[1].set(op=1)
    note('上面一塊完成', '14 格接成一條路徑', '接著處理下面一塊', col=C.V)
    s.step('把每一塊的路徑依序接起來，上面 14 格就完成了，終點恰好是 (1, 0)。下面一塊以相同的方式遞迴。')
    for z in zs:
        z.set(op=0)
    wu.hide()
    hops[0].hide()
    full.show()
    es.style('okfill')
    et.style('okfill')
    note('28 格全部接起來', *[OUT[k:k + 9] for k in range(0, 27, 9)], col=C.G)
    s.step('兩塊接起來，就是經過 28 格的路徑。每走一步換成一個方向字母，共 27 個字母，與範例輸出不同，但同樣合法。')
    return s


def strip():
    log = []
    path = _solve((0, 0, 4, 5), (0, 2), (1, 2), log)
    _, kind, _, st, rest, u, v, inner, j = log[0]
    assert kind == 'strip' and st == (0, 0, 4, 2) and rest == (0, 2, 4, 3) and (inner[j], inner[j + 1]) == ((3, 2), (2, 2)) and (u, v) == ((3, 1), (2, 1))
    assert _full(path, 4, 5) and _full([(y, x - 2) for y, x in inner], 4, 3)
    s = Scene('4×5 方格由 (0, 2) 走到 (1, 2)：切線都不可行，剝下左邊兩行，先求右側 4×3 的路徑，再把 (3, 2) 到 (2, 2) 的一步改成繞進邊條走完 8 格')
    b = _Board(s, 30, 30, 4, 5, 56)
    tx = 30 + 5 * 56 + 40
    head = s.label(tx, 44, '', fs=17, fw=700, fill=C.V, anchor='start')
    ls = [s.label(tx, 80 + k * 28, '', fs=15, fill=C.INK3, anchor='start') for k in range(4)]

    def note(a, *rest_, col=C.V):
        head.set(text=a, fill=col)
        for k, q in enumerate(ls):
            q.set(text=rest_[k] if k < len(rest_) else '')

    row = b.zone((0, 0, 1, 5), fill=C.RL, stroke=C.R, sw=2.6).set(op=.6)
    sz = b.zone(st, fill=C.TL, stroke=C.T, sw=3).set(op=0)
    w0 = b.walk(inner).hide()
    a1, a2 = b.walk(inner[:j + 1]), b.walk(inner[j + 1:])
    a1.hide()
    a2.hide()
    hot = b.hop(inner[j], inner[j + 1], k=0).hide()
    det = b.walk(path[j:j + 10], color=C.O).hide()
    assert path[j] == (3, 2) and path[j + 9] == (2, 2) and path[j + 1] == u and path[j + 8] == v
    es, et = b.end((0, 2), 's', 'on'), b.end((1, 2), 't', 'wall')
    note('切成兩塊不可行', '能分開 s 與 t 的切線只有', '第 0 列下方這一條', '上塊只有一列，s 不在頭尾', col=C.R)
    s.step('s = (0, 2)、t = (1, 2) 上下相鄰。能把兩者分開的切線只有一條，切出的第 0 列又不符合只有一列的條件，所以無法切成兩塊。')
    row.set(op=0)
    sz.set(op=.75)
    note('剝下左邊兩行', '邊條 4 × 2 = 8 格，不含 s 與 t', '剩下的 4×3 由 s 到 t 有解', col=C.T)
    s.step('改成從左邊剝下寬 2 的邊條，也就是青色的 8 格。邊條不含 s 與 t，剩下的 4×3 仍然有解。')
    w0.show()
    note('先求剩下部分的路徑', '4 × 3 = 12 格')
    s.step('先遞迴求出剩下部分的路徑，由 s 走過 12 格到 t。')
    w0.hide()
    a1.show()
    a2.show()
    hot.show()
    note('找一步沿著邊條走', '(3, 2) → (2, 2)', '兩格都緊貼邊條', '左邊的鄰居 (3, 1)、(2, 1) 也相鄰', col=C.O)
    s.step('在這條路徑上找一步，前後兩格都緊貼邊條，例如橙色的 (3, 2) → (2, 2)。它們在邊條中的鄰居 (3, 1) 與 (2, 1) 也相鄰。')
    hot.hide()
    det.show()
    note('繞進邊條再回來', '(3, 2) → (3, 1)', '走完邊條的 8 格', '(2, 1) → (2, 2)', col=C.O)
    s.step('把這一步改成繞進邊條：從 (3, 2) 走到 (3, 1)，走完 8 格，再由 (2, 1) 回到 (2, 2)。其餘的路徑不變，20 格都恰好經過一次。')
    return s


def along():
    s = Scene('緊貼邊條的格子不是端點時，路徑上的兩個鄰居取自上、下、右三個方向，只有一個不在同一行，所以至少有一步沿著邊條')
    u = 46
    for k, (dirs, title) in enumerate(((((-1, 0), (1, 0)), '上與下'), (((-1, 0), (0, 1)), '上與右'), (((1, 0), (0, 1)), '下與右'))):
        x, y = 44 + k * 250, 40
        s.label(x + 1.5 * u, 10, title, fs=16, fw=700, fill=C.INK3)
        for i in range(3):
            for j in range(3):
                s.rect(x + j * u, y + i * u, u, u, fill=C.TL if j == 0 else C.WHITE, stroke=C.T if j == 0 else C.LINE2, sw=1.2)
        cx, cy = x + 1.5 * u, y + 1.5 * u
        for dy, dx in dirs:
            col, sw = (C.O, 4.6) if dy else (C.V, 3.4)
            s.line(cx, cy, cx + dx * u, cy + dy * u, stroke=col, sw=sw)
            s.circle(cx + dx * u, cy + dy * u, 6, fill=col, stroke=C.WHITE, sw=1.4)
        s.circle(cx, cy, 12, fill=C.V, stroke=C.WHITE, sw=1.6)
        s.label(x + .5 * u, y + 3 * u + 16, '邊條', fs=14, fill=C.T, fw=700)
    return s
