from viz import *

CASES = [[0, 2, 1], [1, 1, 1, 1], [5, 3]]
OUT = ['first', 'second', 'first']


def _xor(balls):
    """偶數階球數的 XOR，balls[0] 是第 1 階。"""
    x = 0
    for k, v in enumerate(balls, 1):
        if k % 2 == 0:
            x ^= v
    return x


def _moves(balls):
    """所有合法的一步之後的局面。"""
    for k in range(1, len(balls)):
        for c in range(1, balls[k] + 1):
            t = list(balls)
            t[k] -= c
            t[k - 1] += c
            yield t


class _Stairs:
    """階梯由左到右升高，第 1 階在最左邊。偶數階畫成青色，球放在每一階的上面，下方的格子是球數。"""

    def __init__(self, s, balls, x, base, w=104, h=30, r=10, per=4, cell=(46, 34), fs=14, name=True):
        self.s, self.x, self.base, self.w, self.h, self.r, self.per = s, x, base, w, h, r, per
        self.n = len(balls)
        self.g = g = s.g(0, 0, op=1)
        self.cnt = {}
        for k in range(1, self.n + 1):
            even = k % 2 == 0
            g.rect(x + (k - 1) * w, base - k * h, w, k * h, fill=C.TL if even else C.PAPER2, stroke=C.T if even else C.LINE2, sw=1.6)
            g.label(x + (k - 0.5) * w, base - 15, f'第 {k} 階' if name else k, fs=fs, fill=C.T if even else C.MUTED, fw=600 if even else None)
            self.cnt[k] = g.cell(x + (k - 0.5) * w - cell[0] / 2, base + 10, cell[0], cell[1], balls[k - 1], 'teal' if even else 'idle', 17)
        self.on = {k: [] for k in range(1, self.n + 1)}
        for k, v in enumerate(balls, 1):
            for j in range(v):
                b = g.g(*self.spot(k, j))
                b.dot = b.circle(0, 0, r, fill=C.INK3, stroke=C.WHITE, sw=1.4)
                self.on[k].append(b)

    def spot(self, k, j):
        """第 k 階第 j 顆球的位置，由左到右、由下往上排。"""
        step = self.r * 2 + 3
        left = self.x + (k - 0.5) * self.w - (self.per - 1) / 2 * step
        return left + j % self.per * step, self.base - k * self.h - self.r - 2 - j // self.per * step

    def balls(self):
        return [len(self.on[k]) for k in range(1, self.n + 1)]

    def paint(self, bs, color):
        for b in bs:
            b.dot.set(fill=color)

    def shift(self, k, c, color=C.O, play=True):
        """把第 k 階最後放上的 c 顆球移到第 k - 1 階，回傳移動的球。"""
        assert k >= 2 and 1 <= c <= len(self.on[k])
        bs = self.on[k][-c:]
        self.on[k] = self.on[k][:-c]
        self.paint(bs, color)
        if play:
            self.s.phase(520)
        spots = []
        for b in bs:
            self.on[k - 1].append(b)
            spots.append(self.spot(k - 1, len(self.on[k - 1]) - 1))
        for b, (x, y) in zip(bs, spots):
            b.move(x=x)
        if play:
            self.s.phase(420)
        for b, (x, y) in zip(bs, spots):
            b.move(y=y)
        for q in (k, k - 1):
            self.cnt[q].text(len(self.on[q]))
        return bs


def cancel():
    s = Scene('對手把 2 顆球從第 3 階移進第 2 階，第 2 階由 2 顆變成 4 顆；再把同樣的 2 顆往下移到第 1 階，第 2 階恢復成 2 顆')
    titles = ['原本的局面', '對手把 2 顆移進第 2 階', '把同樣的 2 顆再往下移']
    w, span = 66, 250
    for q in range(3):
        x = 14 + q * span
        b = _Stairs(s, [1, 2, 2], x, 190, w=w, h=30, r=8, per=3, fs=14)
        if q >= 1:
            b.shift(3, 2, play=False)
        if q == 2:
            b.shift(2, 2, play=False)
        assert b.balls() == [[1, 2, 2], [1, 4, 0], [3, 2, 0]][q]
        s.label(x + w * 1.5, 18, titles[q], fs=15, fw=700)
        good = q != 1
        s.label(x + w * 1.5, 256, ['第 2 階有 2 顆', '第 2 階變成 4 顆', '第 2 階恢復成 2 顆'][q], fs=15, fw=600, fill=C.T if good else C.O)
        if q == 1:
            b.cnt[2].style('warm')
        if q:
            s.arrow(x - 44, 132, x - 10, 132, stroke=C.INK3, sw=2.4, head=9)
    return s


def run():
    s = Scene('三筆測資的階梯：0 2 1 先手每一步都讓偶數階球數的 XOR 回到 0 而獲勝；1 1 1 1 一開始就是 0，由後手獲勝；5 3 先手把第 2 階全部移下即獲勝')
    x0, base = 14, 236
    title = s.label(x0, 14, '第 1 筆測資', fs=16, anchor='start', fw=700)
    boards = [_Stairs(s, c, x0, base) for c in CASES]
    for b in boards[1:]:
        b.g.hide()
    res = s.pill(560, 66, '先手必勝', 'okfill', fs=17, w=130, h=38).hide()
    who = s.label(560, 108, '', fs=16, fw=600)
    s.label(560, 146, '偶數階球數的 XOR', fs=14, fill=C.MUTED)
    xs = s.mono(560, 176, '', fs=19, fw=700)

    def show(b, final=False):
        p = b.balls()
        ev = [str(v) for k, v in enumerate(p, 1) if k % 2 == 0]
        x = _xor(p)
        xs.set(text=f's = {x}' if len(ev) == 1 else f's = {" XOR ".join(ev)} = {x}', fill=C.O if x else C.G)
        return x

    def move(b, k, c, turn, back):
        """第 turn 位玩家移動一次，移動的球維持橙色到下一次移動。back 為 True 時，移動之後 s 應該是 0。"""
        for v in b.on.values():
            b.paint(v, C.INK3)
        who.set(text=f'{"先手" if turn == 1 else "後手"}移動 {c} 顆', fill=C.V if turn == 1 else C.T)
        b.shift(k, c)
        s.phase(320)
        x = show(b)
        assert (x == 0) == back
        return x

    # 第 1 筆
    b = boards[0]
    show(b)
    s.step('圓點是球，下方的格子是每一階的球數。每次選第 2 階以上的一階，把一顆以上的球往左移到下一階。青色是偶數階，`s` 是青色格子的 XOR。')
    assert show(b) == 2
    res.text('先手必勝').style('warmfill').show()
    s.step('第 1 筆是 0、2、1。偶數階只有第 2 階，球數是 2，所以 `s` = 2 不是 0，先手必勝。')
    res.hide()
    move(b, 2, 2, 1, True)
    s.step('先手把第 2 階的 2 顆全部移到第 1 階，`s` 變成 0。橙色是剛移動過的球。')
    move(b, 3, 1, 2, False)
    s.step('後手只剩一種走法：把第 3 階的 1 顆移到第 2 階。這顆球進入偶數階，`s` 變成 1。')
    move(b, 2, 1, 1, True)
    assert b.balls() == [3, 0, 0]
    res.text('先手獲勝').style('okfill').show()
    s.step('先手把同一顆球再移到第 1 階，`s` 又回到 0。所有的球都在第 1 階，後手無法行動，先手獲勝。')

    def nxt(k):
        boards[k - 1].g.hide()
        res.hide()
        who.set(text='')
        xs.set(text='')
        s.phase(260)
        boards[k].g.show()
        title.set(text=f'第 {k + 1} 筆測資')
        s.phase(420)
        return boards[k]

    # 第 2 筆
    b = nxt(1)
    assert show(b) == 0
    assert all(_xor(t) and any(_xor(u) == 0 for u in _moves(t)) for t in _moves(CASES[1]))
    res.text('後手必勝').style('okfill').show()
    s.step('第 2 筆是 1、1、1、1。第 2 階與第 4 階各有 1 顆，`s` = 1 XOR 1 = 0，後手必勝。')
    res.hide()
    x = move(b, 3, 1, 1, False)
    s.step(f'例如先手把第 3 階的球移進第 2 階，第 2 階變成 2 顆，`s` = 2 XOR 1 = {x}，不再是 0。')
    move(b, 2, 1, 2, True)
    s.step('後手把同一顆球再移到第 1 階，第 2 階恢復成 1 顆，`s` 回到 0。先手換成其他走法，後手也都能讓 `s` 回到 0。')

    # 第 3 筆
    b = nxt(2)
    assert show(b) == 3
    res.text('先手必勝').style('warmfill').show()
    s.step('第 3 筆是 5、3。偶數階只有第 2 階，球數是 3，所以 `s` = 3 不是 0，先手必勝。')
    res.hide()
    move(b, 2, 3, 1, True)
    assert b.balls() == [8, 0]
    res.text('先手獲勝').style('okfill').show()
    s.step('先手把第 2 階的 3 顆全部移到第 1 階，`s` 變成 0。後手立即無法行動，先手獲勝。三筆的輸出依序是 `first`、`second`、`first`。')
    assert [('first' if _xor(c) else 'second') for c in CASES] == OUT
    return s
