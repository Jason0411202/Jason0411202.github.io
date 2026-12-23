from viz import *

A = [3, 6, 5]
B = 3                             # 範例的數都小於 8，只畫最低的 3 個位元
CW, CH, GAP = 40, 30, 6           # 位元格的寬、高、間隔
PAIR, STEP = CH + 4, CH * 2 + 16  # x 與 basis[b] 的距離、相鄰兩個 b 的距離


def _bin(v):
    return f'{v:0{B}b}'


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
    s = Scene('範例 3、6、5 依序插入線性基：3 放進 basis[1]，6 放進 basis[2]，5 先與 6 做 XOR 變成 3，再與 3 做 XOR 變成 0，不放入，線性基共有兩個數')
    s.label(84, 15, '輸入', fs=14, fill=C.MUTED, anchor='end')
    inp = s.cells(96, 0, A, size=40, gap=6, style='idle', h=30, fs=17)
    vc = s.var(306, -2, 'counter', 0, w=44, h=34, style='idle')
    t = _Shelf(s, 96, 76)
    nx = 96 + B * (CW + GAP) + 58
    note = {(b, k): s.label(nx, t.slot(b) + PAIR * k + CH / 2, '', fs=14, anchor='start', fw=500) for b in range(B) for k in (0, 1)}
    s.step('線性基有 3 列，目前都是空的，每一列最左邊的 1 要落在紫色虛線框裡。右上的 `counter` 是線性基中數的個數，從 0 開始。')
    counter = 0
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
        vc.set(style='idle')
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
                counter += 1
                vc.set(counter, 'warm')
                s.step(head + f'第 {b} 位是 1，而且 `basis[{b}]` 是空的，放進這一列（橙色），`counter` 加一變成 {counter}。')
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
                s.step(head + f'第 {b} 位是 1，`basis[{b}]` 已經有 {_bin(y)}，兩者做 XOR。紅色的 1 互相抵消，x 變成 {_bin(x ^ y)} = {x ^ y}，繼續往下。')
            else:
                note[b - 1, 0].set(text='全部是 0，不放入', fill=C.O)
                s.step(head + f'第 {b} 位是 1，`basis[{b}]` 也是 {_bin(y)}，做 XOR 之後全部抵消成 0，不放進任何一列，`counter` 維持 {counter}。')
            x ^= y
            passed, first = [], False
    assert t.basis == [0, 3, 6] and counter == 2 and 1 << counter == 4
    t.mv.hide()
    for q, c in enumerate(inp):
        c.style('ok' if q < 2 else 'dim')
    for b in range(B):
        t.trail[b].hide()
        note[b, 0].set(text='')
        if t.basis[b]:
            t.row[b].kept(t.basis[b], b, one='ok', lead='okfill')
    vc.set(style='ok')
    s.step('三個數處理完，線性基只有綠色的 6 與 3，`counter` = 2。每個數可以選或不選，共 2 × 2 = 4 種選法，就是範例的輸出 4。')
    return s


def choices():
    s = Scene('兩層選擇：先決定選不選 110，再決定選不選 011，得到 000、011、110、101 四個不同的值；原陣列的 8 個子集合每兩個對應一個值')
    w, h, g = 32, 30, 4
    full = B * (w + g) - g
    lx = [226, 362, 498, 634]
    pos = {'': (sum(lx) / 4, 0), '0': ((lx[0] + lx[1]) / 2, 96), '1': ((lx[2] + lx[3]) / 2, 96)}
    pos.update({p: (x, 192) for p, x in zip(('00', '01', '10', '11'), lx)})
    val = {'': 0}
    for p in ('0', '1', '00', '01', '10', '11'):
        val[p] = val[p[:-1]] ^ ((6, 3)[len(p) - 1] if p[-1] == '1' else 0)
    for p in pos:                                        # 邊：從上一層的格子到下一層的格子
        if not p:
            continue
        (x1, y1), (x2, y2) = pos[p[:-1]], pos[p]
        on = p[-1] == '1'
        s.line(x1, y1 + h + 3, x2, y2 - 3, stroke=C.V if on else C.LINE2, sw=2.4 if on else 1.8)
        mx, my = (x1 + x2) / 2, (y1 + h + y2) / 2
        s.rect(mx - 22, my - 11, 44, 22, fill=C.PAPER, stroke='none', sw=0)
        s.label(mx, my, '選' if on else '不選', fs=15, fill=C.V if on else C.MUTED, fw=600)
    for p, (cx, y) in pos.items():
        for b in range(B):
            c = s.cell(cx - full / 2 + (B - 1 - b) * (w + g), y, w, h, val[p] >> b & 1, 'plain', 17)
            d = B - len(p)                                # 這一層決定的位元
            if p and b == d:
                c.style('on')
            elif b > d:
                c.style('pale')
            else:
                c.t.set(fill=C.MUTED)
    s.label(12, 15, '什麼都還沒選', fs=14, fill=C.MUTED, anchor='start')
    s.mono(12, 57, 'basis[2]=110', fs=15, anchor='start', fw=600)
    s.label(12, 79, '決定第 2 位', fs=14, fill=C.V, anchor='start', fw=500)
    s.mono(12, 153, 'basis[1]=011', fs=15, anchor='start', fw=600)
    s.label(12, 175, '決定第 1 位', fs=14, fill=C.V, anchor='start', fw=500)
    s.label(12, 246, '能湊出的值', fs=14, fill=C.G, anchor='start', fw=600)
    s.label(12, 290, '原陣列中得到', fs=14, fill=C.INK3, anchor='start')
    s.label(12, 310, '這個值的子集合', fs=14, fill=C.INK3, anchor='start')
    subs = {}
    for m in range(1 << len(A)):
        t, who = 0, []
        for i, v in enumerate(A):
            if m >> i & 1:
                t ^= v
                who.append(v)
        subs.setdefault(t, []).append(who)
    assert sorted(subs) == [0, 3, 5, 6] and all(len(v) == 2 for v in subs.values())
    for p, x in zip(('00', '01', '10', '11'), lx):
        s.cell(x - 24, 231, 48, 30, val[p], 'ok', 18)
        for k, who in enumerate(sorted(subs[val[p]], key=len)):
            s.mono(x, 289 + k * 23, '{' + ', '.join(map(str, who)) + '}' if who else '{ }', fs=15, fill=C.INK3)
    assert [val[p] for p in ('00', '01', '10', '11')] == [0, 3, 6, 5]
    return s
