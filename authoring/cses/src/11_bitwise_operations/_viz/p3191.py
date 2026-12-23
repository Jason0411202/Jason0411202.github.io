from viz import *

A = [1, 6, 12, 6]
B = 4                             # 範例的數都小於 16，只畫最低的 4 個位元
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
    s = Scene('範例 1、6、12、6 依序插入線性基：1 放進 basis[0]，6 放進 basis[2]，12 放進 basis[3]，最後的 6 與 basis[2] 做 XOR 之後變成 0，不放入')
    s.label(84, 15, '輸入', fs=14, fill=C.MUTED, anchor='end')
    inp = s.cells(96, 0, A, size=40, gap=6, style='idle', h=30, fs=17)
    t = _Shelf(s, 96, 76)
    nx = 96 + B * (CW + GAP) + 58
    note = {(b, k): s.label(nx, t.slot(b) + PAIR * k + CH / 2, '', fs=14, anchor='start', fw=500) for b in range(B) for k in (0, 1)}
    s.step('線性基有 4 列，`basis[3]` 到 `basis[0]` 由上往下排，目前都是空的。`basis[b]` 只存放最高位元是第 b 位的數，也就是最左邊的 1 要落在紫色虛線框裡。')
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
        t.mv.hide()
        t.mv.g.move(y=t.slot(B - 1))
        t.mv.put(x)
        t.mv.name.show()
        s.phase(60)
        t.mv.show()
        s.phase(420)
        passed = []
        for b in range(B - 1, -1, -1):
            t.look(b)
            if not x >> b & 1:
                note[b, 0].set(text=f'第 {b} 位是 0，通過', fill=C.MUTED)
                passed.append(b)
                s.phase(300)
                t.leave(b, x)
                s.phase(340)
                continue
            t.mv[b].style('on')
            head = f'x = {x} = {_bin(x)}。' + (f'第 {"、".join(map(str, passed))} 位是 0，直接通過。' if passed else '')
            y = t.basis[b]
            if y == 0:
                s.phase(420)
                t.mv.g.move(y=t.slot(b) + PAIR)
                t.mv.name.hide()
                s.phase(420)
                t.mv.hide()
                t.store(b, x, one='warm', lead='warm')
                note[b, 1].set(text=f'第 {b} 位是 1，空的，放入', fill=C.O)
                s.step(head + f'第 {b} 位是 1，而且 `basis[{b}]` 是空的，放進這一列（橙色）。')
                break
            t.mv[b].style('bad')
            t.row[b][b].style('bad')
            note[b, 0].set(text=f'第 {b} 位是 1，已經有數', fill=C.R)
            s.step(head + f'第 {b} 位是 1，但是 `basis[{b}]` 已經放了 {_bin(y)}，兩個 1 在同一個位元（紅色）。')
            t.leave(b, x, x & y)
            t.mv.put(x ^ y).changed(y)
            note[b, 0].set(text=f'{_bin(x)} XOR {_bin(y)}')
            note[b - 1, 0].set(text='全部是 0，不放入', fill=C.O)
            t.look()
            assert x ^ y == 0
            s.step(f'x 換成 x XOR `basis[{b}]`：{_bin(x)} XOR {_bin(y)} = {_bin(x ^ y)}。紅色的 1 兩兩抵消，x 變成 0，不放進任何一列。')
            break
    assert t.basis == [1, 0, 6, 12]
    t.mv.hide()
    for q, c in enumerate(inp):
        c.style('ok' if q < 3 else 'dim')
    for b in range(B):
        t.trail[b].hide()
        note[b, 0].set(text='')
        if t.basis[b]:
            t.row[b].kept(t.basis[b], b, one='ok', lead='okfill')
    s.step('四個數處理完，線性基是 12、6、1（綠色），`basis[1]` 仍是空的。每一列最左邊的 1（深綠色）都在不同的直行，左邊全部是 0，排成階梯的形狀。')
    return s


def swap():
    x, a, y = 14, 12, 2
    assert x ^ a == y and y ^ a == x
    s = Scene('在範例的線性基中再插入 14：14 XOR 12 = 2，放進 basis[1]；12 與 14、12 與 2 這兩組數可以互相換算')
    l, r, y0, dy = 96, 476, 34, 38
    for x0 in (l, r):
        for b in range(B):
            s.mono(x0 + (B - 1 - b) * (CW + GAP) + CW / 2, y0 - 14, b, fs=15, fill=C.MUTED, fw=600)
    p = _Bits(s, l, y0, 'x').put(x)
    q = _Bits(s, l, y0 + dy, 'basis[3]').kept(a, 3)
    s.line(l - 84, y0 + dy * 2 - 4, l + 226, y0 + dy * 2 - 4, stroke=C.INK3, sw=1.4)
    z = _Bits(s, l, y0 + dy * 2, 'XOR').put(y).changed(a)
    for b in range(B):
        if x & a & 1 << b:
            p[b].style('bad')
            q[b].style('bad')
    basis = [1, y, 6, a]
    for b in range(B):
        w = _Bits(s, r, y0 + (B - 1 - b) * dy, f'basis[{b}]').kept(basis[b], b)
        if b == 1:
            w.kept(y, 1, one='warm', lead='warm')
    s.arrow(l + 236, y0 + dy * 2 + CH / 2, r - 96, y0 + dy * 2 + CH / 2, stroke=C.O, sw=2.2)
    s.label((l + 236 + r - 96) / 2, y0 + dy * 2 - 2, '放入', fs=14, fill=C.O, fw=600)
    ty = y0 + dy * 4 + 44
    boxes = []
    for x0, vals, title in ((l + 20, (a, x), '原本的數'), (r + 20, (a, y), '換過之後')):
        t = s.tray(x0, ty, 2, w=52, h=40, gap=8, title=title, fs=14)
        for k, v in enumerate(vals):
            s.cell(*t.slot(k), 52, 40, v, 'warm' if k else 'soft', 19)
        boxes.append(t)
    x1, x2 = boxes[0].x + boxes[0].width + 12, boxes[1].x - 12
    s.arrow(x1, ty + 16, x2, ty + 16, stroke=C.INK3, sw=1.8)
    s.arrow(x2, ty + 38, x1, ty + 38, stroke=C.INK3, sw=1.8)
    s.mono((x1 + x2) / 2, ty + 2, '14 XOR 12 = 2', fs=15, fw=600)
    s.mono((x1 + x2) / 2, ty + 54, '2 XOR 12 = 14', fs=15, fw=600)
    return s


def best():
    basis = [1, 0, 6, 12]
    s = Scene('由第 3 位往第 0 位決定最大值：0000 選 1100 變成 12，不選 0110 因為會變小，basis[1] 是空的，再選 0001 變成 1101 = 13')
    t = _Shelf(s, 96, 34, 'ans')
    for b in range(B):
        if basis[b]:
            t.store(b, basis[b])
    x1 = 96 + B * (CW + GAP) + 58 + 44
    s.mono(x1 + 2 * (CW + GAP) - GAP / 2, 20, 'ans ^ basis[b]', fs=15, fill=C.MUTED, fw=600)
    cand = {b: _Bits(s, x1, t.slot(b) + PAIR).hide() for b in range(B) if basis[b]}
    arr = {b: s.arrow(x1 - 42, t.slot(b) + PAIR + CH / 2, x1 - 10, t.slot(b) + PAIR + CH / 2, stroke=C.INK3, sw=1.8).hide() for b in cand}
    note = {b: s.label(x1, t.slot(b) + CH / 2 + 2, '', fs=15, anchor='start', fw=600) for b in range(B)}
    ans = 0
    t.mv.put(ans).show()
    s.step('左邊是插入完成的線性基。`ans` 從 0000 開始，由上往下經過每一列，逐列決定要不要 XOR 上這一列的數，目標是讓 `ans` 最大。')
    say = {
        3: '第 3 位：0000 XOR 1100 = 1100，由 0 變成 12，變大了，所以選取 `basis[3]`。橙色是 `ans` 剛剛改變的位元。',
        2: '第 2 位：1100 XOR 0110 = 1010，由 12 變成 10，變小了，所以不選 `basis[2]`。`ans` 的第 2 位已經是 1，再 XOR 一次反而變成 0。',
        1: '第 1 位：`basis[1]` 是空的，沒有數可以選，`ans` 維持 12。',
        0: '第 0 位：1100 XOR 0001 = 1101，由 12 變成 13，變大了，所以選取 `basis[0]`。',
    }
    picked = []
    for b in range(B - 1, -1, -1):
        t.look(b)
        t.mv.put(ans)
        t.mv[b].style('on')
        s.phase(420)
        v = ans ^ basis[b]
        new = max(ans, v)
        if basis[b]:
            assert (v > ans) == (ans >> b & 1 == 0)
            t.row[b].kept(basis[b], b, lead='on')
            arr[b].show()
            cand[b].put(v).changed(basis[b]).show()
            s.phase(560)
            good = v > ans
            note[b].set(text=f'{v} 比 {ans} {"大，選取" if good else "小，不選"}', fill=C.G if good else C.R)
            cand[b].put(v, 'ok')
            if not good:
                cand[b].dim()
            cand[b][b].style('okfill' if good else 'bad')
            if good:
                picked.append(basis[b])
                t.row[b].kept(basis[b], b, one='ok', lead='okfill')
            else:
                for c in t.row[b].c:
                    c.style('dim')
        else:
            note[b].set(text='空的，不變', fill=C.MUTED)
        s.phase(420)
        t.leave(b, ans)
        t.mv.put(new).changed(ans ^ new)
        ans = new
        s.step(say[b])
    assert ans == 13 and picked == [12, 1]
    t.look()
    t.mv.put(ans, 'ok')
    t.mv.name.set(fill=C.G)
    s.step('四列都處理完，`ans` = 1101 = 13，與範例的輸出相同。選取的是綠色的 12 與 1，兩者都是原陣列的元素，所以選出的子集合是 1 與 12。')
    return s


def greedy():
    s = Scene('決定第 2 位時，basis[1] 與 basis[0] 在第 3、2 位都是 0，之後不會再改變這兩位；第 2 位是 1 時至少是 1100，第 2 位是 0 時最多是 1011')
    x, y, dy = 100, 30, 38
    for b in range(B):
        s.mono(x + (B - 1 - b) * (CW + GAP) + CW / 2, y - 14, b, fs=15, fill=C.V if b == 2 else C.MUTED, fw=600)
    tx = x + B * (CW + GAP) + 12
    for b in range(B - 1, -1, -1):
        r = _Bits(s, x, y + (B - 1 - b) * dy, f'basis[{b}]', C.V if b == 2 else C.MUTED)
        for q in range(B):
            r[q].text('0' if q > b else '1' if q == b else '?').style('dim' if b == 3 or q > b else 'plain')
            if b == 3:
                r[q].style('dim')
            elif b < 2 and q >= 2:
                r[q].style('ok')
        if b == 2:
            r[2].style('on')
    ys = [y + k * dy + CH / 2 for k in range(B)]
    s.label(tx, ys[0], '已經決定過', fs=15, fill=C.MUTED, anchor='start', fw=500)
    s.label(tx, ys[1], '現在決定要不要選', fs=15, fill=C.V, anchor='start', fw=600)
    s.label(tx, (ys[2] + ys[3]) / 2, '之後才決定，但左邊兩位都是 0，不會再改變第 3、2 位', fs=15, fill=C.G, anchor='start', fw=500)
    s.rect(x - 4, y + 2 * dy - 4, 2 * CW + GAP + 8, dy + CH + 8, fill='none', stroke=C.G, sw=2.4, rx=9)
    y2 = y + 4 * dy + 26
    s.line(x - 84, y2 - 14, tx + 330, y2 - 14, stroke=C.LINE, sw=1.4)
    for k, (v, name, text, color) in enumerate(((0b1100, '第 2 位是 1', '更低的位元全部是 0，也有 12', C.G), (0b1011, '第 2 位是 0', '更低的位元全部是 1，也只有 11', C.R))):
        r = _Bits(s, x, y2 + k * dy)
        r.put(v)
        r.dec.set(text='')
        r[3].style('dim')
        r[2].style('okfill' if k == 0 else 'badfill')
        s.label(x - 12, y2 + k * dy + CH / 2, name, fs=14, fill=color, anchor='end', fw=600)
        s.label(tx, y2 + k * dy + CH / 2, text, fs=15, fill=color, anchor='start', fw=500)
    assert 0b1100 == 12 > 0b1011 == 11
    return s
