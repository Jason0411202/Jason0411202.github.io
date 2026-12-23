from viz import *

X = [3, 7, 2, 9, 2]
N = len(X)
OUT = [(3, 2, 5), (4, 1, 5), (2, 4, 4), (1, 1, 3), (2, 4, 4)]
L = 4            # 範例的數都小於 16，只畫 4 個位元
ALL = 15         # 4 個位元全是 1
W, H, GX, GY = 88, 58, 32, 32  # 遮罩格的大小與間距


def _bin(v):
    return f'{v:04b}'


def _sos(up):
    """AC 程式的 SOS DP。up=False 求子遮罩個數，up=True 求超遮罩個數，傳回一開始與每一輪之後的陣列。"""
    f = [X.count(m) for m in range(16)]
    out = [list(f)]
    for b in range(L):
        for m in range(16):
            if up and not m >> b & 1:
                f[m] += f[m | 1 << b]
            if not up and m >> b & 1:
                f[m] += f[m ^ 1 << b]
        out.append(list(f))
    for m in range(16):  # 與直接計數的結果核對
        assert f[m] == sum((m & v == m) if up else (m | v == m) for v in X)
    return out


class _Board:
    """4 × 4 的遮罩格，列是高兩位、行是低兩位。每格左上是二進位，右上是十進位，下方是目前的值。"""

    def __init__(self, s, x, y, vals):
        self.s, self.v, self.bit = s, list(vals), None
        self.c, self.b, self.d, self.u = {}, {}, {}, {}
        for m in range(16):
            c = s.cell(x + (m & 3) * (W + GX), y + (m >> 2) * (H + GY), W, H, vals[m], 'plain', 21)
            c.t.set(y=39)
            self.b[m] = [c.g.mono(43 - b * 10, 14, m >> b & 1, fs=15, fill=C.MUTED, fw=600) for b in range(L)]
            self.d[m] = c.g.mono(W - 8, 14, m, fs=13, fill=C.MUTED, anchor='end')
            self.u[m] = c.g.line(39, 23, 47, 23, stroke=C.V, sw=2, cap='round').hide()
            self.c[m] = c
            self.look(m)

    def look(self, m, style='plain'):
        """換格子的樣式，連同二進位的顏色；目前處理的位元用紫色。"""
        c, dark = self.c[m], style == 'on'
        c.style(style)
        if style == 'plain' and not self.v[m]:
            c.t.set(fill=C.FAINT)
        for b, n in enumerate(self.b[m]):
            n.set(fill=(C.WHITE if b == self.bit else C.VM) if dark else C.V if b == self.bit else C.MUTED)
        self.d[m].set(fill=C.VM if dark else C.MUTED)
        self.u[m].set(stroke=C.WHITE if dark else C.V)

    def rest(self, bit=None):
        self.bit = bit
        for m in range(16):
            self.look(m)
            if bit is None:
                self.u[m].hide()
            else:
                self.u[m].set(x1=39 - bit * 10, x2=47 - bit * 10).show()

    def put(self, m, v):
        self.v[m] = v
        self.c[m].text(v)

    def link(self, a, b, v):
        """由 a 到 b 的箭頭（兩格只差一個位元），v 不是 0 時是橙色並標出加上的數。"""
        p, q = self.c[a], self.c[b]
        dr, dc = (b >> 2) - (a >> 2), (b & 3) - (a & 3)
        k = 1 if dr + dc > 0 else -1
        col, sw = (C.O, 2.4) if v else (C.LINE2, 1.5)
        if abs(dc) == 1:
            e = (p.cx + k * (W / 2 + 4), p.cy, q.cx - k * (W / 2 + 5), q.cy, 0)
            t = ((e[0] + e[2]) / 2, p.cy - 13)
        elif abs(dc) == 2:
            e = (p.cx + k * 16, p.y - 4, q.cx - k * 16, q.y - 4, k * 46)
            t = ((e[0] + e[2]) / 2, p.y - 15)
        elif abs(dr) == 1:
            e = (p.cx, p.cy + k * (H / 2 + 4), q.cx, q.cy - k * (H / 2 + 5), 0)
            t = (p.cx + 16, (e[1] + e[3]) / 2)
        else:
            e = (p.x + W + 4, p.cy + k * 12, q.x + W + 4, q.cy - k * 12, k * 46)
            t = (p.x + W + 14, (e[1] + e[3]) / 2)
        out = [self.s.arrow(*e[:4], stroke=col, sw=sw, bend=e[4], head=7 if v else 6).hide()]
        if v:
            out.append(self.s.mono(*t, f'+{v}', fs=14, fill=C.O, fw=700).hide())
        return out


class _Panel:
    """右側的查詢結果：每列是串列的一個元素 x，三行是它的三個值。"""

    def __init__(self, s, x, y):
        self.x, self.v = [], [[], [], []]
        s.mono(x + 19, y, 'x', fs=16, fill=C.INK3, fw=600)
        for j, t in enumerate(('第一個', '第二個', '第三個')):
            s.label(x + 54 + j * 50 + 22, y, t, fs=14, fill=C.INK3)
        for i, v in enumerate(X):
            yy = y + 18 + i * 46
            self.x.append(s.cell(x, yy, 38, 38, v, 'plain', 18))
            for j in range(3):
                self.v[j].append(s.cell(x + 54 + j * 50, yy, 44, 38, '', 'ghost', 18))


def cond():
    s = Scene('三個條件的位元對照。x OR y = x：2 = 0010 的 1 都在 3 = 0011 的 1 上；x AND y = x：3 = 0011 的 1 都在 7 = 0111 的 1 上；x AND y = 0：2 = 0010 的 1 都在 9 的補數 6 = 0110 的 1 上')
    z, gap, lab, sep = 32, 11, 58, 22
    pw = lab + 4 * z + 3 * gap
    assert 3 | 2 == 3 and 3 & 7 == 3 and 9 & 2 == 0 and 9 ^ ALL == 6
    panels = [
        ('第一個值', 'x OR y = x', [('x = 3', 3, 'soft'), ('y = 2', 2, 'on'), ('OR', 3 | 2, 'ok')], (0, 1), 2, ('y 的 1 都在 x 的 1 上', 'y 是 x 的子遮罩')),
        ('第二個值', 'x AND y = x', [('x = 3', 3, 'on'), ('y = 7', 7, 'soft'), ('AND', 3 & 7, 'ok')], (0, 1), 3, ('x 的 1 都在 y 的 1 上', 'y 是 x 的超遮罩')),
        ('第三個值的反面', 'x AND y = 0', [('x = 9', 9, 'plain'), ('y = 2', 2, 'on'), ('補數 6', 9 ^ ALL, 'soft')], (1, 2), 2, ('y 的 1 都在補數的 1 上', 'y 是 x 的補數的子遮罩')),
    ]
    for q, (head, title, rows, pair, inner, notes) in enumerate(panels):
        x0 = 8 + q * (pw + sep)
        bx = lambda b: x0 + lab + (3 - b) * (z + gap)
        mid = (bx(3) + bx(0) + z) / 2
        s.label(mid, 10, head, fs=14, fill=C.MUTED)
        s.mono(mid, 34, title, fs=17, fw=700)
        for b in range(L):
            s.mono(bx(b) + z / 2, 62, b, fs=13, fill=C.MUTED)
        if q == 0:
            s.label(x0 + lab - 10, 62, '第幾位', fs=13, fill=C.MUTED, anchor='end')
        for i, (name, v, st) in enumerate(rows):
            y = 76 + i * (z + 10) + (12 if i == 2 and q < 2 else 0)
            zh = any(ord(ch) > 0x2e7f for ch in name)
            (s.label if zh else s.mono)(x0 + lab - 10, y + z / 2, name, fs=15, anchor='end', fw=600, fill=C.INK3)
            for b in range(L):
                s.cell(bx(b), y, z, z, v >> b & 1, st if v >> b & 1 else 'plain', 18)
        if q < 2:
            y = 76 + 2 * (z + 10) + 1
            s.line(bx(3) - 4, y, bx(0) + z + 4, y, stroke=C.LINE2)
        for b in range(L):  # 框住成對的 1
            if inner >> b & 1:
                y1, y2 = 76 + pair[0] * (z + 10), 76 + pair[1] * (z + 10) + z
                assert all(rows[i][1] >> b & 1 for i in pair)
                s.rect(bx(b) - 4, y1 - 4, z + 8, y2 - y1 + 8, fill='none', stroke=C.V, sw=2.2, rx=9)
        s.label(mid, 234, notes[0], fs=15, fill=C.V, fw=500)
        s.label(mid, 260, notes[1], fs=15, fw=700)
        if q:
            s.line(x0 - 7, 4, x0 - 7, 268, stroke=C.LINE, dash='4 5')
    return s


def answer():
    s = Scene('範例中 x = 3、7、2、9 的三個值各由哪些元素組成：紫色是符合條件的元素，綠色是個數，依序是 3 2 5、4 1 5、2 4 4、1 1 3')
    z, gap, x0, gw = 28, 3, 74, 210
    tests = [('第一個值', 'x 的子遮罩', lambda x, y: x | y == x), ('第二個值', 'x 的超遮罩', lambda x, y: x & y == x),
             ('第三個值', '與 x 有共同的 1', lambda x, y: x & y != 0)]
    for j, (name, note, _) in enumerate(tests):
        cx = x0 + j * gw + (5 * z + 4 * gap) / 2
        s.label(cx, 10, name, fs=15, fw=700)
        s.label(cx, 32, note, fs=14, fill=C.MUTED)
    for i, x in enumerate((3, 7, 2, 9)):
        y = 50 + i * 50
        s.mono(56, y + 7, f'x = {x}', fs=16, anchor='end', fw=600)
        s.mono(56, y + 27, _bin(x), fs=14, anchor='end', fill=C.MUTED)
        for j, (_, _, ok) in enumerate(tests):
            hit = [ok(x, v) for v in X]
            for q, v in enumerate(X):
                s.cell(x0 + j * gw + q * (z + gap), y, z, 34, v, 'soft' if hit[q] else 'dim', 16)
            assert sum(hit) == OUT[X.index(x)][j]
            s.cell(x0 + j * gw + 5 * (z + gap) + 5, y, 32, 34, sum(hit), 'ok', 18)
    return s


def _rounds(s, bd, title, up, steps, say, asserts):
    """四輪更新。每一輪先標出這個位元，再顯示箭頭與加上的數，最後換成新的值。"""
    links = []
    for b in range(L):
        lst = []
        for m in range(16):
            if bool(m >> b & 1) != up:  # m 是被更新的那一格
                o = m ^ 1 << b
                lst.append((m, o, steps[b][o], bd.link(o, m, steps[b][o])))
        links.append(lst)
    for b in range(L):
        title.set(f'第 {b} 輪，處理第 {b} 位')
        bd.rest(b)
        s.phase(520)
        for m, o, v, ns in links[b]:
            for n in ns:
                n.show()
            if v:
                bd.look(o, 'warm')
        s.phase(760)
        ex = say[b][0]
        for m, o, v, _ in links[b]:
            assert steps[b + 1][m] == steps[b][m] + v
            if v:
                bd.put(m, steps[b + 1][m])
                bd.look(m, 'on' if m == ex else 'soft')
        assert bd.v == steps[b + 1]
        for m, old, add, new in asserts[b]:
            assert (steps[b][m], steps[b][m ^ 1 << b], steps[b + 1][m]) == (old, add, new)
        s.step(say[b][1])
        for *_, ns in links[b]:
            for n in ns:
                n.hide()
    bd.rest()


def _query(s, bd, pn, col, items):
    """逐一查詢：items 是 (第幾個元素, 要查的遮罩, 這個值)。"""
    for i, m, v in items:
        assert OUT[i][col] == v
        pn.x[i].style('on')
        bd.look(m, 'on')
        s.phase(340)
        pn.v[col][i].text(v).style('ok')
        s.phase(380)
        pn.x[i].style('plain')
        bd.look(m, 'soft')


def sub():
    s = Scene('範例的 sub：每一輪讓某個位元是 1 的格子，加上只差這個位元、該位為 0 的格子。四輪之後查表，得到第一個值 3 4 2 1 2 與第三個值 5 5 4 3 4')
    steps = _sos(False)
    title = s.label(8, 12, '一開始：每個數出現的次數', fs=16, fill=C.V, anchor='start', fw=700)
    bd = _Board(s, 8, 62, steps[0])
    pn = _Panel(s, 520, 96)
    for v in set(X):
        bd.look(v, 'soft')
    s.step('每一格是一個遮罩：左上是二進位，右上是十進位，下方是 `sub` 的值。一開始存放每個數出現的次數：2 出現 2 次，3、7、9 各 1 次，其餘是 0。')
    _rounds(s, bd, title, False, steps, [
        (3, '紫色底線標出第 0 位。這一位是 1 的格子，加上左邊只差這一位的格子。橙色箭頭加上的數不是 0：0011 由 1 變成 1 + 2 = 3；灰色箭頭加上的是 0。'),
        (11, '第 1 位是 1 的格子，加上往左 2 格、只差這一位的格子。只有 1011 改變，加上 1001 的 1；0011 加上 0001 的 0，仍然是 3。'),
        (7, '第 2 位是 1 的格子，加上往上 1 格、只差這一位的格子。例如 0111 由 1 變成 1 + 3 = 4，這 4 個數是 7 與 3、2、2。'),
        (15, '第 3 位是 1 的格子，加上往上 2 格、只差這一位的格子。例如 1111 由 1 變成 1 + 4 = 5，正好是串列全部的 5 個數。'),
    ], [[(3, 1, 2, 3)], [(11, 0, 1, 1), (3, 3, 0, 3)], [(7, 1, 3, 4)], [(15, 1, 4, 5)]])
    f = steps[-1]
    title.set('查詢第一個值：sub[x]')
    _query(s, bd, pn, 0, [(i, x, f[x]) for i, x in enumerate(X)])
    s.step('四輪之後，每格就是串列中這個遮罩的子遮罩個數。第一個值直接查 `sub[x]`，由上往下是 3、4、2、1、2。')
    bd.rest()
    title.set('查詢第三個值：5 - sub[補數]')
    assert 9 ^ ALL == 6 and f[6] == 2
    bd.look(9, 'soft')
    pn.x[3].style('on')
    s.phase(620)
    bd.look(6, 'on')
    s.phase(520)
    pn.v[2][3].text(N - f[6]).style('ok')
    s.step('第三個值要查補數。以 9 為例，1001 的補數是 0110，`sub` 是 2，代表有 2 個數與 9 沒有共同的 1，所以第三個值是 5 - 2 = 3。')
    pn.x[3].style('plain')
    bd.rest()
    assert [(x ^ ALL, f[x ^ ALL]) for x in (3, 7, 2)] == [(12, 0), (8, 0), (13, 1)]
    _query(s, bd, pn, 2, [(i, x ^ ALL, N - f[x ^ ALL]) for i, x in enumerate(X) if x != 9])
    s.step('其餘的補數：3 是 1100，7 是 1000，`sub` 都是 0，第三個值都是 5；2 是 1101，`sub` 是 1，第三個值是 4。第二個值由下一個動畫求出。')
    return s


def sup():
    s = Scene('範例的 sup：與 sub 相同的格子，箭頭方向全部相反，讓某個位元是 0 的格子加上該位為 1 的格子。四輪之後查表，得到第二個值 2 1 4 1 4')
    steps = _sos(True)
    title = s.label(8, 12, '一開始：每個數出現的次數', fs=16, fill=C.V, anchor='start', fw=700)
    bd = _Board(s, 8, 62, steps[0])
    pn = _Panel(s, 520, 96)
    for i in range(N):
        for j in (0, 2):
            pn.v[j][i].text(OUT[i][j]).style('ok')
    for v in set(X):
        bd.look(v, 'soft')
    s.step('格子的排列相同，下方改成 `sup` 的值，一開始同樣是每個數出現的次數。右側已填入上一個動畫求出的第一個值與第三個值。')
    _rounds(s, bd, title, True, steps, [
        (2, '箭頭方向與 `sub` 相反。第 0 位是 0 的格子，加上右邊只差這一位的格子。例如 0010 由 2 變成 2 + 1 = 3。'),
        (0, '第 1 位是 0 的格子，加上往右 2 格、只差這一位的格子。例如 0000 由 0 變成 0 + 3 = 3。'),
        (2, '第 2 位是 0 的格子，加上往下 1 格、只差這一位的格子。例如 0010 由 3 變成 3 + 1 = 4，這 4 個數是 2、2、3、7。'),
        (0, '第 3 位是 0 的格子，加上往下 2 格、只差這一位的格子。例如 0000 由 4 變成 4 + 1 = 5，正好是串列全部的 5 個數。'),
    ], [[(2, 2, 1, 3)], [(0, 0, 3, 3)], [(2, 3, 1, 4)], [(0, 4, 1, 5)]])
    f = steps[-1]
    title.set('查詢第二個值：sup[x]')
    _query(s, bd, pn, 1, [(i, x, f[x]) for i, x in enumerate(X)])
    s.step('四輪之後，每格就是串列中這個遮罩的超遮罩個數。第二個值直接查 `sup[x]`，由上往下是 2、1、4、1、4，三個值都與範例的輸出相同。')
    return s


def spread():
    s = Scene('追蹤一個 2 = 0010 被算進哪些遮罩：一開始只在 0010，第 0 輪後多了 0011，第 1 輪不變，第 2 輪後共 4 格，第 3 輪後共 8 格，每格都只有一次')
    z, gap, x0, y0, sep = 25, 3, 32, 52, 24
    gw = 4 * z + 3 * gap
    has = [{2}]
    for b in range(L):
        cur = has[-1]
        new = {m | 1 << b for m in cur if not m >> b & 1}
        assert not new & cur  # 新的格子原本都沒有這個 2
        has.append(cur | new)
    assert has[-1] == {m for m in range(16) if m & 2 == 2} and [len(h) for h in has] == [1, 2, 2, 4, 8]
    note = ['只在 0010', '複製到右邊 1 格', '2 的第 1 位是 1', '複製到下方 1 格', '複製到下方 2 格']
    for q, h in enumerate(has):
        x = x0 + q * (gw + sep)
        s.label(x + gw / 2, 10, '一開始' if q == 0 else f'第 {q - 1} 輪後', fs=15, fw=700)
        for c in range(4):
            s.mono(x + c * (z + gap) + z / 2, 38, f'{c:02b}', fs=13, fill=C.MUTED)
            if q == 0:
                s.mono(x - 6, y0 + c * (z + gap) + z / 2, f'{c:02b}', fs=13, fill=C.MUTED, anchor='end')
        for m in range(16):
            st = 'plain' if m not in h else 'warm' if q and m not in has[q - 1] else 'soft'
            s.cell(x + (m & 3) * (z + gap), y0 + (m >> 2) * (z + gap), z, z, 1 if m in h else '', st, 16, 5)
        s.label(x + gw / 2, y0 + 4 * (z + gap) + 14, note[q], fs=13, fill=C.O if q in (1, 3, 4) else C.MUTED, fw=500)
        if q == 2:
            s.label(x + gw / 2, y0 + 4 * (z + gap) + 32, '沒有新增', fs=13, fill=C.MUTED, fw=500)
        if q:
            s.arrow(x - sep + 5, y0 + gw / 2, x - 5, y0 + gw / 2, stroke=C.LINE2, sw=1.6, head=6)
    return s
