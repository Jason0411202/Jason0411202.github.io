"""1685 New Flight Routes：縮點後先把源點與匯點配對、串成大環，再把沒配對的接上去。"""
from viz import C, Scene

N = 4
EDGES = [(1, 2), (2, 3), (3, 1), (1, 4), (3, 4)]
# 自訂的縮點圖：3 個源點 A、B、C，4 個匯點 X、Y、Z、W
DAG = [('A', 'M'), ('B', 'M'), ('M', 'X'), ('M', 'Y'), ('C', 'Z'), ('C', 'W')]
ORDER = ['A', 'B', 'C', 'M', 'X', 'Y', 'Z', 'W']
POS = {'A': (72, 100), 'B': (152, 34), 'M': (262, 100), 'X': (452, 100), 'Y': (262, 184), 'C': (452, 252), 'Z': (72, 252), 'W': (262, 318)}


def _scc(n, edges):
    """Kosaraju，與 AC 程式相同，回傳 (order, comp, rep)。"""
    g, rg = {u: [] for u in range(1, n + 1)}, {u: [] for u in range(1, n + 1)}
    for a, b in edges:
        g[a].append(b)
        rg[b].append(a)
    vis, order, comp, rep = set(), [], {}, []

    def dfs1(u):
        vis.add(u)
        for v in g[u]:
            if v not in vis:
                dfs1(v)
        order.append(u)

    def dfs2(u, c):
        comp[u] = c
        for v in rg[u]:
            if v not in comp:
                dfs2(v, c)

    for u in g:
        if u not in vis:
            dfs1(u)
    for u in reversed(order):
        if u not in comp:
            rep.append(u)
            dfs2(u, len(rep) - 1)
    return order, comp, rep


def _pair(nodes, edges):
    """與 AC 程式相同，回傳 (配對, 沒配對的源點, 沒配對的匯點, 新增的邊, 每次 DFS 走過的點)。"""
    out = {u: [b for a, b in edges if a == u] for u in nodes}
    seen, pairs, src, walks = set(), [], [], []

    def find(u, walk):
        seen.add(u)
        walk.append(u)
        if not out[u]:
            return u
        for v in out[u]:
            if v not in seen:
                r = find(v, walk)
                if r is not None:
                    return r
        return None

    for u in nodes:
        if any(b == u for _, b in edges):
            continue
        walk = []
        t = find(u, walk)
        walks.append((u, t, walk))
        if t is None:
            src.append(u)
        else:
            pairs.append((u, t))
    snk = [u for u in nodes if not out[u] and u not in seen]
    add = [(t, pairs[(i + 1) % len(pairs)][0]) for i, (_, t) in enumerate(pairs)]
    for i in range(max(len(src), len(snk))):
        add.append((snk[i] if i < len(snk) else pairs[0][1], src[i] if i < len(src) else pairs[0][0]))
    return pairs, src, snk, add, walks


def _strong(nodes, edges):
    for s in nodes:
        seen, todo = {s}, [s]
        for u in todo:
            for a, b in edges:
                if a == u and b not in seen:
                    seen.add(b)
                    todo.append(b)
        if len(seen) < len(nodes):
            return False
    return True


FINISH, COMP, REP = _scc(N, EDGES)
assert COMP == {1: 0, 2: 0, 3: 0, 4: 1} and REP == [1, 4] and FINISH == [4, 3, 2, 1]
assert _pair([0, 1], [(0, 1)])[3] == [(1, 0)] and _strong(range(1, 5), EDGES + [(4, 1)]) and _strong(range(1, 5), EDGES + [(4, 2)])
PAIRS, SRC, SNK, ADD, WALKS = _pair(ORDER, DAG)
assert PAIRS == [('A', 'X'), ('C', 'Z')] and SRC == ['B'] and SNK == ['Y', 'W']
assert ADD == [('X', 'C'), ('Z', 'A'), ('Y', 'B'), ('W', 'A')] and _strong(ORDER, DAG + ADD)
SOURCES, SINKS = ['A', 'B', 'C'], ['X', 'Y', 'Z', 'W']


def cond():
    """範例的四座城市縮成兩個點。"""
    s = Scene('範例的城市 1、2、3 繞成一圈，屬於同一個 SCC，城市 4 自成一個。縮點後是兩個點，1、2、3 是源點，4 是匯點')
    s.label(120, 10, '原本的航線', fs=16, fw=700)
    pos = {1: (56, 82), 2: (176, 82), 3: (116, 168), 4: (116, 262)}
    s.zone([pos[v] for v in (1, 2, 3)], 36, fill=C.VL, stroke=C.VM)
    s.zone([pos[4]], 36)
    s.graph(pos, EDGES, directed=True, r=20, fs=18, edge='ink', bend={(1, 4): -46})
    s.arrow(272, 168, 340, 168, stroke=C.INK3, sw=2.2, head=9)
    s.label(306, 146, '縮點', fs=15, fill=C.INK3)
    s.label(496, 10, '縮點圖', fs=16, fw=700)
    top, low = s.cell(436, 74, 120, 52, '1, 2, 3', 'soft', 19, rx=26), s.cell(462, 214, 68, 52, '4', 'teal', 19, rx=26)
    s.arrow(496, top.y + 54, 496, low.y - 4, stroke=C.INK, sw=2.4, head=9)
    s.label(576, 100, '源點', fs=16, fw=600, fill=C.V, anchor='start')
    s.label(576, 240, '匯點', fs=16, fw=600, fill=C.T, anchor='start')
    return s


def _dag(s, edge='idle', extra=()):
    """自訂的縮點圖，紫色是源點，青色是匯點。"""
    g = s.graph(POS, DAG, directed=True, r=21, fs=18, edge=edge)
    for v in SOURCES:
        g[v].style('soft')
    for v in SINKS:
        g[v].style('teal')
    return g


def need():
    """每個源點缺一條進來的航線，每個匯點缺一條出去的航線。"""
    s = Scene('自訂的縮點圖有 3 個源點 A、B、C 與 4 個匯點 X、Y、Z、W。每個源點缺少一條進來的航線，每個匯點缺少一條出去的航線，至少要 4 條')
    _dag(s, 'ink')
    way = {'A': (-1, 0), 'B': (-1, 0), 'C': (1, 0), 'X': (1, 0), 'Y': (1, 0), 'Z': (-1, 0), 'W': (1, 0)}
    for v, (dx, dy) in way.items():
        x, y = POS[v]
        a, b = (x + 25 * dx, y + 25 * dy), (x + 62 * dx, y + 62 * dy)
        if v in SOURCES:
            s.arrow(*b, *a, stroke=C.R, sw=2.2, head=8, dash='5 4')
        else:
            s.arrow(*a, *b, stroke=C.R, sw=2.2, head=8, dash='5 4')
    x = 536
    s.label(x, 70, '3 個源點', fs=16, fw=700, fill=C.V, anchor='start')
    s.label(x, 96, '都缺一條進來的航線', fs=15, fill=C.INK3, anchor='start')
    s.label(x, 146, '4 個匯點', fs=16, fw=700, fill=C.T, anchor='start')
    s.label(x, 172, '都缺一條出去的航線', fs=15, fill=C.INK3, anchor='start')
    s.label(x, 230, '至少 max(3, 4) = 4 條', fs=16, fw=700, fill=C.R, anchor='start')
    return s


def match():
    """依序從源點做 DFS，找到沒走過的匯點就停止。"""
    s = Scene('從 A 出發走到 M、X，A 與 X 配對；從 B 出發只能到已走過的 M，沒有配對；從 C 出發走到 Z，C 與 Z 配對；剩下匯點 Y、W 沒走過')
    g = _dag(s)
    x = 548
    s.label(x, 40, '配對', fs=15, fill=C.MUTED, anchor='start')
    pair = [s.mono(x, 68 + 28 * k, '', fs=18, fw=700, anchor='start', fill=C.V) for k in range(2)]
    s.label(x, 144, '沒配對的源點 srcU', fs=15, fill=C.MUTED, anchor='start')
    su = s.mono(x, 172, '', fs=18, fw=700, anchor='start', fill=C.O)
    s.label(x, 220, '沒配對的匯點 sinkU', fs=15, fill=C.MUTED, anchor='start')
    tu = s.mono(x, 248, '', fs=18, fw=700, anchor='start', fill=C.O)
    s.step('自訂的縮點圖，紫色是源點，青色是匯點。依序從 A、B、C 做 DFS，只走沒走過的點，走過的標記由三次 DFS 共用。')
    done = 0
    say = {
        ('A', 'A'): '從 A 出發，標記 A 走過，它的鄰居是 M。',
        ('A', 'M'): '走到 M。M 不是匯點，它的鄰居依序是 X、Y，先看 X。',
        ('A', 'X'): '走到 X。X 是匯點，立刻停止，A 與 X 配成第 0 組。M 的另一個鄰居 Y 還沒檢查。',
        ('B', 'B'): '從 B 出發，唯一的鄰居 M 已經走過，不再往下走，找不到匯點，B 沒有配對。',
        ('C', 'C'): '從 C 出發，標記 C 走過，它的鄰居依序是 Z、W，先看 Z。',
        ('C', 'Z'): '走到 Z。Z 是匯點，立刻停止，C 與 Z 配成第 1 組。W 還沒檢查。',
    }
    for u, t, walk in WALKS:
        for k, v in enumerate(walk):
            g[v].style('on')
            if k:
                g.edge(walk[k - 1], v).style('on')
            if v == t:
                pair[done].set(text=f'第 {done} 組：{u} → {t}')
                done += 1
            if t is None:
                g.edge('B', 'M').style('bad')
                su.set(text=u)
                g[v].style('warm')
            s.step(say[u, v])
            if t is None:
                g.edge('B', 'M').style('idle')
    tu.set(text='、'.join(SNK))
    for v in SNK:
        g[v].style('warm')
    s.step('三次 DFS 都結束。走過的匯點都已經配對，所以沒走過的 Y 與 W 就是沒配對的匯點。')
    return s


def ring():
    """新增航線：配對串成大環，再接上沒配對的源點與匯點。"""
    s = Scene('新增 X 到 C、Z 到 A，兩組配對串成大環 A、M、X、C、Z；再新增 Y 到 B、W 到 A，共 4 條，八個點都能互相抵達')
    g = _dag(s)
    for a, b in (('A', 'M'), ('M', 'X'), ('C', 'Z')):
        g.edge(a, b).style('on')
    for v in ('A', 'M', 'X', 'C', 'Z'):
        g[v].style('on')
    for v in SRC + SNK:
        g[v].style('warm')
    new = {e: g.link(*e, style='warm', dash=None, head=10).hide() for e in ADD}
    x = 548
    s.label(x, 40, '新增的航線', fs=15, fill=C.MUTED, anchor='start')
    rows = [s.mono(x, 70 + 30 * k, '', fs=18, fw=700, anchor='start', fill=C.O) for k in range(4)]
    total = s.label(x, 204, '', fs=16, fw=700, fill=C.G, anchor='start')
    s.step('紫色是配好的兩組：A → M → X 與 C → Z。橙色是沒配對的源點 B 與匯點 Y、W。')
    say = [
        '第 0 組的匯點 X 連到第 1 組的源點 C，兩組就接在一起。',
        '最後一組的匯點 Z 連回第 0 組的源點 A，形成大環 A → M → X → C → Z → A，環上的點彼此都能互相抵達。',
        '沒配對的匯點 Y 連到沒配對的源點 B。大環經過 M 走得到 Y 與 B，B 也能經過 M 回到大環。',
        '源點用完了，多出的匯點 W 連到第 0 組的源點 A。大環經過 C 走得到 W，W 也能回到大環。',
    ]
    for k, e in enumerate(ADD):
        new[e].show()
        rows[k].set(text=f'{e[0]} → {e[1]}')
        if k == 2:
            for v in 'YB':
                g[v].style('on')
        if k == 3:
            g['W'].style('on')
            total.set(text=f'{len(ADD)} 條 = max(3, 4)')
        s.step(say[k])
    return s


def reach():
    """沒配對的源點與匯點為什麼都連得上大環：路線上最後一個走過的點，一定在某一組的路上。"""
    s = Scene('從沒配對的源點 B 走到沒走過的匯點 Y，路線上最後一個走過的點是 M。M 還有鄰居沒檢查就停止，所以它在第 0 組由源點 A 走到匯點 X 的路上')
    assert SRC == ['B'] and WALKS[0] == ('A', 'X', ['A', 'M', 'X']) and 'Y' in SNK
    p = {'A': (64, 130), 'M': (300, 130), 'X': (536, 130), 'B': (180, 44), 'Y': (420, 216)}
    for a, b, col, dash in (('A', 'M', C.V, None), ('M', 'X', C.V, None), ('B', 'M', C.O, '7 5'), ('M', 'Y', C.O, '7 5')):
        (x1, y1), (x2, y2) = p[a], p[b]
        k = 27 / ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        s.arrow(x1 + (x2 - x1) * k, y1 + (y2 - y1) * k, x2 - (x2 - x1) * k, y2 - (y2 - y1) * k, stroke=col, sw=2.8, head=10, dash=dash)
    for v, st in (('A', 'soft'), ('M', 'on'), ('X', 'soft'), ('B', 'warm'), ('Y', 'warm')):
        x, y = p[v]
        s.cell(x - 23, y - 23, 46, 46, v, st, 20, rx=23)
    s.label(64, 172, '某一組的源點', fs=15, fill=C.V, fw=600)
    s.label(536, 172, '同一組的匯點', fs=15, fill=C.V, fw=600)
    s.label(212, 34, '沒配對的源點', fs=15, fill=C.O, fw=600, anchor='start')
    s.label(452, 226, '沒走過的匯點', fs=15, fill=C.O, fw=600, anchor='start')
    s.label(330, 92, '最後一個走過的點', fs=15, fw=700, anchor='start')
    return s


def run():
    """範例：Kosaraju 找出兩個 SCC，配成一組，新增一條航線。"""
    s = Scene('範例第一次 DFS 的離開順序是 4、3、2、1。反向圖上由 1 出發得到 SCC 1、3、2，由 4 出發得到 SCC 4。源點與匯點各一個，新增 4 到 1 一條航線')
    pos = {1: (90, 82), 2: (220, 82), 3: (155, 172), 4: (155, 270)}
    zone = [s.zone([pos[v] for v in pos if COMP[v] == c], 36, fill=f, stroke=t, op=0) for c, (f, t) in enumerate(((C.VL, C.VM), (C.TL, C.TM)))]
    bend = {(1, 4): -46}
    g = s.graph(pos, EDGES, directed=True, r=20, fs=18, edge='ink', bend=bend)
    back = {(a, b): g.link(b, a, bend=-bend.get((a, b), 0), style='warm', dash=None).hide() for a, b in EDGES}
    new = g.link(REP[1], REP[0], bend=130, style='warm', dash=None, head=10).hide()
    x = 330
    s.label(x, 30, '離開順序 order', fs=15, fill=C.MUTED, anchor='start')
    order = s.cells(x, 46, [''] * N, size=44, gap=8, style='idle', fs=18)
    s.label(x, 128, 'SCC 與代表城市', fs=15, fill=C.MUTED, anchor='start')
    groups = [s.label(x, 158 + 32 * c, '', fs=17, fw=600, fill=col, anchor='start') for c, col in enumerate((C.V, C.T))]
    out = s.label(x, 252, '', fs=17, fw=700, fill=C.O, anchor='start')
    s.step('範例的 4 座城市與 5 條航線。先用 Kosaraju 演算法找出所有 SCC，它會做兩次 DFS。')
    for a, b in ((1, 2), (2, 3), (3, 4)):
        g.edge(a, b).style('on')
    for c, v in zip(order, FINISH):
        c.text(v)
        c.style('soft')
    s.step('第一次 DFS 從 1 出發，走 1 → 2 → 3 → 4。所有鄰居都處理完才離開，所以 4 最先離開，再來是 3、2、1。')
    for a, b in EDGES:
        g.edge(a, b).hide()
        back[a, b].show()
        back[a, b].style('idle')
    for v in (1, 3, 2):
        g[v].style('on')
        order[FINISH.index(v)].style('on')
    back[3, 1].style('on')
    back[2, 3].style('on')
    zone[0].show()
    groups[0].set(text='SCC 0：1、3、2，代表 1')
    s.step('把航線反向，依離開時間由晚到早處理。從最晚離開的 1 出發，走到 3 與 2，這三座城市就是一個 SCC。')
    for v in (1, 3, 2):
        g[v].style('soft')
        order[FINISH.index(v)].style('soft')
    back[3, 1].style('idle')
    back[2, 3].style('idle')
    g[4].style('tealfill')
    order[0].style('tealfill')
    zone[1].show()
    groups[1].set(text='SCC 1：4，代表 4')
    s.step('2、3 已經分配，跳過。從 4 出發，反向的航線都通往已分配的城市，所以 4 自成一個 SCC。')
    g[4].style('teal')
    order[0].style('soft')
    for a, b in EDGES:
        back[a, b].hide()
        g.edge(a, b).show()
        g.edge(a, b).style('ink' if COMP[a] != COMP[b] else 'idle')
    groups[0].set(text='SCC 0：1、3、2，是源點')
    groups[1].set(text='SCC 1：4，是匯點')
    s.step('換回原本的方向，只看兩端屬於不同 SCC 的 1 → 4 與 3 → 4。SCC 0 沒有航線進來，SCC 1 沒有航線出去。')
    new.show()
    out.set(text='新增 1 條：4 → 1')
    s.step('從源點走到匯點，配成唯一的一組，匯點直接連回自己的源點。用代表城市輸出 4 1，範例輸出的 4 2 也是合法答案。')
    return s
