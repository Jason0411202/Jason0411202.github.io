from collections import deque

from viz import *

N = 5
LINKS = [(1, 2), (1, 3), (1, 4), (2, 3), (5, 4)]


def _adj():
    adj = {v: [] for v in range(1, N + 1)}
    for a, b in LINKS:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def _bfs():
    """與 AC 程式相同的 BFS。回傳 dist、par 與每次取出時對每個鄰居的處理。"""
    adj, dist, par, log = _adj(), {1: 0}, {}, []
    q = deque([1])
    while q:
        u = q.popleft()
        acts = []
        for v in adj[u]:
            if v not in dist:
                dist[v], par[v] = dist[u] + 1, u
                q.append(v)
                acts.append((v, True))
            else:
                acts.append((v, False))
        log.append((u, acts, list(q)))
    return dist, par, log


DIST, PAR, LOG = _bfs()
assert [u for u, _, _ in LOG] == [1, 2, 3, 4, 5] and DIST == {1: 0, 2: 1, 3: 1, 4: 1, 5: 2} and PAR == {2: 1, 3: 1, 4: 1, 5: 4}
POS = {1: (50, 130), 2: (250, 40), 3: (250, 130), 4: (250, 220), 5: (450, 220)}


def _overlay(s, a, b, style='on'):
    """蓋在連線上、由 a 指向 b 的箭頭。"""
    return Edge(s, POS[a], POS[b], 22, True, 0, '', style, 15, 11)


def layers():
    """依 dist 分層：一條連線最多往右前進一層，所以走到第 d 層至少要 d 條連線。"""
    adj = _adj()
    assert all(abs(DIST[a] - DIST[b]) <= 1 for a in adj for b in adj[a])
    s = Scene('把範例的五台電腦依 dist 由左到右分成三層：1 在第 0 層，2、3、4 在第 1 層，5 在第 2 層。每條連線都在同一層或相鄰兩層之間，由 1 直接連到 5 的連線不可能存在')
    for d in range(3):
        x = 50 + d * 200
        s.rect(x - 58, -46, 116, 306, fill=C.PAPER2, stroke='none', sw=0, rx=16)
        s.label(x, -26, f'第 {d} 層', fs=16, fw=700, fill=C.INK3)
        s.mono(x, -4, f'dist = {d}', fs=14, fill=C.MUTED)
    e = Edge(s, POS[1], POS[5], 22, False, -262, '', 'bad', 15, 9)
    e.path.set(dash='7 6', sw=2.4)
    x, y = e.at(0.56)
    s.mark(x, y, False, r=11)
    s.label(x + 22, y + 18, '不可能有這條連線', fs=15, anchor='start', fill=C.R, fw=600)
    g = s.graph(POS, LINKS, r=22, fs=19, edge='ink')
    for v, u in PAR.items():
        _overlay(s, u, v)
    for v in g:
        g[v].style('soft')
    return s


def run():
    """範例推演：依序取出 1 到 5，第一次找到時記錄 dist 與 par，最後沿箭頭往回走。"""
    s = Scene('在範例的五台電腦上做 BFS：1 找到 2、3、4，4 再找到 5，每台電腦旁邊是 dist，箭頭記錄從哪一台走過來；最後從 5 沿著箭頭往回走，得到 1、4、5')
    g = s.graph(POS, LINKS, r=22, fs=19, edge='ink')
    side = {1: 'up', 2: 'up', 3: 'right', 4: 'down', 5: 'up'}
    tag = {v: g.tag(v, '0' if v == 1 else '-1', side[v], fs=18, color=C.V if v == 1 else C.MUTED) for v in g}
    arrow = {v: _overlay(s, u, v).hide() for v, u in PAR.items()}
    s.mono(136, 308, 'queue', fs=17, anchor='end', fw=600, fill=C.MUTED)
    q = s.queue(150, 283, 4, w=46, h=36, fs=18)
    note = s.label(392, 66, '', fs=16, anchor='start', fw=600)
    note2 = s.label(392, 92, '', fs=16, anchor='start', fw=600)
    out = s.label(392, 308, '', fs=18, anchor='start', fw=700)
    q.push(1)
    g[1].style('soft')
    s.step('圓圈是電腦，線是連線，旁邊的數字是 `dist`：從 1 走到這台電腦最少要幾條連線。1 自己是 0，其他是 -1，代表還沒找到。')
    caps = {
        1: '取出 1，相連的 2、3、4 都還沒找到，`dist` 都設為 0 + 1 = 1，依序放入 `queue`。紫色箭頭就是 `par`，記錄從哪一台走過來。',
        2: '取出 2。相連的 1 與 3 都已經找到，不再更新。例如經過 2 走到 3 要 2 條連線，不會比 3 原本的 1 更短。',
        3: '取出 3。相連的 1 與 2 也都已經找到，沒有新的電腦可以放入。',
        4: '取出 4。1 已經找到；5 還沒找到，`dist` 設為 1 + 1 = 2，箭頭由 4 指向 5，把 5 放入 `queue`。',
        5: '取出 5，相連的 4 已經找到。`queue` 空了，BFS 結束。5 的 `dist` 是 2，不是 -1，代表訊息可以送到。',
    }
    prev = None
    for u, acts, rest in LOG:
        if prev:
            g[prev].style('soft')
        for a, b in LINKS:
            g.edge(a, b).style('ink')
        for v in tag:
            tag[v].set(fill=C.V if tag[v].text != '-1' else C.MUTED)
        note.set(text='')
        note2.set(text='')
        assert q.values()[0] == u
        q[0].style('on')
        s.phase(420)
        q.pop()
        g[u].style('on')
        s.phase(420)
        old = []
        for v, new in acts:
            back = PAR.get(u) == v       # 這條連線上已經畫了箭頭，改讓箭頭變色
            line = arrow[u] if back else g.edge(u, v)
            line.style('warm')
            s.phase(420)
            if back:
                line.style('on')
            if new:
                arrow[v].show()
                tag[v].set(text=DIST[v], fill=C.V)
                g[v].style('soft')
                q.push(v)
                s.phase(300)
                g.edge(u, v).style('ink')
            else:
                old.append(v)
                tag[v].set(fill=C.O)
        if old:
            note.set(text='、'.join(map(str, old)) + ' 的 dist 不是 -1', fill=C.O)
            note2.set(text='已經找到過，略過', fill=C.O)
        assert q.values() == rest
        s.step(caps[u])
        prev = u
    note.set(text='')
    note2.set(text='')
    for v in g:
        g[v].style('plain' if v in (1, 4, 5) else 'dim')
        tag[v].set(fill=C.G if v in (1, 4, 5) else C.FAINT)
    for a, b in LINKS:
        g.edge(a, b).style('dim')
    for v in arrow:
        arrow[v].style('idle')
    path, v = [N], N
    g[N].style('okfill')
    out.set(text=f'收集：{N}', fill=C.G)
    s.phase(420)
    while v != 1:
        arrow[v].style('ok')
        v = PAR[v]
        path.append(v)
        g[v].style('okfill')
        out.set(text='收集：' + ' '.join(map(str, path)))
        s.phase(520)
    assert path == [5, 4, 1]
    s.step('還原路線：從 5 開始，沿著箭頭的反方向退回 4，再退回 1，依序收集到 5 4 1。每退一步，`dist` 恰好少 1。')
    out.set(text='反轉：' + ' '.join(map(str, path[::-1])))
    k = len(path)
    assert k == DIST[N] + 1 == 3
    note.set(text=f'{k - 1} 條連線', fill=C.G)
    note2.set(text=f'{k - 1} + 1 = {k} 台電腦', fill=C.G)
    s.step('反轉之後就是從 1 到 5 的路線 1 4 5。路線上有 2 條連線，每條連線走到一台新的電腦，再加上起點 1，共 3 台，與範例相同。')
    return s
