from viz import *

N = 5
ROADS = [(1, 3), (1, 2), (5, 3), (1, 5), (2, 4), (4, 5)]


def _solve():
    """與 AC 程式相同的 DFS。回傳環的路線、par 與每次檢查鄰居的結果。"""
    adj = {v: [] for v in range(1, N + 1)}
    for a, b in ROADS:
        adj[a].append(b)
        adj[b].append(a)
    par, vis, log, end = {}, set(), [], []

    def dfs(u):
        vis.add(u)
        for v in adj[u]:
            if v == par.get(u, 0):
                log.append((u, v, 'skip'))
                continue
            if v in vis:
                log.append((u, v, 'cycle'))
                end.extend((v, u))
                return True
            par[v] = u
            log.append((u, v, 'go'))
            if dfs(v):
                return True
        return False

    assert any(i not in vis and dfs(i) for i in range(1, N + 1))
    route, v = [end[0]], end[1]
    while v != end[0]:
        route.append(v)
        v = par[v]
    return route + [end[0]], par, log, vis


ROUTE, PAR, LOG, VIS = _solve()
assert ROUTE == [1, 5, 3, 1] and VIS == {1, 3, 5}
assert LOG == [(1, 3, 'go'), (3, 1, 'skip'), (3, 5, 'go'), (5, 3, 'skip'), (5, 1, 'cycle')]


def run():
    """範例推演：1 → 3 → 5，在 5 看到走過的 1，形成環。"""
    s = Scene('在範例的五座城市上做 DFS：從 1 走到 3，再走到 5，在 5 看到已經走過的 1，形成環；沿著 par 往回走，得到路線 1、5、3、1')
    r = 23
    pos = {1: (50, 122), 3: (200, 36), 5: (350, 122), 2: (116, 244), 4: (284, 244)}
    g = s.graph(pos, ROADS, r=r, fs=19, edge='ink')
    go = {v: Edge(s, pos[u], pos[v], r, True, 0, '', 'on', 15, 11).hide() for v, u in PAR.items()}
    tag = {3: g.tag(3, '', 'up', fs=16, color=C.V), 5: g.tag(5, '', 'right', fs=16, color=C.V)}
    n1 = s.label(424, 210, '', fs=17, anchor='start', fw=700)
    n2 = s.label(424, 238, '', fs=16, anchor='start', fw=500)
    g[1].style('on')
    s.step('圓圈是城市，線是道路。從 1 開始做 DFS，每次走到一座還沒走過的城市。深紫色是目前所在的城市，箭頭是走過的路線。')
    caps = {
        (1, 3): '在 1 檢查第一個鄰居 3：還沒走過，沿著道路走到 3，並記錄 `par[3]` = 1，代表 3 是從 1 走過來的。',
        (3, 1): '在 3 檢查鄰居 1：雖然已經走過，但 1 就是 `par[3]`，這條道路剛剛才走過來，不算環，跳過。',
        (3, 5): '3 的下一個鄰居是 5：還沒走過，走到 5，並記錄 `par[5]` = 3。',
        (5, 3): '在 5 檢查鄰居 3：3 是 `par[5]`，同樣是剛走過來的道路，跳過。',
        (5, 1): '5 的下一個鄰居是 1：已經走過，而且不是 `par[5]`。這是一條還沒走過的道路，接回路線上的 1，繞成一個環。',
    }
    last = None
    for u, v, act in LOG:
        if last:                                  # 上一步檢查的道路恢復原本的顏色
            last.style('on')
        n1.set(text='')
        n2.set(text='')
        if act == 'go':
            s.phase(300)
            go[v].show()
            s.phase(480)
            g[u].style('soft')
            g[v].style('on')
            tag[v].set(text=f'par = {u}')
            last = None
        elif act == 'skip':
            last = go[u]
            last.style('warm')
            n1.set(text=f'{v} = par[{u}]', fill=C.O)
            n2.set(text='剛走過來的道路，跳過', fill=C.O)
        else:
            g.edge(u, v).style('warm')
            n1.set(text=f'{v} ≠ par[{u}]', fill=C.G)
            n2.set(text='接回走過的城市，是環', fill=C.G)
            s.phase(700)
            g.edge(u, v).style('ok')
        s.step(caps[u, v])
    start, end = ROUTE[0], ROUTE[1]
    n1.set(text=f'路線：{start}', fill=C.G)
    n2.set(text='')
    g[start].style('okfill')
    s.phase(480)
    got = [start]
    v = end
    while v != start:
        got.append(v)
        g[v].style('okfill')
        n1.set(text='路線：' + ' '.join(map(str, got)))
        s.phase(480)
        go[v].style('ok')
        tag[v].set(fill=C.G)
        s.phase(420)
        v = PAR[v]
    got.append(start)
    assert got == ROUTE
    n1.set(text='路線：' + ' '.join(map(str, got)))
    s.step('還原環：先記下 1，走新的道路到 5，再沿著 `par` 由 5 退回 3，由 3 退回 1，依序得到 1 5 3 1。')
    for x in (2, 4):
        g[x].style('dim')
    for a, b in ((1, 2), (2, 4), (4, 5)):
        g.edge(a, b).style('dim')
    pairs = {frozenset(e) for e in ROADS}
    assert all(frozenset(e) in pairs for e in zip(ROUTE, ROUTE[1:])) and len(set(ROUTE[:-1])) == 3
    n2.set(text='共 4 個數', fill=C.G)
    s.step('輸出 4 與 1 5 3 1。1-5、5-3、3-1 都有道路，1、5、3 互不相同，所以合法。範例的 3 5 1 3 是同一個環，只有起點與方向不同。')
    return s


def cases():
    """在 u 看到走過的鄰居 v，只有三種可能的位置。"""
    s = Scene('在 u 看到走過的鄰居 v 的三種情況。左圖 v 就是 par[u]，是剛走過來的同一條道路；中圖 v 在路線上更前面，新的道路與路線繞成環；右圖 v 已經走完並退回，這種道路不可能存在')
    r, W3 = 21, 240
    titles = ['v 是 par[u]', 'v 在路線上更前面', 'v 已經走完並退回']
    ends = [('同一條道路，跳過', C.O), ('是環', C.G), ('不會發生', C.R)]
    pos = [{'s': (96, 64), 'v': (96, 146), 'u': (96, 228)},
           {'s': (50, 64), 'v': (50, 146), 'a': (50, 228), 'u': (150, 228)},
           {'s': (104, 64), 'v': (46, 164), 'a': (162, 146), 'u': (162, 228)}]
    walk = [[('s', 'v'), ('v', 'u')], [('s', 'v'), ('v', 'a'), ('a', 'u')], [('s', 'a'), ('a', 'u')]]
    for q in range(3):
        x = 14 + q * W3
        p = {k: (a + x, b) for k, (a, b) in pos[q].items()}
        s.label(x + 100, 12, titles[q], fs=16, fw=700)
        if q == 0:
            Edge(s, p['u'], p['v'], r, True, -64, '', 'warm', 15, 10).path.set(dash='6 5')
        if q == 1:
            Edge(s, p['u'], p['v'], r, False, 0, '', 'ok', 15, 10)
        if q == 2:
            Edge(s, p['s'], p['v'], r, True, 0, '', 'idle', 15, 10)
            e = Edge(s, p['u'], p['v'], r, False, 0, '', 'bad', 15, 10)
            e.path.set(dash='6 5')
            s.mark(*e.at(0.5), False, r=10)
        for a, b in walk[q]:
            Edge(s, p[a], p[b], r, True, 0, '', 'ok' if q == 1 and a != 's' else 'on', 15, 10)
        for k, (cx, cy) in p.items():
            st = 'on' if k == 'u' else 'dim' if q == 2 and k == 'v' else 'soft'
            s.cell(cx - r, cy - r, 2 * r, 2 * r, '' if k in 'sa' else k, st, 19, r)
        s.label(p['s'][0] + 30, p['s'][1], '起點', fs=14, fill=C.MUTED, anchor='start')
        s.label(x + 100, 276, ends[q][0], fs=16, fw=700, fill=ends[q][1])
        if q:
            s.line(x - 22, 2, x - 22, 286, stroke=C.LINE, dash='4 5')
    return s
