from collections import deque

from viz import *

N, OUT = 7, [2, 4, 6, 1, 5, 3, 7]


def _order(n):
    """直接在圓圈上模擬，不使用 queue，用來核對移除順序。"""
    ring, i, res = list(range(1, n + 1)), 0, []
    while ring:
        i = (i + 1) % len(ring)
        res.append(ring.pop(i))
        i = i % len(ring) if ring else 0
    return res


assert _order(N) == OUT


class _Ring:
    """圍成一圈的小孩，1 號在正上方，順時針排列。cut 是剪開的位置，畫在輪到的小孩前面。"""

    def __init__(self, s, cx, cy, R, n, r=18, fs=17):
        self.cx, self.cy, self.R, self.n = cx, cy, R, n
        s.circle(cx, cy, R, fill='none', stroke=C.LINE2, sw=2)
        self.node = {}
        for v in range(1, n + 1):
            a = self.ang(v)
            self.node[v] = s.cell(cx + R * math.cos(a) - r, cy + R * math.sin(a) - r, 2 * r, 2 * r, v, 'plain', fs, r)
        self.cut = s.line(*self.ends(1), stroke=C.INK3, sw=2.4, dash='5 4')
        # 圓心的方向箭頭：順時針的圓弧
        q, a, b = R * 0.36, math.radians(-150), math.radians(110)
        p = [(cx + q * math.cos(t), cy + q * math.sin(t)) for t in (a, b)]
        s.path(f'M{num(p[0][0])} {num(p[0][1])} A{num(q)} {num(q)} 0 1 1 {num(p[1][0])} {num(p[1][1])}', stroke=C.MUTED, sw=1.8, cap='round')
        d = b + math.pi / 2
        h = [(p[1][0] - 8 * math.cos(d + t), p[1][1] - 8 * math.sin(d + t)) for t in (0.68, -0.4)]
        s.path(f'M{num(h[0][0])} {num(h[0][1])} L{num(p[1][0])} {num(p[1][1])} L{num(h[1][0])} {num(h[1][1])}', stroke=C.MUTED, sw=1.8, cap='round', join='round')

    def ang(self, v):
        return math.radians(-90 + (v - 1) * 360 / self.n)

    def ends(self, v):
        a = self.ang(v) - math.pi / self.n
        c, d = math.cos(a), math.sin(a)
        return self.cx + (self.R - 20) * c, self.cy + (self.R - 20) * d, self.cx + (self.R + 24) * c, self.cy + (self.R + 24) * d

    def cut_before(self, v):
        x1, y1, x2, y2 = self.ends(v)
        self.cut.set(x1=x1, y1=y1, x2=x2, y2=y2)


def cut():
    s = Scene('把圓圈從輪到的小孩前面剪開，拉直成一列：一開始是 1 到 7；跳過 1 之後圓圈不變，剪開的位置移到 2 前面，拉直後 1 變成最後一個')
    q = deque(range(1, N + 1))
    size, gap = 38, 5
    wide = N * (size + gap) - gap
    for k, title in enumerate(('輪到 1', '跳過 1 之後，輪到 2')):
        x = k * 372
        mid = x + wide / 2
        s.label(mid, 6, title, fs=16, fw=700)
        g = _Ring(s, mid, 132, 80, N)
        if k:
            q.append(q.popleft())
            g.cut_before(q[0])
            g.node[1].style('warm')
        g.node[q[0]].style('on')
        # 沿著圓圈由輪到的小孩數一遍，就是拉直後的順序
        assert list(q) == [(q[0] - 1 + i) % N + 1 for i in range(N)]
        y = 262
        for i, v in enumerate(q):
            s.cell(x + i * (size + gap), y, size, size, v, 'on' if i == 0 else 'warm' if k and i == N - 1 else 'plain', fs=17)
        for xx in (x - 7, x + wide + 7):
            s.line(xx, y - 8, xx, y + size + 8, stroke=C.INK3, sw=2.4, dash='5 4')
        s.label(x + size / 2, y - 16, '開頭', fs=14, fill=C.V, fw=500)
        s.label(x + wide - size / 2, y - 16, '尾端', fs=14, fill=C.O if k else C.MUTED, fw=500)
        if k:
            a, b, yy = x + size / 2, x + wide - size / 2, y + size + 10
            s.path(f'M{num(a)} {yy} v14 H{num(b)} v-12 M{num(b - 5)} {yy + 8} L{num(b)} {yy + 1} L{num(b + 5)} {yy + 8}', stroke=C.O, sw=2, cap='round', join='round')
            s.label(mid, yy + 30, '1 由開頭移到尾端，其他人依序往前', fs=14, fill=C.O, fw=500)
        else:
            s.label(mid, y + size + 40, '從虛線剪開，順著箭頭的方向拉直', fs=14, fill=C.INK3)
    s.arrow(wide + 22, 132, 372 - 22, 132, stroke=C.INK3, sw=2.2)
    return s


def run():
    s = Scene('範例 n = 7 的圓圈與 queue 對照：每一輪把開頭移到尾端，再取出新的開頭，移除順序是 2 4 6 1 5 3 7')
    g = _Ring(s, 122, 124, 92, N)
    size, gap, x0, y0 = 44, 6, 292, 46
    s.label(x0 - 7, 24, 'queue：左邊是開頭，右邊是尾端', fs=14, fill=C.MUTED, anchor='start')
    tray = s.tray(x0 - 7, y0 - 7, N, w=size, gap=gap)
    cells = {v: s.cell(*tray.slot(v - 1), size, size, v, 'plain', fs=18) for v in range(1, N + 1)}
    s.label(x0 - 7, 168, '輸出的順序', fs=14, fill=C.MUTED, anchor='start')
    y1 = 184
    for i in range(N):
        s.cell(x0 + i * (size + gap), y1, size, size, '', 'ghost')
    q, out = deque(range(1, N + 1)), []

    def shift():
        """其餘的小孩往前遞補。"""
        for i, v in enumerate(q):
            cells[v].move(*tray.slot(i))

    def head():
        if q:
            cells[q[0]].style('on')
            g.node[q[0]].style('on')
            g.cut_before(q[0])

    head()
    s.step('左邊是圍成一圈的 7 個小孩，沿著箭頭方向前進，紫色是目前輪到的小孩。從虛線剪開再拉直，就是右邊的 `queue`，開頭正是輪到的小孩。')
    skipped = gone = None

    def skip():
        nonlocal skipped
        v = q.popleft()
        cells[v].style('warm').move(y=y0 + 58)
        g.node[v].style('warm')
        s.phase(380)
        q.append(v)
        cells[v].move(x=tray.slot(len(q) - 1)[0])
        for i, w in enumerate(q):
            if w != v:
                cells[w].move(*tray.slot(i))
        s.phase(480)
        cells[v].move(y=y0)
        skipped = v
        if q[0] != v:
            head()
        return v

    def drop():
        nonlocal gone
        v = q.popleft()
        cells[v].style('bad')
        g.node[v].style('bad')
        s.phase(520)
        cells[v].move(x0 + len(out) * (size + gap), y1).style('ok')
        out.append(v)
        s.phase(520)
        shift()
        head()
        gone = v
        return v

    def tidy():
        nonlocal skipped, gone
        if skipped is not None and skipped in q:
            style = 'on' if q[0] == skipped else 'plain'
            cells[skipped].style(style)
            g.node[skipped].style(style)
        if gone is not None:
            g.node[gone].style('dim')
        skipped = gone = None

    a = skip()
    s.step(f'第 1 輪先跳過 {a}：把開頭的 {a} 移到尾端。圓圈上沒有任何人離開，只是剪開的位置往前一格，現在輪到 {q[0]}。')
    tidy()
    b = drop()
    s.step(f'接著移除紅色的 {b}：從開頭取出並輸出，圓圈上的 {b} 離開。新的開頭是 {q[0]}，下一輪從 {q[0]} 開始。')
    while q:
        t = len(out) + 1
        tidy()
        s.phase(260)
        last = len(q) == 1
        a = skip()
        s.phase(420)
        b = drop()
        if last:
            cap = f'第 {t} 輪：圈中只剩 {a}。{a} 移到尾端之後仍然是開頭，所以接著就被移除，不需要另外處理。'
        elif (a, b) == (7, 1):
            cap = f'第 {t} 輪：跳過橙色的 {a}，移除紅色的 {b}。圓圈上 {a} 的下一個是 {b}，在 `queue` 中 {b} 早已排在 {a} 後面，繞回開頭不需要另外判斷。'
        elif len(q) == 1:
            cap = f'第 {t} 輪：跳過橙色的 {a}，把它移到尾端，再移除紅色的 {b}。圈中只剩下紫色的 {q[0]}。'
        elif t == 2:
            cap = f'第 {t} 輪：跳過橙色的 {a}，把它移到尾端，再移除紅色的 {b}。灰色是已經離開的小孩，下一輪從紫色的 {q[0]} 開始。'
        else:
            cap = f'第 {t} 輪：跳過橙色的 {a}，把它移到尾端，再移除紅色的 {b}。下一輪從紫色的 {q[0]} 開始。'
        s.step(cap)
    tidy()
    g.cut.hide()
    assert out == OUT
    s.step('`queue` 變成空的，所有小孩都已移除。輸出由左到右是 2 4 6 1 5 3 7，與範例相同。')
    return s
