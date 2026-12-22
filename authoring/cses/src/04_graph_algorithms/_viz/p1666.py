from viz import *


def _solve(n, roads):
    """與 AC 程式相同：依編號掃描，遇到還沒走過的城市就當作代表並做 DFS。回傳代表與每個連通分量的走訪順序。"""
    adj = {v: [] for v in range(1, n + 1)}
    for a, b in roads:
        adj[a].append(b)
        adj[b].append(a)
    vis, rep, comp = set(), [], []

    def dfs(u):
        vis.add(u)
        comp[-1].append(u)
        for v in adj[u]:
            if v not in vis:
                dfs(v)

    for i in range(1, n + 1):
        if i not in vis:
            rep.append(i)
            comp.append([])
            dfs(i)
    return rep, comp


def _joined(n, roads):
    return len(_solve(n, roads)[0]) == 1


def count():
    """一條新道路最多讓連通分量少一個；把代表依序串起來，每一條都恰好少一個。"""
    roads = [(1, 2), (1, 3), (4, 5), (7, 8), (7, 9), (8, 9)]
    rep, comp = _solve(9, roads)
    assert rep == [1, 4, 6, 7] and comp == [[1, 2, 3], [4, 5], [6], [7, 8, 9]]
    s = Scene('九座城市分成四個連通分量，代表是 1、4、6、7。依序建造 1-4、4-6、6-7 三條新道路，連通分量由四個變成三個、兩個、一個；建在同一個連通分量裡的 2-3 不會改變個數')
    pos = {1: (75, 52), 2: (34, 136), 3: (116, 136), 4: (258, 52), 5: (258, 136), 6: (404, 52), 7: (587, 52), 8: (546, 136), 9: (628, 136)}
    for c in comp:
        xs = [pos[v][0] for v in c]
        ys = [pos[v][1] for v in c]
        s.rect(min(xs) - 36, 14, max(xs) - min(xs) + 72, 160, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=22)
    left = [4, 3, 2, 1]
    for k, (a, b) in enumerate(zip(rep, rep[1:])):
        assert len(_solve(9, roads + list(zip(rep, rep[1:]))[:k + 1])[0]) == left[k + 1]
        Edge(s, pos[a], pos[b], 21, False, 0, '', 'warm', 15, 9)
        m = (max(pos[v][0] for v in comp[k]) + min(pos[v][0] for v in comp[k + 1])) / 2
        s.mono(m, 30, f'{left[k]} → {left[k + 1]}', fs=17, fill=C.O, fw=700)
        s.label(m, 74, f'第 {k + 1} 條', fs=14, fill=C.O, fw=600)
    assert len(_solve(9, roads + [(2, 3)])[0]) == 4
    e = Edge(s, pos[2], pos[3], 21, False, 0, '', 'idle', 15, 9)
    e.path.set(dash='5 5', stroke=C.MUTED)
    s.label(75, 192, '建在這裡：個數不變', fs=14, fill=C.MUTED, fw=600)
    g = s.graph(pos, roads, r=21, fs=18, edge='ink')
    for v in rep:
        g[v].style('on')
    return s


def run():
    """範例推演：依編號掃描，每個連通分量留下一個代表，最後把代表連起來。"""
    n, roads = 4, [(1, 2), (3, 4)]
    rep, comp = _solve(n, roads)
    assert rep == [1, 3] and comp == [[1, 2], [3, 4]]
    s = Scene('在範例的四座城市上依編號掃描：城市 1 與 3 成為兩個連通分量的代表，再建造 1-3 這條新道路，四座城市全部互通')
    r = 23
    pos = {1: (60, 112), 2: (200, 112), 3: (400, 112), 4: (540, 112)}
    zones = [s.rect(pos[c[0]][0] - 46, 66, pos[c[-1]][0] - pos[c[0]][0] + 92, 92, fill=C.VL, stroke=C.VM, sw=1.6, rx=26, op=0) for c in comp]
    new = Edge(s, pos[1], pos[3], r, False, 150, '', 'ok', 15, 9).hide()
    alt = Edge(s, pos[2], pos[3], r, False, 0, '', 'idle', 15, 9).hide()
    alt.path.set(dash='6 5', stroke=C.MUTED)
    alt_t = s.label(300, 97, '範例的答案', fs=14, fill=C.MUTED).hide()
    g = s.graph(pos, roads, r=r, fs=19, edge='ink')
    walk = {c[1]: Edge(s, pos[c[0]], pos[c[1]], r, True, 0, '', 'on', 15, 11).hide() for c in comp}
    ring = s.circle(*pos[1], r + 9, fill='none', stroke=C.O, sw=3.4, op=1)
    s.mono(68, 218, 'rep', fs=17, fill=C.MUTED, anchor='end', fw=600)
    q = s.queue(82, 193, 3, w=46, h=36, fs=18, style='on')
    out = s.label(586, 211, '', fs=18, fw=700, anchor='end', fill=C.G)
    s.step('圓圈是城市，線是已有的道路，白色是還沒走過的城市。橙圈依編號由 1 掃描到 4，下方的 `rep` 存放每個連通分量的代表。')
    vis = set()
    caps = {
        1: ('橙圈在城市 1，它還沒走過，屬於新的連通分量。把 1 加入 `rep` 當作代表，以深紫色表示。',
            '從 1 開始 DFS，沿著道路走到 2，之後沒有新的城市可走，DFS 結束。1 與 2 都標記為走過，是第一個連通分量。'),
        2: '橙圈移到城市 2：已經走過，與代表 1 屬於同一個連通分量，直接略過。',
        3: ('橙圈移到城市 3，它還沒走過，表示從 1 走不到這裡，屬於另一個連通分量。把 3 加入 `rep`。',
            '從 3 開始 DFS，走到 4 之後結束。3 與 4 都標記為走過，是第二個連通分量。'),
        4: '橙圈移到城市 4：已經走過，直接略過。掃描結束，`rep` 裡有 2 個代表，只需要 2 - 1 = 1 條新道路。',
    }
    got = []
    for i in range(1, n + 1):
        for e in walk.values():
            e.hide()
        ring.set(cx=pos[i][0], cy=pos[i][1])
        s.phase(480)
        if i in vis:
            s.step(caps[i])
            continue
        g[i].style('on')
        got.append(i)
        q.push(i)
        c = comp[len(got) - 1]
        vis.add(i)
        s.step(caps[i][0])
        for v in c[1:]:
            walk[v].show()
            s.phase(420)
            g[v].style('soft')
            vis.add(v)
        s.phase(300)
        zones[len(got) - 1].show()
        s.step(caps[i][1])
    assert got == rep
    ring.hide()
    for e in walk.values():
        e.hide()
    s.phase(300)
    new.show()
    for v in g:
        g[v].style('ok')
    for v in rep:
        g[v].style('okfill')
    for z in zones:
        z.set(fill=C.GL, stroke=C.GM)
    out.set(text='新道路 1 3')
    assert _joined(n, roads + [(1, 3)]) and _joined(n, roads + [(2, 3)])
    s.step('把 `rep` 中相鄰的兩個代表 1 與 3 連起來，四座城市全部互通，輸出新道路 1 3。')
    alt.show()
    alt_t.show()
    s.step('範例的答案是連接 2 與 3 的虛線。兩個連通分量之間不論選哪兩座城市相連，都會合併成一個，所以 1 3 同樣合法。')
    return s
