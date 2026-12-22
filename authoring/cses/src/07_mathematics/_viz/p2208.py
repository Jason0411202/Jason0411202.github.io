from viz import *

CASES = [[1, 2, 3], [2, 2], [5, 5, 4, 5]]
OUT = ['first', 'second', 'first']


class _Coins:
    """每一堆由下往上排，每列兩枚。數量是奇數的堆，最上面會有一枚落單，畫成橙色。"""

    def __init__(self, s, heaps, x, base, w=96, r=14):
        self.s, self.heaps, self.x, self.base, self.w, self.r = s, list(heaps), x, base, w, r
        self.g = g = s.g(0, 0, op=1)
        g.line(x - 8, base, x + len(heaps) * w - 8, base, stroke=C.LINE2, sw=2)
        self.num, self.c = [], []
        for i, v in enumerate(heaps):
            g.label(x + i * w + 40, base + 16, f'第 {i + 1} 堆', fs=14, fill=C.MUTED)
            self.num.append(g.cell(x + i * w + 17, base + 30, 46, 34, v, 'plain', 18))
            self.c.append([])
            for j in range(v):
                b = g.g(*self.spot(i, j), op=1)
                b.dot = b.circle(0, 0, r, fill=C.GL, stroke=C.G, sw=2)
                self.c[i].append(b)
        self.paint()

    def spot(self, i, j):
        return self.x + i * self.w + 40 + (-17 if j % 2 == 0 else 17), self.base - self.r - 4 - j // 2 * (2 * self.r + 4)

    def paint(self):
        """成對的硬幣是綠色，落單的一枚是橙色。回傳奇數堆的編號，從 0 開始。"""
        odd = []
        for i, v in enumerate(self.heaps):
            for j, b in enumerate(self.c[i][:v]):
                single = v % 2 == 1 and j == v - 1
                b.dot.set(fill=C.O if single else C.GL, stroke=C.O if single else C.G)
            self.num[i].text(v).style('warm' if v % 2 else 'ok' if v else 'dim')
            if v % 2:
                odd.append(i)
        return odd

    def take(self, idx):
        """從 idx 的每一堆各取走最上面的一枚。"""
        for i in idx:
            assert self.heaps[i] > 0
            self.c[i][self.heaps[i] - 1].dot.set(fill=C.V, stroke=C.V)
        self.s.phase(480)
        gone = []
        for i in idx:
            b = self.c[i][self.heaps[i] - 1]
            b.move(y=b.pos[1] - 46)
            gone.append(b)
            self.heaps[i] -= 1
        self.s.phase(380)
        for b in gone:
            b.hide()
        return self.paint()


def run():
    s = Scene('三筆測資的硬幣兩枚一列：1 2 3 與 5 5 4 5 都有硬幣落單，先手一次全部取走，留下成對的局面；2 2 全部成對，先手每次都會使硬幣落單，由後手獲勝')
    x0, base = 22, 168
    title = s.label(x0 - 8, -6, '第 1 筆測資', fs=16, anchor='start', fw=700)
    s.legend(x0 + 122, -6, [('ok', '成對'), ('warmfill', '落單')], fs=14)
    boards = [_Coins(s, c, x0, base) for c in CASES]
    for b in boards[1:]:
        b.g.hide()
    res = s.pill(506, 72, '先手必勝', 'okfill', fs=17, w=130, h=38).hide()
    who = s.label(506, 122, '', fs=16, fw=600)

    def judge(k):
        odd = boards[k].paint()
        assert ('first' if odd else 'second') == OUT[k]
        res.text('先手必勝' if odd else '後手必勝').style('warmfill' if odd else 'okfill').show()
        return odd

    def nxt(k):
        boards[k - 1].g.hide()
        res.hide()
        who.set(text='')
        s.phase(260)
        boards[k].g.show()
        title.set(text=f'第 {k + 1} 筆測資')
        s.phase(420)

    def turn(k, idx, name):
        res.hide()
        who.set(text=f'{name}取走 {len(idx)} 枚', fill=C.V if name == '先手' else C.T)
        return boards[k].take(idx)

    s.step('每一堆的硬幣兩枚排成一列，由下往上疊。數量是偶數的堆全部成對；數量是奇數的堆，最上面會有一枚落單，標成橙色。')
    assert judge(0) == [0, 2]
    s.step('第 1 筆是 1、2、3。第 1 堆與第 3 堆各有一枚落單，先手必勝。')
    assert turn(0, [0, 2], '先手') == [] and boards[0].heaps == [0, 2, 2]
    s.step('先手同時取走這兩枚落單的硬幣，留給後手 0、2、2，每一堆都成對。')

    nxt(1)
    assert judge(1) == []
    s.step('第 2 筆是 2、2。每一堆都成對，沒有硬幣落單，後手必勝。接著看先手為什麼無法獲勝。')
    assert turn(1, [0], '先手') == [0]
    s.step('先手至少要從一堆取走一枚，例如第 1 堆。每一堆一次最多取一枚，所以這一堆剩下的一枚就落單了。')
    assert turn(1, [0], '後手') == []
    s.step('後手取走落單的一枚，每一堆又都成對。先手再次面對沒有硬幣落單的局面。')
    assert turn(1, [1], '先手') == [1]
    s.step('先手只剩一種走法：從第 2 堆取走一枚，剩下的一枚又落單了。')
    assert turn(1, [1], '後手') == [] and boards[1].heaps == [0, 0]
    res.text('後手獲勝').style('okfill').show()
    s.step('後手取走最後一枚，獲勝。先手若一開始就從兩堆各取一枚，兩堆都會有一枚落單，後手同時取走這兩枚，仍是後手獲勝。')

    nxt(2)
    assert judge(2) == [0, 1, 3]
    s.step('第 3 筆是 5、5、4、5。三堆 5 各有一枚落單，先手必勝。')
    assert turn(2, [0, 1, 3], '先手') == [] and boards[2].heaps == [4, 4, 4, 4]
    s.step('先手同時取走這三枚，留給後手 4、4、4、4，每一堆都成對。之後後手每次使硬幣落單，先手都能全部取走。三筆的輸出依序是 `first`、`second`、`first`。')
    return s


def total():
    s = Scene('總數同樣是 2 枚：兩堆各 1 枚時兩枚都落單，先手一次取走兩枚而獲勝；一堆 2 枚時全部成對，先手只能取 1 枚，後手取走最後一枚')
    data = [([1, 1], '兩堆各 1 枚', '先手一次取走兩枚，獲勝', 'first'), ([2], '一堆 2 枚', '先手只能取一枚，後手取走最後一枚', 'second')]
    for q, (h, name, note, out) in enumerate(data):
        x = 14 + q * 364
        assert ('first' if any(v % 2 for v in h) else 'second') == out and sum(h) == 2
        s.label(x + 160, 10, name, fs=16, fw=700)
        s.label(x + 160, 36, '總數 2，是偶數', fs=14, fill=C.MUTED)
        b = _Coins(s, h, x + 160 - len(h) * 48 + 8, 112)
        b.paint()
        first = out == 'first'
        s.pill(x + 160, 206, '先手必勝' if first else '後手必勝', 'warmfill' if first else 'okfill', fs=16, w=120, h=34)
        s.label(x + 160, 242, note, fs=15, fill=C.INK3, fw=500)
        if q:
            s.line(x - 22, 0, x - 22, 254, stroke=C.LINE, dash='4 5')
    return s
