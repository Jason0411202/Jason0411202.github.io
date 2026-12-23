from viz import *

A = [3, 1, 3, 4]
N = len(A)
L = 3            # 範例的數都不超過 4，只畫 3 個位元
OUT = [7, 4, 0, 3, 1]
X0, CW, CG, CH = 104, 56, 14, 40  # 第一格的左緣、格寬、格距、格高


def _bin(v):
    return f'{v:03b}'


def _subsets():
    """每個非空子集合（以選取的位置表示）與它的 AND。"""
    out = []
    for s in range(1, 1 << N):
        pick = [i for i in range(N) if s >> i & 1]
        v = A[pick[0]]
        for i in pick:
            v &= A[i]
        out.append((pick, v))
    return out


EXACT = [sum(v == m for _, v in _subsets()) for m in range(8)]
assert EXACT == OUT + [0, 0, 0]


def _add():
    """AC 程式的第一段：f 一開始與每一輪之後的內容，最後得到超遮罩的個數 c。"""
    f = [A.count(m) for m in range(8)]
    out = [list(f)]
    for b in range(L):
        for m in range(8):
            if not m >> b & 1:
                f[m] += f[m | 1 << b]
        out.append(list(f))
    assert f == [sum(v & m == m for v in A) for m in range(8)]
    return out


def _sub():
    """AC 程式的第二段：g = 2^c - 1 與每一輪相減之後的內容，最後是 AND 恰好等於 mask 的子集合數。"""
    g = [2 ** c - 1 for c in _add()[-1]]
    assert g == [sum(v & m == m for _, v in _subsets()) for m in range(8)]
    out = [list(g)]
    for b in range(L):
        for m in range(8):
            if not m >> b & 1:
                g[m] -= g[m | 1 << b]
        out.append(list(g))
    assert g == EXACT
    return out


def _power(s, x, y, fs=15, fill=C.MUTED):
    """靠右對齊的 2^c - 1，c 畫成上標。"""
    s.mono(x, y, ' - 1', fs=fs, fill=fill, anchor='end', fw=600)
    s.mono(x - fs * 2.02, y - fs * 0.36, 'c', fs=13, fill=fill, anchor='end', fw=600)
    s.mono(x - fs * 2.02 - 8, y, '2', fs=fs, fill=fill, anchor='end', fw=600)


class _Rounds:
    """上方是 8 個遮罩，每一列是一輪之後的陣列。"""

    def __init__(self, s, names, ys):
        self.s, self.ys = s, ys
        self.cx = [X0 + m * (CW + CG) + CW / 2 for m in range(8)]
        s.label(X0 - 14, 12, '遮罩', fs=14, fill=C.MUTED, anchor='end')
        self.bits, self.line = {}, []
        for m in range(8):
            for b in range(L):
                self.bits[m, b] = s.mono(self.cx[m] + (1 - b) * 11, 12, m >> b & 1, fs=17, fill=C.INK3, fw=600)
            self.line.append(s.line(self.cx[m] - 5, 23, self.cx[m] + 5, 23, stroke=C.V, sw=2.2, cap='round').hide())
        self.row = []
        for name, y in zip(names, ys):
            if name:
                s.label(X0 - 14, y + CH / 2, name, fs=14, fill=C.MUTED, anchor='end')
            self.row.append([s.cell(X0 + m * (CW + CG), y, CW, CH, '', 'ghost', 19) for m in range(8)])

    def bit(self, b=None):
        """標出目前處理的位元。"""
        for (m, q), n in self.bits.items():
            n.set(fill=C.V if q == b else C.INK3 if b is None else C.MUTED)
        for m, ln in enumerate(self.line):
            if b is None:
                ln.hide()
            else:
                ln.set(x1=self.cx[m] + (1 - b) * 11 - 5, x2=self.cx[m] + (1 - b) * 11 + 5).show()

    def fill(self, r, vals, style='plain'):
        for m in range(8):
            self.row[r][m].text(vals[m]).style(style)
            if style == 'plain' and not vals[m]:
                self.row[r][m].t.set(fill=C.FAINT)

    def links(self, r, b, vals, sign, color):
        """第 r 列到第 r + 1 列的箭頭：灰色直線是照抄，斜線由這一位是 1 的格子指向這一位是 0 的格子。"""
        s, y1, y2 = self.s, self.ys[r] + CH + 3, self.ys[r + 1] - 5
        down = [s.arrow(self.cx[m], y1, self.cx[m], y2, stroke=C.LINE2, sw=1.5, head=6).hide() for m in range(8)]
        side = []
        for m in range(8):
            if m >> b & 1:
                continue
            o = m | 1 << b
            v = vals[o]
            xa, xb = self.cx[o] - 6, self.cx[m] + 8
            n = [s.arrow(xa, y1, xb, y2, stroke=color if v else C.LINE2, sw=2.4 if v else 1.5, head=8 if v else 6).hide()]
            if v:
                # 標籤放在兩行之間的空白處：第 2 輪的斜線很密，改放在線的上方
                x = self.cx[o] - (CW + CG) * (2.5 if b == 2 else 0.5) + (9 if b == 0 else 0)
                y = y1 + (xa - x) / (xa - xb) * (y2 - y1) + (-13 if b == 2 else 12)
                n.append(s.mono(x, y, f'{sign}{v}', fs=15, fill=color, fw=700).hide())
            side.append((m, o, v, n))
        return down, side

    def play(self, r, b, old, new, down, side, src, ex, cap):
        """播放一輪：先標出位元與來源，再顯示箭頭，最後寫出新的一列。ex 是說明中舉例的格子。"""
        s = self.s
        self.bit(b)
        self.fill(r, old)
        s.phase(420)
        for n in down:
            n.show()
        for m, o, v, ns in side:
            for n in ns:
                n.show()
            if v:
                self.row[r][o].style(src)
        s.phase(620)
        self.fill(r + 1, new)
        for m, o, v, _ in side:
            if v:
                self.row[r + 1][m].style('on' if m == ex else 'soft')
        self.row[r][ex].style('soft')
        s.step(cap)
        for c in self.row[r]:
            c.style('dim')
        for n in down:
            n.set(stroke=C.LINE)
        for m, o, v, ns in side:
            for n in ns:
                if n.tag == 'path':
                    n.set(stroke=(C.OM if src == 'warm' else C.RM) if v else C.LINE)
                else:
                    n.hide()


def groups():
    s = Scene('範例 3 1 3 4 的 15 個非空子集合依 AND 分成四堆：0 有 7 個，1 有 4 個，3 有 3 個，4 有 1 個。外框圈住 AND 包含 001 的兩堆，共 7 個，都只由 3、1、3 組成')
    z, h, gap, sep, y0, dy = 25, 26, 3, 46, 66, 33
    gw = N * z + (N - 1) * gap
    piles = [0, 1, 3, 4]
    left = lambda q: 8 + q * (gw + sep)
    sub = _subsets()
    for q, v in enumerate(piles):
        x = left(q)
        s.mono(x + gw / 2, 12, f'AND = {v}', fs=17, fw=700)
        s.mono(x + gw / 2 - 20, 38, _bin(v), fs=15, fill=C.MUTED)
        mine = sorted((p for p, w in sub if w == v), key=lambda p: (len(p), p))
        assert len(mine) == OUT[v]
        s.label(x + gw / 2 + 24, 38, f'{len(mine)} 個', fs=15, fill=C.G, fw=700)
        for i, p in enumerate(mine):
            for k in range(N):
                s.cell(x + k * (z + gap), y0 + i * dy, z, h, A[k] if k in p else '', 'soft' if k in p else 'dim', 16, 5)
    # 外框：AND 包含 001 的兩堆
    inside = [p for p, w in sub if w & 1]
    assert len(inside) == 7 == 2 ** 3 - 1 and all(3 not in p for p in inside) and {w for p, w in sub if w & 1} == {1, 3}
    x1, x2, y2 = left(1) - 16, left(2) + gw + 16, y0 + 7 * dy + 2
    s.rect(x1, -8, x2 - x1, y2 + 8, fill='none', stroke=C.O, sw=2.2, rx=12, dash='7 5')
    m = (x1 + x2) / 2
    s.label(m, y0 + 4 * dy + 24, 'AND 都包含 001，只由 3、1、3 組成', fs=15, fill=C.O, fw=600)
    s.mono(m, y0 + 4 * dy + 52, '4 + 3 = 7 = 2 × 2 × 2 - 1', fs=16, fill=C.O, fw=700)
    return s


def count():
    s = Scene('範例的 f 逐輪更新：每一輪讓某個位元是 0 的格子加上該位為 1 的格子，三輪之後是超遮罩個數 4 3 2 2 1 0 0 0，再換成 2 的 c 次方減 1，得到 15 7 3 3 1 0 0 0')
    ys = [36, 128, 220, 312, 386]
    f, g = _add(), _sub()[0]
    t = _Rounds(s, ['出現次數', '第 0 位後', '第 1 位後', '第 2 位後', ''], ys)
    _power(s, X0 - 14, ys[4] + CH / 2)
    xr = X0 + 8 * (CW + CG)
    tc = s.mono(xr, ys[3] + CH / 2, '= c', fs=17, fill=C.V, anchor='start', fw=700).hide()
    tg = s.mono(xr, ys[4] + CH / 2, '= g', fs=17, fill=C.V, anchor='start', fw=700).hide()
    lk = [t.links(b, b, f[b], '+', C.O) for b in range(L)]
    last = [s.arrow(t.cx[m], ys[3] + CH + 3, t.cx[m], ys[4] - 5, stroke=C.LINE2, sw=1.5, head=6).hide() for m in range(8)]
    t.fill(0, f[0])
    for v in set(A):
        t.row[0][v].style('soft')
    s.step('上方是遮罩的二進位，最上面一列是 `f` 一開始的值，也就是每個數出現的次數：3 出現 2 次，1 與 4 各 1 次。目標是讓每格變成超遮罩的個數 c。')
    assert (f[0][2], f[0][3], f[1][2]) == (0, 2, 2) and (f[1][1], f[1][3], f[2][1]) == (1, 2, 3) and (f[2][0], f[2][4], f[3][0]) == (3, 1, 4)
    t.play(0, 0, f[0], f[1], *lk[0], 'warm', 2, '第 0 輪看最右邊的位元：這一位是 0 的格子，加上這一位是 1 的那一格，其餘照抄。例如 010 的 0 加上 011 的 2，得到 2。')
    t.play(1, 1, f[1], f[2], *lk[1], 'warm', 1, '第 1 輪看中間的位元。例如 001 的 1 加上 011 的 2，得到 3，這三個數是 1 與兩個 3。')
    t.play(2, 2, f[2], f[3], *lk[2], 'warm', 0, '第 2 輪看最左邊的位元。例如 000 的 3 加上 100 的 1，得到 4，因為任何數都包含 000。')
    t.bit()
    t.fill(3, f[3], 'soft')
    tc.show()
    s.step('三輪之後，每格就是 c，也就是陣列中包含這個遮罩的數有幾個。例如 001 是 3，對應 3、1、3；011 是 2，對應兩個 3；101 是 0，沒有數包含它。')
    t.fill(3, f[3])
    for n in last:
        n.show()
    s.phase(520)
    t.fill(4, g, 'soft')
    tg.show()
    t.row[3][1].style('soft')
    t.row[4][1].style('on')
    assert g[1] == 7 and f[3][1] == 3 and f[3][5] == 0 and g[5] == 0
    s.step('最後把每個 c 換成 2^c - 1，就是 AND 包含這個遮罩的子集合數 `g`。例如 001 的 c = 3，2^3 - 1 = 7；101 的 c = 0，2^0 - 1 = 0。')
    return s


def undo():
    s = Scene('範例的 g 逐輪還原：每一輪讓某個位元是 0 的格子減去該位為 1 的格子，由 15 7 3 3 1 0 0 0 變成 7 4 0 3 1 0 0 0，前 5 格就是答案')
    ys = [36, 128, 220, 312]
    g = _sub()
    t = _Rounds(s, ['還原前', '第 0 位後', '第 1 位後', '第 2 位後'], ys)
    s.mono(X0 + 8 * (CW + CG), ys[0] + CH / 2, '= g', fs=17, fill=C.V, anchor='start', fw=700)
    lk = [t.links(b, b, g[b], '-', C.R) for b in range(L)]
    t.fill(0, g[0], 'soft')
    s.step('最上面一列是上一個動畫得到的 `g`：每格是 AND 包含這個遮罩的子集合數。接下來的箭頭方向與求 c 時相同，只是把加法換成減法。')
    assert (g[0][0], g[0][1], g[1][0]) == (15, 7, 8) and (g[1][1], g[1][3], g[2][1]) == (7, 3, 4) and (g[2][0], g[2][4], g[3][0]) == (8, 1, 7)
    t.play(0, 0, g[0], g[1], *lk[0], 'bad', 0, '第 0 輪看最右邊的位元：這一位是 0 的格子，減去這一位是 1 的那一格，其餘照抄。例如 000 的 15 減去 001 的 7，剩下 8。')
    t.play(1, 1, g[1], g[2], *lk[1], 'bad', 1, '第 1 輪看中間的位元。例如 001 的 7 減去 011 的 3，剩下 4；011 的中間位元已經是 1，照抄 3。')
    t.play(2, 2, g[2], g[3], *lk[2], 'bad', 0, '第 2 輪看最左邊的位元。例如 000 的 8 減去 100 的 1，剩下 7。')
    t.bit()
    t.fill(3, g[3])
    for m in range(5):
        t.row[3][m].style('ok')
        assert g[3][m] == OUT[m]
    for m in range(5, 8):
        t.row[3][m].style('dim')
    s.brace(t.cx[0] - CW / 2, t.cx[4] + CW / 2, ys[3] + CH + 8, 'k = 0 到 4 的答案', fs=15, color=C.G, fw=600)
    s.step('三個位元都處理完，每格就是 AND 恰好等於這個遮罩的子集合數。前 5 格 7 4 0 3 1 就是 k = 0 到 4 的答案，與範例的輸出相同。')
    return s


def remove():
    s = Scene('g[000] 在每一輪之後還包含哪些 AND 的值：還原前包含全部 15 個，第 0 輪減去第 0 位是 1 的 7 個，第 1 輪減去 0 個，第 2 輪減去 AND 為 100 的 1 個，剩下 AND 為 000 的 7 個')
    x, w, gap, h, dy = 100, 50, 6, 36, 58
    g = _sub()
    s.label(x - 14, 14, 'AND 的值', fs=14, fill=C.MUTED, anchor='end')
    for m in range(8):
        s.mono(x + m * (w + gap) + w / 2, 14, _bin(m), fs=16, fill=C.INK3, fw=600)
    xr = x + 8 * (w + gap) + 10
    keep = set(range(8))
    for r in range(L + 1):
        y = 34 + r * dy
        s.label(x - 14, y + h / 2, '還原前' if r == 0 else f'第 {r - 1} 位後', fs=15, fill=C.INK3, anchor='end', fw=500)
        cut = set() if r == 0 else {m for m in keep if m >> (r - 1) & 1}
        for m in range(8):
            st = 'dim' if m not in keep else 'bad' if m in cut else 'soft'
            s.cell(x + m * (w + gap), y, w, h, EXACT[m] if m in keep else '', st, 18)
        keep -= cut
        assert g[r][0] == sum(EXACT[m] for m in keep)
        if r == 0:
            s.mono(xr, y + h / 2, f'g[000] = {g[0][0]}', fs=17, anchor='start', fw=700)
        else:
            o = 1 << (r - 1)
            v = sum(EXACT[m] for m in cut)
            assert v == g[r - 1][o] and g[r - 1][0] - v == g[r][0]
            s.mono(xr, y + h / 2 - 9, f'{g[r - 1][0]} - {v} = {g[r][0]}', fs=17, anchor='start', fw=700)
            s.mono(xr, y + h / 2 + 12, f'減去 g[{_bin(o)}]', fs=14, anchor='start', fill=C.R)
    s.legend(x, 34 + 4 * dy + 2, [('soft', '仍然包含'), ('bad', '這一輪減去'), ('dim', '先前已減去')], fs=14)
    return s


def diamond():
    s = Scene('001 的四個超遮罩依多出的 1 的個數分成三行：001 加 7，011 減 3，101 減 0，111 加 0，合計 4')
    g = _sub()[0]
    w, h = 128, 62
    pos = {1: (8, 96), 3: (232, 46), 5: (232, 146), 7: (456, 96)}
    mid = {m: (px + w / 2, py + h / 2) for m, (px, py) in pos.items()}
    for a, b in ((1, 3), (1, 5), (3, 7), (5, 7)):
        bit = (a ^ b).bit_length() - 1
        x1, y1, x2, y2 = pos[a][0] + w + 6, mid[a][1], pos[b][0] - 7, mid[b][1]
        s.arrow(x1, y1 + (y2 - y1) * 0.08, x2, y2 - (y2 - y1) * 0.08, stroke=C.LINE2, sw=1.8)
        top = 3 in (a, b)  # 上半部的連線
        s.label((x1 + x2) / 2 + (-25 if a == 1 else 25), mid[1][1] + (-51 if top else 51), f'補上第 {bit} 位', fs=14, fill=C.MUTED)
    total = 0
    for q, (k, t) in enumerate(((0, '多出 0 個 1：加'), (1, '多出 1 個 1：減'), (2, '多出 2 個 1：加'))):
        s.label(8 + q * 224 + w / 2, 12, t, fs=15, fw=700, fill=C.R if k % 2 else C.V)
    for m, (px, py) in pos.items():
        k = bin(m ^ 1).count('1')
        neg = k % 2
        total += -g[m] if neg else g[m]
        s.rect(px, py, w, h, fill=C.RL if neg else C.VL, stroke=C.R if neg else C.V, sw=1.6, rx=9)
        for b in range(L):
            extra = b > 0 and m >> b & 1
            s.mono(px + 26 + (2 - b) * 13, py + h / 2, m >> b & 1, fs=20, fw=700, fill=(C.R if neg else C.V) if extra else C.INK)
        s.mono(px + w - 34, py + h / 2, f'{"-" if neg else "+"}{g[m]}', fs=22, fw=700, fill=C.R if neg else C.V)
    assert total == OUT[1] == 4 and [g[m] for m in (1, 3, 5, 7)] == [7, 3, 0, 0]
    s.mono(8 + 224 + w / 2, 246, '7 - 3 - 0 + 0 = 4', fs=19, fw=700, fill=C.G)
    return s
