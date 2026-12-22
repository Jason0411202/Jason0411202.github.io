from collections import deque

from viz import *

GRID = ['########', '#M..A..#', '#.#.M#.#', '#M#..#..', '#.######']
DIRS = (('U', -1, 0), ('D', 1, 0), ('L', 0, -1), ('R', 0, 1))


def _cells(grid, chars):
    return [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch in chars]


def _monsters(grid):
    """與 AC 程式相同的多起點 BFS：每一格最早有怪物到達的時間，走不到的格子不在結果裡。"""
    dist = {v: 0 for v in _cells(grid, 'M')}
    q = deque(dist)
    while q:
        r, c = q.popleft()
        for _, dr, dc in DIRS:
            v = r + dr, c + dc
            if 0 <= v[0] < len(grid) and 0 <= v[1] < len(grid[0]) and grid[v[0]][v[1]] != '#' and v not in dist:
                dist[v] = dist[r, c] + 1
                q.append(v)
    return dist


def _player(grid, mdist):
    """與 AC 程式相同的第二次 BFS。回傳時間、來源方向、出口，以及每次取出時對四個方向的判斷。"""
    a = _cells(grid, 'A')[0]
    dist, frm, log, q = {a: 0}, {}, [], deque([a])
    while q:
        r, c = q.popleft()
        if r in (0, len(grid) - 1) or c in (0, len(grid[0]) - 1):
            return dist, frm, (r, c), log
        acts = []
        for ch, dr, dc in DIRS:
            v = r + dr, c + dc
            if grid[v[0]][v[1]] == '#' or v in dist:
                continue
            ok = dist[r, c] + 1 < mdist.get(v, math.inf)
            if ok:
                dist[v], frm[v] = dist[r, c] + 1, (ch, (r, c))
                q.append(v)
            acts.append((v, dist[r, c] + 1, ok))
        log.append(((r, c), acts))
    return dist, frm, None, log


def _poly(points):
    """依序經過各點的折線。"""
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in points)


def _route(frm, end):
    out, v = [], end
    while v in frm:
        out.append((v, frm[v][0]))
        v = frm[v][1]
    return out


MDIST = _monsters(GRID)
TIME, FROM, EXIT, LOG = _player(GRID, MDIST)
BACK = _route(FROM, EXIT)
assert ''.join(ch for _, ch in reversed(BACK)) == 'RRDDR' and EXIT == (3, 7)


def run():
    """範例推演：先讓所有怪物同時擴散求出 mdist，再讓玩家從 A 擴散，只走進時間小於 mdist 的格子。"""
    s = Scene('範例推演：三隻怪物同時擴散，每一格左上角填入怪物最早到達的時間；接著玩家從 A 擴散，只走進自己更早到達的格子，第 5 步走到最右邊的邊界格，路徑是 RRDDR')
    t = s.table(0, 0, [['' for _ in row] for row in GRID], w=58, h=50, gap=16, first=(0, 0), fs=20, rx=6)
    for r, row in enumerate(GRID):
        for c, ch in enumerate(row):
            t[r, c].style('wall' if ch == '#' else 'plain')
    floor = _cells(GRID, '.AM')
    md = {v: s.label(t[v].x + 12, t[v].y + 14, '', fs=17, fill=C.R, fw=700, mono=True) for v in floor}
    big = {v: s.label(t[v].cx + 6, t[v].cy + 7, '', fs=21, fill=C.INK, fw=700, mono=True) for v in floor}
    cmp = {v: s.label(t[v].cx + 1, t[v].cy + 12, '', fs=18, fill=C.INK, fw=700, mono=True) for v in floor}
    y = t.bottom + 30
    s.label(t.x, y, '左上角紅字：怪物最早到達的時間 mdist', fs=16, anchor='start', fill=C.R, fw=600)
    who = s.label(t.right, y, '', fs=16, anchor='end', fill=C.V, fw=600)
    out = s.label(t.x, y + 34, '', fs=18, anchor='start', fw=700)
    start = _cells(GRID, 'A')[0]
    t[start].style('soft')
    big[start].set(text='A', fill=C.V)
    for v in _cells(GRID, 'M'):
        t[v].style('badfill')
        big[v].set(text='M', fill=C.WHITE)
        md[v].set(fill=C.WHITE)
    s.step('深色是牆壁，A 是玩家，M 是怪物。玩家要走到地圖最外圈的邊界格，途中不能碰到怪物。先計算每一格最早在第幾步會有怪物到達。')
    for v in _cells(GRID, 'M'):
        md[v].set(text=0)
    s.step('把三隻怪物同時放進 `queue`，它們所在的格子在第 0 步就有怪物，`mdist` 都是 0。')
    top = max(MDIST.values())
    assert top == 6

    def ring(k):
        for v in floor:
            if MDIST[v] == k:
                md[v].set(text=k)
                t[v].style('warm')
            elif 0 < MDIST[v] < k:
                t[v].style('soft' if v == start else 'plain')

    ring(1)
    s.step('三隻怪物同時往外走一步，橙色的格子是第 1 步就能走到的格子，`mdist` 填 1。A 旁邊就有怪物，所以 A 也是 1。')
    ring(2)
    s.step('再走一步，填上 2。每一格只填第一次被走到的時間，也就是最近的那一隻怪物需要的步數。')
    for k in range(3, top + 1):
        ring(k)
        s.phase(560)
    ring(top + 1)
    s.step('一直擴散到沒有新的格子，`mdist` 就全部填完。例如最右邊的邊界格是 6，代表怪物最快在第 6 步才能到那裡。')
    who.set(text='中間紫字：玩家到達的時間')
    big[start].set(text=0, fill=C.WHITE)
    t[start].style('on')
    md[start].set(fill=C.WHITE)
    s.step('接著從 A 做第二次 BFS。玩家在第 0 步站在 A，中間的紫字記錄玩家到達的時間。之後每走一步，都要比怪物更早到達。')
    arrows, last = {}, None

    def look(u, acts, cap):
        nonlocal last
        if last is not None:
            t[last].style('soft')
            md[last].set(fill=C.R)
            big[last].set(fill=C.V)
        t[u].style('on')
        md[u].set(fill=C.WHITE)
        big[u].set(fill=C.WHITE)
        last = u
        s.phase(420)
        for v, k, ok in acts:
            m = MDIST[v]
            if v not in _cells(GRID, 'M'):        # 先顯示比較，再決定能不能走進去
                t[v].style('warm' if ok else 'bad')
                cmp[v].set(text=f'{k}<{m}' if ok else f'{k}≥{m}', fill=C.G if ok else C.R)
            if not ok:
                s.mark((t[u].cx + t[v].cx) / 2, (t[u].cy + t[v].cy) / 2, False, r=8)
            s.phase(620)
            if ok:
                cmp[v].set(text='')
                arrows[v] = t.arrow(u, v, stroke=C.V, sw=2.6, inset=0.56)
                t[v].style('soft')
                big[v].set(text=k, fill=C.V)
                s.phase(300)
        if cap:
            s.step(cap)
        else:
            s.phase(300)

    caps = [
        '從 A 出發，下一步是第 1 步。左右兩格的 `mdist` 是 2，1 < 2，玩家更早到達，可以走進去。下方的 `mdist` 是 0，怪物已經在那裡，不能走。',
        '取出 A 左邊的格子，下一步是第 2 步。相鄰兩格的 `mdist` 都是 1，2 ≥ 1，怪物可以先走到那裡等待，都不能走進去。',
        '取出 A 右邊的格子。再往右一格的 `mdist` 是 3，2 < 3，可以走進去，時間記為 2。',
        None,
        '接著往下走兩格：3 < 4，4 < 5，玩家都更早到達，時間依序記為 3 與 4。',
        '往右走：5 < 6，走到最右邊一行的格子，時間記為 5。',
    ]
    assert len(LOG) == len(caps)
    for (u, acts), cap in zip(LOG, caps):
        look(u, acts, cap)
    t[last].style('soft')
    md[last].set(fill=C.R)
    big[last].set(fill=C.V)
    t[EXIT].style('okfill')
    md[EXIT].set(fill=C.WHITE)
    big[EXIT].set(fill=C.WHITE)
    s.step('取出這一格，它是邊界格，玩家成功逃出，共走 5 步。')
    got = []
    for v, ch in BACK:
        got.append(ch)
        arrows[v].set(stroke=C.G)
        u = FROM[v][1]
        t[u].style('ok')
        big[u].set(fill=C.G)
        out.set(text='倒著收集：' + ' '.join(got), fill=C.INK)
        s.phase(480)
    s.step('還原路徑：從邊界格沿著箭頭的反方向退回 A，沿途收集到 R、D、D、R、R，順序與實際走的相反。')
    out.set(text='反轉：' + ' '.join(reversed(got)) + '，共 5 步', fill=C.G)
    s.step('反轉之後得到 RRDDR，與範例相同。路徑上每一格的玩家時間都小於左上角的 `mdist`，每一步都比怪物更早到達。')
    return s


def window():
    """同一格的時間軸：從 mdist 開始，怪物任何時刻都可能在這一格，只有更早經過才安全。"""
    s = Scene('mdist 為 3 的一格在時間軸上的情形：第 3 步起怪物隨時可能在這一格，玩家在第 2 步經過安全，在第 3 步與第 4 步到達都會碰到怪物')
    x0, dx, y = 60, 92, 150
    x = lambda k: x0 + k * dx
    s.rect(x(3) - 26, y - 100, x(6) - x(3) + 74, 126, fill=C.RL, stroke='none', sw=0, rx=10)
    s.label((x(3) - 26 + x(6) + 48) / 2, y - 120, '第 3 步起，怪物隨時可能在這一格', fs=16, fill=C.R, fw=700)
    s.arrow(x(0) - 26, y, x(6) + 56, y, stroke=C.INK, sw=1.8)
    for k in range(7):
        s.line(x(k), y - 5, x(k), y + 5, stroke=C.INK, sw=1.8)
        s.mono(x(k), y + 48, k, fs=17, fill=C.R if k == 3 else C.INK3, fw=700 if k == 3 else 500)
    s.label(x(6) + 62, y + 48, '時間', fs=15, fill=C.MUTED, anchor='start')
    s.label(x(3), y + 74, 'mdist = 3', fs=16, fill=C.R, fw=700, mono=True)
    for k, tx, ok in ((2, '較早', True), (3, '同時', False), (4, '較晚', False)):
        s.label(x(k), y - 80, tx, fs=16, fill=C.G if ok else C.R, fw=700)
        s.cell(x(k) - 19, y - 62, 38, 38, 'A', 'okfill' if ok else 'badfill', 18, 19)
        s.arrow(x(k), y - 22, x(k), y - 7, stroke=C.G if ok else C.R, sw=2, head=6)
        s.mark(x(k) + 24, y - 60, ok, r=9)
    return s


def swap():
    """玩家與怪物互相穿過：怪物在前一步就站在那一格，所以 mdist 一定更小，已經被同一個條件排除。"""
    s = Scene('第 2 步玩家在左邊的格子 X、怪物在右邊的格子 Y，第 3 步兩者互換位置。怪物在第 2 步就站在 Y，所以 Y 的 mdist 最多是 2，玩家第 3 步才到，條件不成立')
    w = 62
    for q, k in enumerate((2, 3)):
        y = 34 + q * 118
        s.label(0, y + w / 2, f'第 {k} 步', fs=17, fw=700, anchor='start')
        for j, name in enumerate('XY'):
            x = 84 + j * (w + 10)
            player = (j == 0) == (k == 2)
            s.cell(x, y, w, w, 'A' if player else 'M', 'on' if player else 'badfill', 22, 8)
            if q == 0:
                s.mono(x + w / 2, 16, name, fs=17, fw=700, fill=C.INK3)
    a, b, y0, y1 = 84 + w / 2, 84 + w + 10 + w / 2, 34 + w + 6, 34 + 118 - 6
    s.arrow(a + 4, y0, b - 4, y1, stroke=C.V, sw=2.4)
    s.arrow(b - 4, y0, a + 4, y1, stroke=C.R, sw=2.4)
    s.label(262, 34 + w / 2 - 14, '怪物在第 2 步就站在 Y', fs=16, anchor='start', fw=600, fill=C.R)
    s.label(262, 34 + w / 2 + 14, 'Y 的 mdist ≤ 2', fs=17, anchor='start', fw=700, fill=C.R)
    s.label(262, 34 + 118 + w / 2 - 14, '玩家在第 3 步才走到 Y', fs=16, anchor='start', fw=600, fill=C.V)
    s.label(262, 34 + 118 + w / 2 + 14, '3 < mdist 不成立，不會走進 Y', fs=17, anchor='start', fw=700)
    return s


def safe():
    """任何一條安全路線上的格子，第二次 BFS 到達的時間不會比較晚，所以也都走得進去。"""
    grid = ['########', '#M...###', '#..A....', '########']
    route = [(2, 3), (1, 3), (1, 4), (2, 4), (2, 5), (2, 6), (2, 7)]
    mdist = _monsters(grid)
    time, frm, end, _ = _player(grid, mdist)
    red = [mdist[v] for v in route]
    bfs = [time[v] for v in route]
    k = len(route) - 1
    assert all(abs(a - c) + abs(b - d) == 1 for (a, b), (c, d) in zip(route, route[1:])) and end == route[-1]
    assert all(i < red[i] for i in range(k + 1))                       # 路線本身是安全的
    assert all(bfs[i] <= i for i in range(k + 1)) and bfs != list(range(k + 1))
    assert red == [3, 2, 3, 4, 5, 6, 7] and bfs == [0, 1, 2, 1, 2, 3, 4]
    s = Scene('左圖的地圖上有一條繞路的安全路線，共 6 步，以及第二次 BFS 走的捷徑，共 4 步。右圖把路線上每一格的三個數字畫成三條線：mdist 最高，路線的步數在中間，第二次 BFS 的時間最低')
    t = s.table(0, 54, [['' for _ in row] for row in grid], w=40, h=40, gap=8, first=(0, 0), fs=18, rx=6)
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            t[r, c].style('wall' if ch == '#' else 'badfill' if ch == 'M' else 'plain')
            if ch == 'M':
                t[r, c].text('M')
    s.label(t.x, 6, '橙色：一條安全的路線，數字是第幾步', fs=16, fw=700, fill=C.O, anchor='start')
    s.label(t.x, 32, '紫色：第二次 BFS 走的路線', fs=16, fw=700, fill=C.V, anchor='start')
    s.path(_poly([(t[v].cx, t[v].cy) for v in route]), fill='none', stroke=C.OM, sw=9)
    for i, v in enumerate(route):
        s.circle(t[v].cx, t[v].cy, 14, fill=C.OL, stroke=C.O, sw=1.8)
        s.mono(t[v].cx, t[v].cy, i, fs=17, fw=700, fill=C.O)
    for v, _ in _route(frm, end):
        t.arrow(frm[v][1], v, stroke=C.V, sw=2.6, inset=0.38)
    ox, oy, ux, uy = 418, 230, 33, 27
    s.line(ox - 12, oy + 32, ox + k * ux + 12, oy + 32, stroke=C.LINE2, sw=1.4)
    for i in range(k + 1):
        s.mono(ox + i * ux, oy + 50, i, fs=16, fill=C.O, fw=700)
    s.label(ox + k * ux / 2, oy + 74, '橙色路線的第幾步', fs=15, fill=C.MUTED)
    for vals, color, name in ((list(range(k + 1)), C.O, '路線步數'), (red, C.R, 'mdist'), (bfs, C.V, 'BFS 時間')):
        xy = [(ox + i * ux, oy - v * uy) for i, v in enumerate(vals)]
        s.path(_poly(xy), fill='none', stroke=C.OM if color == C.O else color, sw=9 if color == C.O else 2.4)
        for (x, y), v in zip(xy, vals):
            if color != C.O:
                s.circle(x, y, 4.5, fill=color, stroke=C.WHITE, sw=1.2)
                s.mono(x, y + (-15 if color == C.R else 15), v, fs=15, fw=700, fill=color)
        s.label(xy[-1][0] + 14, xy[-1][1], name, fs=16, fw=700, fill=color, anchor='start')
    return s
