from collections import deque

from viz import *


def max_flow(n, edges):
    """與 AC 程式相同：BFS 找增廣路徑，每次送 1 單位。回傳（依序找到的增廣路徑, 剩餘容量）。"""
    cap, adj = {}, {v: [] for v in range(1, n + 1)}
    for a, b in edges:
        cap.setdefault((b, a), 0)
        cap[a, b] = 1
        adj[a].append(b)
        adj[b].append(a)
    paths = []
    while True:
        parent, q = {1: 1}, deque([1])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in parent and cap[u, v] > 0:
                    parent[v] = u
                    q.append(v)
        if n not in parent:
            return paths, cap, set(parent)
        p = [n]
        while p[-1] != 1:
            p.append(parent[p[-1]])
        p = p[::-1]
        for u, v in zip(p, p[1:]):
            cap[u, v] -= 1
            cap[v, u] += 1
        paths.append(p)


def walk(n, edges, cap, k):
    """與 AC 程式相同的取出路線：回傳每條路線的（每次走到的房間, 刪除繞圈之後的路線）。"""
    out = {v: [b for a, b in edges if a == v] for v in range(1, n + 1)}
    res = []
    for _ in range(k):
        route, moves = [1], []
        while route[-1] != n:
            u = route[-1]
            v = next(x for x in out[u] if cap[u, x] == 0)
            cap[u, v] = 1
            if v in route:
                gone = route[route.index(v) + 1:]
                route = route[:route.index(v) + 1]
                moves.append((u, v, gone))
            else:
                route.append(v)
                moves.append((u, v, []))
        res.append((moves, route))
    return res


def run():
    """範例推演：兩次增廣求出最大流，再沿著有流量的傳送門取出路線。"""
    E = [(1, 2), (1, 3), (2, 6), (3, 4), (3, 5), (4, 6), (5, 6)]
    s = Scene('在範例上執行：第一次增廣 1→2→6，第二次增廣 1→3→4→6，之後從 1 走不出去；沿著有流量的傳送門取出兩條路線 1 2 6 與 1 3 4 6')
    pos = {1: (30, 120), 2: (230, 34), 3: (160, 196), 4: (320, 150), 5: (320, 250), 6: (490, 120)}
    g = s.graph(pos, E, directed=True, r=22, fs=19, edge='ink')
    s.label(30, 162, '起點', fs=14, fill=C.MUTED)
    s.label(490, 162, '終點', fs=14, fill=C.MUTED)
    total = s.var(580, 100, '總流量', 0, w=52, h=40, fs=19, namew=0)
    paths, cap, seen = max_flow(6, E)
    assert paths == [[1, 2, 6], [1, 3, 4, 6]] and seen == {1}
    s.step('圓圈是房間，箭頭是傳送門，整場遊戲各只能使用一次，所以容量都是 1。先求出從 1 送到 6 的最大流，得到最多能玩幾天。')

    def aug(k, cap_):
        for e in zip(paths[k], paths[k][1:]):
            g.edge(*e).style('on')
            s.phase(420)
        total.set(k + 1)
        s.step(cap_)
        for e in zip(paths[k], paths[k][1:]):
            g.edge(*e).style('teal')

    aug(0, '第一次 BFS 找到 1 → 2 → 6，送出 1 單位流量，這兩個傳送門都用滿。')
    aug(1, '第二次 BFS 找到 1 → 3 → 4 → 6，再送出 1 單位，總流量是 2。青色是先前已有流量的傳送門。')
    for e in ((1, 2), (1, 3)):
        g.edge(*e).style('bad')
    total.set(style='okfill')
    s.step('從 1 出發的兩個傳送門都已用滿，BFS 走不出去，最大流是 2，所以最多能玩 2 天。接下來把流量拆成路線。')
    for e in ((1, 2), (1, 3)):
        g.edge(*e).style('teal')
    for e in ((3, 5), (5, 6)):
        g.edge(*e).style('dim')
    total.set(style='soft')
    lines = []

    def take(k, moves, route, cap_):
        for u, v, gone in moves:
            assert not gone
            g.edge(u, v).style('on')
            s.phase(420)
        lines.append(s.label(230, 312 + 30 * k, f'第 {k + 1} 條：{" → ".join(map(str, route))}', fs=17, fw=700, fill=C.V))
        s.step(cap_)
        for u, v, _ in moves:
            g.edge(u, v).style('ok')
        lines[-1].set(fill=C.G)

    r = walk(6, E, dict(cap), 2)
    assert [x[1] for x in r] == [[1, 2, 6], [1, 3, 4, 6]]
    take(0, *r[0], '從 1 出發，每一步都走一個有流量而且還沒用過的傳送門：1 → 2 → 6，得到第 1 條路線。走過的傳送門之後不再使用。')
    take(1, *r[1], '再從 1 出發。1 → 2 已經走過（綠色），改走 1 → 3 → 4 → 6，得到第 2 條路線。2 條路線沒有共用傳送門，與範例相同。')
    return s


def cycle():
    """自訂例子：流量含有環，沿著流量走會回到走過的房間。"""
    E = [(1, 2), (2, 3), (3, 4), (2, 7), (7, 8), (8, 9), (1, 5), (5, 6), (6, 4), (4, 2), (4, 9)]
    s = Scene('九個房間的例子：取出第 1 條路線時走 1→2→3→4 之後又回到 2，把 3 與 4 從路線中刪除，再走 7、8、9；第 2 條路線是 1→5→6→4→9')
    pos = {1: (30, 130), 2: (160, 44), 3: (270, 130), 4: (160, 216), 5: (30, 236), 6: (88, 306), 7: (300, 44), 8: (420, 44), 9: (500, 150)}
    g = s.graph(pos, E, directed=True, r=21, fs=18, edge='teal', bend={(6, 4): 0})
    s.label(30, 92, '起點', fs=14, fill=C.MUTED)
    s.label(500, 188, '終點', fs=14, fill=C.MUTED)
    paths, cap, _ = max_flow(9, E)
    assert paths == [[1, 2, 3, 4, 9], [1, 5, 6, 4, 2, 7, 8, 9]] and all(cap[e] == 0 for e in E)
    r = walk(9, E, cap, 2)
    assert r[0][0] == [(1, 2, []), (2, 3, []), (3, 4, []), (4, 2, [3, 4]), (2, 7, []), (7, 8, []), (8, 9, [])] and r[0][1] == [1, 2, 7, 8, 9]
    assert r[1][1] == [1, 5, 6, 4, 9] and not any(m[2] for m in r[1][0])
    st = s.queue(150, 350, 6, w=48, h=38, fs=18)
    s.label(136, 375, '目前的路線', fs=15, anchor='end', fw=600)
    st.push(1)
    g[1].style('soft')
    s.step('自訂的例子，最大流是 2，青色代表 11 個傳送門都有流量。取出第 1 條路線，下方記錄路線上的房間，從 1 出發。')

    def go(u, v):
        g.edge(u, v).style('on')
        st.push(v)
        g[v].style('soft')
        s.phase(420)

    for u, v, _ in r[0][0][:3]:
        go(u, v)
    s.step('每一步都選還沒用過的傳送門，依序走到 2、3、4。')
    g.edge(4, 2).style('bad')
    g[2].style('bad')
    s.step('從 4 走到 2，但是 2 已經在路線上，代表 2 → 3 → 4 → 2 繞了一圈。')
    for v in (4, 3):
        assert st.pop(-1) == v
        g[v].style('plain')
        s.phase(420)
    g[2].style('soft')
    for e in ((2, 3), (3, 4), (4, 2)):
        g.edge(*e).style('dim')
    s.step('把繞的這一圈刪除：從路線的尾端依序移除 4 與 3，直到尾端是 2。這三個傳送門標記成用過，之後不會再走。')
    for u, v, _ in r[0][0][4:]:
        go(u, v)
    assert st.values() == r[0][1]
    s.step('從 2 出發還有 2 → 7 沒用過，繼續走到 9。第 1 條路線是 1 → 2 → 7 → 8 → 9，沒有重複的房間。')
    for e in zip(r[0][1], r[0][1][1:]):
        g.edge(*e).style('ok')
    for v in r[0][1]:
        g[v].style('plain')
    while len(st):
        st.pop(-1)
    st.push(1)
    g[1].style('soft')
    s.phase(700)
    for u, v, _ in r[1][0]:
        go(u, v)
    s.step('第 2 條路線走剩下的傳送門：1 → 5 → 6 → 4 → 9。兩條路線都經過了不同的傳送門，刪除的那一圈不影響路線的數量。')
    return s
