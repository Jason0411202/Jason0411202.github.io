from viz import *
from collections import deque

DR = [1, 2, 2, 1, -1, -2, -2, -1]
DC = [2, 1, -1, -2, -2, -1, 1, 2]
# 每一層的底色與文字顏色
LAYER = [(C.V, C.WHITE), (C.VL, C.INK), (C.TL, C.INK), (C.OL, C.INK), (C.GL, C.INK), (C.RL, C.INK), (C.PAPER3, C.INK)]


def _paint(cell, d):
    f, t = LAYER[d]
    cell.r.set(fill=f, stroke=C.V if d == 0 else C.LINE2, sw=1.2)
    cell.t.set(fill=t)


def _token(s, x, y, r=13):
    g = s.g(x, y)
    g.circle(0, 0, r, fill=C.V, stroke=C.WHITE, sw=1.5)
    g.label(0, 0, '馬', fs=r, fill=C.WHITE, fw=700)
    return g


def reverse():
    s = Scene('左圖從 A 走 3 步到左上角，右圖把同一條路線的箭頭全部反向，從左上角走 3 步到 A')
    path = [(4, 3), (2, 4), (1, 2), (0, 0)]
    n, sz = 5, 42
    for k in range(2):
        x0, y0 = 20 + k * 340, 36
        s.label(x0 + n * sz / 2, 14, ['從 A 走到左上角：3 步', '箭頭全部反向，從左上角走到 A：3 步'][k], fs=15, fw=700)
        g = s.grid(x0, y0, n, n, sz, fs=17)
        for r, c in path:
            g[r][c].style('pale')
        g[0][0].style('ok')
        g[4][3].style('on').text('A')
        P = lambda q: (x0 + (q[1] + .5) * sz, y0 + (q[0] + .5) * sz)
        for a, b in zip(path, path[1:]):
            assert sorted((abs(a[0] - b[0]), abs(a[1] - b[1]))) == [1, 2]
            p, q = (P(a), P(b)) if k == 0 else (P(b), P(a))
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
            s.arrow(p[0] + ux * 14, p[1] + uy * 14, q[0] - ux * 14, q[1] - uy * 14, stroke=C.V if k == 0 else C.G, sw=2.4, head=9)
    return s


def moves():
    s = Scene('騎士的 8 種跳法與方向陣列 dr、dc 的對應')
    sz, x0, y0 = 42, 20, 14
    g = s.grid(x0 + 1.5, y0 + 1.5, 5, 5, sz - 3, gap=3, rx=4, fs=17)
    for d in range(8):
        g[2 + DR[d]][2 + DC[d]].style('soft').text(d)
    _token(s, x0 + 2.5 * sz, y0 + 2.5 * sz, 15)
    x = 316
    for r, (name, vals) in enumerate([('d', range(8)), ('dr', DR), ('dc', DC)]):
        y = 40 + r * 46
        s.mono(x - 14, y + 18, name, fs=16, fw=700, anchor='end', fill=C.V if r == 0 else C.INK)
        for i, v in enumerate(vals):
            s.cell(x + i * 44, y, 40, 36, v, 'soft' if r == 0 else 'idle', fs=16)
    s.label(x, 200, '例如 d = 0：列加 1、行加 2', fs=15, anchor='start')
    return s


def bfs():
    n, sz = 8, 36
    s = Scene('8×8 棋盤從左上角出發的 BFS，步數由 0 逐層擴散到 6')
    x0, y0 = 34, 30
    for i in range(n):
        s.mono(x0 + (i + .5) * sz, y0 - 14, i, fs=12, fill=C.MUTED)
        s.mono(x0 - 14, y0 + (i + .5) * sz, i, fs=12, fill=C.MUTED)
    g = s.grid(x0, y0, n, n, sz, fs=17)
    cur = s.rect(x0, y0, sz, sz, fill='none', stroke=C.O, sw=3.5, rx=3, op=0)
    dist = [[-1] * n for _ in range(n)]
    dist[0][0] = 0
    q = deque([(0, 0)])
    g[0][0].text(0)
    _paint(g[0][0], 0)
    qx, qy = 380, 62
    s.mono(qx, 38, 'queue', fs=16, fw=700, anchor='start')
    s.label(qx + 62, 38, '左上角是最前面，格內是（列, 行）', fs=13, fill=C.MUTED, anchor='start')
    slot = [s.cell(qx + (i % 4) * 76, qy + (i // 4) * 42, 70, 36, '', 'ghost', fs=14).hide() for i in range(20)]
    note = s.label(qx, 296, '', fs=16, anchor='start', fw=600, fill=C.O)

    def show_q():
        for i, c in enumerate(slot):
            if i < len(q):
                r0, c0 = q[i]
                c.show().text(f'{r0},{c0}')
                f, t = LAYER[dist[r0][c0]]
                c.r.set(fill=f, stroke=C.LINE2)
                c.t.set(fill=t)
            else:
                c.hide()

    def pop():
        r, c = q.popleft()
        new = []
        for d in range(8):
            a, b = r + DR[d], c + DC[d]
            if 0 <= a < n and 0 <= b < n and dist[a][b] == -1:
                dist[a][b] = dist[r][c] + 1
                q.append((a, b))
                new.append((a, b))
        for a, b in new:
            g[a][b].text(dist[a][b])
            _paint(g[a][b], dist[a][b])
        cur.set(op=1, x=x0 + c * sz, y=y0 + r * sz)
        show_q()
        return (r, c), new

    show_q()
    s.step('格內的數字是步數 `dist`，空白代表尚未走過。一開始只有左上角是 0，並放入 `queue`。')
    (r, c), new = pop()
    s.step(f'取出最前面的 ({r}, {c})（橙框）。8 種跳法只有 2 種在棋盤內，步數都設為 1，放入 `queue`。')
    (r, c), new = pop()
    s.step(f'取出 ({r}, {c})，步數是 1。把跳得到而且還沒走過的 {len(new)} 格設為 2，排到 `queue` 的最後面。')
    (r, c), new = pop()
    s.step(f'取出 ({r}, {c})，步數也是 1，又找到 {len(new)} 格步數 2。步數 1 的格子到此全部處理完，`queue` 裡只剩步數 2。')
    for layer in range(2, 7):
        cnt = 0
        while q and dist[q[0][0]][q[0][1]] == layer:
            _, new = pop()
            cnt += len(new)
            if layer < 5:
                s.phase(170)
        if layer < 6:
            total = sum(v == layer + 1 for row in dist for v in row)
            assert total == cnt
            s.step(f'處理完步數 {layer} 的格子，得到 {cnt} 格步數 {layer + 1}。' + ('`queue` 永遠是步數小的排在前面，所以棋盤是一層一層往外填。' if layer == 2 else ''))
    cur.hide()
    assert all(v >= 0 for row in dist for v in row) and max(max(r) for r in dist) == 6
    s.step('最後一格的步數是 6，`queue` 清空，每一格都有答案，與範例的輸出相同。')
    return s
