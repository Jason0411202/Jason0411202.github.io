"""1742 Robot Path：哪些情況會停下、二分搜停下的指令、放大兩倍避開起點、掃描線檢查交叉、停下的確切距離。"""
from bisect import bisect_left, bisect_right

from viz import C, Scene

MOVES = [('U', 2), ('R', 3), ('D', 1), ('L', 5), ('U', 2)]
ANS = 9
DIR = {'U': (0, 1), 'R': (1, 0), 'D': (0, -1), 'L': (-1, 0)}


def _points(moves):
    """每個指令的起點，最後一項是全部走完的終點。"""
    p = [(0, 0)]
    for c, x in moves:
        p.append((p[-1][0] + DIR[c][0] * x, p[-1][1] + DIR[c][1] * x))
    return p


def _closed(moves):
    """放大兩倍的閉線段 (起點, 終點)，除了第一段之外起點都前移 1，與程式的 sx、sy、ex、ey 相同。"""
    p, out = _points(moves), []
    for i, (c, _) in enumerate(moves):
        (x, y), (u, v), (dx, dy) = p[i], p[i + 1], DIR[c]
        k = 1 if i else 0
        out.append(((2 * x + k * dx, 2 * y + k * dy), (2 * u, 2 * v)))
    return out


def _events(segs):
    """(ys, 事件)：事件是 (x, type, lo, hi, 指令)，type 0 加入、1 查詢、2 移除，依 x 與 type 排序。"""
    ys = sorted({a[1] for a, b in segs if a[1] == b[1]})
    ev = []
    for i, (a, b) in enumerate(segs):
        if a[1] == b[1]:
            k = bisect_left(ys, a[1]) + 1
            ev += [(min(a[0], b[0]), 0, k, k, i), (max(a[0], b[0]), 2, k, k, i)]
        else:
            lo, hi = sorted((a[1], b[1]))
            ev.append((a[0], 1, bisect_left(ys, lo) + 1, bisect_right(ys, hi), i))
    return ys, sorted(ev, key=lambda v: v[:2])


def _overlap(segs, k):
    """前 k 段中是否有兩段在同一條直線上重疊。"""
    rows = sorted(((a[1] != b[1], a[1] if a[1] == b[1] else a[0]), *(sorted((a[0], b[0])) if a[1] == b[1] else sorted((a[1], b[1])))) for a, b in segs[:k])
    last, top = None, 0
    for line, lo, hi in rows:
        if line == last and lo <= top:
            return True
        top = max(top, hi) if line == last else hi
        last = line
    return False


def _cross(segs, k):
    """前 k 段中是否有水平與垂直線段交叉，以掃描線與計數判斷。"""
    ys, ev = _events(segs)
    cnt = [0] * (len(ys) + 1)
    for _, t, lo, hi, i in ev:
        if i < k:
            if t == 1 and sum(cnt[lo:hi + 1]) > 0:
                return True
            if t != 1:
                cnt[lo] += 1 - t
    return False


def _bad(segs, k):
    return _overlap(segs, k) or _cross(segs, k)


def _best(moves, j):
    """與程式相同：回傳 (best, {可能碰到的線段: 沿前進方向的距離})。"""
    p, (dx, dy) = _points(moves), DIR[moves[j][0]]
    best, dist = moves[j][1], {}
    if j and DIR[moves[j - 1][0]] == (-dx, -dy):
        best = 0
    axis = 0 if dy == 0 else 1
    for i in range(j - 1):
        a, b = p[i], p[i + 1]
        if min(a[1 - axis], b[1 - axis]) <= p[j][1 - axis] <= max(a[1 - axis], b[1 - axis]):
            dist[i] = min((q[axis] - p[j][axis]) * (dx + dy) for q in (a, b))
            if dist[i] >= 0:
                best = min(best, dist[i])
    return best, dist


def _solve(moves):
    """回傳 (二分搜試過的 (lo, hi, mid, bad), 停下的指令 j, best, 總距離)；沒有停下時 j 是 None。"""
    segs, n, log = _closed(moves), len(moves), []
    total = sum(x for _, x in moves)
    if not _bad(segs, n):
        return log, None, 0, total
    lo, hi = 1, n
    while hi - lo > 1:
        mid = (lo + hi) // 2
        log.append((lo, hi, mid, _bad(segs, mid)))
        lo, hi = (lo, mid) if log[-1][3] else (mid, hi)
    j = hi - 1
    best = _best(moves, j)[0]
    return log, j, best, sum(x for _, x in moves[:j]) + best


def _walk(moves):
    """逐格模擬，回傳 (停下的指令, 在該指令走的距離, 總距離)。"""
    seen, at, total = {(0, 0)}, (0, 0), 0
    for i, (c, x) in enumerate(moves):
        if i and DIR[moves[i - 1][0]] == (-DIR[c][0], -DIR[c][1]):
            return i, 0, total
        for t in range(1, x + 1):
            at, total = (at[0] + DIR[c][0], at[1] + DIR[c][1]), total + 1
            if at in seen:
                return i, t, total
            seen.add(at)
    return None, 0, total


def _along(a, b, t):
    """從 a 往 b 走 t 單位的點。"""
    n = abs(b[0] - a[0]) + abs(b[1] - a[1])
    return a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n


def _text(moves):
    return '、'.join(f'{c} {x}' for c, x in moves)


assert _solve(MOVES) == ([(1, 5, 3, False), (3, 5, 4, True)], 3, 3, ANS) and _walk(MOVES) == (3, 3, ANS)

# 四種停下的情況：(標題, 指令, 平面的 x 範圍, 各段編號的位置與方向, 是哪一種檢查找到的)
CASES = [
    ('穿過舊路徑', [('U', 3), ('R', 2), ('D', 2), ('L', 4)], (-2.4, 2.6), (((0, 2.1), 'w'), ((1, 3), 'n'), ((2, 2), 'e'), ((1.1, 1), 's')), 'cross'),
    ('回到出發點', [('U', 2), ('R', 2), ('D', 2), ('L', 2)], (-0.6, 2.6), (((0, 1), 'w'), ((1, 2), 'n'), ((2, 1), 'e'), ((1.1, 0), 's')), 'cross'),
    ('在同一條直線上碰到', [('R', 2), ('U', 2), ('L', 4), ('D', 2), ('R', 3)], (-2.6, 2.6),
     (((1.1, 0), 'n'), ((2, 1), 'e'), ((-1, 2), 'n'), ((-2, 1), 'w'), ((-1, 0), 's')), 'overlap'),
    ('立刻往回走', [('U', 3), ('D', 2)], (-1, 1.6), (((0, 1.5), 'w'), ((0.42, 2), 'e')), 'overlap'),
]


def cases():
    s = Scene('四條自訂的小路徑：穿過舊路徑時第 4 個指令走 2 停下，回到出發點時第 4 個指令走 2 停下，在同一條直線上碰到第 1 段時第 5 個指令走 2 停下，立刻往回走時第 2 個指令走 0 停下')
    x, u = 30, 33
    for title, moves, (x0, x1), tags, how in CASES:
        j, t, total = _walk(moves)
        segs = _closed(moves)
        assert _solve(moves)[1:] == (j, t, total) and len(tags) == j + 1
        assert (_cross(segs, j + 1), _overlap(segs, j + 1)) == ((True, False) if how == 'cross' else (False, True))
        p = s.plane(x, 60, x0, x1, -0.6, 3.6, unit=u, names=('', ''))
        mid = x + p.w / 2
        pts = _points(moves)
        stop, end = _along(pts[j], pts[j + 1], t), pts[j + 1]
        for i in range(j + 1):
            a, b = pts[i], pts[i + 1] if i < j else stop
            if a != b:
                p.vec(a, b, 'on', head=8, sw=3)
            p.label(tags[i][0], i + 1, side=tags[i][1], fs=15, mono=True, color=C.V if a != b else C.MUTED, d=7, fw=700)
        if stop != end:  # 沒有執行的部分；落在舊路徑上時往旁邊移一點
            off = (0, 0) if how == 'cross' else (0.42, 0) if stop[0] == end[0] else (0, -0.36)
            p.vec((stop[0] + off[0], stop[1] + off[1]), (end[0] + off[0], end[1] + off[1]), 'idle', head=8, dash='5 4', sw=2.4)
        if stop != (0, 0):
            p.dot((0, 0), style='on', r=5)
        p.dot(stop, style='bad', r=7.5)
        s.label(mid, 24, title, fs=16, fill=C.INK, fw=700)
        y = p.y + p.h + 40
        s.label(mid, y, _text(moves), fs=14, fill=C.MUTED)
        s.label(mid, y + 25, f'第 {j + 1} 個指令走 {t} 停下', fs=14, fill=C.R, fw=600)
        x += p.w + 46
    return s


def run():
    log, j, best, total = _solve(MOVES)
    pts, segs, n = _points(MOVES), _closed(MOVES), len(MOVES)
    s = Scene('範例的二分搜：五條線段中 bad(5) 為真，bad(3) 為假，bad(4) 為真，因此機器人在第 4 個指令停下；前 3 個指令共走 6，第 4 個指令再走 3 碰到第 1 段，總距離是 9')
    p = s.plane(34, 34, -3, 4, -1, 4, unit=46, uy=46)
    seg = [p.vec(pts[i], pts[i + 1], 'ink', head=9, sw=3.2) for i in range(n)]
    trail = [p.seg(pts[i], pts[i], 'ok', sw=5.5).hide() for i in range(j + 1)]
    num = [p.label(((pts[i][0] + pts[i + 1][0]) / 2 + dx, (pts[i][1] + pts[i + 1][1]) / 2 + dy), i + 1, side=side, fs=16, mono=True, color=C.INK3, d=8, fw=700)
           for i, (side, dx, dy) in enumerate((('w', 0, -0.45), ('n', 0, 0), ('e', 0, 0), ('s', 0.9, 0), ('w', 0, 0)))]
    p.dot((0, 0), style='ink', r=5)
    stop = _along(pts[j], pts[j + 1], best)
    hit = p.dot(stop, style='bad', r=8).hide()
    bot = p.dot((0, 0), style='on', r=8).hide()

    x = 474
    s.label(x - 14, 81, '指令', fs=15, fill=C.MUTED, anchor='end')
    ins = s.arr(x, 62, [f'{c} {v}' for c, v in MOVES], size=44, gap=5, h=38, style='plain', fs=15, index=False)
    for i in range(1, n + 1):
        s.mono(ins.cx(i), 46, i, fs=14, fill=C.MUTED)
    s.mono(x - 14, 137, 'bad(k)', fs=15, fill=C.MUTED, anchor='end')
    val = s.arr(x, 118, ['?'] * n, size=44, gap=5, h=38, style='dim', fs=16, index=False)
    pl, ph, pm = val.pointer(1, 'lo', color=C.V), val.pointer(n, 'hi', color=C.V), val.pointer(3, 'mid', color=C.O)
    for q in (pl, ph, pm):
        q.hide()
    say = s.label(x, 214, '', fs=16, fill=C.INK, anchor='start', fw=700)
    ln = [s.label(x, 244 + 26 * i, '', fs=16, fill=C.G, anchor='start', fw=700) for i in range(2)]

    def look(k):
        """只看前 k 段，其餘畫成淡色。"""
        for i in range(n):
            seg[i].style('on' if i < k else 'idle')
            num[i].set(fill=C.V if i < k else C.FAINT)
            ins[i + 1].style('soft' if i < k else 'dim')

    def judge(k):
        look(k)
        s.phase(700)
        bad = _bad(segs, k)
        if bad:
            hit.show()
            for i in (0, 3):
                seg[i].style('bad')
                num[i].set(fill=C.R)
            say.set(text='第 4 段與第 1 段相交', fill=C.R)
        else:
            say.set(text=f'前 {k} 段沒有相交', fill=C.G)
        val[k].text('真' if bad else '假').style('bad' if bad else 'ok')
        return bad

    s.step('先假設機器人永遠不會停，把範例的五條線段全部畫出來，編號對應右邊的指令。`bad(k)` 代表前 k 條線段中有沒有兩條相交，要找出第一個為真的 k。')
    val[1].text('假').style('ok')
    pl.show()
    assert judge(n)
    ph.show()
    s.step('先檢查全部 5 段。第 4 段與第 1 段在 (0, 1) 相交，`bad(5)` 為真，hi 放在 5。只有 1 條線段時不可能相交，`bad(1)` 為假，lo 放在 1。')
    lo, hi = 1, n
    cap = {3: 'mid = (1 + 5) / 2 = 3，只看前 3 段。沒有任何兩段相交，`bad(3)` 為假，第一個為真的 k 在 3 的右邊，lo 移到 3。',
           4: 'mid = (3 + 5) / 2 = 4，只看前 4 段。第 4 段與第 1 段相交，`bad(4)` 為真，hi 移到 4。lo 與 hi 相鄰，搜尋結束。'}
    for a, b, mid, bad in log:
        assert (a, b) == (lo, hi)
        hit.hide()
        say.set(text='')
        val.point(pm, mid)
        pm.show()
        assert judge(mid) == bad
        s.phase(900)
        lo, hi = (lo, mid) if bad else (mid, hi)
        val.point(pl, lo)
        val.point(ph, hi)
        pm.hide()
        s.step(cap[mid])
    assert (lo, hi) == (j, j + 1)

    # 機器人實際走的路
    look(0)
    hit.hide()
    say.set(text=f'機器人在第 {j + 1} 個指令停下', fill=C.INK)
    ins[j + 1].style('soft')
    bot.show()
    s.phase(500)
    got = []
    for i in range(j):
        trail[i].show()
        s.phase(30)
        trail[i].at(pts[i], pts[i + 1])
        bot.at(pts[i + 1])
        ins[i + 1].style('ok')
        got.append(MOVES[i][1])
        ln[0].set(text='已走：' + ' + '.join(map(str, got)) + (f' = {sum(got)}' if len(got) > 1 else ''))
        s.phase(700)
    s.step('`bad(3)` 為假，機器人走完前 3 個指令都沒有停，共走 2 + 3 + 1 = 6。`bad(4)` 為真，所以在第 4 個指令的過程中停下。')
    trail[j].show()
    s.phase(30)
    trail[j].at(pts[j], stop)
    bot.at(stop)
    s.phase(900)
    bot.hide()
    hit.show()
    ins[j + 1].style('ok')
    say.set(text=f'第 4 個指令走 {best} 停下', fill=C.R)
    ln[1].set(text=f'總距離：{sum(got)} + {best} = {total}')
    s.step('第 4 個指令從 (3, 1) 往左，走 3 單位後在 (0, 1) 碰到第 1 段，立刻停下。總距離是 6 + 3 = 9，與範例的輸出相同。')
    return s


TURNS = [('往右轉', 'R', 2), ('繼續往上', 'U', 2), ('往回走', 'D', 2)]


def double():
    s = Scene('先往上走 3，接著往右、往上、往下三種情況。原本的座標中兩段都共用 (0, 3)，三種情況都判成相交；座標放大兩倍並把第二段的起點前移 1 之後，往右與往上和第一段相距 1，只有往下仍然重疊')
    u, y1, y2 = 27, 84, 336
    s.label(20, 50, '原本的座標：兩段都包含端點 (0, 3)，三種情況都判成相交', fs=15, fill=C.INK, anchor='start', fw=600)
    s.label(20, 302, '座標乘以 2，第二段的起點前移 1：只有往回走仍然相交', fs=15, fill=C.INK, anchor='start', fw=600)
    for q, (title, c, x) in enumerate(TURNS):
        moves = [('U', 3), (c, x)]
        X, back = 46 + q * 236, c == 'D'
        a, b = _points(moves)[:2], _points(moves)[1:]
        p = s.plane(X, y1, -2.4, 2.8, 0, 5.4, unit=u, names=('', ''))
        mid = X + p.w / 2
        s.label(mid, 18, f'{title}：U 3、{c} {x}', fs=16, fill=C.O, fw=700)
        p.seg(*a, 'on', sw=10, op=0.3)
        p.vec(*b, 'warm', head=8, sw=3)
        p.dot((0, 0), style='on', r=4.5)
        p.dot((0, 3), '(0, 3)', side='w', style='bad', r=6.5, fs=14)
        s.label(mid, p.y + p.h + 36, '相交' if back else '沒有停下，卻判成相交', fs=14, fill=C.R, fw=600)
        # 放大兩倍
        (s1, e1), (s2, e2) = _closed(moves)
        d = s.plane(X, y2, -4.8, 5.6, 0, 10.8, unit=u / 2, ticks=2, names=('', ''))
        d.seg(s1, e1, 'on', sw=10, op=0.3)
        d.vec(s2, e2, 'warm', head=8, sw=3)
        d.dot(s1, style='on', r=4.5)
        d.dot(e1, f'({e1[0]}, {e1[1]})', side='w', style='on', r=4.5, fs=14)
        text = f'({s2[0]}, {s2[1]})'
        d.dot(s2, '' if c == 'R' else text, side='e', style='warm', r=4.5, fs=14)
        if c == 'R':  # 標籤放在箭頭下方，與箭頭留出間隔
            d.label(s2, text, side='se', fs=14, color=C.O, mono=True, d=14.5, fw=600)
        over = _bad(_closed(moves), 2)
        gap = abs(s2[0] - e1[0]) + abs(s2[1] - e1[1])
        assert gap == 1 and over == back == (_walk(moves)[0] is not None)
        s.label(mid, d.y + d.h + 36, '重疊，判成相交' if over else f'相距 {gap}，沒有相交', fs=14, fill=C.R if over else C.G, fw=600)
    return s


class _Count:
    """右側的計數格，與平面上水平線段的 y 座標對齊。"""

    def __init__(self, s, p, x, ys):
        self.s, self.p, self.x, self.ys, self.h = s, p, x, ys, 36
        self.c = [s.cell(x, p.at(0, y)[1] - self.h / 2, 46, self.h, 0, 'plain', fs=18) for y in ys]
        self.bg = s.rect(x - 6, 0, 58, 10, fill='none', stroke=C.O, sw=2.6, rx=9).hide()
        for k, y in enumerate(ys, 1):
            s.label(x + 62, p.at(0, y)[1], f'編號 {k}，y = {y}', fs=14, fill=C.INK3, anchor='start')
        self.val = [0] * len(ys)
        self.reset()

    def reset(self):
        self.bg.hide()
        for v, c in zip(self.val, self.c):
            c.text(v).style('pale' if v else 'plain')
            c.t.set(fill=C.V if v else C.FAINT)

    def frame(self, lo, hi):
        """橙框圍住編號 lo 到 hi。"""
        top, low = self.c[hi - 1].y - 6, self.c[lo - 1].y + self.h + 6
        self.bg.set(y=top, height=low - top).show()


def sweep():
    segs, n = _closed(MOVES), len(MOVES)
    ys, ev = _events(segs)
    assert ys == [2, 4] and [e[4] for e in ev] == [3, 4, 0, 1, 3, 2, 1]
    s = Scene('放大兩倍後的範例以掃描線檢查交叉：bad(3) 的兩次查詢總和都是 0，結果為假；bad(4) 在 x = -4 加入第 4 段，x = 0 查詢第 1 段時總和是 1，結果為真')
    p = s.plane(34, 52, -5, 7, -1, 7, unit=33, uy=31, names=('x', ''))
    s.mono(p.x - 13, p.y - 17, 'y', fs=13, fill=C.MUTED)
    seg = [p.seg(a, b, 'ink', sw=3.4) for a, b in segs]
    ends = [[p.dot(q, style='ink', r=4.5) for q in ab] for ab in segs]
    num = [p.label(((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy), i + 1, side=side, fs=16, mono=True, color=C.INK3, d=8, fw=700)
           for i, ((a, b), (side, dx, dy)) in enumerate(zip(segs, (('w', 0, -1), ('n', 0, 0), ('e', 0, 0), ('s', 2, 0), ('w', 0, 0))))]
    hit = p.dot((0, 2), style='bad', r=8).hide()
    line = p.vline(-5, 'warm')
    line.set(sw=1.8, y1=p.y - 22, y2=p.y + p.h, op=0)
    lt = s.mono(p.at(-5, 0)[0], p.y - 34, '', fs=15, fill=C.O, fw=700, op=0)
    x = 470
    cnt = _Count(s, p, x, ys)
    title = s.label(x - 4, 26, '', fs=17, fill=C.INK, anchor='start', fw=700)
    s.label(x - 4, 60, '進行中的水平線段數量', fs=14, fill=C.MUTED, anchor='start')
    fm = s.label(x - 4, 252, '', fs=16, fill=C.O, anchor='start', fw=700)
    res = s.label(x - 4, 282, '', fs=16, fill=C.INK, anchor='start', fw=700)

    def look(k):
        for i in range(n):
            st = 'ink' if i < k else 'dim'
            seg[i].style(st)
            num[i].set(fill=C.INK3 if i < k else C.FAINT)
            for q in ends[i]:
                q.style(st)

    def paint(i, st):
        seg[i].style(st)
        num[i].set(fill={'on': C.V, 'warm': C.O, 'idle': C.MUTED, 'bad': C.R}[st])
        for q in ends[i]:
            q.style('dim' if st == 'idle' else st)

    s.step('這是範例放大兩倍、起點前移 1 之後的五條閉線段，轉彎處都空出 1。水平線段只有 y = 2 與 y = 4 兩種高度，右邊各用一格記錄掃描線目前穿過幾條。')
    say = {
        (3, 0, 1): 'x = 0 是第 1 段，y 從 0 到 4，查詢編號 1 到 2。第 2 段從 x = 1 才開始，還沒有加入，總和是 0，沒有交叉。',
        (3, 1, 0): 'x = 1 是第 2 段的左端點。把第 2 段加入，y = 4 是編號 2，這一格由 0 變成 1。',
        (3, 6, 1): 'x = 6 是第 3 段，y 從 2 到 3，只查詢編號 1。第 2 段的 y = 4 不在範圍內，總和是 0，轉彎處沒有被誤判。',
        (3, 6, 2): '第 2 段的右端點也在 x = 6，查詢完才移除，編號 2 變回 0。事件全部處理完，沒有交叉，`bad(3)` 為假。',
        (4, -4, 0): '換成檢查前 4 段，從頭開始掃描。x = -4 是第 4 段的左端點，y = 2 是編號 1，這一格變成 1。',
        (4, 0, 1): 'x = 0 查詢第 1 段，y 從 0 到 4，也就是編號 1 到 2。總和是 1，代表第 4 段與第 1 段交叉，`bad(4)` 為真。',
    }
    out = {}
    for k in (3, 4):
        live = set()
        cnt.val = [0] * len(ys)
        assert not _overlap(segs, k)
        look(k)
        title.set(text=f'bad({k})：只看前 {k} 段')
        res.set(text='')
        out[k] = False
        for X, t, lo, hi, i in ev:
            if i >= k:
                continue
            cnt.reset()
            fm.set(text='', fill=C.O)
            for q in range(k):
                if seg[q].st == 'warm':
                    paint(q, 'idle')
            line.at(X).set(op=1)
            lt.set(x=p.at(X, 0)[0], text=f'x = {X}', op=1)
            s.phase(600)
            if t == 1:
                paint(i, 'warm')
                cnt.frame(lo, hi)
                s.phase(600)
                part = cnt.val[lo - 1:hi]
                got = sum(part)
                assert got == sum(1 for q in live if lo <= bisect_left(ys, segs[q][0][1]) + 1 <= hi)
                fm.set(text='總和：' + (' + '.join(map(str, part)) + f' = {got}' if len(part) > 1 else str(got)), fill=C.R if got else C.G)
                if got:
                    out[k] = True
                    hit.show()
                    for c, v in zip(cnt.c[lo - 1:hi], part):
                        if v:
                            c.style('bad')
                    paint(3, 'bad')
                    paint(0, 'bad')
                    res.set(text=f'交叉，bad({k}) 為真', fill=C.R)
            else:
                (live.add if t == 0 else live.discard)(i)
                cnt.val[lo - 1] += 1 - t
                cnt.reset()
                cnt.c[lo - 1].style('on' if t == 0 else 'bad')
                cnt.c[lo - 1].t.set(fill=C.WHITE if t == 0 else C.R)
                paint(i, 'on' if t == 0 else 'idle')
                if t == 2:
                    res.set(text=f'沒有交叉，bad({k}) 為假', fill=C.G)
            s.step(say[k, X, t])
            if out[k]:
                break
    assert out == {3: False, 4: True} == {k: _bad(segs, k) for k in (3, 4)}
    return s


PATH = [('U', 4), ('R', 3), ('D', 3), ('R', 4), ('U', 4), ('L', 2), ('D', 3), ('L', 6)]


def best():
    _, j, d, total = _solve(PATH)
    b, dist = _best(PATH, j)
    pts = _points(PATH)
    (sx, sy), dx = pts[j], DIR[PATH[j][0]][0]
    assert _walk(PATH) == (j, d, total) == (7, 2, 25) and b == d and dist == {0: 5, 2: 2, 4: -2} and (sx, sy, dx) == (5, 2, -1)
    s = Scene('自訂的路徑在 (5, 2) 往左前進：第 1 段在 x = 0，距離 5；第 3 段在 x = 3，距離 2，最先碰到；第 5 段在 x = 7，距離是 -2，在背後碰不到')
    p = s.plane(34, 34, -2, 8, 0, 6, unit=40, uy=42)
    look = {0: ('on', C.V), 2: ('ok', C.G), 4: ('ink', C.MUTED)}
    for i in range(j):
        p.vec(pts[i], pts[i + 1], look[i][0] if i in dist else 'idle', head=8, sw=4 if i in dist else 2.4)
    for i, side, pt in ((0, 'w', (0, 3)), (1, 'n', (1.5, 4)), (2, 'e', (3, 3.3)), (3, 's', (6.3, 1)), (4, 'e', (7, 3.3)), (5, 'n', (6, 5)), (6, 'e', (5, 3.3))):
        p.label(pt, i + 1, side=side, fs=16 if i in dist else 14, mono=True, color=look[i][1] if i in dist else C.MUTED, d=8, fw=700)
    stop = _along(pts[j], pts[j + 1], d)
    p.vec(stop, pts[j + 1], 'idle', head=8, dash='5 4', sw=2.2)
    p.seg(pts[j], stop, 'warm', sw=5)
    p.label((4, 2), f'距離 {d}', side='n', fs=15, color=C.O, d=8, fw=700)
    p.vec((sx, sy), (7, sy), 'idle', head=8, dash='3 4', sw=2)
    p.label((6, 2), f'距離 {dist[4]}', side='n', fs=15, color=C.MUTED, d=7, fw=700)
    p.vec((sx, 0.5), (0, 0.5), 'on', head=8, sw=2)
    p.label((1.5, 0.5), f'距離 {dist[0]}', side='n', fs=15, color=C.V, d=6, fw=700)
    p.dot((sx, sy), style='warm', r=6.5)
    p.dot(stop, style='bad', r=8)
    p.label((sx, sy), '(5, 2)', side='se', fs=14, mono=True, color=C.O, d=9, fw=700)
    p.label(stop, '(3, 2)', side='sw', fs=14, mono=True, color=C.R, d=10, fw=700)
    x = 478
    note = {0: '碰得到，但距離較遠', 2: '最先碰到，在這裡停下', 4: '在背後，碰不到'}
    for r, i in enumerate((0, 2, 4)):
        y, X = 62 + r * 82, pts[i][0]
        assert dist[i] == (X - sx) * dx
        s.label(x, y, f'第 {i + 1} 段，x = {X}', fs=15, fill=look[i][1], anchor='start', fw=700)
        s.mono(x, y + 25, f'({X} - {sx}) × ({dx}) = {dist[i]}', fs=17, fill=C.INK, anchor='start', fw=700)
        s.label(x, y + 48, note[i], fs=14, fill=look[i][1], anchor='start')
    return s
