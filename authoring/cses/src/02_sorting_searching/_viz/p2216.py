from viz import *

A = [4, 2, 1, 5, 3]
N = len(A)
POS = {v: i for i, v in enumerate(A)}
BREAKS = [v for v in range(2, N + 1) if POS[v] < POS[v - 1]]


def passed():
    s = Scene('陣列 4 2 1 5 3：收集 2 之後，3 在右邊，同一輪走得到；收集 1 之後，2 在左邊，這一輪已經走過，所以 2 是斷點')
    size, gap = 48, 8
    for q, v in enumerate((3, 2)):
        x, y, u = 20 + q * 348, 84, v - 1
        ok = POS[v] > POS[u]
        assert ok == (q == 0)
        s.label(x, 14, f'收集 {u} 之後，要找 {v}', fs=16, fw=700, anchor='start')
        a = s.arr(x, y, A, size=size, gap=gap, first=0, style='plain')
        for i in range(POS[u]):
            a[i].style('dim')
        a[POS[u]].style('on')
        a[POS[v]].style('ok' if ok else 'badfill')
        x1, x2, color = a.cx(POS[u]), a.cx(POS[v]), C.G if ok else C.R
        k = 1 if ok else -1
        s.arrow(x1 + 4 * k, y - 6, x2 - 4 * k, y - 6, stroke=color, sw=2.2, bend=(36 if ok else -36), head=8)
        s.label((x1 + x2) / 2, y - 38, '往右走就會遇到' if ok else '往左，這一輪走不回去', fs=14, fill=color, fw=600)
        a.brace(0, POS[u] - 1, '已經走過', fs=14, color=C.MUTED)
        a.brace(POS[u] + 1, N - 1, '還沒走到', fs=14, color=C.INK3)
        s.mark(x + 11, y + 122, ok, r=11)
        s.label(x + 30, y + 122, f'{v} 在 {u} 的右邊，同一輪收集' if ok else f'{v} 在 {u} 的左邊，{v} 是斷點，多一輪', fs=15, anchor='start',
                fill=color, fw=600)
        if q:
            s.line(x - 38, 6, x - 38, y + 134, stroke=C.LINE, dash='4 5')
    return s


ROUND = [('soft', C.V), ('teal', C.T), ('warm', C.O)]


def run():
    s = Scene('陣列 4 2 1 5 3 逐輪收集：第 1 輪收到 1，第 2 輪收到 2、3，第 3 輪收到 4、5，斷點是 2 與 4')
    size, gap = 52, 16
    a = s.arr(112, 20, A, size=size, gap=gap, first=0, style='plain')
    s.label(20, 46, '陣列', fs=15, anchor='start', fw=600)
    left, right = a.x - 14, a.cx(N - 1) + size / 2 + 28
    top, rowh = 118, 64
    want = s.var(right + 26, 24, '要找', 1, w=50, h=42, fs=16, namew=44)
    want.name.set(fs=15)
    rows = []
    for r in range(len(BREAKS) + 1):
        y = top + r * rowh
        g = s.g(0, 0)
        g.rect(left, y, right - left, 50, fill=C.PAPER2, stroke='none', sw=0, rx=8)
        g.label(20, y + 25, f'第 {r + 1} 輪', fs=15, fill=ROUND[r][1], anchor='start', fw=700)
        g.walk = g.arrow(left + 4, y + 25, left + 20, y + 25, stroke=ROUND[r][1], sw=2.2, head=8)
        rows.append(g.hide())
    rows[0].show()
    s.step('上排是陣列，下方的數字是索引。每一輪都從左走到右，依 1、2、3、… 的順序收集，收到的數字往下放到那一輪的橫列。')

    def walk(r, i):
        """第 r 輪走到索引 i 的位置；i = N 代表走到底。"""
        y = top + r * rowh + 25
        rows[r].walk.to(left + 4, y, right - 6 if i == N else a.cx(i), y)

    def take(r, v):
        i = POS[v]
        c = s.cell(a[i].x, a.y, size, size, v, ROUND[r][0], fs=22).hide()
        a[i].style(ROUND[r][0])
        s.phase(320)
        c.show()
        s.phase(30)
        c.resize(h=42).move(y=top + r * rowh + 4)

    r, at, broken = 0, -1, []
    for v in range(1, N + 1):
        want.set(v)
        if v == 1 or POS[v] < POS[v - 1]:
            if v > 1:
                # 這一輪走到底也遇不到 v
                a[POS[v]].style('bad')
                s.phase(560)
                walk(r, N)
                s.phase(560)
                y = top + r * rowh + 25
                s.pill(right + 14, y, f'{v} 是斷點', 'badfill', fs=15, h=30, anchor='start')
                broken.append(v)
                s.step(f'接著要找 {v}。{v} 在索引 {POS[v]}，位於 {v - 1} 的左邊，這一輪已經走過，走到底也遇不到。'
                       + (f'這樣的 {v} 稱為斷點，必須多走一輪。' if len(broken) == 1 else f'{v} 也是斷點，再多走一輪。'))
                a[POS[v]].style('plain')
                r += 1
            rows[r].show()
            at = -1
        skipped = []
        for i in range(at + 1, POS[v] + 1):
            walk(r, i)
            s.phase(300)
            if i < POS[v] and A[i] > v:
                skipped.append(A[i])
        take(r, v)
        at = POS[v]
        if v == 1:
            cap = f'第 1 輪先找 1。依序走過 {"、".join(map(str, skipped))}，都不是 1，走到索引 {at} 收到 1。'
        elif rows[r] and POS[v] < POS[v - 1]:
            cap = f'第 {r + 1} 輪重新從左邊開始走，在索引 {at} 收到 {v}。'
        else:
            cap = f'接著要找 {v}。{v} 在索引 {at}，位於 {v - 1} 的右邊，同一輪繼續往右走就能收到。'
        s.step(cap)
    assert broken == BREAKS == [2, 4] and r + 1 == 3
    walk(r, N)
    want.hide()
    s.pill(right + 14, top + r * rowh + 25, '收集完畢', 'okfill', fs=15, h=30, anchor='start')
    s.step(f'5 個數字都收集完。斷點是 2 與 4，每個斷點多一輪，加上一定存在的第 1 輪，答案是 1 + {len(broken)} = {r + 1} 輪。')
    return s


def pos():
    s = Scene('pos 依數字 1 到 5 排列是 2、1、4、0、3：由左到右變小兩次，對應斷點 2 與 4')
    size, gap = 52, 68
    a = s.arr(76, 40, [POS[v] for v in range(1, N + 1)], size=size, gap=gap, first=1, name='pos', style='plain')
    s.label(20, a.y + size + 12, '數字 v', fs=14, fill=C.MUTED, anchor='start')
    for v in range(2, N + 1):
        down = POS[v] < POS[v - 1]
        x1, x2 = a[v - 1].x + size + 7, a[v].x - 7
        color = C.R if down else C.G
        s.arrow(x1, a.y + size / 2, x2, a.y + size / 2, stroke=color, sw=2.2)
        s.label((x1 + x2) / 2, a.y + size / 2 - 17, '變小' if down else '變大', fs=15, fill=color, fw=700)
        s.label((x1 + x2) / 2, a.y + size + 36, f'{v} 是斷點' if down else '同一輪', fs=15, fill=color, fw=600)
        if down:
            a[v].style('bad')
    return s
