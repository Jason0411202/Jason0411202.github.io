from collections import deque

from viz import *


class Flow:
    """與 AC 程式相同：每條街道兩個方向的容量都是 1，BFS 依讀入順序檢查相連的路口，每次送 1 單位。"""

    def __init__(self, n, streets):
        self.n, self.cap, self.adj = n, {}, {v: [] for v in range(1, n + 1)}
        for a, b in streets:
            self.cap[a, b] = self.cap[b, a] = 1
            self.adj[a].append(b)
            self.adj[b].append(a)

    def bfs(self):
        """回傳（增廣路徑或 None, 走得到的路口與前一個路口）。"""
        parent, q = {1: 1}, deque([1])
        while q:
            u = q.popleft()
            for v in self.adj[u]:
                if v not in parent and self.cap[u, v] > 0:
                    parent[v] = u
                    q.append(v)
        if self.n not in parent:
            return None, parent
        p = [self.n]
        while p[-1] != 1:
            p.append(parent[p[-1]])
        return p[::-1], parent

    def send(self, p):
        for u, v in zip(p, p[1:]):
            self.cap[u, v] -= 1
            self.cap[v, u] += 1


STREETS = [(1, 2), (1, 3), (2, 3), (3, 4), (1, 4)]


def run():
    """範例推演：兩條互不共用街道的路線，最後一次 BFS 走不出去的街道就是要封鎖的。"""
    s = Scene('在範例上執行：先找出 1→4 與 1→3→4 兩條互不共用街道的路線，最後一次 BFS 只走得到 1、2、3，封鎖跨出這個範圍的 1-4 與 3-4 兩條街道')
    zone = s.rect(-6, 22, 336, 232, fill=C.TL, stroke=C.T, sw=1.8, rx=28, op=0)
    pos = {1: (42, 66), 2: (100, 206), 3: (282, 186), 4: (470, 66)}
    g = s.graph(pos, STREETS, r=22, fs=19, edge='ink')
    s.label(42, 24, '銀行', fs=15, fill=C.MUTED, dy=0) if False else None
    bank = s.label(42, 34, '銀行', fs=14, fill=C.MUTED)
    s.label(470, 34, '港口', fs=14, fill=C.MUTED)
    way = s.graph(pos, [(1, 4), (1, 3), (3, 4), (1, 2), (2, 3)], directed=True, r=22, fs=19)
    for v in pos:
        way[v].hide()
    for e in [(1, 4), (1, 3), (3, 4), (1, 2), (2, 3)]:
        way.edge(*e).hide()
    note = s.label(400, 186, '', fs=17, fw=700, anchor='start')
    net = Flow(4, STREETS)
    s.step('圓圈是路口，線是街道，兩個方向都能走。先找出互不共用街道的路線，每條路線都從銀行 1 走到港口 4，看最多能有幾條。')

    def route(want, cap, style):
        p, _ = net.bfs()
        assert p == want
        for a, b in zip(p, p[1:]):
            g.edge(a, b).style('dim')
            way.edge(a, b).show().style(style)
            s.phase(500)
        net.send(p)
        s.step(cap)

    route([1, 4], '第一次 BFS 找到路線 1 → 4。這條街道已經用掉，之後的路線不能共用。', 'on')
    route([1, 3, 4], '第二次 BFS 找到路線 1 → 3 → 4，與第一條沒有共用街道。封鎖一條街道最多只能切斷其中一條路線，所以至少要封鎖 2 條。', 'warm')
    p, parent = net.bfs()
    assert p is None and list(parent) == [1, 2, 3] and parent[2] == 1 and parent[3] == 2
    zone.show()
    g[1].style('teal')
    s.phase(600)
    way.edge(1, 2).show().style('teal')
    g[2].style('teal')
    s.phase(600)
    way.edge(2, 3).show().style('teal')
    g[3].style('teal')
    s.step('第三次 BFS：1 → 4 與 1 → 3 都已用掉，只能走到 2，再走到 3；3 → 4 也已用掉，到不了港口。走得到的 1、2、3 圈在一起。')
    cut = [(a, b) for a, b in STREETS if (a in parent) != (b in parent)]
    assert cut == [(3, 4), (1, 4)] and len(cut) == 2
    way.edge(1, 2).hide()
    way.edge(2, 3).hide()
    way.edge(1, 3).hide()
    way.edge(1, 4).hide()
    way.edge(3, 4).hide()
    for e in STREETS:
        g.edge(*e).style('bad' if e in cut else 'ink')
    for a, b in cut:
        x, y = g.edge(a, b).at(0.72 if (a, b) == (1, 4) else 0.5)
        s.mark(x, y, False, r=11)
    note.set(text='封鎖 2 條', fill=C.R)
    s.step('恰好一端在圈內的街道是 3-4 與 1-4，正好也是 2 條。封鎖它們之後，從銀行出發只能在圈內移動，到不了港口，這就是答案。')
    return s


def cancel():
    """兩條路線以相反方向經過同一條街道時，可以改成都不經過它。"""
    s = Scene('左圖的兩條路線以相反方向經過街道 a-b；右圖把它們經過 a 與 b 之後的部分交換，兩條路線都不再經過 a-b')
    P = {'1': (24, 110), 'a': (150, 34), 'b': (150, 186), 'n': (276, 110)}
    Q = {v: (x + 390, y) for v, (x, y) in P.items()}
    l = s.graph(P, [('1', 'a'), ('a', 'b'), ('b', 'n'), ('1', 'b'), ('b', 'a'), ('a', 'n')], directed=True, r=21, fs=18,
                bend={('a', 'b'): 24, ('b', 'a'): 24})
    for e in (('1', 'a'), ('a', 'b'), ('b', 'n')):
        l.edge(*e).style('on')
    for e in (('1', 'b'), ('b', 'a'), ('a', 'n')):
        l.edge(*e).style('teal')
    s.arrow(320, 110, 366, 110, stroke=C.MUTED, sw=2)
    s.graph({v: Q[v] for v in 'ab'}, [('a', 'b')], r=21, fs=18, edge='dim')
    r = s.graph(Q, [('1', 'a'), ('a', 'n'), ('1', 'b'), ('b', 'n')], directed=True, r=21, fs=18)
    for e in (('1', 'a'), ('a', 'n')):
        r.edge(*e).style('on')
    for e in (('1', 'b'), ('b', 'n')):
        r.edge(*e).style('teal')
    s.label(150, 238, 'a 與 b 之間來回各走一次', fs=16, fw=600)
    s.label(540, 238, '這條街道不再使用', fs=16, fw=600)
    # 以 AC 程式的更新方式確認：兩個方向各送 1 單位之後，剩餘容量回到原本的 1
    cap = {('a', 'b'): 1, ('b', 'a'): 1}
    for e in (('a', 'b'), ('b', 'a')):
        cap[e] -= 1
        cap[e[::-1]] += 1
    assert set(cap.values()) == {1}
    return s
