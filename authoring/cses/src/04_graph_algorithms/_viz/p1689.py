from viz import *

DR = (-2, -1, 1, 2, 2, 1, -1, -2)
DC = (1, 2, 2, 1, -1, -2, -2, -1)
SAMPLE = ['4 1 6 21 28 43 16 19', '7 22 3 44 17 20 29 42', '2 5 24 27 48 41 18 15', '23 8 45 40 25 56 47 30',
          '52 39 26 61 46 49 14 57', '9 64 53 50 55 60 31 34', '38 51 62 11 36 33 58 13', '63 10 37 54 59 12 35 32']


def _tour(x, y):
    """與 AC 程式相同的 dfs。回傳事件清單：('go', 列, 行, 第幾步, 候選)、('undo', 列, 行, 第幾步)。候選是 (還能跳到幾格, 列, 行)，依嘗試順序排列。"""
    B, log = [[0] * 8 for _ in range(8)], []

    def can(r, c):
        return 0 <= r < 8 and 0 <= c < 8 and B[r][c] == 0

    def degree(r, c):
        return sum(can(r + DR[d], c + DC[d]) for d in range(8))

    def dfs(r, c, step):
        B[r][c] = step
        cand = sorted((degree(r + DR[d], c + DC[d]), d) for d in range(8) if can(r + DR[d], c + DC[d]))
        log.append(('go', r, c, step, [(k, r + DR[d], c + DC[d]) for k, d in cand]))
        if step == 64:
            return True
        for _, d in cand:
            if dfs(r + DR[d], c + DC[d], step + 1):
                return True
        B[r][c] = 0
        log.append(('undo', r, c, step))
        return False

    assert dfs(y - 1, x - 1, 1)
    at = {B[r][c]: (r, c) for r in range(8) for c in range(8)}
    assert sorted(at) == list(range(1, 65))
    for k in range(1, 64):
        assert sorted((abs(at[k][0] - at[k + 1][0]), abs(at[k][1] - at[k + 1][1]))) == [1, 2]
    return log, B, at


RUN, FINAL, AT = _tour(2, 1)
assert all(e[0] == 'go' for e in RUN) and [' '.join(map(str, row)) for row in FINAL] == SAMPLE

SIZE = 40


class _Board:
    """8 × 8 的棋盤，列與行從 1 開始標示。walk() 走到一格並填入步數，cand() 顯示候選格子還能跳到幾格。"""

    def __init__(self, s, x=30, y=30, rows=8, cols=8, size=SIZE, fs=16):
        self.s, self.x, self.y, self.size, self.fs = s, x, y, size, fs
        self.c = {(r, c): s.cell(x + c * size, y + r * size, size - 3, size - 3, '', 'idle', fs, 4) for r in range(rows) for c in range(cols)}
        for c in range(cols):
            s.mono(x + (c + 0.5) * size - 1.5, y - 13, c + 1, fs=13, fill=C.MUTED)
        for r in range(rows):
            s.mono(x - 14, y + (r + 0.5) * size - 1.5, r + 1, fs=13, fill=C.MUTED)
        self.cur, self.shown = None, []

    def walk(self, r, c, step):
        self.clear()
        if self.cur:
            self.c[self.cur].style('soft')
        self.c[r, c].text(step).style('on')
        self.cur = (r, c)

    def undo(self, r, c, back):
        self.clear()
        self.c[r, c].text('').style('idle')
        self.cur = back
        self.c[back].style('on')

    def cand(self, items):
        self.clear()
        for k, r, c in items:
            self.c[r, c].text(k).style('warm')
            self.shown.append((r, c))

    def clear(self):
        for v in self.shown:
            if v != self.cur:
                self.c[v].text('').style('idle')
        self.shown = []


def _panel(s, x, y):
    """右側的說明：目前第幾步，以及兩種顏色的意義。"""
    s.label(x, y + 18, '目前走到第', fs=16, fill=C.INK3, anchor='start')
    step = s.var(x + 90, y, '', '', w=48, h=36, fs=18, namew=0)
    s.label(x + 148, y + 18, '步', fs=16, fill=C.INK3, anchor='start')
    s.legend(x, y + 70, [('soft', '已經走過，數字是第幾步')], fs=14)
    s.legend(x, y + 98, [('warm', '候選格子，數字是跳過去')], fs=14)
    s.label(x + 23, y + 120, '之後還能再跳到幾格', fs=14, fill=C.INK3, anchor='start')
    return step


def run():
    """範例推演：前幾步逐步示範，之後連續填滿 64 格。"""
    s = Scene('從第 1 列第 2 行出發，每一步都跳到還能再跳的格數最少的候選格子：第 4 步走進左上角，第 19 步右上角，第 32 步右下角，第 64 步填滿整個棋盤，途中沒有撤銷')
    b = _Board(s)
    step = _panel(s, 384, 34)
    go = lambda k: (b.walk(*AT[k], k), step.set(k))
    go(1)
    s.step('範例的起點是 x = 2、y = 1，也就是第 1 列第 2 行，填入 1。騎士每跳一次就填入下一個數字，目標是填滿到 64。')
    assert RUN[0][4] == [(3, 2, 0), (5, 1, 3), (7, 2, 2)]
    b.cand(RUN[0][4])
    s.step('下一步可以跳到橙色的三格。數字是跳過去之後，還能再跳到幾格沒走過的格子，分別是 3、5、7。')
    go(2)
    s.step('選數字最小的 3，跳過去填入 2。')
    assert RUN[1][4] == [(5, 1, 2), (5, 4, 1), (7, 3, 2)] and AT[3] == (1, 2)
    b.cand(RUN[1][4])
    s.step('從 2 出發同樣有三格，數字是 5、5、7。最小的 5 有兩格，數字相同時，程式由上方開始依順時針方向選第一個，也就是第 2 列第 3 行。')
    go(3)
    s.phase(700)
    assert RUN[2][4][0] == (1, 0, 0) and len(RUN[2][4]) == 5 and [k for k, *_ in RUN[2][4]] == [1, 3, 5, 7, 7]
    b.cand(RUN[2][4])
    s.step('填入 3，從這裡出發有五格。左上角的角落數字是 1，表示跳過去之後只剩一個出口，它是五格中最小的。')
    go(4)
    s.phase(800)
    assert len(RUN[3][4]) == 1 and AT[5] == (2, 1)
    go(5)
    s.step('走進角落填入 4，再從唯一的出口離開，填入 5。角落已經走過，之後不必再處理。')

    def fast(a, z):
        for k in range(a, z + 1):
            go(k)
            if k < z:
                s.phase(170)

    assert (AT[19], AT[32], AT[63]) == ((0, 7), (7, 7), (7, 0))
    fast(6, 20)
    s.step('之後每一步都使用相同的規則。第 18 步的下一步可以跳進右上角，第 19 步就先走進去，第 20 步離開。')
    fast(21, 33)
    s.step('右下角也一樣，第 32 步走進去，第 33 步離開。剩下的白色格子集中在中間與左下方。')
    fast(34, 64)
    s.step('走到第 64 步，全部填滿，途中沒有撤銷任何一步。')
    for v in b.c.values():
        v.style('ok')
    b.c[AT[1]].style('okfill')
    b.c[AT[64]].style('okfill')
    s.step('依序輸出每一格的數字，第一列是 4 1 6 21 28 43 16 19。與範例不同，但相鄰的兩個數字之間都是一次騎士的跳法，同樣合法。')
    return s


def corner():
    """走到第 3 步之後，先走或不先走角落的差別。"""
    s = Scene('左圖：第 4 步不走角落，角落只剩第 3 列第 2 行一個入口，之後走進去就出不來；右圖：第 4 步走進角落，第 5 步從第 3 列第 2 行離開')
    for k, (title, color) in enumerate((('第 4 步不走角落', C.R), ('第 4 步走進角落', C.G))):
        x = 30 + 350 * k
        s.label(x + 100, 8, title, fs=17, fw=700, fill=color)
        b = _Board(s, x, 58, 5, 5, 44, 18)
        for t in (1, 2, 3):
            b.c[AT[t]].text(t).style('soft')
        at = lambda r, c: (x + (c + 0.5) * 44 - 1.5, 58 + (r + 0.5) * 44 - 1.5)

        def hop(p, q, stroke, a=16, z=20, dash=None):
            (x1, y1), (x2, y2) = at(*p), at(*q)
            L = math.hypot(x2 - x1, y2 - y1)
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            n = s.arrow(x1 + ux * a, y1 + uy * a, x2 - ux * z, y2 - uy * z, stroke=stroke, sw=2.8, head=9)
            if dash:
                n.set(dash=dash)

        # 角落只和兩格相通：其中一格就是第 3 步的位置，另一格是第 3 列第 2 行
        near = [(0 + DR[d], 0 + DC[d]) for d in range(8) if 0 <= DR[d] < 8 and 0 <= DC[d] < 8]
        assert sorted(near) == sorted([AT[3], AT[5]]) and AT[4] == (0, 0)
        if k == 0:
            b.c[0, 0].text('?').style('bad')
            hop((1, 2), (0, 4), C.V, 18, 14)
            hop((2, 1), (0, 0), C.R, 12, 22, '6 5')
            s.label(x + 110, 306, '角落只剩一個入口，進去就出不來', fs=15, fill=C.R, fw=600)
        else:
            b.c[0, 0].text(4).style('ok')
            b.c[2, 1].text(5).style('ok')
            hop((1, 2), (0, 0), C.G, 18, 20)
            hop((0, 0), (2, 1), C.G, 18, 20)
            s.label(x + 110, 306, '從一邊進去，從另一邊出來', fs=15, fill=C.G, fw=600)
    return s


def undo():
    """唯一需要撤銷的起點 x = 5、y = 6：第 55 步選錯，試完後面所有走法後退回第 54 步改走另一格。"""
    log, final, at = _tour(5, 6)
    s = Scene('起點 x = 5、y = 6：第 55 步有兩格的數字都是 2，先選的那一格最後走不完；全部撤銷回到第 54 步，改選另一格後走到 64')
    b = _Board(s)
    step = _panel(s, 384, 34)
    note = s.label(384, 214, '', fs=17, fw=700, anchor='start')
    B = {}
    first = [e for e in log if e[0] == 'go' and e[3] == 54]
    assert len(first) == 1 and first[0][4] == [(2, 6, 1), (2, 3, 0)]
    i = log.index(first[0])
    assert all(e[0] == 'go' for e in log[:i + 1]) and [e[3] for e in log[:i + 1]] == list(range(1, 55))
    for e in log[:i]:
        b.c[e[1], e[2]].text(e[3]).style('soft')
    b.cur = log[i - 1][1:3]
    b.walk(*log[i][1:4])
    step.set(54)
    b.cand(first[0][4])
    s.step('另一個起點 x = 5、y = 6，前 54 步已經走完，剩下 10 格白色與橙色的格子。兩格候選的數字都是 2，依方向順序先試下方的那一格。')
    # 第一次走到底
    j = i + 1
    path = [log[i][1:3]]
    while log[j][0] == 'go':
        b.walk(*log[j][1:4])
        path.append(log[j][1:3])
        step.set(log[j][3])
        j += 1
        if log[j][0] == 'go':
            s.phase(320)
    assert log[j - 1][3] == 60 and log[j - 1][4] == [] and log[i + 1][1:3] == (6, 1)
    left = [v for v in b.c if v not in {e[1:3] for e in log[:j]}]
    assert len(left) == 4
    b.c[path[-1]].style('badfill')
    note.set(text='還剩 4 格，卡住', fill=C.R)
    s.step('依規則走到第 60 步，周圍已經沒有還沒走過的格子可以跳，但是棋盤上還剩 4 格白色，走不完。')
    # 撤銷回到第 54 步。中間還試過其他走法，全部失敗
    tried = [e for e in log[j:] if e[0] == 'undo']
    assert len(tried) == 46 and tried[-1][1:] == (6, 1, 55)
    for v, w in zip(reversed(path[1:]), reversed(path[:-1])):
        b.undo(*v, w)
        step.set(54 + path.index(w))
        if w != path[0]:
            s.phase(260)
    note.set(text='撤銷，退回第 54 步', fill=C.O)
    s.step('從第 60 步往回撤銷，每退一步就改試其他候選格子。這些嘗試全部走不完，畫面上省略不畫，最後連第 55 步也撤銷。')
    b.cand(first[0][4])
    b.c[6, 1].text('').style('bad')
    note.set(text='改選另一格', fill=C.V)
    s.step('回到第 54 步，下方那一格已經確定不行，改選數字同樣是 2 的另一格。')
    b.shown.append((6, 1))
    last = [e for e in log if e[0] == 'go'][-10:]
    assert [e[3] for e in last] == list(range(55, 65)) and last[0][1:3] == (3, 0)
    for e in last:
        b.walk(*e[1:4])
        step.set(e[3])
        if e[3] < 64:
            s.phase(320)
    note.set(text='填滿 64 格', fill=C.G)
    calls = sum(e[0] == 'go' for e in log)
    assert calls == 110 == 64 + len(tried)
    s.step('接下來一路走到第 64 步，填滿棋盤。整個過程共呼叫 dfs 110 次：最後的路線 64 次，加上撤銷的 46 次。')
    return s
