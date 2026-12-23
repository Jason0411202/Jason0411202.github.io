from viz import *

A, K = [3, 5, 14, 8], 9
B = 4                             # 範例的數都小於 16，只畫最低的 4 個位元
OUT = [0, 0, 3, 3, 5, 5, 6, 6, 8]
CW, CH, GAP = 40, 30, 6           # 位元格的寬、高、間隔
PAIR, STEP = CH + 4, CH * 2 + 16  # x 與 basis[b] 的距離、相鄰兩個 b 的距離


def _bin(v, w=B):
    return f'{v:0{w}b}'


def _build():
    """與 AC 程式相同的插入過程，回傳 basis 與沒有放入的數。"""
    basis, gone = [0] * B, []
    for v in A:
        x = v
        for b in range(B - 1, -1, -1):
            if not x >> b & 1:
                continue
            if basis[b] == 0:
                basis[b] = x
                break
            x ^= basis[b]
        if x == 0:
            gone.append(v)
    return basis, gone


def _reduce(basis):
    """化成最簡形式，回傳新的 basis 與每一次 XOR 的 (b, c, 之前, 之後)。"""
    basis, log = list(basis), []
    for b in range(B):
        if basis[b] == 0:
            continue
        for c in range(b + 1, B):
            if basis[c] >> b & 1:
                log.append((b, c, basis[c], basis[c] ^ basis[b]))
                basis[c] ^= basis[b]
    return basis, log


def _pick(v, j):
    val = 0
    for i, q in enumerate(v):
        if j >> i & 1:
            val ^= q
    return val


BASIS, GONE = _build()
DONE, LOG = _reduce(BASIS)
V0, V = [v for v in BASIS if v], [v for v in DONE if v]
R = len(V)
assert BASIS == [0, 3, 5, 14] and GONE == [8] and DONE == [0, 3, 5, 8] and LOG == [(1, 3, 14, 13), (2, 3, 13, 8)]


class _Bits:
    """一個數的位元格：由左到右是第 B-1 到第 0 個位元，左邊是名稱，右邊是十進位，整列可以一起移動。"""

    def __init__(self, s, x, y, name='', color=C.MUTED):
        self.g = s.g(x, y)
        self.c = [self.g.cell(i * (CW + GAP), 0, CW, CH, '', 'ghost', 17) for i in range(B)]
        self.name = self.g.mono(-12, CH / 2, name, fs=15, fill=color, anchor='end', fw=600)
        self.dec = self.g.mono(B * (CW + GAP) + 6, CH / 2, '', fs=15, fill=C.INK3, anchor='start', fw=600)

    def __getitem__(self, b):
        """第 b 個位元的格子。"""
        return self.c[B - 1 - b]

    def put(self, v, one='pale', zero='plain'):
        for b in range(B):
            self[b].text(v >> b & 1).style(one if v >> b & 1 else zero)
            if not v >> b & 1:
                self[b].t.set(fill=C.MUTED)
        self.dec.set(text=f'= {v}')
        return self

    def kept(self, v, top, one='pale', lead='soft'):
        """已經放進線性基的數：最高位元 top 用 lead，左邊必定是 0 的格子是灰色。"""
        assert v >> top == 1
        self.put(v, one)
        for b in range(top + 1, B):
            self[b].style('dim')
        self[top].style(lead)
        return self

    def dim(self):
        for c in self.c:
            c.style('dim')
        self.dec.set(fill=C.FAINT)
        return self

    def changed(self, diff):
        """diff 為 1 的位元剛被 XOR 翻轉，塗成橙色。"""
        for b in range(B):
            if diff >> b & 1:
                self[b].style('warm')
        return self

    def hide(self):
        self.g.hide()
        return self

    def show(self):
        self.g.show()
        return self


class _Shelf:
    """線性基的畫法：由上往下是 basis[B-1] 到 basis[0]，每一列上方留一行給經過這一列的數。"""

    def __init__(self, s, x, y, who='x'):
        self.s, self.x, self.y = s, x, y
        self.head = {b: s.mono(self.cx(b), y - 14, b, fs=15, fill=C.MUTED, fw=600) for b in range(B)}
        s.label(x - 12, y - 14, '第幾位', fs=13, fill=C.MUTED, anchor='end')
        self.row = {b: _Bits(s, x, self.slot(b) + PAIR, f'basis[{b}]') for b in range(B - 1, -1, -1)}
        self.hole = {b: s.rect(self.cx(b) - CW / 2, self.slot(b) + PAIR, CW, CH, fill='none', stroke=C.V, sw=1.8, rx=6, dash='4 3', op=1)
                     for b in range(B)}
        self.trail = {b: _Bits(s, x, self.slot(b), who).hide() for b in range(B)}
        self.mv = _Bits(s, x, self.slot(B - 1), who, C.V).hide()
        self.basis = [0] * B

    def cx(self, b):
        return self.x + (B - 1 - b) * (CW + GAP) + CW / 2

    def slot(self, b):
        """數經過第 b 列時停留的高度，b = -1 是所有列都處理完的位置。"""
        return self.y + (B - 1 - b) * STEP

    def look(self, b=None):
        """正在檢查第 b 位。"""
        for q, t in self.head.items():
            t.set(fill=C.V if q == b else C.MUTED)

    def store(self, b, v, **kw):
        self.basis[b] = v
        self.row[b].kept(v, b, **kw)
        self.hole[b].hide()

    def leave(self, b, v, hit=0):
        """數離開第 b 列往下一列移動，原地留下灰色的痕跡，淡紫色框是檢查過的位元。
        hit 是與 basis[b] 做 XOR 時互相抵消的位元，兩邊都塗成紅色。"""
        t = self.trail[b].put(v).dim().show()
        for q in range(B):
            if hit >> q & 1:
                t[q].style('bad')
                self.row[b][q].style('bad')
        if not hit:
            t[b].r.set(stroke=C.VM, sw=1.6)
        self.mv.g.move(y=self.slot(b - 1))


def insert():
    s = Scene('範例 3、5、14、8 依序插入線性基：3、5、14 分別放進 basis[1]、basis[2]、basis[3]，8 依序與 14、5、3 做 XOR 之後變成 0，不放入')
    s.label(84, 15, '輸入', fs=14, fill=C.MUTED, anchor='end')
    inp = s.cells(96, 0, A, size=40, gap=6, style='idle', h=30, fs=17)
    vr = s.var(388, -2, 'r', 0, w=44, h=34, style='idle')
    t = _Shelf(s, 96, 76)
    nx = 96 + B * (CW + GAP) + 58
    note = {(b, k): s.label(nx, t.slot(b) + PAIR * k + CH / 2, '', fs=14, anchor='start', fw=500) for b in range(B) for k in (0, 1)}
    s.step('線性基有 4 列，目前都是空的，每一列最左邊的 1 要落在紫色虛線框裡。右上的 `r` 是線性基中數的個數，從 0 開始。')
    r = 0
    for k, x in enumerate(A):
        for b in range(B):
            t.trail[b].hide()
            note[b, 0].set(text='')
            note[b, 1].set(text='')
            if t.basis[b]:
                t.row[b].kept(t.basis[b], b)
        t.look()
        for q in range(k):
            inp[q].style('pale')
        inp[k].style('on')
        vr.set(style='idle')
        t.mv.hide()
        t.mv.g.move(y=t.slot(B - 1))
        t.mv.put(x)
        t.mv.name.show()
        s.phase(60)
        t.mv.show()
        s.phase(420)
        passed, first = [], True
        for b in range(B - 1, -1, -1):
            if x == 0:
                break
            t.look(b)
            if not x >> b & 1:
                note[b, 0].set(text=f'第 {b} 位是 0，通過', fill=C.MUTED)
                passed.append(b)
                s.phase(300)
                t.leave(b, x)
                s.phase(340)
                continue
            head = f'x = {x} = {_bin(x)}。' + (f'第 {"、".join(map(str, passed))} 位是 0，直接通過。' if passed else '') if first else f'x 現在是 {_bin(x)}。'
            t.mv.put(x)
            t.mv[b].style('on')
            y = t.basis[b]
            if y == 0:
                s.phase(420)
                t.mv.g.move(y=t.slot(b) + PAIR)
                t.mv.name.hide()
                s.phase(420)
                t.mv.hide()
                t.store(b, x, one='warm', lead='warm')
                note[b, 1].set(text=f'第 {b} 位是 1，空的，放入', fill=C.O)
                r += 1
                vr.set(r, 'warm')
                s.step(head + f'第 {b} 位是 1，而且 `basis[{b}]` 是空的，放進這一列（橙色），`r` 變成 {r}。')
                break
            t.mv[b].style('bad')
            t.row[b][b].style('bad')
            note[b, 0].set(text=f'第 {b} 位是 1，已經有數', fill=C.R)
            s.phase(700)
            t.leave(b, x, x & y)
            t.mv.put(x ^ y).changed(y)
            note[b, 0].set(text=f'{_bin(x)} XOR {_bin(y)}')
            t.look()
            if x ^ y:
                s.step(head + f'第 {b} 位是 1，`basis[{b}]` 已經有 {_bin(y)}，兩者做 XOR。紅色的 1 互相抵消，x 變成 {_bin(x ^ y)}，繼續往下。')
            else:
                note[b - 1, 0].set(text='全部是 0，不放入', fill=C.O)
                s.step(head + f'第 {b} 位是 1，`basis[{b}]` 也是 {_bin(y)}，做 XOR 之後全部抵消成 0，不放進任何一列，`r` 維持 {r}。')
            x ^= y
            passed, first = [], False
    assert t.basis == BASIS and r == R == 3
    t.mv.hide()
    for q, c in enumerate(inp):
        c.style('ok' if q < 3 else 'dim')
    for b in range(B):
        t.trail[b].hide()
        note[b, 0].set(text='')
        if t.basis[b]:
            t.row[b].kept(t.basis[b], b, one='ok', lead='okfill')
    vr.set(style='ok')
    s.step('四個數處理完，線性基是綠色的 14、5、3，`r` = 3。灰色的 8 沒有放入，因為它等於 14 XOR 5 XOR 3，能由線性基得到。')
    return s


def twice():
    s = Scene('8 個不同的值各由兩個子集合得到：不選 8 的 8 種選法恰好各得到一個值，選 8 的 8 種選法也恰好各得到一個值')
    x0, w, dx, ch, dy = 112, 46, 64, 25, 28
    good = V0                                             # 放進線性基的數
    rows = {}
    for use in (0, 1):
        for m in range(1 << R):
            who = [v for i, v in enumerate(good) if m >> i & 1] + GONE * use
            t = 0
            for v in who:
                t ^= v
            assert (use, t) not in rows                   # 同一列中每個值只出現一次
            rows[use, t] = who
    vals = sorted({t for _, t in rows})
    assert len(vals) == 8 and len(rows) == 16
    s.label(x0 - 16, 15, 'XOR 值', fs=14, fill=C.G, anchor='end', fw=600)
    for k, v in enumerate(vals):
        s.cell(x0 + k * dx, 0, w, 30, v, 'ok', 18)
    for use in (0, 1):
        y = 50 + use * (4 * dy + 20)
        s.label(x0 - 16, y + 2 * dy - 12, '選 8' if use else '不選 8', fs=16, fill=C.O if use else C.V, anchor='end', fw=700)
        s.label(x0 - 16, y + 2 * dy + 11, '8 種選法', fs=13, fill=C.MUTED, anchor='end')
        s.rect(x0 - 8, y - 7, 7 * dx + w + 16, 4 * dy + 11, fill='none', stroke=C.OM if use else C.VM, sw=1.6, rx=10)
        for k, v in enumerate(vals):
            for i, q in enumerate(A):
                on = q in rows[use, v]
                s.cell(x0 + k * dx, y + i * dy, w, ch, q, ('warm' if q in GONE else 'soft') if on else 'dim', 15, 5)
    return s


def order():
    s = Scene('選法編號 j 由 000 到 111 得到的值：化簡前是 0、3、5、6、14、13、11、8，後半越來越小；化簡後是 0、3、5、6、8、11、13、14，由小到大')
    for q, (v, title) in enumerate(((V0, '化簡前'), (V, '化簡後'))):
        x = 24 + q * 352
        val = [_pick(v, j) for j in range(1 << R)]
        assert (val == sorted(val)) == (q == 1)
        s.label(x + 150, 10, title + '：' + '、'.join(f'v[{i}] = {t}' for i, t in enumerate(v)), fs=15, fw=600)
        b = s.bars(x, 206, val, unit=11, w=30, gap=9, first=0, fs=16, index=False)
        for j in range(1 << R):
            down = j and val[j] < val[j - 1]
            b[j].style('bad' if down else 'ok' if q else 'pale')
            s.mono(b.cx(j), 221, _bin(j, R), fs=13, fill=C.MUTED)
        s.label(x + 150, 244, '選法編號 j', fs=13, fill=C.MUTED)
        if q:
            s.line(x - 22, 4, x - 22, 250, stroke=C.LINE, dash='4 5')
    return s


def reduce():
    s = Scene('由低位往高位化簡：basis[3] 先與 basis[1] 做 XOR 變成 1101，再與 basis[2] 做 XOR 變成 1000，之後每個最高位元的直行只剩一個 1')
    x, y, dy = 96, 34, 42
    head = {b: s.mono(x + (B - 1 - b) * (CW + GAP) + CW / 2, y - 14, b, fs=15, fill=C.MUTED, fw=600) for b in range(B)}
    s.label(x - 12, y - 14, '第幾位', fs=13, fill=C.MUTED, anchor='end')
    row = {b: _Bits(s, x, y + (B - 1 - b) * dy, f'basis[{b}]') for b in range(B - 1, -1, -1)}
    s.rect(x + 3 * (CW + GAP), y + 3 * dy, CW, CH, fill='none', stroke=C.V, sw=1.8, rx=6, dash='4 3')
    band = s.rect(0, y - 5, CW + 10, 4 * dy + CH - dy + 10, fill='none', stroke=C.V, sw=2.6, rx=9, op=0)
    lx = 474                                              # 右邊的直式
    calc = [_Bits(s, lx, y + k * dy).hide() for k in range(3)]
    rule = s.line(lx - 84, y + 2 * dy - 6, lx + 226, y + 2 * dy - 6, stroke=C.INK3, sw=1.4, op=0)
    vlab = {b: s.mono(x + B * (CW + GAP) + 58, y + (B - 1 - b) * dy + CH / 2, f'v[{i}]', fs=16, fill=C.G, anchor='start', fw=700).hide()
            for i, b in enumerate(b for b in range(B) if DONE[b])}
    basis = list(BASIS)
    clean = set()                                         # 已經清成 0 的 (列, 位元)

    def paint():
        for c in range(B):
            if basis[c]:
                row[c].kept(basis[c], c)
        for c, b in clean:
            row[c][b].style('ok')

    paint()
    for b in range(B):
        for c in range(b + 1, B):
            if basis[b] and basis[c] >> b & 1:
                row[c][b].style('bad')
    s.step('紫色外框是每個數的最高位元。目標是讓每個最高位元所在的直行，其他列都是 0；目前 `basis[3]` 的第 2、1 位還有紅色的 1，要把它們消掉。')
    k = 0
    for b in range(B):
        if basis[b] == 0:
            continue
        paint()
        for q in range(b, B):
            for c in range(q + 1, B):
                if basis[q] and basis[c] >> q & 1:
                    row[c][q].style('bad')
        for q, t in head.items():
            t.set(fill=C.V if q == b else C.MUTED)
        for t in calc:
            t.hide()
        rule.set(opacity=0)
        up = [c for c in range(b + 1, B)]
        if not up:
            break
        band.set(x=x + (B - 1 - b) * (CW + GAP) - 5).show()
        row[b][b].style('on')
        todo = [c for c in up if basis[c] >> b & 1]
        fine = [c for c in up if not basis[c] >> b & 1]
        assert len(todo) == 1
        c = todo[0]
        s.step((f'由低位往高位處理。`basis[0]` 是空的，跳過。' if k == 0 else '') + f'第 {b} 位這一行（紫框），'
               + (f'`basis[{fine[0]}]` 是 0，不必處理；' if fine else '') + f'`basis[{c}]` 是 1，要與 `basis[{b}]` 做 XOR，把它消掉。')
        old, new = basis[c], basis[c] ^ basis[b]
        assert LOG[k] == (b, c, old, new)
        for t, v, name in zip(calc, (old, basis[b], new), (f'basis[{c}]', f'basis[{b}]', 'XOR')):
            t.put(v).name.set(text=name)
        for q in range(B):
            if old & basis[b] & 1 << q:
                calc[0][q].style('bad')
                calc[1][q].style('bad')
        calc[2].changed(basis[b])
        calc[2][b].style('ok')
        calc[0].show()
        calc[1].show()
        rule.set(opacity=1)
        s.phase(560)
        calc[2].show()
        s.phase(560)
        keep = basis[c] >> c
        basis[c] = new
        assert new >> c == keep == 1 and all(basis[c2] >> b2 & 1 == 0 for c2, b2 in clean)
        clean.add((c, b))
        paint()
        for q in range(B):
            if basis[b] >> q & 1 and q != b:
                row[c][q].style('warm')
        k += 1
        s.step(f'`basis[{c}]` 換成 {_bin(old)} XOR {_bin(basis[b])} = {_bin(new)}，第 {b} 位變成 0（綠色）。'
               + ('最左邊的 1 沒有改變。' if k == 1 else f'`basis[{b}]` 的第 1 位是 0，所以先前清掉的第 1 位沒有變回 1。'))
    assert basis == DONE and k == len(LOG)
    band.hide()
    for q, t in head.items():
        t.set(fill=C.MUTED)
    for c in range(B):
        if basis[c]:
            row[c].kept(basis[c], c, lead='okfill')
    for c, b in clean:
        row[c][b].style('ok')
    for t in vlab.values():
        t.show()
    s.step('`basis[3]` 上方沒有更高的列，處理完畢。每個最高位元（深綠色）所在的直行都只剩一個 1。由低到高依序存成 `v[0]` = 3、`v[1]` = 5、`v[2]` = 8。')
    return s


def run():
    s = Scene('選法編號 j 由 000 開始往上數，依序得到 0、3、5、6、8，每個值輸出兩次，輸出第 9 個數 8 之後停止')
    n, rep = len(A), 1
    i = 0
    while i < n - R and rep < K:
        rep *= 2
        i += 1
    assert rep == 2
    x1, x2, x3, y, dy, h, w = 70, 262, 500, 62, 38, 30, 36
    tops = [t.bit_length() - 1 for t in V]
    s.label(x1 + 1.5 * (w + 6) - 3, 10, '選法 j', fs=15, fill=C.INK3, fw=600)
    s.label(x2 + 2 * (w + 6) - 3, 10, 'val', fs=15, fill=C.INK3, fw=600)
    s.label(x3 + 40, 10, '輸出', fs=15, fill=C.INK3, fw=600)
    for i in range(R):
        s.mono(x1 + (R - 1 - i) * (w + 6) + w / 2, 40, f'v[{i}]', fs=14, fill=C.V, fw=600)
    for b in range(B):
        s.mono(x2 + (B - 1 - b) * (w + 6) + w / 2, 40, b, fs=14, fill=C.V if b in tops else C.MUTED, fw=600)
    s.label(x2 - 12, 40, '第幾位', fs=13, fill=C.MUTED, anchor='end')
    J, VAL, OUTC, DEC = [], [], [], []
    for j in range(1 << R):
        yy = y + j * dy
        J.append([s.cell(x1 + (R - 1 - i) * (w + 6), yy, w, h, j >> i & 1, 'plain', 16) for i in range(R)])
        VAL.append([s.cell(x2 + (B - 1 - b) * (w + 6), yy, w, h, '', 'ghost', 16) for b in range(B)])
        DEC.append(s.mono(x2 + B * (w + 6) + 6, yy + h / 2, '', fs=16, fill=C.INK, anchor='start', fw=700))
        OUTC.append([s.cell(x3 + t * 42, yy, 36, h, '', 'ghost', 16) for t in range(rep)])
        for c in J[j]:
            c.t.set(fill=C.FAINT)
    ptr = s.g(x1 - 14, y + h / 2)
    ptr.path('M0 0 L-10 -6 L-10 6 Z', fill=C.V, stroke='none', sw=0)
    ptr.hide()
    vc = s.var(x3 + 92, y, 'counter', 0, w=40, h=30, style='idle', fs=14, namew=70)
    vk = s.var(x3 + 92, y + dy, 'k', K, w=40, h=30, style='idle', fs=14, namew=70)
    vp = s.var(x3 + 92, y + 2 * dy, 'rep', rep, w=40, h=30, style='idle', fs=14, namew=70)

    def paint(j, on, val):
        for i in range(R):
            c = J[j][i]
            c.style(on if j >> i & 1 else 'plain')
            if not j >> i & 1:
                c.t.set(fill=C.MUTED)
        for b in range(B):
            c = VAL[j][b]
            bit = val >> b & 1
            c.text(bit).style((on if b in tops else 'pale') if bit else 'plain')
            if not bit:
                c.t.set(fill=C.MUTED)
        DEC[j].set(text=f'= {val}')

    s.step('每一列是一種選法：j 的三個位元代表選不選 `v[2]` = 8、`v[1]` = 5、`v[0]` = 3，中間是選取的數做 XOR 的結果 `val`。每個值輸出 `rep` = 2 次，共輸出 k = 9 個。')
    out, j = [], 0
    while len(out) < K:
        val = _pick(V, j)
        if j:
            paint(j - 1, 'soft', _pick(V, j - 1))
            for c in OUTC[j - 1]:
                c.style('ok')
        ptr.move(y=y + j * dy + h / 2).show()
        vc.set(style='idle')
        s.phase(420)
        paint(j, 'on', val)
        s.phase(520)
        put = 0
        for t in range(rep):
            if len(out) == K:
                break
            out.append(val)
            OUTC[j][t].text(val).style('warm')
            put += 1
        vc.set(len(out), 'warm')
        who = [f'`v[{i}]`' for i in range(R) if j >> i & 1]
        parts = [str(V[i]) for i in range(R - 1, -1, -1) if j >> i & 1]
        cap = f'j = {_bin(j, R)}：' + ('什麼都不選，`val` = 0。' if not who else f'只選 {who[0]}，`val` = {val}。' if len(who) == 1 else f'選 {"、".join(reversed(who))}，`val` = {" XOR ".join(parts)} = {val}。')
        cap += f'輸出 {put} 次，`counter` 變成 {len(out)}。' if put == rep else f'只輸出 {put} 次，`counter` 就達到 k = {K}，結束。'
        s.step(cap)
        j += 1
    assert out == OUT
    paint(j - 1, 'soft', _pick(V, j - 1))
    ptr.hide()
    for q in range(j):
        for t, c in enumerate(OUTC[q]):
            if c.st != 'ghost':
                c.style('ok')
    for q in range(j, 1 << R):
        val = _pick(V, q)
        for i in range(R):
            J[q][i].style('dim')
        for b in range(B):
            VAL[q][b].text(val >> b & 1).style('dim')
        DEC[q].set(text=f'= {val}', fill=C.FAINT)
    for q in range(1 << R):                               # val 在各基底最高位元上的值就是 j 的位元
        assert all(_pick(V, q) >> tops[i] & 1 == q >> i & 1 for i in range(R))
    vc.set(style='ok')
    s.step('輸出 0 0 3 3 5 5 6 6 8，與範例相同；灰色是不必計算的選法。每一列中，`val` 的第 3、2、1 位與 j 的三個位元完全相同，所以 j 越大，`val` 越大。')
    return s
