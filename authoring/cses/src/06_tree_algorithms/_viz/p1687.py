"""1687 Company Queries I：把 k 拆成 2 的冪次，每段跳躍預先存在 up 表。"""
from viz import C, Scene, rooted, tree_pos

BOSS = [1, 1, 3, 3]  # 員工 2 到 5 的上司
QUERY = [(4, 1), (4, 2), (4, 3)]
OUT = [3, 1, -1]


def _table(boss, log):
    """與 AC 程式相同的建表方式，up[j][0] 一律是 0。"""
    n = len(boss) + 1
    up = [[0] * (n + 1) for _ in range(log)]
    up[0][2:] = boss
    for j in range(1, log):
        for x in range(1, n + 1):
            up[j][x] = up[j - 1][up[j - 1][x]]
    return up


def _arc(s, p, q, r, k, gap, color, text):
    """由 p 往左跳到 q 的弧線，k = -1 畫在上方、1 畫在下方，畫法與 1688 的橫向鏈一致。"""
    (x1, y1), (x2, y2) = p, q
    y1, y2 = y1 + k * (r + 3), y2 + k * (r + 3)
    cy = y1 + k * (34 + 5 * (x1 - x2) / gap)
    top = (y1 + 2 * cy + y2) / 4
    line = s.path(f'M{x1} {y1} Q{(x1 + x2) / 2} {cy} {x2} {y2}', stroke=color, sw=2.2)
    return line, s.label((x1 + x2) / 2, top + k * 11, text, fs=14, fill=color, fw=600)


def split():
    n, k = 15, 13
    up = _table(list(range(1, n)), 4)
    s = Scene('一條 15 位員工的鏈，從員工 15 往上 13 層：逐層走要 13 步，拆成 1 層、4 層、8 層只要跳 3 次，同樣停在員工 2')
    gap, r, y = 47, 16, 100
    pos = {v: (20 + gap * v, y) for v in range(1, n + 1)}
    g = s.graph(pos, [(v, v + 1) for v in range(1, n)], r=r, fs=15)
    x, hops = n, []
    for j in range(4):
        if k >> j & 1:
            u = up[j][x]
            _arc(s, pos[x], pos[u], r, -1, gap, C.V, f'{1 << j} 層')
            hops.append(1 << j)
            x = u
            g[x].style('soft')
    assert hops == [1, 4, 8] and sum(hops) == k and x == n - k == 2
    g[n].style('on')
    g[x].style('okfill')
    for v in range(n, x, -1):
        (x1, y1), (x2, _) = pos[v], pos[v - 1]
        s.path(f'M{x1 - 3} {y1 + r + 4} Q{(x1 + x2) / 2} {y1 + r + 24} {x2 + 3} {y1 + r + 4}', stroke=C.LINE2, sw=2)
    s.label((pos[n][0] + pos[x][0]) / 2, y + r + 38, f'逐層往上走：{k} 步', fs=15, fill=C.MUTED, fw=600)
    s.label((pos[n][0] + pos[x][0]) / 2, 8, f'倍增：{len(hops)} 次跳躍，1 + 4 + 8 = {k}', fs=15, fill=C.V, fw=600)
    return s


def build():
    n = 9
    up = _table(list(range(1, n)), 3)
    s = Scene('9 位員工排成一條鏈，依序填出往上 1 層、2 層、4 層的上司，每一列都由上一列連查兩次得到')
    gap, r, y, x0 = 58, 17, 104, 92
    pos = {v: (x0 + gap * v, y) for v in range(n + 1)}
    g = s.graph(pos, [(v, v + 1) for v in range(1, n)], r=r, fs=15)
    g[0].style('dim')
    w, h, top = 46, 34, 148
    cell = {}
    for j in range(3):
        cy = top + j * (h + 8) + h / 2
        s.mono(x0 - 36, cy - 8, f'up[{j}]', fs=15, fill=C.INK3, anchor='end', fw=600)
        s.label(x0 - 36, cy + 10, f'往上 {1 << j} 層', fs=13, fill=C.MUTED, anchor='end')
        for x in range(n + 1):
            cell[j, x] = s.cell(pos[x][0] - w / 2, cy - h / 2, w, h, '', 'plain', 17)
            if x == 0:
                cell[j, x].text(0).style('dim')
    known, arcs = set(), []

    def put(j, x, style=None):
        known.add((j, x))
        cell[j, x].text(up[j][x]).style(style or ('plain' if up[j][x] else 'dim'))

    def clear():
        for a in arcs:
            a.hide()
        arcs.clear()
        for v in g:
            g[v].style('plain' if v else 'dim')
        for (j, x), c in cell.items():
            c.style('dim' if x == 0 or (j, x) in known and not up[j][x] else 'plain')

    def hop(x, u, color, text, k=-1):
        arcs.extend(_arc(s, pos[x], pos[u], r, k, gap, color, text))

    def look(j, x):
        """連查兩次上一列：深紫是第一次查的格子，淺紫是第二次查的格子。"""
        a, b = up[j - 1][x], up[j - 1][up[j - 1][x]]
        assert b == up[j][x]
        g[x].style('on')
        cell[j - 1, x].style('on')
        hop(x, a, C.V, f'{1 << j - 1} 層')
        s.phase(620)
        g[a].style('soft')
        cell[j - 1, a].style('soft')
        if a:
            hop(a, b, C.V, f'{1 << j - 1} 層')
        return a, b

    for x in range(1, n + 1):
        put(0, x)
    s.step(f'自訂例子：{n} 位員工排成一條鏈，左端的 1 是總經理，灰色的 0 代表不存在。表格的每一行對齊上方的員工，`up[0]` 是直屬上司，直接由輸入得到。')

    clear()
    a, b = look(1, n)
    assert (a, b) == (8, 7)
    s.step(f'計算 `up[1][{n}]`，也就是員工 {n} 往上 2 層。先查深紫色的 `up[0][{n}]` = {a}，再從員工 {a} 出發，查淺紫色的 `up[0][{a}]` = {b}，等於連續兩次往上 1 層。')
    for q in arcs:
        q.hide()
    arcs.clear()
    hop(n, b, C.O, '2 層')
    g[a].style('plain')
    g[b].style('warm')
    put(1, n, 'warm')
    s.step(f'兩段接起來就是橙色的 2 層，填入 `up[1][{n}] = up[0][up[0][{n}]]` = {b}。')

    clear()
    for x in range(1, n):
        put(1, x)
        s.phase(150)
    assert [x for x in range(1, n + 1) if not up[1][x]] == [1, 2]
    s.step('其他員工的算法相同，整列填完。員工 1 與 2 往上 2 層已經超過總經理，所以是灰色的 0。')

    clear()
    a, b = look(2, n)
    assert (a, b) == (7, 5)
    s.phase(620)
    for q in arcs:
        q.hide()
    arcs.clear()
    hop(n, b, C.O, '4 層')
    g[a].style('plain')
    g[b].style('warm')
    put(2, n, 'warm')
    s.step(f'往上 4 層是連續兩次往上 2 層，改查 `up[1]` 這一列：`up[1][{n}]` = {a}，再查 `up[1][{a}]` = {b}，所以 `up[2][{n}]` = {b}。')

    clear()
    a, b = look(2, 2)
    assert (a, b) == (0, 0) and up[1][0] == 0
    cell[1, 0].style('bad')
    g[0].style('bad')
    put(2, 2, 'warm')
    s.step('`up[2][2]`：先查 `up[1][2]` = 0，已經超過總經理。再查紅色的 `up[1][0]`，仍然是 0。0 那一行全部填 0，超過之後就一直停在 0。')

    clear()
    for x in range(1, n):
        put(2, x)
    for j in range(3):
        cell[j, n].style('ok')
        g[up[j][n]].style('ok')
    g[n].style('on')
    s.step(f'三列都填完。每一列只用到上一列，所以依 j 由小到大計算，跳躍的層數每次加倍。綠色是員工 {n} 往上 1、2、4 層的上司 {up[0][n]}、{up[1][n]}、{up[2][n]}。')
    return s


def run():
    n = len(BOSS) + 1
    up = _table(BOSS, 3)
    assert not any(up[2])
    edges = [(p, i) for i, p in enumerate(BOSS, 2)]
    kids, _ = rooted(edges)
    s = Scene('範例的三筆詢問都從員工 4 出發：k 的二進位是 01、10、11，依位元查 up 表，分別停在 3、1 與不存在的 0')
    pos = tree_pos(kids, 1, 40, 84, 100, 78)
    pos[0] = (pos[1][0], 12)
    g = s.graph(pos, edges)
    g[0].style('dim')
    x0, w, h = 362, 44, 38
    s.label(x0 - 12, 12, '員工 x', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 + 5 * 48 + 36, 12, 'k 的位元', fs=14, fill=C.MUTED)
    cell, bit = {}, []
    for x in range(1, n + 1):
        s.mono(x0 + (x - 1) * 48 + w / 2, 12, x, fs=14, fill=C.MUTED)
    for j in range(2):
        y = 28 + j * 46
        s.mono(x0 - 12, y + h / 2, f'up[{j}]', fs=15, fill=C.INK3, anchor='end', fw=600)
        for x in range(1, n + 1):
            cell[j, x] = s.cell(x0 + (x - 1) * 48, y, w, h, '', 'plain', 17)
        bit.append(s.cell(x0 + 5 * 48 + 16, y, 40, h, '', 'plain', 17))
        s.label(x0 + 5 * 48 + 64, y + h / 2, f'× {1 << j} 層', fs=14, fill=C.MUTED, anchor='start')
    ask, ans = [], []
    s.label(x0 - 12, 170, '詢問 x k', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 12, 214, '答案', fs=14, fill=C.MUTED, anchor='end')
    for i, (x, k) in enumerate(QUERY):
        ask.append(s.cell(x0 + i * 88, 152, 76, 36, f'{x} {k}', 'plain', 17))
        ans.append(s.cell(x0 + i * 88, 196, 76, 36, '', 'plain', 17))
    hops = []

    def hop(p, q, bend, text, side):
        """由節點 p 跳到節點 q 的弧線，bend 是往旁邊彎的程度。"""
        (x1, y1), (x2, y2) = pos[p], pos[q]
        r = g.r + 3
        cx, cy = (x1 + x2) / 2 + bend, (y1 + y2) / 2
        a, b = ((cx - x1) ** 2 + (cy - y1) ** 2) ** .5, ((cx - x2) ** 2 + (cy - y2) ** 2) ** .5
        sx, sy, ex, ey = x1 + (cx - x1) / a * r, y1 + (cy - y1) / a * r, x2 + (cx - x2) / b * r, y2 + (cy - y2) / b * r
        hops.append(s.path(f'M{sx:.1f} {sy:.1f} Q{cx:.1f} {cy:.1f} {ex:.1f} {ey:.1f}', stroke=C.V, sw=2.6))
        mx = (sx + 2 * cx + ex) / 4 + side * 9
        hops.append(s.label(mx, (sy + 2 * cy + ey) / 4, text, fs=14, fill=C.V, fw=600, anchor='start' if side > 0 else 'end'))

    def begin(i):
        for a in hops:
            a.hide()
        hops.clear()
        x, k = QUERY[i]
        for v in g:
            g[v].style('dim' if v == 0 else 'plain')
        g[x].style('on')
        for (j, v), c in cell.items():
            c.style('plain' if up[j][v] else 'dim')
        for j in range(2):
            bit[j].text(k >> j & 1).style('soft' if k >> j & 1 else 'dim')
        for a, c in enumerate(ask):
            c.style('on' if a == i else 'plain')

    def jump(j, x, bend, side):
        u = up[j][x]
        bit[j].style('on')
        cell[j, x].style('on')
        s.phase(560)
        hop(x, u, bend, f'{1 << j} 層', side)
        g[x].style('pale')
        g[u].style('on' if u else 'badfill')
        return u

    def answer(i, x):
        v = x if x else -1
        assert v == OUT[i]
        ans[i].text(v).style('ok')

    for x in range(1, n + 1):
        cell[0, x].text(up[0][x]).style('plain' if up[0][x] else 'dim')
    s.step('範例的樹畫在左邊，灰色的 0 代表不存在的上司。右邊的 `up[0]` 直接由輸入得到：員工 2、3 的上司是 1，員工 4、5 的上司是 3。')
    for x in range(1, n + 1):
        cell[1, x].text(up[1][x]).style('warm' if up[1][x] else 'dim')
    assert up[1][1:] == [0, 0, 0, 1, 1]
    s.step('`up[1]` 是往上 2 層：員工 4、5 先到 3、再到 1，填入橙色的 1；員工 1、2、3 往上 2 層不存在，填 0。再往上的 `up[2]` 開始全部是 0，省略不畫。')

    begin(0)
    x = jump(0, 4, -30, -1)
    answer(0, x)
    s.step(f'詢問 `4 1`：k = 1，只有第 0 位是 1，查深紫色的 `up[0][4]` = {x}。員工 4 往上 1 層是員工 3，輸出 3。')

    begin(1)
    x = jump(1, 4, -38, 1)
    answer(1, x)
    s.step(f'詢問 `4 2`：k = 2 的二進位是 10。第 0 位是 0，不跳；第 1 位是 1，查 `up[1][4]` = {x}，一次往上 2 層到員工 1，輸出 1。')

    begin(2)
    x = jump(0, 4, -30, -1)
    assert x == 3
    s.step(f'詢問 `4 3`：k = 3 的二進位是 11，兩個位元都要跳。先看第 0 位，查 `up[0][4]` = {x}，x 變成 3。')
    bit[0].style('soft')
    cell[0, 4].style('pale')
    x = jump(1, x, 34, 1)
    assert x == 0
    answer(2, x)
    s.step('再看第 1 位，這次從新的位置 3 出發，查 `up[1][3]` = 0。x 停在紅色的 0，代表往上 3 層已經超過總經理，輸出 `-1`。')
    return s
