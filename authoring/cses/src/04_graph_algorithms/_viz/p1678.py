from viz import *

SAMPLE = [(1, 3), (2, 1), (2, 4), (3, 2), (3, 4)]
OWN = [(1, 2), (2, 3), (1, 4), (4, 2), (4, 5), (5, 6), (6, 4)]


def _dfs(n, edges):
    """與 AC 程式相同：回傳事件紀錄與輸出的旅程。"""
    adj = {v: [b for a, b in edges if a == v] for v in range(1, n + 1)}
    state, parent, log, found = {v: 0 for v in adj}, {}, [], []

    def go(v):
        state[v] = 1
        for u in adj[v]:
            log.append(('look', v, u, state[u]))
            if state[u] == 0:
                parent[u] = v
                if go(u):
                    return True
            elif state[u] == 1:
                found.extend((u, v))
                return True
        state[v] = 2
        log.append(('done', v))
        return False

    for v in adj:
        if state[v] == 0:
            log.append(('start', v))
            if go(v):
                break
    start, v = found
    route = [start]
    while v != start:
        route.append(v)
        v = parent[v]
    return log, parent, route + [start]


def _check(route, edges):
    """旅程合法：每一段都有航線，頭尾相同，中途的城市互不相同。"""
    return all(e in edges for e in zip(route, route[1:])) and route[0] == route[-1] and len(set(route)) == len(route) - 1


class _Walk:
    """DFS 的畫面：城市依狀態換顏色，右邊的堆疊是目前的路徑。"""

    def __init__(self, s, pos, edges, depth, x, y, legend):
        self.s, self.par = s, {}
        self.g = s.graph(pos, edges, directed=True, r=22, fs=19, edge='ink')
        self.st = s.queue(x, y, depth, w=76, h=36, vertical=True, title='目前的路徑', fs=18, style='on')
        s.legend(*legend, [('plain', '0 尚未拜訪'), ('on', '1 在目前的路徑上'), ('dim', '2 處理完畢'), ('ok', '找到的環')], fs=15, gap=22)

    def enter(self, u, v=None):
        """走到 u，v 是前一座城市。"""
        if v:
            self.g.edge(v, u).style('on')
            self.s.phase(420)
            self.par[u] = v
        self.g[u].style('on')
        self.st.push(u)

    def leave(self, v):
        assert self.st.pop(-1) == v
        self.g[v].style('dim')
        if v in self.par:
            self.g.edge(self.par[v], v).style('idle')

    def cycle(self, route):
        """把環上的城市與航線標成綠色，其餘的城市維持原本的狀態。堆疊中環的部分同樣標成綠色。"""
        ring = list(zip(route, route[1:]))
        for a, b in self.g.multi:
            self.g.edge(a, b).style('ok' if (a, b) in ring else 'on' if self.par.get(b) == a and b in self.st.values() else 'dim')
        for v in self.g:
            if v in route:
                self.g[v].style('ok')
        path = self.st.values()
        assert path[path.index(route[0]):] == route[:-1]
        for k, v in enumerate(path):
            if v in route:
                self.st[k].style('ok')


def run():
    """範例推演：1 → 3 → 2，再看到 2 → 1 指回目前的路徑。"""
    log, parent, back = _dfs(4, SAMPLE)
    assert log == [('start', 1), ('look', 1, 3, 0), ('look', 3, 2, 0), ('look', 2, 1, 1)]
    route = back[::-1]
    assert route == [1, 3, 2, 1] and _check(route, SAMPLE) and _check([2, 1, 3, 2], SAMPLE)
    s = Scene('在範例上做 DFS：從城市 1 走到 3，再走到 2，航線 2 → 1 指回目前路徑上的城市 1，得到環 1 → 3 → 2 → 1，與範例輸出的環相同，起點不同')
    w = _Walk(s, {1: (46, 158), 3: (206, 50), 2: (206, 266), 4: (366, 158)}, SAMPLE, 3, 482, 40, (24, 358))
    w.enter(1)
    s.step('圓圈是城市，箭頭是航線，顏色代表城市的狀態。從城市 1 開始 DFS，城市 1 進入目前的路徑，標成紫色。')
    w.enter(3, 1)
    s.step('城市 1 的航線 1 → 3 指向白色的城市 3，走過去，並記錄 `parent[3] = 1`。')
    w.enter(2, 3)
    s.step('城市 3 的第一條航線 3 → 2 指向白色的城市 2，走過去，並記錄 `parent[2] = 3`。')
    w.g.edge(2, 1).style('warm')
    s.step('城市 2 的第一條航線 2 → 1（橙色）指向紫色的城市 1。1 在目前的路徑上，代表可以從 1 走到 2；加上這條航線，又從 2 回到 1，形成一個環。')
    w.cycle(route)
    s.label(432, 200, '往回走收集到的城市', fs=14, anchor='start', fw=600)
    c = s.arr(432, 212, [''] * len(back), size=40, gap=6, style='ghost', fs=18, index=False)
    s.label(432, 274, '反轉之後', fs=14, anchor='start', fw=600)
    r = s.arr(432, 286, [''] * len(back), size=40, gap=6, style='ghost', fs=18, index=False)
    for k, v in enumerate(back, 1):
        c[k].text(v).style('soft')
        s.phase(420)
    assert parent == {3: 1, 2: 3}
    s.step('先記下環的起點 1，再從 2 沿著 `parent` 往回走，依序是 2、3，走到 1 為止，最後再記一次 1。')
    for k, v in enumerate(route, 1):
        r[k].text(v).style('ok')
        c[len(back) + 1 - k].style('dim')
        s.phase(320)
    s.step('往回走的順序與航線相反，反轉之後是 1 3 2 1，共 4 座。範例輸出的 2 1 3 2 是同一個環，只是起點不同，兩者都合法。')
    return s


def states():
    """自訂例子：指向處理完畢的城市不是環，指向目前路徑上的城市才是環。"""
    log, parent, back = _dfs(6, OWN)
    assert log == [('start', 1), ('look', 1, 2, 0), ('look', 2, 3, 0), ('done', 3), ('done', 2), ('look', 1, 4, 0),
                   ('look', 4, 2, 2), ('look', 4, 5, 0), ('look', 5, 6, 0), ('look', 6, 4, 1)]
    route = back[::-1]
    assert route == [4, 5, 6, 4] and _check(route, OWN)
    s = Scene('自訂的六座城市：DFS 先走完 2 與 3 並標成灰色，之後航線 4 → 2 指向灰色的 2，不是環；航線 6 → 4 指向目前路徑上的 4，形成環 4 → 5 → 6 → 4')
    w = _Walk(s, {1: (46, 124), 2: (196, 44), 3: (346, 44), 4: (196, 204), 5: (346, 204), 6: (271, 296)}, OWN, 4, 470, 62, (24, 350))
    note = s.label(222, 124, '', fs=16, fw=700, anchor='start')
    w.enter(1)
    s.step('自訂的六座城市，每座城市的航線依照目的地編號由小到大檢查。右邊的堆疊是目前的路徑，從城市 1 開始 DFS。')
    w.enter(2, 1)
    s.phase(600)
    w.enter(3, 2)
    s.step('航線 1 → 2 與 2 → 3 都指向白色的城市，依序走過去，目前的路徑是 1、2、3。')
    w.leave(3)
    s.phase(700)
    w.leave(2)
    s.step('城市 3 沒有出發的航線，處理完畢，標成灰色並離開路徑。退回城市 2，它的航線也都檢查過，同樣標成灰色。')
    w.enter(4, 1)
    s.step('退回城市 1，下一條航線 1 → 4 指向白色的城市 4，走過去，目前的路徑是 1、4。')
    w.g.edge(4, 2).style('warm')
    note.set(text='不是環', fill=C.O)
    s.step('航線 4 → 2（橙色）指向灰色的城市 2。從 2 只能走到同樣是灰色的 3，回不到 4，所以不是環，略過。只看有沒有拜訪過，就會在這裡誤判。')
    w.g.edge(4, 2).style('idle')
    note.set(text='')
    w.enter(5, 4)
    s.phase(600)
    w.enter(6, 5)
    s.step('航線 4 → 5 與 5 → 6 都指向白色的城市，依序走過去，目前的路徑是 1、4、5、6。')
    w.g.edge(6, 4).style('warm')
    s.step('航線 6 → 4（橙色）指向紫色的城市 4。目前的路徑可以從 4 走到 6，加上這條航線又回到 4，形成一個環。')
    w.cycle(route)
    s.step('從 6 沿著 `parent` 往回走到 4 就停止，得到環 4 → 5 → 6 → 4。城市 1 雖然也在路徑上，但它在 4 之前，不屬於這個環。')
    return s
