"""1703 Critical Cities：沿著一條路線掃描，用 far 判斷有沒有繞路跨過每座城市。"""
from collections import deque

from viz import C, Scene, sub

N = 5
FLIGHTS = [(1, 2), (2, 3), (2, 4), (3, 5), (4, 5)]
OUT = [1, 2, 5]


def _solve(n, edges):
    """與 AC 程式相同的步驟，回傳 (par, 走出佇列的順序, P, 每個位置的 (處理前的 far, 依序遇到的事件), 答案)。"""
    adj = {v: [] for v in range(1, n + 1)}
    for a, b in edges:
        adj[a].append(b)
    par, q, order = {1: 0}, deque([1]), []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            if v not in par:
                par[v] = u
                q.append(v)
    path, v = [], n
    while v:
        path.append(v)
        v = par[v]
    path.reverse()
    pos = {v: i for i, v in enumerate(path)}
    vis, far, log, ans = set(), 0, [], []
    for i, p in enumerate(path):
        before, ev = far, []
        if far == i:
            ans.append(p)
        st = [p]
        while st:
            u = st.pop()
            for w in adj[u]:
                if w in pos:
                    far = max(far, pos[w])
                    ev.append((u, w, far))
                elif w not in vis:
                    vis.add(w)
                    st.append(w)
                    ev.append((u, w, far))
        log.append((before, ev))
    return par, order, path, log, sorted(ans)


def _brute(n, edges):
    """逐一刪除每座城市，檢查 1 能否抵達 n。"""
    res = []
    for c in range(1, n + 1):
        seen, st = {1} - {c}, [1] if c != 1 else []
        while st:
            u = st.pop()
            for a, b in edges:
                if a == u and b != c and b not in seen:
                    seen.add(b)
                    st.append(b)
        if n not in seen:
            res.append(c)
    return res


PAR, ORDER, PATH, LOG, ANS = _solve(N, FLIGHTS)
assert ANS == OUT == _brute(N, FLIGHTS) and PATH == [1, 2, 3, 5] and [b for b, _ in LOG] == [0, 1, 3, 3]

p = lambda i: 'p' + sub(i)


def avoid():
    """避開某座城市的路線，一定有一段繞路跨過它。"""
    s = Scene('路線 P 是 p0 到 p5，一條避開 p3 的路線依序經過 p0、u、p2、p1、x、y、p4、p5，其中 p1 經過 x、y 到 p4 的這一段跨過了 p3')
    dx, y0 = 112, 86
    pos = {i: (34 + i * dx, y0) for i in range(6)}
    pos.update(u=(34 + dx, 18), x=(34 + 2 * dx - 14, 168), y=(34 + 3 * dx + 14, 168))
    names = {i: p(i) for i in range(6)}
    edges = [(i, i + 1) for i in range(5)] + [(0, 'u'), ('u', 2), (2, 1), (1, 'x'), ('x', 'y'), ('y', 4)]
    g = s.graph(pos, edges, directed=True, r=20, fs=17, names=names, edge='idle', bend={(2, 1): 22})
    for i in range(6):
        s.mono(pos[i][0], y0 + (36 if i not in (1, 4) else 36), i, fs=14, fill=C.MUTED)
    s.label(34 + 5 * dx + 30, y0 + 36, '位置', fs=13, fill=C.MUTED, anchor='start')
    row = [(i, i + 1) for i in range(5)]
    for e in row:
        g.edge(*e).style('ink')
    g[3].style('on')
    s.step(f'中間這一排是 P，點下方的數字是位置，另外的點不在 P 上。判斷紫色的 {p(3)} 是不是關鍵城市。')
    route = [0, 'u', 2, 1, 'x', 'y', 4, 5]
    for a, b in zip(route, route[1:]):
        g.edge(a, b).style('warm')
        s.phase(260)
    s.step(f'假設有一條路線避開 {p(3)}，標成橙色，依序經過 {p(0)}、u、{p(2)}、{p(1)}、x、y、{p(4)}、{p(5)}。')
    g[1].style('warmfill')
    s.step(f'沿著橙色路線，找出最後一次經過的、位置小於 3 的 P 上城市。這裡先到 {p(2)} 再回到 {p(1)}，所以是 {p(1)}。')
    g[4].style('warmfill')
    for a, b in ((0, 'u'), ('u', 2), (2, 1), (4, 5)):
        g.edge(a, b).style('idle')
    g.edge(4, 5).style('ink')
    s.step(f'{p(1)} 之後遇到的下一座 P 上城市，位置不會小於 3，也不是 {p(3)}，所以位置大於 3，這裡是 {p(4)}。途中的 x、y 都不在 P 上。')
    for a, b in ((0, 1), (1, 'x'), ('x', 'y'), ('y', 4), (4, 5)):
        g.edge(a, b).style('ok')
    for v in (0, 1, 'x', 'y', 4, 5):
        g[v].style('ok')
    g[3].style('dim')
    s.step(f'反過來，有這樣一段繞路時，沿著 P 走到 {p(1)}，經過 x、y 到 {p(4)}，再沿著 P 走到終點，就避開了 {p(3)}。')
    return s


def once():
    """不在 P 上的城市只需要走一次。"""
    s = Scene('p0 與 p1 都有航線到 x，x 有航線到 p2。處理 p0 時已經走過 x，far 變成 2；處理 p1 時再遇到 x，不需要再走')
    dx, y0 = 120, 46
    n, edges = 5, [(1, 2), (2, 3), (3, 5), (1, 4), (4, 3), (2, 4)]
    _, _, path, log, ans = _solve(n, edges)
    assert path == [1, 2, 3, 5] and [b for b, _ in log] == [0, 2, 2, 3] and ans == _brute(n, edges) == [1, 3, 5]
    assert (2, 4) not in [(a, b) for a, b, _ in log[1][1]]
    pos = {1: (40, y0), 2: (40 + dx, y0), 3: (40 + 2 * dx, y0), 5: (40 + 3 * dx, y0), 4: (40 + dx, y0 + 98)}
    g = s.graph(pos, [e for e in edges if e != (2, 4)], directed=True, r=20, fs=17, names={1: p(0), 2: p(1), 3: p(2), 5: p(3), 4: 'x'}, edge='idle')
    for e in ((1, 2), (2, 3), (3, 5)):
        g.edge(*e).style('ink')
    for e in ((1, 4), (4, 3)):
        g.edge(*e).style('warm')
    g[4].style('warmfill')
    g.link(2, 4, 0, 'bad')
    x = 40 + 3 * dx + 44
    for k, (t, c) in enumerate(((f'處理 {p(0)}：第一次走到 x', C.O), ('從 x 抵達位置 2，far = 2', C.O), (f'處理 {p(1)}：再次遇到 x', C.R), ('從 x 仍只能抵達位置 2，略過', C.R))):
        s.label(x, y0 - 24 + k * 27 + (10 if k > 1 else 0), t, fs=15, fill=c, anchor='start', fw=700 if k % 2 == 0 else None)
    return s


POS = {1: (44, 92), 2: (164, 92), 3: (284, 92), 5: (404, 92), 4: (284, 186)}


def run():
    """範例：BFS 找出 P，再依序處理 P 上的城市。"""
    s = Scene('範例先以 BFS 找出路線 1、2、3、5，再依序處理：far 在處理前依序是 0、1、3、3，等於位置的是城市 1、2、5')
    g = s.graph(POS, FLIGHTS, directed=True, r=22, fs=19, edge='idle')
    spots = {v: s.mono(POS[v][0], POS[v][1] + 40, '', fs=15, fill=C.MUTED) for v in PATH}
    head = s.label(446, 132, '位置', fs=14, fill=C.MUTED, anchor='start')
    head.hide()
    far = s.g(0, 0)
    far.label(0, 0, 'far', fs=16, fw=700, fill=C.O, mono=True)
    far.path('M0 12 V28 M-5 22 L0 28 L5 22', stroke=C.O, sw=2.2, cap='round', join='round')
    far.hide()
    q = s.queue(500, 20, 3, w=40, h=34, title='queue')
    q.tray.box.show()
    q.tray.title.show()
    when = s.label(500, 7, '', fs=14, fill=C.MUTED, anchor='start')
    cmpv = [s.mono(500, 34 + k * 27, '', fs=17, fw=600, anchor='start', fill=C.INK3) for k in range(2)]
    verdict = s.label(500, 92, '', fs=17, fw=700, anchor='start')
    ans = s.tray(500, 170, 3, w=40, h=36, title='關鍵城市')
    # BFS
    seen = {1}
    q.push(1)
    g[1].style('soft')
    s.step('範例的五座城市與航線。先做 BFS 找出任意一條從 1 到 5 的路線，右上方的 `queue` 存放等待處理的城市，一開始只有 1。')
    adj = {v: [b for a, b in FLIGHTS if a == v] for v in POS}
    say = {1: '從 `queue` 取出 1，走到 2，記錄 `par[2] = 1`，把 2 放入 `queue`。',
           2: '取出 2，走到 3 與 4，記錄 `par[3] = 2`、`par[4] = 2`，兩座城市依序放入。',
           3: '取出 3，走到 5，記錄 `par[5] = 3`。之後取出 4 時，5 已經走過，不再更新。'}
    for u in ORDER[:3]:
        assert q.pop() == u
        g[u].style('on')
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                assert PAR[v] == u
                g.edge(u, v).style('on')
                g[v].style('soft')
                q.push(v)
        s.step(say[u])
        g[u].style('pale')
    assert PAR[5] == 3 and q.values() == [4, 5]

    # 找出 P
    while len(q):
        q.pop()
    q.tray.box.hide()
    q.tray.title.hide()
    for v in POS:
        g[v].style('tealfill' if v in PATH else 'plain')
    for a, b in FLIGHTS:
        g.edge(a, b).style('teal' if (a, b) in zip(PATH, PATH[1:]) else 'idle')
    for i, v in enumerate(PATH):
        spots[v].set(text=i)
    head.show()
    s.step('從 5 沿著 `par` 往回走：5、3、2、1，反轉後得到路線 P，標成青色。點下方是在 P 上的位置，4 不在 P 上。')

    fx = lambda i: POS[PATH[i]][0]
    far.move(fx(0), 32).show()
    got = 0
    caps = {
        1: ['處理城市 1 之前，`far` 是 0，等於它的位置，1 是關鍵城市。從 1 能抵達位置 1 的城市 2，`far` 變成 1。'],
        2: ['處理城市 2 之前，`far` 是 1，等於它的位置，2 是關鍵城市。',
            '從 2 抵達位置 2 的城市 3，`far` 變成 2。城市 4 不在 P 上，要從 4 繼續往下走。',
            '從 4 抵達位置 3 的城市 5，`far` 變成 3。這段繞路 2、4、5 跨過了位置 2。'],
        3: ['處理城市 3 之前，`far` 是 3，大於它的位置 2，前面有繞路跨過 3，所以 3 不是關鍵城市。從 3 只能抵達 5，`far` 不變。'],
        5: ['處理城市 5 之前，`far` 是 3，等於它的位置，5 是關鍵城市。排序後輸出 `3` 與 `1 2 5`。'],
    }
    cur = 0
    for i, v in enumerate(PATH):
        before, ev = LOG[i]
        assert before == cur
        ok = before == i
        for e in FLIGHTS:
            g.edge(*e).style('teal' if e in zip(PATH, PATH[1:]) else 'idle')
        for w in POS:
            g[w].style('tealfill' if w in PATH else 'plain')
        g[v].style('on')
        when.set(text=f'處理城市 {v} 之前')
        cmpv[0].set(text=f'位置 {i}')
        cmpv[1].set(text=f'far  {before}')
        verdict.set(text='相等，是關鍵城市' if ok else 'far 較大，不是', fill=C.G if ok else C.R)
        if ok:
            s.cell(*ans.slot(got), 40, 36, v, 'okfill', 18, 6)
            got += 1
        if v == 2:
            s.step(caps[v][0])
            for (a, b, f), extra in zip(ev[:1], (None,)):
                g.edge(a, b).style('warm')
                cur = f
            far.move(fx(cur), 32)
            g.edge(2, 4).style('warm')
            g[4].style('warmfill')
            assert ev[1][:2] == (2, 4) and cur == 2
            s.step(caps[v][1])
            a, b, f = ev[2]
            assert (a, b, f) == (4, 5, 3)
            g.edge(a, b).style('warm')
            cur = f
            far.move(fx(cur), 32)
            s.step(caps[v][2])
            continue
        if ev:
            s.phase(700)
        for a, b, f in ev:
            g.edge(a, b).style('warm')
            cur = f
        far.move(fx(cur), 32)
        s.step(caps[v][0])
    assert got == len(OUT)
    return s
