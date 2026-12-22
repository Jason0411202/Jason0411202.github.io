from viz import *

BITS = (4, 2, 1)
COLX = {4: 150, 2: 290, 1: 384}   # 每一種小組在畫面上的左緣
COLW = {4: 104, 2: 58, 1: 36}
ROW = 46


class _Board:
    """每一堆一列，拆成 4、2、1 三種小組；同樣大小的小組在同一行。"""

    def __init__(self, s, heaps, y=34, names=None):
        self.s, self.y, self.heaps = s, y, list(heaps)
        self.root = s.g(0, 0, op=1)
        g = self.root
        for b in BITS:
            g.label(COLX[b] + COLW[b] / 2, y - 18, f'{b} 根一組', fs=14, fill=C.MUTED)
        self.num, self.blocks = [], []
        for i, v in enumerate(heaps):
            yy = y + i * ROW
            g.label(14, yy + 19, f'第 {i + 1} 堆', fs=15, anchor='start', fill=C.INK3)
            self.num.append(g.cell(80, yy, 42, 38, v, 'plain', 18))
            row = {}
            for b in BITS:
                q = g.g(COLX[b], yy, op=1)
                q.box = q.rect(0, 0, COLW[b], 38, fill=C.PAPER, stroke=C.LINE2, sw=1.4, rx=8)
                step = (COLW[b] - 16) / max(1, b - 1) if b > 1 else 0
                q.st = [q.line(8 + step * k if b > 1 else COLW[b] / 2, 8, 8 + step * k if b > 1 else COLW[b] / 2, 30,
                               stroke=C.INK3, sw=4, cap='round') for k in range(b)]
                row[b] = q
            self.blocks.append(row)
        self.base = y + len(heaps) * ROW + 8
        g.line(14, self.base - 4, COLX[1] + COLW[1] + 6, self.base - 4, stroke=C.LINE2, sw=1.6)
        g.label(14, self.base + 18, '這一行的小組數', fs=14, anchor='start', fill=C.INK3)
        self.stat = {b: g.cell(COLX[b] + COLW[b] / 2 - 33, self.base + 4, 66, 28, '', 'ghost', 14, 14) for b in BITS}
        self.draw()

    def draw(self, hot=()):
        """依 heaps 顯示小組。hot 是要標成紫色的堆。"""
        for i, v in enumerate(self.heaps):
            self.num[i].text(v).style('on' if i in hot else 'plain' if v else 'dim')
            for b in BITS:
                self.blocks[i][b].show(1 if v & b else 0)

    def count(self):
        """標出每一行的小組數是成對還是落單，回傳 XOR。"""
        x = 0
        for v in self.heaps:
            x ^= v
        for b in BITS:
            n = sum(1 for v in self.heaps if v & b)
            odd = n % 2
            assert bool(x & b) == bool(odd)
            self.stat[b].text(f'{n} {"落單" if odd else "成對"}' if n else '0').style('warm' if odd else 'ok')
            for i, v in enumerate(self.heaps):
                self.blocks[i][b].box.set(fill=C.OL if odd else C.GL, stroke=C.O if odd else C.G)
        return x

    def plain(self):
        for b in BITS:
            self.stat[b].text('').style('ghost')
            for i in range(len(self.heaps)):
                self.blocks[i][b].box.set(fill=C.PAPER, stroke=C.LINE2)


def split():
    s = Scene('3、5、6 三堆各自拆成 4 根、2 根、1 根的小組：3 是 2 加 1，5 是 4 加 1，6 是 4 加 2，三種小組各有 2 個，全部成對')
    b = _Board(s, [3, 5, 6])
    assert b.count() == 0
    for i, t in enumerate(('3 = 2 + 1', '5 = 4 + 1', '6 = 4 + 2')):
        v = [3, 5, 6][i]
        s.mono(452, b.y + i * ROW + 19, f'{t[0]} = {v:03b}', fs=16, anchor='start', fill=C.INK3)
    s.mono(452, b.base + 18, 's = 000', fs=16, anchor='start', fill=C.G, fw=700)
    s.label(452, b.y - 18, '二進位', fs=14, anchor='start', fill=C.MUTED)
    return s


def judge():
    s = Scene('依序判斷三筆測資：5 7 2 5 與 4 1 都有落單的小組，先手取完一步後可以讓全部小組成對；3 5 6 全部成對，後手必勝')
    cases = [[5, 7, 2, 5], [4, 1], [3, 5, 6]]
    moves = [(0, 0), (0, 1), None]
    title = s.label(14, -14, '第 1 筆測資', fs=16, anchor='start', fw=700)
    res = s.pill(560, 60, '先手必勝', 'okfill', fs=17, w=130, h=38).hide()
    xs = s.mono(560, 112, '', fs=18, fw=700)
    boards = [_Board(s, c, y=44) for c in cases]
    for q in boards[1:]:
        q.root.hide()
    for k, (b, mv) in enumerate(zip(boards, moves)):
        if k:
            boards[k - 1].root.hide()
            res.hide()
            xs.set(text='')
            s.phase(260)
            b.root.show()
            title.set(text=f'第 {k + 1} 筆測資')
        if k == 0:
            s.step('每一列是一堆棍子，每一堆都拆成 4 根、2 根、1 根的小組，同樣大小的小組放在同一行。接著看每一行的小組能不能兩兩成對。')
        else:
            s.phase(420)
        x = b.count()
        first = x != 0
        xs.set(text=f's = {x:03b} = {x}', fill=C.O if first else C.G)
        res.text('先手必勝' if first else '後手必勝').style('warmfill' if first else 'okfill')
        res.show()
        odd = [str(q) for q in BITS if x & q]
        heaps = '、'.join(map(str, b.heaps))
        if first:
            s.step(f'第 {k + 1} 筆是 {heaps}：{" 根與 ".join(odd)} 根的小組落單，對應的位元是 1，`s` = {x} 不是 0，先手必勝。')
            i, to = mv
            top = max(q for q in BITS if x & q)
            old = b.heaps[i]
            assert old & top and to == old ^ x
            b.draw(hot=(i,))
            s.phase(520)
            b.heaps[i] = to
            b.draw(hot=(i,))
            assert b.count() == 0
            res.hide()
            xs.set(text=f's = 000 = 0', fill=C.G)
            tail = f'全部取走' if to == 0 else f'取走 {old - to} 根，剩 {to} 根'
            s.step(f'先手的走法：最大的落單小組是 {top} 根，在第 {i + 1} 堆。把這一堆的 {old} 根{tail}，所有小組就都成對，留給對手 `s` = 0 的局面。')
        else:
            s.step(f'第 {k + 1} 筆是 {heaps}：三種小組都成對，`s` = 0。先手無論怎麼取，都會讓某一種小組落單，後手必勝。')
    return s


def play():
    s = Scene('從 3 5 6 開始實際玩一局：先手每取一次就讓某些小組落單，後手都能恢復成對，最後由後手取走最後一根')
    b = _Board(s, [3, 5, 6], y=44)
    who = s.pill(560, 60, '輪到先手', 'pale', fs=16, w=130, h=36)
    xs = s.mono(560, 110, 's = 000', fs=18, fw=700, fill=C.G)
    b.count()
    s.step('從第 3 筆測資的 3、5、6 開始玩，所有小組都成對，輪到先手。看後手如何讓先手永遠面對成對的局面。')
    moves = [(2, 2), (1, 1), (0, 0), (2, 1), (1, 0), (2, 0)]
    for k, (i, to) in enumerate(moves):
        first = k % 2 == 0
        old = b.heaps[i]
        x0 = 0
        for v in b.heaps:
            x0 ^= v
        if not first:
            assert to == old ^ x0 and old & max(q for q in BITS if x0 & q)
        assert to < old
        b.draw(hot=(i,))
        s.phase(520)
        b.heaps[i] = to
        b.draw(hot=(i,))
        x = b.count()
        assert (x != 0) == first
        xs.set(text=f's = {x:03b}', fill=C.O if x else C.G)
        who.text('輪到後手' if first else '輪到先手').style('warm' if first else 'pale')
        act = f'從第 {i + 1} 堆取走 {old - to} 根' + (f'，剩 {to} 根' if to else '，這一堆取完了')
        odd = ' 根與 '.join(str(q) for q in BITS if x & q)
        if first:
            s.step(f'先手{act}。現在 {odd} 根的小組落單。')
        elif k < len(moves) - 1:
            top = max(q for q in BITS if x0 & q)
            s.step(f'最大的落單小組是 {top} 根，在第 {i + 1} 堆。後手{act}，所有小組又都成對。')
        else:
            who.text('後手獲勝').style('okfill')
            s.step(f'後手{act}。棍子全部取完，後手取走最後一根，獲勝。')
    assert b.heaps == [0, 0, 0]
    return s
