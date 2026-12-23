from viz import *

MV = [(2, 5), (6, 10), (4, 7), (9, 10)]
QS = [(5, 9), (2, 10), (7, 10)]
OUT = [0, 2, 1]
M, LOG = 10, 3  # 圖上把時間的最大值縮小為 10，只畫 k = 0、1、2 三列


def _init():
    """每部電影的結束時間記在開始時間上並取最小值，其餘都是哨兵 M + 1。"""
    up = [[M + 1] * LOG for _ in range(M + 2)]
    for a, b in MV:
        up[a][0] = min(up[a][0], b)
    return up


def _table():
    """與 AC 程式相同，t 由大到小計算。"""
    up = _init()
    for t in range(M, 0, -1):
        up[t][0] = min(up[t][0], up[t + 1][0])
        for k in range(1, LOG):
            up[t][k] = up[up[t][k - 1]][k - 1]
    return up


def _jumps(up, a, b):
    """查詢時依序嘗試的 (目前時間, k, 跳到的時間, 是否跳)。"""
    t, out = a, []
    for k in range(LOG - 1, -1, -1):
        v = up[t][k]
        out.append((t, k, v, v <= b))
        if v <= b:
            t = v
    return out


def _greedy(a, b):
    """逐步模擬貪心，回傳目前時間依序經過的值。"""
    path = [a]
    while True:
        e = min((f for s, f in MV if s >= path[-1]), default=M + 1)
        if e > b:
            return path
        path.append(e)


UP = _table()
assert [UP[t][0] for t in range(1, M + 2)] == [5, 5, 7, 7, 10, 10, 10, 10, 10, 11, 11]
assert [UP[t][1] for t in range(1, M + 2)] == [10] * 4 + [11] * 7
assert [UP[t][2] for t in range(1, M + 2)] == [11] * 11
for _a in range(1, M):
    for _b in range(_a + 1, M + 1):
        assert sum(1 << k for _, k, _, ok in _jumps(UP, _a, _b) if ok) == len(_greedy(_a, _b)) - 1
assert [len(_greedy(a, b)) - 1 for a, b in QS] == OUT


def greedy():
    a, b = 2, 10
    assert _greedy(a, b) == [2, 5, 10]
    s = Scene('查詢 [2, 10] 的貪心：在時間 2 選最早結束的 [2, 5]，在時間 5 選 [6, 10]，目前時間依序是 2、5、10')
    y0, rh = 34, 40
    ax = s.axis(84, 604, y0 + 4 * rh + 62, 1, 11, ticks=range(1, 11))
    s.label(ax.x1 + 12, ax.y + 17, '時間', fs=13, fill=C.MUTED)
    bars = {}
    for i, (l, r) in enumerate(MV):
        y = y0 + i * rh
        s.mono(ax.x0 - 14, y + 14, f'[{l}, {r}]', fs=14, fill=C.INK3, anchor='end')
        bars[l, r] = ax.bar(l, r, y, '第 0 部', 'plain', h=28)
        bars[l, r].t.set(text='')
    ax.vline(b, 18, ax.y, stroke=C.LINE2, sw=2.2, dash='6 5')
    s.label(ax.at(b), ax.y + 40, '離開時間 10', fs=14, fill=C.MUTED, fw=600)
    now = ax.vline(a, 18, ax.y, sw=2.6)
    nowt = s.mono(ax.at(a), 8, f't = {a}', fs=15, fill=C.V, fw=700)
    s.step('橫條是範例的四部電影，由開始時間畫到結束時間。查詢 [2, 10] 在時間 2 抵達，紫色直線是目前時間 t，灰色虛線是離開時間。')
    arcs, cnt = [], 0
    word = {2: '開始時間不早於 2 的電影都可以選，塗成淺紫色，這裡四部都可以。其中最早結束的是 [2, 5]，選為第 1 部，塗成綠色。',
            5: '還能選的 [6, 10] 與 [9, 10] 都在時間 10 結束，選哪一部都一樣，這裡選 [6, 10] 當作第 2 部。'}
    move = {5: '看完第 1 部，目前時間由 2 移到 5，以弧線表示。[4, 7] 在時間 4 就開始，已經錯過，變成灰色。',
            10: '看完第 2 部，目前時間移到 10，之後沒有電影開始，貪心結束。時間依序是 2 → 5 → 10，前進 2 次，答案是 2。'}
    used = set()
    t = a
    while True:
        can = [(l, r) for l, r in MV if l >= t]
        if not can:
            break
        for m in can:
            bars[m].style('pale')
        s.phase(620)
        pick = min(can, key=lambda m: m[1])
        assert pick[1] == UP[t][0]
        used.add(pick)
        cnt += 1
        bars[pick].text(f'第 {cnt} 部').style('okfill')
        s.step(word[t])
        e = pick[1]
        arc = s.arrow(ax.at(t), ax.y - 8, ax.at(e), ax.y - 8, stroke=C.V, sw=2.4, bend=62, head=9, op=1).hide()
        s.phase(30)
        arc.show()
        ax.slide(now, e)
        nowt.set(text=f't = {e}', x=ax.at(e))
        s.phase(640)
        for l, r in MV:
            if l < e and (l, r) not in used:
                bars[l, r].style('dim')
        t = e
        s.step(move[e])
    assert cnt == 2 and t == b
    return s


class _Grid:
    """倍增表：一行對應一個時間 t，一列對應一個 k；格子 (t, k) 是 up[t][k]。"""

    def __init__(self, s, x0, y0, up, w=38, gap=4, h=34, gapy=20):
        self.s, self.x0, self.y0, self.w, self.gap, self.h, self.gapy = s, x0, y0, w, gap, h, gapy
        s.mono(x0 - 12, y0, 't', fs=15, fill=C.MUTED, anchor='end')
        self.head = {t: s.mono(self.x(t), y0, t, fs=15, fill=C.MUTED, fw=700) for t in range(1, M + 2)}
        self.top = y0 + 26
        self.c = {(t, k): s.cell(self.x(t) - w / 2, self.y(k), w, h, up[t][k], 'plain', 16) for k in range(LOG) for t in range(1, M + 2)}
        for k in range(LOG):
            s.mono(x0 - 12, self.y(k) + 9, f'up[t][{k}]', fs=14, fill=C.INK3, anchor='end')
            s.label(x0 - 12, self.y(k) + 27, f'看 {1 << k} 部之後', fs=13, fill=C.MUTED, anchor='end')
        s.label(self.x(M + 1), self.y(LOG - 1) + h + 14, '哨兵', fs=13, fill=C.MUTED)

    def x(self, t):
        return self.x0 + (t - 1) * (self.w + self.gap) + self.w / 2

    def y(self, k):
        return self.top + k * (self.h + self.gapy)

    def __getitem__(self, tk):
        return self.c[tk]

    def elbow(self, v, t, k, color=C.O):
        """由格子 (v, k-1) 沿著列之間的空隙走到格子 (t, k)。"""
        y1, y2 = self.y(k - 1) + self.h + 2, self.y(k) - 2
        m = y1 + 6
        return self.s.path(f'M{num(self.x(v))} {num(y1)} V{num(m)} H{num(self.x(t))} V{num(y2)} M{num(self.x(t) - 4.5)} {num(y2 - 6)} L{num(self.x(t))} {num(y2)} L{num(self.x(t) + 4.5)} {num(y2 - 6)}',
                           stroke=color, sw=2.2, cap='round', join='round', op=1)


def build():
    up, full = _init(), _table()
    s = Scene('M 縮小為 10 的倍增表：t 由 10 填到 1，第一列取右邊一格的較小值，其餘各列查上一列中右邊已填好的格子')
    g = _Grid(s, 112, 94, up)
    for i, (l, r) in enumerate(MV):  # 上方是四部電影，與時間對齊
        y = 8 + (i // 2) * 32
        wide = r - l > 1
        s.cell(g.x(l), y, g.x(r) - g.x(l), 26, f'[{l}, {r}]' if wide else '', 'pale', 14)
        if not wide:
            s.mono(g.x(l) - 8, y + 13, f'[{l}, {r}]', fs=14, fw=600, anchor='end')
    s.label(g.x0 - 12, 21, '電影', fs=13, fill=C.MUTED, anchor='end')
    for (t, k), c in g.c.items():
        c.style('plain' if t == M + 1 else 'dim')
    for l, _ in MV:
        g[l, 0].style('warm')
    s.step('上方是四部電影，與下方的時間 t 對齊。先把每部電影的結束時間寫在開始時間的第一列，塗成橙色，例如 [2, 5] 在 t = 2 寫 5；其餘先填 11，代表沒有電影可看。')
    tmp = []

    def rest(t):
        """t 右邊是已經填好的行，左邊還沒處理。"""
        for o in tmp:
            o.hide()
        tmp.clear()
        for (u, k), c in g.c.items():
            c.style('plain' if u > t else 'dim')
        for u, h in g.head.items():
            h.set(fill=C.V if u == t else C.MUTED)

    def first(t):
        """第一列：這一格與右邊一格取較小值。"""
        own, nxt = up[t][0], up[t + 1][0]
        up[t][0] = min(own, nxt)
        g[t, 0].style('soft')
        g[t + 1, 0].style('soft')
        s.phase(520)
        if nxt < own:
            a = s.arrow(g.x(t + 1), g.y(0) - 3, g.x(t), g.y(0) - 3, stroke=C.O, sw=2.2, bend=-22, head=7, op=1)
            tmp.append(a)
        g[t, 0].text(up[t][0]).style('warm')
        return own, nxt

    def more(t, k):
        """第 k 列：查 up[t][k - 1] 那一行的第 k - 1 列。"""
        v = up[t][k - 1]
        up[t][k] = up[v][k - 1]
        g[t, k - 1].style('soft')
        g[v, k - 1].style('soft')
        g.head[v].set(fill=C.V)
        s.phase(620)
        tmp.append(g.elbow(v, t, k))
        g[t, k].text(up[t][k]).style('warm')
        return v

    for t in range(M, 0, -1):
        rest(t)
        own, nxt = first(t)
        if t == 10:
            assert (own, nxt) == (11, 11)
            for k in (1, 2):
                assert more(t, k) == 11
            for o in tmp:
                o.hide()
            for u in (10, 11):
                for k in range(LOG):
                    g[u, k].style('warm' if u == 10 else 'plain')
            s.step('t 由大到小填。t = 10：這一格與右邊都是 11，第一列維持 11，代表時間 10 之後沒有電影；看更多部同樣沒有電影，也都是 11。')
        elif t == 9:
            assert (own, nxt) == (10, 11)
            s.phase(500)
            g[t, 0].style('soft')
            assert more(t, 1) == 10
            up[t][2] = up[up[t][1]][1]
            g[t, 2].style('warm')
            s.step('t = 9：這一格是電影 [9, 10] 的 10，比右邊的 11 小，填 10。看完之後在時間 10，再看一部要查 `up[10][0]`，得到 11，所以第二列填 11，第三列也是 11。')
        elif t in (8, 7, 6, 5):
            assert up[t][0] == 10
            up[t][1], up[t][2] = up[up[t][0]][0], up[up[up[t][0]][0]][1]
            s.phase(260)
            if t == 5:
                for o in tmp:
                    o.hide()
                for u in (8, 7, 6, 5):
                    for k in range(LOG):
                        g[u, k].style('warm')
                g[9, 0].style('plain')
                for u in (6, 7, 8):
                    g.head[u].set(fill=C.V)
                s.step('t = 8 到 5：右邊的 10 都不大於這一格，第一列都填 10，代表最早在時間 10 看完下一部。第二列同樣查 `up[10][0]`，都是 11。')
        elif t == 4:
            assert (own, nxt) == (7, 10)
            s.step('t = 4：這一格是電影 [4, 7] 的 7，比右邊的 10 小，填 7。也就是從時間 4 看一部電影，最早在 7 結束。')
            g[5, 0].style('plain')
            assert more(t, 1) == 7 and up[4][1] == 10
            s.step('從 4 看兩部：第一列寫著先看一部會到 7，再查 t = 7 的第一列，從 7 看一部會到 10。所以 `up[4][1]` = `up[7][0]` = 10。')
            tmp[-1].hide()
            g[4, 0].style('plain')
            g[7, 0].style('plain')
            g.head[7].set(fill=C.MUTED)
            assert more(t, 2) == 10 and up[4][2] == 11
            s.step('從 4 看四部：先看兩部會到 10，再查 t = 10 的第二列，從 10 看兩部是 11，沒有電影可看。所以 `up[4][2]` = `up[10][1]` = 11。')
        else:
            s.phase(420)
            v = more(t, 1)
            up[t][2] = up[up[t][1]][1]
            g[t, 2].style('warm')
            g[t, 0].style('warm')
            if t == 3:
                assert (own, nxt, v, up[t][1]) == (11, 7, 7, 10)
                s.step('t = 3：沒有電影在時間 3 開始，右邊的 7 比較小，第一列填 7。第二列查 `up[7][0]` = 10，第三列與 t = 4 一樣是 11。')
            elif t == 2:
                assert (own, nxt, v, up[t][1]) == (5, 7, 5, 10)
                s.step('t = 2：電影 [2, 5] 的 5 比右邊的 7 小，第一列填 5。第二列查 `up[5][0]` = 10，正是上一個動畫走過的 2 → 5 → 10。')
            else:
                assert (own, nxt, v, up[t][1]) == (11, 5, 5, 10)
                s.step('t = 1：第一列取右邊的 5，第二列查 `up[5][0]` = 10，第三列是 11。整張表填完，每一格查的都是右邊已經填好的格子。')
        for k in range(LOG):
            assert up[t][k] == full[t][k] and int(g[t, k].t.text) == full[t][k]
    assert up == full
    return s


def run():
    s = Scene('範例的三筆查詢：由 k = 2 到 k = 0 依序嘗試跳躍，跳完不超過離開時間 b 才跳，答案是 0、2、1')
    g = _Grid(s, 112, 140, UP)
    px = g.x(M + 1) + 52
    s.label(px, 14, '查詢', fs=13, fill=C.MUTED, anchor='start')
    rows = [(s.cell(px, 28 + i * 42, 84, 34, f'[{a}, {b}]', 'dim', 16),
             s.mono(px + 94, 28 + i * 42 + 17, '', fs=18, fw=700, anchor='start', fill=C.G)) for i, (a, b) in enumerate(QS)]
    s.mono(px, 184, 'counter', fs=14, fill=C.MUTED, anchor='start')
    cv = s.cell(px + 68, 167, 44, 34, 0, 'plain', 17)
    gx = lambda b: g.x(b) + (g.w + g.gap) / 2
    lim = s.line(0, 24, 0, g.y(LOG - 1) + g.h + 4, stroke=C.INK3, sw=2.2, dash='7 5', op=1).hide()
    limt = s.mono(0, 12, '', fs=15, fill=C.INK3, fw=700).hide()
    lane = {k: 36 + (LOG - 1 - k) * 32 for k in range(LOG)}
    for k, y in lane.items():
        s.label(g.x0 - 12, y, f'看 {1 << k} 部', fs=14, fill=C.INK3, anchor='end')
        s.line(g.x(1) - 14, y, g.x(M + 1) + 14, y, stroke=C.PAPER3, sw=1.6)
    s.step('下方是填好的倍增表，k ≥ 3 的各列也全部是 11，圖中省略。每筆查詢由上往下嘗試看 4 部、2 部、1 部，箭頭指向看完的時間，不超過離開時間 b 才跳。')
    tmp, ans = [], [None] * len(QS)

    def clear():
        for o in tmp:
            o.hide()
        tmp.clear()
        for c in g.c.values():
            c.style('plain')

    def attempt(t, k, v, ok):
        """嘗試從 t 跳 2^k 部：先標出查的格子，再畫出這一列的箭頭。"""
        g[t, k].style('soft')
        s.phase(460)
        col = C.G if ok else C.R
        tmp.append(s.arrow(g.x(t), lane[k], g.x(v) - 2, lane[k], stroke=col, sw=3, head=11, op=1))
        tmp.append(s.circle(g.x(t), lane[k], 5, fill=col, stroke=C.WHITE, sw=1.4, op=1))
        g[t, k].style('ok' if ok else 'bad')

    for i, (a, b) in enumerate(QS):
        clear()
        for h in g.head.values():
            h.set(fill=C.MUTED)
        for r, (c, _) in enumerate(rows):
            c.style('pale' if ans[r] is not None else 'dim')
        rows[i][0].style('on')
        counter = 0
        cv.text(0).style('plain')
        lim.set(x1=gx(b), x2=gx(b))
        limt.set(text=f'b = {b}', x=gx(b))
        g.head[a].set(fill=C.V)
        s.phase(30)
        lim.show()
        limt.show()
        s.phase(480)
        for t, k, v, ok in _jumps(UP, a, b):
            cv.style('plain')
            attempt(t, k, v, ok)
            if ok:
                counter += 1 << k
                s.phase(520)
                g.head[t].set(fill=C.MUTED)
                g.head[v].set(fill=C.V)
                cv.text(counter).style('warm')
            if i == 1:
                if k == 2:
                    assert (t, v, ok) == (2, 11, False)
                    s.step('查詢 [2, 10] 從時間 2 出發。先試 k = 2，看 4 部，`up[2][2]` = 11，箭頭越過虛線 b = 10，以紅色表示不跳。')
                elif k == 1:
                    assert (t, v, ok) == (2, 10, True)
                    s.step('再試 k = 1，看 2 部，`up[2][1]` = 10，沒有越過虛線，以綠色表示要跳。`counter` 加 2，目前時間由 2 變成 10。')
                else:
                    assert (t, v, ok, counter) == (10, 11, False, 2)
                    ans[i] = counter
                    rows[i][1].set(text=counter)
                    s.step('最後試 k = 0，從時間 10 看 1 部，`up[10][0]` = 11，越過虛線，不跳。所有的 k 都試過，答案是 2。')
            elif k:
                s.phase(420)
        ans[i] = counter
        rows[i][1].set(text=counter)
        assert counter == OUT[i]
        if i == 0:
            s.step('查詢 [5, 9] 從時間 5 出發。看 4 部與 2 部都會到 11，看 1 部會到 10，全部越過虛線 b = 9，一次都不能跳，答案是 0。')
        elif i == 2:
            s.step('查詢 [7, 10] 從時間 7 出發。看 4 部與 2 部都會到 11，不跳；看 1 部是 `up[7][0]` = 10，沒有越過虛線，跳過去，答案是 1。')
    assert ans == OUT
    clear()
    lim.hide()
    limt.hide()
    for h in g.head.values():
        h.set(fill=C.MUTED)
    cv.style('plain')
    for c, _ in rows:
        c.style('ok')
    s.step(f'三筆查詢的答案依序是 {"、".join(map(str, ans))}。')
    return s
