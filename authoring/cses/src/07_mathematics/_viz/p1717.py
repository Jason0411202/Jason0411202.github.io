from itertools import permutations

from viz import *

N = 4


def _derange(n):
    """n 個人的全部錯排。p[j - 1] 是禮物 j 送給誰。"""
    return [p for p in permutations(range(1, n + 1)) if all(v != j for j, v in enumerate(p, 1))]


def _count(n):
    dp = [1, 0] + [0] * (n - 1)
    for i in range(2, n + 1):
        dp[i] = (i - 1) * (dp[i - 1] + dp[i - 2])
    assert all(dp[i] == len(_derange(i)) for i in range(n + 1))
    return dp


class _Ban:
    """不能送的對象：紅色虛線加上叉。叉放在靠近禮物的位置，不與交叉的線重疊。"""
    T = 0.24

    def __init__(self, s, x1, y1, x2, y2):
        self.y1, self.y2 = y1, y2
        self.l = s.line(x1, y1, x2, y2, stroke=C.R, sw=2, dash='5 5')
        self.m = s.mark(x1 + (x2 - x1) * self.T, y1 + (y2 - y1) * self.T, False, r=9)

    def to(self, x1, x2):
        self.l.set(x1=x1, x2=x2)
        self.m.move(x1 + (x2 - x1) * self.T)
        return self

    def show(self, on=True):
        for q in (self.l, self.m):
            q.show() if on else q.hide()
        return self


def cases():
    dp = _count(N)
    k = 2
    s = Scene('4 個人的錯排：禮物 1 送給小孩 2 之後，禮物 2 送給小孩 1 時剩下 2 個人的錯排；不送給小孩 1 時，把小孩 1 與小孩 2 對調位置，就是 3 個人的錯排')
    X = lambda j: 130 + (j - 1) * 130
    yt, yb = 20, 160
    t0, t1 = yt + 22, yb - 24
    s.label(24, yt, '禮物', fs=15, fill=C.MUTED, anchor='start')
    s.label(24, yb, '小孩', fs=15, fill=C.MUTED, anchor='start')
    frame = s.rect(X(3) - 50, yt - 30, X(4) - X(3) + 100, yb - yt + 60, fill='none', stroke=C.V, sw=2.4, rx=12, op=0)
    ftxt = s.label((X(3) + X(4)) / 2, yb + 48, '', fs=16, fill=C.V, fw=700, op=0)
    ban = {j: _Ban(s, X(j), t0, X(j), t1) for j in range(1, N + 1)}
    pick = {j: s.arrow(X(1) + 14, t0, X(j) - 12, t1, stroke=C.V, sw=2.6, head=10, op=0) for j in range(2, N + 1)}
    pair = s.arrow(X(1), t0, X(1), t1, stroke=C.LINE2, sw=2.6, head=10, op=0)
    ask = s.line(X(k) - 12, t0, X(1) + 12, t1, stroke=C.O, sw=2.4, dash='3 6', op=0)
    swap = s.arrow(X(k) - 12, t0, X(1) + 14, t1, stroke=C.O, sw=2.8, head=10, op=0)
    way = {2: 3, 3: 4, 4: 1}
    slot = {1: k, 3: 3, 4: 4}
    assert (k, *[way[j] for j in (2, 3, 4)]) in _derange(N) and all(slot[way[j]] != j for j in way)
    go = {j: s.arrow(X(j) + (12 if slot[v] > j else -12), t0, X(slot[v]) - (12 if slot[v] > j else -14), t1, stroke=C.G, sw=2.8, head=10, op=0)
          for j, v in way.items()}
    gift = {j: s.cell(X(j) - 22, yt - 18, 44, 36, j, 'plain', fs=18) for j in range(1, N + 1)}
    kid = {j: s.cell(X(j) - 20, yb - 20, 40, 40, j, 'plain', fs=18, rx=20) for j in range(1, N + 1)}
    tag = s.mono(X(k), yb + 34, 'k', fs=17, fill=C.V, fw=700, op=0)
    fy = 268
    s.mono(60, fy, 'dp[4] =', fs=18, anchor='start', fw=700)
    box = {}
    for name, x, w in (('k 的選法', 160, 76), ('情況一', 282, 104), ('情況二', 418, 104)):
        box[name] = s.cell(x, fy - 22, w, 44, '', 'ghost', fs=18)
        s.label(x + w / 2, fy + 38, name, fs=14, fill=C.MUTED)
    s.mono(250, fy, '×', fs=19)
    s.mono(270, fy, '(', fs=24)
    s.mono(402, fy, '+', fs=19)
    s.mono(534, fy, ')', fs=24)
    s.step('上排是 4 個小孩帶來的禮物，下排是收禮物的小孩。紅色虛線連到禮物的主人，代表不能送給自己。目標是算出 `dp[4]`，也就是合法分法的個數。')
    for j in pick:
        pick[j].show()
    gift[1].style('soft')
    ban[1].show(False)
    s.phase(900)
    for j in (3, 4):
        pick[j].hide()
    tag.show()
    box['k 的選法'].text(N - 1).style('soft')
    s.step('先決定禮物 1 送給誰，令對象是小孩 k。k 不能是 1，所以有 3 種選法。以下看 k = 2，另外兩種的推論相同。')
    gift[1].style('dim')
    kid[k].style('dim')
    pick[k].set(stroke=C.LINE2)
    ban[k].show(False)
    tag.hide()
    s.phase(600)
    gift[k].style('warm')
    ask.show()
    s.step('禮物 1 與小孩 2 已經配對，改成灰色。接著看小孩 2 帶來的禮物 2，依照是否送給小孩 1 分成兩種情況。')
    ask.hide()
    swap.show()
    kid[1].style('warm')
    s.phase(700)
    frame.show()
    ftxt.set(text='2 個人的錯排').show()
    box['情況一'].text('dp[2]').style('soft')
    s.step('情況一：禮物 2 送給小孩 1，兩人互換禮物。剩下 3 與 4，仍然不能送給自己，就是 2 個人的錯排，有 `dp[2]` 種。')
    frame.hide()
    ftxt.hide()
    swap.hide()
    kid[1].style('plain')
    gift[k].style('plain')
    pick[k].hide()
    ban[k].to(X(k), X(1))
    s.phase(300)
    ban[k].show()
    s.step('情況二：禮物 2 不送給小孩 1，所以在兩者之間也畫上紅線。剩下的 3 份禮物各有一條紅線，連到 3 個不同的小孩。')
    kid[k].move(y=yb + 26)
    s.phase(300)
    kid[1].move(x=X(k) - 20)
    kid[k].move(x=X(1) - 20)
    ban[k].to(X(k), X(k))
    s.phase(800)
    kid[k].move(y=yb - 20)
    s.phase(300)
    pair.show()
    frame.set(x=X(2) - 50, width=X(4) - X(2) + 100).show()
    ftxt.set(text='3 個人的錯排', x=X(3)).show()
    box['情況二'].text('dp[3]').style('soft')
    s.step('把小孩 1 與小孩 2 對調位置，三條紅線又都是垂直的。紫框內的條件與 3 個人的錯排完全相同，有 `dp[3]` 種。')
    for j in go:
        go[j].show()
        s.phase(400)
    s.step('例如禮物 2、3、4 依序送給小孩 3、4、1。三條綠線都沒有與紅線重合，正是 3 個人的其中一種錯排。')
    for j in go:
        go[j].hide()
    frame.hide()
    ftxt.hide()
    pair.hide()
    kid[k].move(y=yb + 26)
    s.phase(300)
    kid[1].move(x=X(1) - 20)
    kid[k].move(x=X(k) - 20)
    s.phase(700)
    kid[k].move(y=yb - 20)
    s.phase(300)
    gift[1].style('soft')
    kid[k].style('plain')
    pick[k].set(stroke=C.V)
    for j in pick:
        pick[j].show()
    for b in box.values():
        b.style('ok')
    assert dp[4] == 3 * (dp[2] + dp[3])
    s.step('k 換成 3 或 4 時，同樣有 `dp[2]` + `dp[3]` 種分法。k 有 3 種選法，所以 `dp[4]` = 3 × (`dp[2]` + `dp[3]`)。')
    return s


def _mini(parent, x, y, p, k):
    """一種分法的小圖：上排是禮物，下排是小孩，線連到收到禮物的人。"""
    n, dx, w, h = len(p), 29, 124, 70
    g = parent.g(x, y)
    g.box = g.rect(0, 0, w, h, fill=C.WHITE, stroke=C.LINE, sw=1.2, rx=7)
    X = lambda j: w / 2 + (j - (n + 1) / 2) * dx
    for j, v in enumerate(p, 1):
        color, sw = (C.V, 2.4) if j == 1 else (C.O, 2.4) if j == k else (C.LINE2, 1.8)
        g.line(X(j), 24, X(v), 46, stroke=color, sw=sw)
    for j in range(1, n + 1):
        g.rect(X(j) - 9, 5, 18, 18, fill=C.PAPER2, stroke=C.LINE2, sw=1, rx=3)
        g.mono(X(j), 14, j, fs=13, fw=600)
        g.circle(X(j), 56, 9.5, fill=C.PAPER2, stroke=C.LINE2, sw=1)
        g.mono(X(j), 56, j, fs=13, fw=600)
    return g


def run():
    dp = _count(N)
    assert dp == [1, 0, 1, 2, 9]
    s = Scene('dp[0] 到 dp[4] 依序是 1、0、1、2、9。每個人數的錯排依 k 分列，每一列由情況一的 dp[i-2] 種與情況二的 dp[i-1] 種組成')
    x0, cw, gap = 74, 84, 26
    X = lambda i: x0 + i * (cw + gap)
    s.mono(20, 48, 'dp', fs=17, fill=C.MUTED, anchor='start', fw=600)
    cell = []
    for i in range(N + 1):
        s.mono(X(i) + cw / 2, 12, i, fs=14, fill=C.MUTED)
        cell.append(s.cell(X(i), 26, cw, 44, dp[i] if i < 2 else '', 'idle' if i < 2 else 'ghost', fs=20))
    form = s.mono(20, 98, '', fs=17, anchor='start', fw=600)
    hy, gy, dy, c1, c2 = 134, 172, 78, 90, 262
    h1 = s.label(c1 + 62, hy, '情況一：與小孩 k 互換', fs=14, fill=C.INK3)
    h2 = s.label(c2 + 128, hy, '情況二：禮物 k 送給其他人', fs=14, fill=C.INK3)
    n1 = s.mono(c1 + 62, hy + 21, '', fs=15, fill=C.T, fw=700)
    n2 = s.mono(c2 + 128, hy + 21, '', fs=15, fill=C.T, fw=700)
    ks = [s.mono(20, gy + r * dy + 35, f'k = {r + 2}', fs=16, fill=C.V, anchor='start', fw=700) for r in range(N - 1)]
    sums = [s.mono(540, gy + r * dy + 35, '', fs=16, anchor='start', fw=600) for r in range(N - 1)]
    zero = {}
    for r in range(N - 1):
        zero[r, 1] = s.label(c1 + 62, gy + r * dy + 35, '0 種', fs=15, fill=C.FAINT)
        zero[r, 2] = s.label(c2 + 128, gy + r * dy + 35, '0 種', fs=15, fill=C.FAINT)
    for q in [h1, h2, *ks, *sums, *zero.values()]:
        q.hide()
    intro = s.g(0, 0)
    for x, i, text in ((74, 0, '不必送禮物'), (344, 1, '只能送給自己')):
        intro.rect(x, 128, 250, 118, fill=C.WHITE, stroke=C.LINE, sw=1.2, rx=8)
        intro.label(x + 16, 150, f'{i} 個人', fs=16, fw=700, anchor='start')
        intro.label(x + 16, 186, text, fs=15, fill=C.INK3, anchor='start')
        intro.label(x + 16, 218, f'{dp[i]} 種分法', fs=16, fill=C.G if dp[i] else C.R, fw=700, anchor='start')
    intro.cell(528, 140, 26, 26, 1, 'plain', fs=15, rx=4)
    intro.cell(528, 208, 26, 26, 1, 'plain', fs=15, rx=13)
    intro.line(541, 170, 541, 204, stroke=C.R, sw=2, dash='4 4')
    intro.mark(541, 187, False, r=8)
    intro.label(20, 274, '接下來的小圖：上排是禮物，下排是小孩。', fs=14, fill=C.MUTED, anchor='start')
    for x, a, b in ((20, C.V, '禮物 1，送給小孩 k'), (230, C.O, '小孩 k 帶來的禮物'), (430, C.LINE2, '其餘的禮物')):
        intro.line(x, 302, x + 28, 302, stroke=a, sw=2.8)
        intro.label(x + 36, 302, b, fs=14, fill=C.INK3, anchor='start')
    s.step('`dp[i]` 是 i 個人的錯排數。只有 1 個人時只能拿到自己的禮物，所以 `dp[1]` = 0。沒有人時唯一的分法是什麼都不做，所以 `dp[0]` = 1。')
    intro.hide()
    h1.show()
    h2.show()
    old = []
    for i in range(2, N + 1):
        for g in old:
            g.hide()
        for q in [*ks, *sums, *zero.values()]:
            q.hide()
        old = []
        allp = _derange(i)
        groups = {k: ([p for p in allp if p[0] == k and p[k - 1] == 1], [p for p in allp if p[0] == k and p[k - 1] != 1]) for k in range(2, i + 1)}
        for c in cell:
            c.style('ghost' if c.t.text == '' else 'idle')
        cell[i - 2].style('teal')
        cell[i - 1].style('teal')
        cell[i].style('soft')
        n1.set(text=f'dp[{i - 2}] = {dp[i - 2]}')
        n2.set(text=f'dp[{i - 1}] = {dp[i - 1]}')
        form.set(text=f'dp[{i}] = {i - 1} × (dp[{i - 2}] + dp[{i - 1}]) = {i - 1} × ({dp[i - 2]} + {dp[i - 1]})')
        for r, k in enumerate(range(2, i + 1)):
            a, b = groups[k]
            assert len(a) == dp[i - 2] and len(b) == dp[i - 1]
            ks[r].show()
            s.phase(350)
            for p in a:
                old.append(_mini(s, c1, gy + r * dy, p, k))
            for t, p in enumerate(b):
                old.append(_mini(s, c2 + (66 if len(b) == 1 else t * 132), gy + r * dy, p, k))
            if not a:
                zero[r, 1].show()
            if not b:
                zero[r, 2].show()
            sums[r].set(text=f'{len(a)} + {len(b)} = {len(a) + len(b)}').show()
            if i == N and r == 0:
                s.step('i = 4、k = 2：情況一剩下 3 與 4 互換，有 `dp[2]` = 1 種；情況二是 3 個人的錯排，有 `dp[3]` = 2 種。這一列共 3 種。')
        if i < N:
            s.phase(500)
            cell[i].text(dp[i]).style('on')
        if i == 2:
            s.step('i = 2：k 只能是 2。情況一是兩人互換，剩下 0 個人，有 `dp[0]` = 1 種；情況二有 `dp[1]` = 0 種。`dp[2]` = 1 × (1 + 0) = 1。')
        elif i == 3:
            s.step('i = 3：k 可以是 2 或 3，共兩列。情況一剩下 1 個人，有 `dp[1]` = 0 種；情況二是 2 個人的錯排，有 `dp[2]` = 1 種。`dp[3]` = 2 × (0 + 1) = 2。')
        else:
            s.step('k = 3 與 k = 4 也各有 1 + 2 = 3 種，三列的分法都不相同，因為禮物 1 送給不同的小孩。')
    assert len(old) == 9
    cell[N].text(dp[N]).style('okfill')
    for g in old:
        g.box.set(fill=C.GL, stroke=C.G)
    s.step('3 列各 3 種，`dp[4]` = 3 × (1 + 2) = 9，圖中就是 4 個人的全部錯排，與範例的輸出相同。')
    return s
