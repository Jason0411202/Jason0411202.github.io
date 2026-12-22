from collections import deque

from viz import *


class Flow:
    """與 AC 程式相同的做法：BFS 找增廣路徑，cap 存剩餘容量，相連的點依讀入順序檢查。"""

    def __init__(self, n, edges):
        self.n, self.cap, self.adj, self.total = n, {}, {v: [] for v in range(1, n + 1)}, 0
        for a, b, c in edges:
            self.cap[a, b] = self.cap.get((a, b), 0) + c
            self.cap.setdefault((b, a), 0)
            self.adj[a].append(b)
            self.adj[b].append(a)

    def bfs(self):
        """回傳（增廣路徑或 None, 走得到的點）。"""
        parent, q = {1: 1}, deque([1])
        while q:
            u = q.popleft()
            for v in self.adj[u]:
                if v not in parent and self.cap[u, v] > 0:
                    parent[v] = u
                    q.append(v)
        if self.n not in parent:
            return None, set(parent)
        p = [self.n]
        while p[-1] != 1:
            p.append(parent[p[-1]])
        return p[::-1], set(parent)

    def send(self, path):
        es = list(zip(path, path[1:]))
        f = min(self.cap[e] for e in es)
        for u, v in es:
            self.cap[u, v] -= f
            self.cap[v, u] += f
        self.total += f
        return f


def back():
    """只用原本的邊會卡住，加上反向邊之後可以修正先前的選擇。"""
    s = Scene('六個點、每條邊容量 1 的網路：先送出 1→2→5→6 之後，只用原本的邊找不到第二條路徑；加上反向邊 5→2 之後找到 1→4→5→2→3→6，總流量變成 2')
    pos = {1: (30, 120), 2: (180, 40), 3: (350, 40), 4: (180, 200), 5: (350, 200), 6: (500, 120)}
    E = [(1, 2, 1), (2, 5, 1), (5, 6, 1), (1, 4, 1), (4, 5, 1), (2, 3, 1), (3, 6, 1)]
    flow = {(a, b): 0 for a, b, c in E}
    g = s.graph(pos, [(a, b, f'0/{c}') for a, b, c in E], directed=True, r=21, fs=18, edge='ink', wfs=16, bend={(2, 5): 30})
    rev = s.graph({2: pos[2], 5: pos[5]}, [(5, 2, '退回 1')], directed=True, r=21, bend={(5, 2): 30}, wfs=14)
    rev[2].hide()
    rev[5].hide()
    r = rev.edge(5, 2)
    r.path.set(**{'stroke-dasharray': '6 5'})
    r.hide()
    total = s.var(600, 100, '總流量', 0, w=52, h=40, fs=19, namew=0)
    s.label(30, 158, '起點', fs=14, fill=C.MUTED)
    s.label(500, 158, '終點', fs=14, fill=C.MUTED)
    net = Flow(6, E)
    s.step('每條邊的容量都是 1，標示「0/1」代表容量 1、目前送出 0。目標是讓起點 1 送到終點 6 的總流量最大。')
    p, _ = net.bfs()
    assert p == [1, 2, 5, 6]
    f = net.send(p)
    for a, b in zip(p, p[1:]):
        g.edge(a, b).style('on')
        g.edge(a, b).text(f'{f}/1')
        flow[a, b] = f
    total.set(net.total)
    s.step('假設先找到 1 → 2 → 5 → 6，沿著它送出 1 單位，這三條邊都用滿了。')
    for a, b in zip(p, p[1:]):
        g.edge(a, b).style('bad')
    g.edge(1, 4).style('on')
    g.edge(4, 5).style('on')
    s.step('再找下一條路徑：從 1 只能走到 4，再走到 5，而 5 → 6 已經用滿，走不下去。只沿著原本的邊送，總流量停在 1。')
    r.show()
    r.style('teal')
    g.edge(5, 6).style('ink')
    g.edge(1, 2).style('ink')
    g.edge(2, 5).style('ink')
    s.step('2 → 5 已經送出 1 單位，因此加上一條容量 1 的反向邊 5 → 2（虛線）。走反向邊的意思是把 2 → 5 上的流量退回。')
    p, _ = net.bfs()
    assert p == [1, 4, 5, 2, 3, 6]
    r.style('on')
    for a, b in ((2, 3), (3, 6)):
        g.edge(a, b).style('on')
    s.step('有了反向邊，就能從 5 走到 2，再經過 3 抵達終點，得到第二條路徑 1 → 4 → 5 → 2 → 3 → 6。')
    f = net.send(p)
    for a, b in zip(p, p[1:]):
        if (a, b) in flow:
            flow[a, b] += f
        else:
            flow[b, a] -= f
    r.hide()
    for (a, b), v in flow.items():
        g.edge(a, b).text(f'{v}/1')
        g.edge(a, b).style('ok' if v else 'dim')
    total.set(net.total, 'okfill')
    assert net.total == 2 and flow[2, 5] == 0 and net.bfs()[0] is None
    s.step('沿著它送出 1 單位後，2 → 5 的流量退回成 0。結果是 1 → 2 → 3 → 6 與 1 → 4 → 5 → 6 各送 1 單位，總流量為 2。')
    return s


def run():
    """範例推演：兩次增廣，最後一次 BFS 走得到的點形成最小割。"""
    E = [(1, 2, 3), (2, 4, 2), (1, 3, 4), (3, 4, 5), (4, 1, 3)]
    s = Scene('在範例上執行：第一次沿 1→2→4 送 2，第二次沿 1→3→4 送 4，之後從 1 只走得到 2，跨出這個範圍的兩條邊容量總和是 6，與總流量相同')
    zone = s.rect(-34, 0, 300, 176, fill=C.TL, stroke=C.T, sw=1.8, rx=24, op=0)
    pos = {1: (20, 118), 2: (212, 44), 3: (212, 212), 4: (430, 128)}
    g = s.graph(pos, [(a, b, f'0/{c}') for a, b, c in E], directed=True, r=22, fs=19, edge='ink', wfs=17, bend={(4, 1): 290})
    s.label(20, 82, '伺服器', fs=14, fill=C.MUTED)
    s.label(462, 128, '下載端', fs=14, fill=C.MUTED, anchor='start')
    total = s.var(560, 24, '總流量', 0, w=52, h=40, fs=19, namew=0)
    size = {(a, b): c for a, b, c in E}
    flow = {k: 0 for k in size}
    net = Flow(4, E)
    s.step('標示「0/3」代表容量 3、目前送出 0。每次用 BFS 找一條從 1 到 4、每條邊都還有剩餘容量的路徑。')

    def aug(want, cap):
        p, _ = net.bfs()
        assert p == want
        es = list(zip(p, p[1:]))
        for e in es:
            g.edge(*e).style('on')
        s.phase(800)
        f = net.send(p)
        for e in es:
            flow[e] += f
            g.edge(*e).text(f'{flow[e]}/{size[e]}')
        total.set(net.total)
        s.step(cap)
        for e in es:
            g.edge(*e).style('bad' if flow[e] == size[e] else 'ink')

    aug([1, 2, 4], '找到 1 → 2 → 4。1 → 2 剩 3，2 → 4 剩 2，整條路徑最多能送較小的 2。兩條邊的流量都加 2，2 → 4 用滿。')
    aug([1, 3, 4], '2 → 4 已經用滿（紅色），這次找到 1 → 3 → 4，剩餘容量是 4 與 5，送出 4 單位，1 → 3 用滿。總流量是 6。')
    p, seen = net.bfs()
    assert p is None and seen == {1, 2}
    g[1].style('teal')
    s.phase(600)
    g[2].style('teal')
    g.edge(1, 2).style('teal')
    s.step('第三次 BFS：1 → 3 用滿，只能沿著還剩 1 的 1 → 2 走到 2；2 → 4 也用滿，到不了 4，演算法結束。')
    zone.show()
    cut = [(a, b) for a, b, c in E if a in seen and b not in seen]
    assert cut == [(2, 4), (1, 3)] and sum(size[e] for e in cut) == net.total == 6
    g.edge(1, 2).style('ink')
    g.edge(3, 4).style('dim')
    g.edge(4, 1).style('dim')
    s.label(462, 196, '1 → 3 與 2 → 4', fs=16, fill=C.R, fw=600, anchor='start')
    s.label(462, 222, '4 + 2 = 6', fs=18, fill=C.R, fw=700, mono=True, anchor='start')
    total.set(style='okfill')
    s.step('為什麼不能再多：從 1 走得到的點圈在一起，離開這個範圍只有 1 → 3 與 2 → 4 兩條邊，容量總和 4 + 2 = 6，任何送法都不會超過 6。')
    return s
