from viz import *

TEAM = {1: 'on', 2: 'tealfill'}      # 第 1 隊是紫色，第 2 隊是青色


def _color(n, pairs, first=1):
    """與 AC 程式相同的 DFS 分隊。回傳 color、每位學生由誰推出來、推論的順序，以及兩端同隊的邊。"""
    adj = {v: [] for v in range(1, n + 1)}
    for a, b in pairs:
        adj[a].append(b)
        adj[b].append(a)
    color, by, order, bad = {}, {}, [], []

    def dfs(u):
        for v in adj[u]:
            if v not in color:
                color[v], by[v] = 3 - color[u], u
                order.append((v, u))
                dfs(v)
            elif color[v] == color[u]:
                bad.append((u, v))

    for start in range(1, n + 1):
        if start in color:
            continue
        color[start] = first
        order.append((start, None))
        dfs(start)
    return color, by, order, bad


def run():
    """範例推演：兩個互不相連的朋友群，各自從第一位學生開始做 DFS 分隊。"""
    n, pairs = 5, [(1, 2), (1, 3), (4, 5)]
    color, by, order, bad = _color(n, pairs)
    assert not bad and [color[v] for v in range(1, n + 1)] == [1, 2, 2, 1, 2]
    assert order == [(1, None), (2, 1), (3, 1), (4, None), (5, 4)]
    s = Scene('替範例的五位學生分隊：從 1 開始 DFS 分到第 1 隊，沿邊把 2 與 3 分到第 2 隊；4 與前面的學生沒有關係，重新從第 1 隊開始，朋友 5 分到第 2 隊')
    r = 23
    pos = {1: (70, 112), 2: (230, 40), 3: (230, 184), 4: (410, 112), 5: (570, 112)}
    g = s.graph(pos, pairs, r=r, fs=19, edge='ink')
    go = {v: Edge(s, pos[u], pos[v], r, True, 0, '', 'warm', 15, 11).hide() for v, u in by.items()}
    ring = s.circle(*pos[1], r + 9, fill='none', stroke=C.O, sw=3.4, op=0)
    a = s.arr(96, 256, [0] * n, size=46, gap=6, name='color', fs=19)
    for k, x in ((1, 410), (2, 510)):
        fill, stroke, _, _ = STYLES[TEAM[k]]
        s.circle(x, 279, 9, fill=fill, stroke=stroke)
        s.label(x + 17, 279, f'第 {k} 隊', fs=16, anchor='start', fw=600)
    s.step('圓圈是學生，線的兩端是朋友，必須分在不同隊。下方的 `color` 記錄每位學生的隊伍，0 代表還沒分隊。目標是讓每條線的兩端不同色。')

    def paint(v):
        g[v].style(TEAM[color[v]])
        a[v].text(color[v]).style(TEAM[color[v]])

    def at(v):
        ring.set(cx=pos[v][0], cy=pos[v][1]).show()

    at(1)
    s.phase(420)
    paint(1)
    s.step('從學生 1 開始。1 還沒分隊，第一位可以任意選，分到第 1 隊，塗成紫色，再呼叫 `dfs(1)`。')
    go[2].show()
    s.phase(420)
    paint(2)
    at(2)
    s.phase(500)
    go[2].hide()
    g.edge(1, 2).style('ok')
    s.step('沿著 1–2 走到還沒分隊的朋友 2，分到相反的第 2 隊並遞迴 `dfs(2)`。2 的朋友只有 1，兩端不同色，退回 1。')
    at(1)
    s.phase(420)
    go[3].show()
    s.phase(420)
    paint(3)
    at(3)
    s.phase(500)
    go[3].hide()
    g.edge(1, 3).style('ok')
    s.step('回到 1 繼續看下一個朋友 3，分到第 2 隊並遞迴 `dfs(3)`。3 的朋友只有 1，沒有衝突，1、2、3 這個連通分量分完了。')
    at(4)
    s.phase(500)
    paint(4)
    s.step('依編號往下找還沒分隊的學生，找到 4。從 4 走不到 1、2、3，選哪一隊都不會影響前面的結果，同樣分到第 1 隊並呼叫 `dfs(4)`。')
    go[5].show()
    s.phase(420)
    paint(5)
    at(5)
    s.phase(500)
    go[5].hide()
    ring.hide()
    g.edge(4, 5).style('ok')
    assert all(color[x] != color[y] for x, y in pairs)
    s.step('沿著 4–5 把 5 分到第 2 隊，5 的朋友只有 4，沒有衝突。所有學生都分完，`color` 就是答案 1 2 2 1 2，與範例相同。')
    return s


def conflict():
    """無解的例子：隊伍沿著 DFS 路徑一路推出來，回到起點 1 時兩端同隊；起點換隊只是整體互換。"""
    n, pairs = 5, [(1, 2), (1, 3), (2, 4), (3, 5), (4, 5)]
    s = Scene('五位學生圍成一圈、相鄰兩位是朋友的無解例子。左圖起點 1 在第 1 隊，沿 DFS 依序推出 2、4、5、3，最後 3 與 1 同在第 1 隊；右圖起點改成第 2 隊，每個人都換到另一隊，1 與 3 仍然同隊')
    res = [_color(n, pairs, first) for first in (1, 2)]
    assert all({frozenset(e) for e in bad} == {frozenset((1, 3))} for _, _, _, bad in res)
    assert all(res[0][0][v] + res[1][0][v] == 3 for v in range(1, n + 1))
    for q, (color, by, order, bad) in enumerate(res):
        x = 20 + q * 372
        s.label(x + 130, 10, f'起點 1 分到第 {q + 1} 隊', fs=16, fw=700, fill=C.V if q == 0 else C.T)
        pos = {1: (x + 130, 62), 2: (x + 34, 134), 3: (x + 226, 134), 4: (x + 70, 236), 5: (x + 190, 236)}
        g = s.graph(pos, pairs, r=23, fs=19, edge='ink')
        for v, u in by.items():
            g.edge(u, v).hide()
            Edge(s, pos[u], pos[v], 23, True, 0, '', 'ink', 15, 11)
        for v in g:
            g[v].style(TEAM[color[v]])
        g.edge(1, 3).style('bad')
        s.label(x + 130, 276, '1 與 3 是朋友，卻同隊', fs=15, fill=C.R, fw=600)
    s.line(20 + 372 - 55, 2, 20 + 372 - 55, 284, stroke=C.LINE, dash='4 5')
    return s
