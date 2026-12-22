from viz import *

N, ANS = 4, 16456                   # 範例


def _rot(n, i, j, t):
    """第 i 列第 j 行的格子順時針旋轉 90 度 t 次之後的位置，列與行都從 1 開始。"""
    for _ in range(t % 4):
        i, j = j, n + 1 - i
    return i, j


def _groups(n, t):
    """旋轉 90 × t 度時必須同色的格子。每一組由最先讀到的格子開始，依經過的順序排列。"""
    seen, out = set(), []
    for i in range(1, n + 1):
        for j in range(1, n + 1):
            g, c = [], (i, j)
            while c not in seen:
                seen.add(c)
                g.append(c)
                c = _rot(n, *c, t)
            if g:
                out.append(g)
    return out


for _n in range(1, 12):             # 三種角度的組數公式，n 為奇數與偶數都要成立
    _s = _n * _n
    assert [len(_groups(_n, t)) for t in range(4)] == [_s, (_s + 3) // 4, (_s + 1) // 2, (_s + 3) // 4]


def _names(n, t):
    """每一格所屬的組，以字母表示。"""
    return {c: chr(65 + q) for q, g in enumerate(_groups(n, t)) for c in g}


def _mini(s, x, y, black, S=7):
    """一種塗法的小圖，black 是塗黑的格子。"""
    g, w = s.g(x, y), N * S
    g.rect(-w / 2, -w / 2, w, w, fill=C.WHITE, stroke=C.LINE2, sw=1.2)
    for i, j in black:
        g.rect(-w / 2 + (j - 1) * S, -w / 2 + (i - 1) * S, S, S, fill=C.INK3, stroke='none')
    return g


class _Board:
    """n × n 的方格，cell[i, j] 是第 i 列第 j 行。poly() 是某一格繞著中心旋轉後的外框。"""

    def __init__(self, s, x, y, n, S=46, G=4, fs=19):
        self.n, self.x, self.y, self.S, self.P = n, x, y, S, S + G
        self.w = n * self.P - G
        self.cx, self.cy = x + self.w / 2, y + self.w / 2
        self.cell = {(i, j): s.cell(x + (j - 1) * self.P, y + (i - 1) * self.P, S, S, '', 'plain', fs, 5)
                     for i in range(1, n + 1) for j in range(1, n + 1)}

    def poly(self, i, j, deg, pad=0):
        dx, dy = (j - (self.n + 1) / 2) * self.P, (i - (self.n + 1) / 2) * self.P
        h, a = self.S / 2 - pad, math.radians(deg)
        pts = [(dx + u * h, dy + v * h) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        pts = [(self.cx + x * math.cos(a) - y * math.sin(a), self.cy + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
        return 'M' + ' L'.join(f'{num(x)} {num(y)}' for x, y in pts) + ' Z'

    def mid(self, c):
        return self.cell[c].cx, self.cell[c].cy


def run():
    s = Scene('範例 4 × 4 的方格：旋轉 0、90、180、270 度時，必須同色的格子分成 16、4、8、4 組，不變的塗法共 65824 種，除以 4 得到 16456')
    gs = [_groups(N, t) for t in range(4)]
    cnt = [2 ** len(g) for g in gs]
    assert cnt == [65536, 16, 256, 16] and sum(cnt) == 65824 == ANS * 4
    B = _Board(s, 26, 40, N)
    for k in range(1, N + 1):
        s.mono(B.cell[1, k].cx, B.y - 14, k, fs=14, fill=C.MUTED)
        s.mono(B.x - 12, B.cell[k, 1].cy, k, fs=14, fill=C.MUTED)
    s.label(B.x + B.w + 10, B.y - 14, '行', fs=14, fill=C.MUTED, anchor='start')
    s.label(B.x - 12, B.y + B.w + 14, '列', fs=14, fill=C.MUTED)
    # 沿著箭頭依序經過的位置
    way = [(1, 2)]
    for _ in range(3):
        way.append(_rot(N, *way[-1], 1))
    assert way == [(1, 2), (2, 4), (4, 3), (3, 1)] and set(way) == set(gs[1][1])

    def arrow(p, q, side=0, cut=14):
        """side 是往行進方向右側平移的距離，來回的兩個箭頭才不會重疊。"""
        (x1, y1), (x2, y2) = B.mid(p), B.mid(q)
        L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        ox, oy = -uy * side, ux * side
        return s.arrow(x1 + ux * cut + ox, y1 + uy * cut + oy, x2 - ux * cut + ox, y2 - uy * cut + oy, stroke=C.V, sw=2.4, head=9).hide()

    turn = {1: [arrow(way[k], way[(k + 1) % 4]) for k in range(4)],
            3: [arrow(way[(k + 1) % 4], way[k]) for k in range(4)],
            2: [arrow(way[0], way[2], 7, 8), arrow(way[2], way[0], 7, 8)]}
    fly = [s.path(B.poly(*c, 0), fill=C.V, stroke=C.WHITE, sw=1.5, join='round').hide() for c in gs[1][1]]
    # 右側：每一種旋轉一列
    X, WD, ROW, top = 262, 458, 54, 14
    masks = (['1000011000010100', '0110000011000001', '0001101000100011', '1100010000101000', '0010100101000110'],
             None, ['1100000000000011', '1000110000110001', '0100001001000010', '1110000000000111', '0001011001101000'], None)
    quarter = [gs[1][1], gs[1][0], gs[1][3], gs[1][0] + gs[1][3], gs[1][1] + gs[1][3]]
    show = [[[(i // N + 1, i % N + 1) for i, v in enumerate(m) if v == '1'] for m in ms] if ms else quarter for ms in masks]
    same = lambda cs, t: {_rot(N, *c, t) for c in cs} == set(cs)
    assert not any(same(c, 2) for c in show[0]) and all(same(c, 2) and not same(c, 1) for c in show[2])
    assert all(same(c, 1) and same(c, 3) for c in show[1])
    box, lab, minis, num_, cntl = [], [], [], [], []
    for t in range(4):
        y = top + t * ROW
        box.append(s.rect(X, y, WD, ROW - 8, fill=C.PAPER, stroke=C.PAPER3, sw=1.4, rx=8))
        lab.append(s.label(X + 12, y + 23, f'{90 * t} 度', fs=15, anchor='start', fw=600, fill=C.MUTED))
        minis.append([_mini(s, X + 78 + q * 35, y + 23, c).hide() for q, c in enumerate(show[t])] +
                     [s.label(X + 78 + 5 * 35 - 4, y + 23, '⋯', fs=20, fill=C.INK3).hide()])
        num_.append(s.label(X + 314, y + 23, f'{len(gs[t])} 組', fs=15, anchor='end', fw=600).hide())
        cntl.append(s.mono(X + WD - 12, y + 23, f'2{sup(len(gs[t]))} = {cnt[t]}', fs=16, anchor='end', fw=700).hide())
    total = s.label(X + WD - 206, top + 4 * ROW + 20, ' + '.join(map(str, cnt)) + f' = {sum(cnt)}', fs=16, anchor='end', fw=700).hide()
    ans = s.pill(X + WD - 95, top + 4 * ROW + 20, f'65824 / 4 = {ANS}', 'okfill', fs=16, w=190, h=36).hide()

    def focus(t):
        for q in range(4):
            on = q == t
            box[q].set(stroke=C.V if on else C.PAPER3, sw=2 if on else 1.4, fill=C.WHITE if on else C.PAPER)
            lab[q].set(fill=C.V if on else C.INK if q < t else C.MUTED)

    def clear():
        for c in B.cell.values():
            c.text('').style('plain')
        for a in sum(turn.values(), []):
            a.hide()
        for f in fly:
            f.hide()

    def letters(t, looks):
        for a in sum(turn.values(), []):
            a.hide()
        for q, g in enumerate(gs[t]):
            for k, c in enumerate(g):       # 沒有指定顏色時，每一組最先讀到的格子塗成紫色
                B.cell[c].text(chr(65 + q)).style(looks[q] if looks else 'plain' if k else 'soft')

    def result(t):
        for m in minis[t]:
            m.show()
        num_[t].show()
        cntl[t].show()

    def trace(t):
        """紫色格子跟著整個方格旋轉，每轉一次就在經過的位置留下顏色與箭頭。"""
        clear()
        f, deg = fly[0], {1: 90, 2: 180, 3: -90}[t]
        f.set(d=B.poly(1, 2, 0))
        s.phase(60)
        f.show()
        B.cell[1, 2].style('soft')
        s.phase(260)
        pos = (1, 2)
        parts = 6 if t == 2 else 3
        for k in range(2 if t == 2 else 4):
            for q in range(1, parts + 1):
                f.set(d=B.poly(1, 2, deg * k + deg * q / parts))
                s.phase(150)
            pos = _rot(N, *pos, t)
            B.cell[pos].style('soft')
            turn[t][k if t != 3 else (3 - k) % 4].show()
            s.phase(240)
        assert pos == (1, 2)
        f.hide()

    four = ('soft', 'teal', 'warm', 'black')
    s.step('範例 n = 4 的方格有 16 格，每格塗黑色或白色。右邊要算出旋轉 0 度、90 度、180 度、270 度時，各有幾種塗法保持不變。')
    focus(0)
    letters(0, ())
    result(0)
    s.step('旋轉 0 度，每一格都留在原位。16 格各自成為一組，標為 A 到 P，每組有黑白 2 種選擇，共有 2^16 = 65536 種塗法不變，右邊畫出其中 5 種。')
    focus(1)
    trace(1)
    s.step('順時針旋轉 90 度，第 1 列第 2 行的格子轉到第 2 列第 4 行。連續旋轉四次，依序經過四個紫色位置後回到原位，這四格必須同色。')
    letters(1, four)
    result(1)
    s.step('其他格子也一樣，每 4 格一組，16 格分成 A、B、C、D 四組。每組有黑白 2 種選擇，共有 2^4 = 16 種塗法不變。')
    clear()
    black = set(gs[1][1])
    for f, c in zip(fly, gs[1][1]):
        f.set(d=B.poly(*c, 0), fill=C.INK3)
        f.show()
    s.phase(500)
    for q in range(1, 5):
        for f, c in zip(fly, gs[1][1]):
            f.set(d=B.poly(*c, 90 * q / 4))
        s.phase(220)
    assert {_rot(N, *c, 1) for c in black} == black
    s.step('例如 B 組塗黑色，其他三組塗白色。整個方格旋轉 90 度之後，每一格的顏色都與原本相同，這就是其中一種不變的塗法。')
    for f in fly:
        f.hide()
    fly[0].set(fill=C.V)
    focus(2)
    trace(2)
    s.step('旋轉 180 度，第 1 列第 2 行的格子轉到第 4 列第 3 行，再旋轉一次就回到原位，所以這兩格必須同色。')
    letters(2, ())
    result(2)
    s.step('其他格子也兩兩一組，16 格分成 A 到 H 共 8 組，每個紫色格子代表一組。每組有黑白 2 種選擇，共有 2^8 = 256 種塗法不變。')
    focus(3)
    trace(3)
    s.phase(300)
    letters(3, four)
    result(3)
    s.step('旋轉 270 度等於反方向旋轉 90 度，格子以相反的順序經過同樣的四個位置。分組與旋轉 90 度相同，也有 2^4 = 16 種塗法不變。')
    focus(4)
    for c in B.cell.values():
        c.style('dim')
    for c in cntl:
        c.set(fill=C.G)
    total.show()
    ans.show()
    s.step('四種旋轉的不變塗法數加總為 65824，除以旋轉的種數 4，得到 16456，與範例的輸出相同。')
    return s


def _panel(s, x, n, t, region, foot):
    """以字母標出每一組。region 是每一組各取一格的範圍，塗成紫色，正中央自成一組時塗成青色。"""
    B, name = _Board(s, x, 34, n, S=38, G=8, fs=17), _names(n, t)
    mid = ((n + 1) // 2,) * 2 if n % 2 else None
    s.label(B.cx, 10, f'n = {n}', fs=17, fw=700)
    for c, cell in B.cell.items():
        cell.text(name[c]).style('teal' if c == mid else 'soft' if c in region else 'plain')
    assert len({name[c] for c in region}) == len(region) and len(region) + bool(mid) == len(_groups(n, t))
    s.label(B.cx, 34 + B.w + 26, foot, fs=17, fw=700, fill=C.G)
    return B


def half():
    s = Scene('旋轉 180 度的分組：n 是 4 時 16 格兩兩一組，共 8 組；n 是 5 時正中央自成一組，其餘 24 格兩兩一組，共 13 組')
    for x, n in ((60, 4), (380, 5)):
        sq = n * n
        order = [(i, j) for i in range(1, n + 1) for j in range(1, n + 1)]
        # 旋轉 180 度把順序完全反過來：第 k 格轉到第 s + 1 − k 格
        assert all(_rot(n, *c, 2) == order[sq - 1 - k] for k, c in enumerate(order))
        foot = f'{sq} / 2 = {sq // 2} 組' if n % 2 == 0 else f'{sq - 1} / 2 + 1 = {(sq + 1) // 2} 組'
        _panel(s, x, n, 2, order[:sq // 2], foot)
    return s


def quarter():
    s = Scene('旋轉 90 度的分組：n 是 4 時分成四塊 2 × 2 的區域，共 4 組；n 是 5 時分成四塊 2 × 3 的區域加上正中央，共 7 組')
    for x, n in ((60, 4), (380, 5)):
        a, b = n // 2, (n + 1) // 2         # 紫色區域有 a 列、b 行
        region = [(i, j) for i in range(1, a + 1) for j in range(1, b + 1)]
        parts = [[_rot(n, *c, t) for c in region] for t in range(4)]
        assert len(set(sum(parts, []))) == 4 * a * b == n * n - n % 2
        foot = f'{n * n} / 4 = {a * b} 組' if n % 2 == 0 else f'{n * n - 1} / 4 + 1 = {a * b + 1} 組'
        B = _panel(s, x, n, 1, region, foot)
        for t, part in reversed(list(enumerate(parts))):
            (i1, j1), (i2, j2) = min(part), max(part)
            x1, y1 = B.cell[i1, j1].x, B.cell[i1, j1].y
            s.rect(x1 - 2.4, y1 - 2.4, (j2 - j1) * B.P + B.S + 4.8, (i2 - i1) * B.P + B.S + 4.8, fill='none', stroke=C.V if t == 0 else C.INK3, sw=2.4, rx=8)
    return s
