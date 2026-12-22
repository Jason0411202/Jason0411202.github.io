from viz import *

CASES = [[5, 7, 2, 5], [4, 1], [4, 4, 4]]
OUT = ['first', 'first', 'second']


def _mex(vals):
    m = 0
    while m in vals:
        m += 1
    return m


def sg():
    s = Scene('一堆 0 到 8 根的 SG 值：每次看左邊最多三格，0 到 3 之中沒有出現的最小值就是這一格的 SG 值，依序是 0、1、2、3 循環')
    n = 9
    x0, y0, y1 = 84, 26, 146
    a = s.arr(x0, y0, [''] * n, size=48, gap=8, first=0, style='ghost', fs=21)
    s.label(x0 - 14, y0 + 24, 'SG 值', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, y0 + 60, '根數', fs=13, fill=C.MUTED, anchor='end')
    pick = s.cells(x0, y1, [0, 1, 2, 3], size=48, gap=8, fs=21)
    s.label(x0 - 14, y1 + 24, '候選', fs=14, fill=C.MUTED, anchor='end')
    s.label(pick[3].x + 66, y1 + 13, '紫框內出現過的值劃掉，', fs=14, fill=C.MUTED, anchor='start')
    s.label(pick[3].x + 66, y1 + 35, '剩下的最小值就是 SG 值', fs=14, fill=C.MUTED, anchor='start')
    cut = [s.line(c.x + 9, c.y + 39, c.x + 39, c.y + 9, stroke=C.MUTED, sw=2.4, cap='round', op=1).hide() for c in pick]
    f = a.frame(0, 0).hide()
    a[0].text(0).style('okfill')
    g = [0]
    s.step('上排每一格是一堆的根數，格子裡要填這一堆的 SG 值，綠色是剛確定的值。0 根時沒有棍子可取，無法行動，SG 值是 0。下排用來找其餘格子的 SG 值。')
    for x in range(1, n):
        lo = max(0, x - 3)
        for c, l in zip(pick, cut):
            c.style('idle')
            l.hide()
        for j in range(x):
            a[j].style('idle')
        a[x].text('?').style('on')
        a.fit(f, lo, x - 1)
        for j in range(lo, x):
            a[j].style('soft')
        s.phase(560)
        win = g[lo:x]
        for v in win:
            pick[v].style('dim')
            cut[v].show()
        s.phase(560)
        m = _mex(win)
        assert m <= 3
        pick[m].style('okfill')
        fly = s.cell(pick[m].x, pick[m].y, 48, 48, m, 'okfill', 21).hide()
        s.phase(320)
        fly.show()
        s.phase(30)
        fly.move(a[x].x, a[x].y)
        s.phase(620)
        g.append(m)
        a[x].text(m).style('okfill')
        fly.hide()
        vals = '、'.join(map(str, win))
        if x == 1:
            s.step('1 根：只能取 1 根，走到 0 根。紫框內只有 0，把候選的 0 劃掉，剩下的最小值是 1。')
        elif x == 2:
            s.step('2 根：可以走到 1 根或 0 根。紫框內是 0、1，劃掉之後，剩下的最小值是 2。')
        elif x == 3:
            s.step('3 根：可以走到左邊三格。紫框內是 0、1、2，只剩下 3 沒有劃掉，SG 值是 3。')
        elif x == 4:
            s.step(f'4 根：最多取 3 根，走不到 0 根，紫框離開了最左邊的 0。框內是 {vals}，剩下的是 0，SG 值又回到 0。')
        else:
            s.step(f'{x} 根：紫框右移一格，框內是 {vals}，剩下的是 {m}，SG 值是 {m}。')
    assert g == [x % 4 for x in range(n)]
    f.hide()
    for c, l in zip(pick, cut):
        c.style('idle')
        l.hide()
    for x in range(n):
        a[x].style('ok' if g[x] == 0 else 'idle')
    a.frame(0, 3, color=C.G, pad=3)
    a.frame(4, 7, color=C.G, pad=3)
    a.brace(0, 3, '一輪', color=C.G, fs=14)
    a.brace(4, 7, '下一輪', color=C.G, fs=14)
    s.step('從 3 根起，每次框住的三格恰好是 0 到 3 之中的三個數，缺少哪一個就填哪一個。所以 SG 值以 0、1、2、3 循環，也就是根數除以 4 的餘數。')
    return s


BITS = (4, 2, 1)
COLX = {4: 138, 2: 270, 1: 356}   # 4 根一組、2 根一組、1 根一組在畫面上的左緣
COLW = {4: 104, 2: 58, 1: 36}
REMX, ROW = 424, 46


class _Board:
    """沿用 Nim Game I 的畫法：每一堆一列，4 根一組畫成灰色，餘數拆成 2 根與 1 根的小組。"""

    def __init__(self, s, heaps, y=44):
        assert max(heaps) < 8
        self.s, self.y, self.heaps = s, y, list(heaps)
        self.root = g = s.g(0, 0, op=1)
        for b in BITS:
            g.label(COLX[b] + COLW[b] / 2, y - 18, f'{b} 根一組', fs=14, fill=C.MUTED)
        g.label(REMX + 21, y - 18, '餘數', fs=14, fill=C.MUTED)
        self.num, self.rem, self.blocks = [], [], []
        for i, v in enumerate(heaps):
            yy = y + i * ROW
            g.label(14, yy + 19, f'第 {i + 1} 堆', fs=15, anchor='start', fill=C.INK3)
            self.num.append(g.cell(78, yy, 42, 38, v, 'plain', 18))
            self.rem.append(g.cell(REMX, yy, 42, 38, v % 4, 'plain', 18))
            row = {}
            for b in BITS:
                q = g.g(COLX[b], yy, op=1)
                q.box = q.rect(0, 0, COLW[b], 38, fill=C.PAPER2 if b == 4 else C.PAPER, stroke=C.LINE if b == 4 else C.LINE2, sw=1.4, rx=8)
                step = (COLW[b] - 16) / max(1, b - 1) if b > 1 else 0
                for k in range(b):
                    xx = 8 + step * k if b > 1 else COLW[b] / 2
                    q.line(xx, 8, xx, 30, stroke=C.FAINT if b == 4 else C.INK3, sw=4, cap='round')
                row[b] = q
            self.blocks.append(row)
        self.base = y + len(heaps) * ROW + 8
        g.line(14, self.base - 4, REMX + 42, self.base - 4, stroke=C.LINE2, sw=1.6)
        g.label(14, self.base + 18, '這一行的小組數', fs=14, anchor='start', fill=C.INK3)
        g.cell(COLX[4] + COLW[4] / 2 - 33, self.base + 4, 66, 28, '不計', 'dim', 14, 14)
        self.stat = {b: g.cell(COLX[b] + COLW[b] / 2 - 33, self.base + 4, 66, 28, '', 'ghost', 14, 14) for b in (2, 1)}
        self.draw()

    def draw(self, hot=()):
        """依 heaps 顯示小組。hot 是要標成紫色的堆。"""
        for i, v in enumerate(self.heaps):
            st = 'on' if i in hot else 'plain' if v else 'dim'
            self.num[i].text(v).style(st)
            self.rem[i].text(v % 4).style('pale' if i in hot else 'plain')
            for b in BITS:
                self.blocks[i][b].show(1 if v & b else 0)

    def count(self):
        """標出 2 根與 1 根的小組是成對還是落單，回傳餘數的 XOR。"""
        x = 0
        for v in self.heaps:
            x ^= v % 4
        for b in (2, 1):
            n = sum(1 for v in self.heaps if v & b)
            odd = n % 2
            assert bool(x & b) == bool(odd)
            self.stat[b].text(f'{n} {"落單" if odd else "成對"}' if n else '0').style('warm' if odd else 'ok')
            for row in self.blocks:
                row[b].box.set(fill=C.OL if odd else C.GL, stroke=C.O if odd else C.G)
        return x


def judge():
    s = Scene('依序判斷 5 7 2 5、4 1、4 4 4 三筆測資：4 根一組不計入，只看餘數拆成的 2 根與 1 根小組是否成對，前兩筆落單由先手獲勝，第三筆由後手獲勝')
    moves = [(0, 1), (1, 1), None]
    title = s.label(14, -14, '第 1 筆測資', fs=16, anchor='start', fw=700)
    res = s.pill(566, 60, '先手必勝', 'okfill', fs=17, w=130, h=38).hide()
    who = s.label(566, 60, '', fs=16, fw=600, fill=C.V)
    xs = s.mono(566, 112, '', fs=18, fw=700)
    boards = [_Board(s, c) for c in CASES]
    for q in boards[1:]:
        q.root.hide()
    for k, (b, mv) in enumerate(zip(boards, moves)):
        if k:
            boards[k - 1].root.hide()
            res.hide()
            who.set(text='')
            xs.set(text='')
            s.phase(260)
            b.root.show()
            title.set(text=f'第 {k + 1} 筆測資')
            s.phase(420)
        else:
            s.step('每一列是一堆棍子。先框出灰色的 4 根一組，剩下的餘數再拆成 2 根與 1 根的小組。灰色不計入，只看 2 根與 1 根的小組能不能兩兩成對。')
        x = b.count()
        first = x != 0
        assert first == (OUT[k] == 'first')
        xs.set(text=f's = {x:02b} = {x}', fill=C.O if first else C.G)
        res.text('先手必勝' if first else '後手必勝').style('warmfill' if first else 'okfill')
        res.show()
        heaps = '、'.join(map(str, b.heaps))
        rem = '、'.join(str(v % 4) for v in b.heaps)
        if first:
            odd = [q for q in (2, 1) if x & q]
            assert odd == [1]
            n = sum(1 for v in b.heaps if v & 1)
            s.step(f'第 {k + 1} 筆是 {heaps}，餘數是 {rem}。1 根的小組有 {n} 個，落單，`s` = {x} 不是 0，先手必勝。')
            i, take = mv
            r = b.heaps[i] % 4
            assert take == r - (r ^ x) and 1 <= take <= 3
            res.hide()
            who.set(text=f'先手取走 {take} 根')
            b.draw(hot=(i,))
            s.phase(520)
            b.heaps[i] -= take
            b.draw(hot=(i,))
            assert b.count() == 0
            xs.set(text='s = 00 = 0', fill=C.G)
            left = '、'.join(map(str, b.heaps))
            s.step(f'先手的走法：第 {i + 1} 堆有一個落單的 1 根小組，把它取走，留下 {left}。沒有小組落單了，留給對手 `s` = 0 的局面。')
        else:
            s.step(f'第 {k + 1} 筆是 {heaps}。每一堆都剛好是 4 根一組，餘數全部是 0，沒有任何落單的小組，`s` = 0，後手必勝。三筆的輸出依序是 `first`、`first`、`second`。')
    return s


def reply():
    s = Scene('4 4 4 的一局：先手從三堆依序取 1、2、3 根，後手每次從同一堆取走剩下的 3、2、1 根，最後一根由後手取走')
    x0, step = 96, 38
    no = iter('①②③④⑤⑥')
    left = [4, 4, 4]
    for i, k in enumerate((1, 2, 3)):
        y = 14 + i * 84
        s.label(x0 - 18, y + 46, f'第 {i + 1} 堆', fs=16, anchor='end', fill=C.INK3)
        x = x0
        for who, c, style, color in (('先手', k, 'soft', C.V), ('後手', 4 - k, 'teal', C.T)):
            assert 1 <= c <= 3
            w = max(c * step + 14, 52)
            fill, stroke, _, sw = STYLES[style]
            s.rect(x, y + 22, w, 48, fill=fill, stroke=stroke, sw=sw, rx=9)
            for j in range(c):
                xx = x + w / 2 + (j - (c - 1) / 2) * step
                s.line(xx, y + 32, xx, y + 60, stroke=color, sw=5, cap='round')
            left[i] -= c
            s.label(x + w / 2, y + 8, f'{next(no)} {who}取 {c} 根', fs=15, fill=color, fw=600)
            x += w + (74 if who == '先手' else 0)
        s.label(x + 28, y + 46, f'{k} + {4 - k} = 4，這一堆取完', fs=15, anchor='start', fill=C.INK3)
    assert left == [0, 0, 0]
    return s
