"""1707 Graph Girth：每個點各當一次起點做 BFS，用不在 BFS 樹上的邊算出最短的環。"""
import math
from collections import deque

from viz import C, Scene

N = 5
EDGES_IN = [(1, 2), (1, 3), (2, 4), (2, 5), (3, 4), (4, 5)]
OUT = 3
INF = float('inf')


def _adj(n, edges):
    adj = {v: [] for v in range(1, n + 1)}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def _solve(n, edges, prune=True):
    """與 AC 程式相同。log 是每個起點的 (s, 事件)，事件是 (u, dist[u], [(鄰居, 種類, 算出的值), …], 取出後的 queue)，提早結束時第三項是 None。"""
    adj, ans, log = _adj(n, edges), INF, []
    for s in range(1, n + 1):
        dist, par, q, ev = {s: 0}, {s: 0}, deque([s]), []
        while q:
            u = q.popleft()
            if prune and 2 * dist[u] >= ans:
                ev.append((u, dist[u], None, list(q)))
                break
            acts = []
            for v in adj[u]:
                if v not in dist:
                    dist[v], par[v] = dist[u] + 1, u
                    q.append(v)
                    acts.append((v, 'tree', None))
                elif v != par[u]:
                    ans = min(ans, dist[u] + dist[v] + 1)
                    acts.append((v, 'extra', dist[u] + dist[v] + 1))
                else:
                    acts.append((v, 'par', None))
            ev.append((u, dist[u], acts, list(q)))
        log.append((s, ev, dist, par))
    return ans, log


def _girth(n, edges):
    """暴力：逐一拿掉每條邊，看兩端還要走幾條邊才會相遇。"""
    best = INF
    for k, (a, b) in enumerate(edges):
        adj, d, q = _adj(n, edges[:k] + edges[k + 1:]), {a: 0}, deque([a])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in d:
                    d[v] = d[u] + 1
                    q.append(v)
        best = min(best, d.get(b, INF) + 1)
    return best


ANS, LOG = _solve(N, EDGES_IN)
assert ANS == OUT == _girth(N, EDGES_IN) == _solve(N, EDGES_IN, False)[0]


def _least(ev):
    """這次 BFS 算出的最小值。"""
    return min(val for _, _, acts, _ in ev if acts for _, _, val in acts if val is not None)


LEAST = {s: _least(ev) for s, ev, *_ in LOG}
assert LEAST == {1: 4, 2: 3, 3: 4, 4: 3, 5: 3}


def _lane(s, p, q, off, color, r=20, **kw):
    """由 p 走到 q 的箭頭，往行進方向的右側偏移 off，去程與回程才不會疊在一起。"""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    a, b = r + 3, L - r - 4
    f = lambda t: (p[0] + dx * t - dy * off, p[1] + dy * t + dx * off)
    return s.arrow(*f(a), *f(b), stroke=color, sw=3, head=8, op=1, **kw)


def closed():
    """封閉路線不一定是環：去掉來回重複的一段之後才是環。"""
    n, edges = 7, [(1, 2), (2, 3), (3, 4), (3, 5), (4, 6), (5, 7), (6, 7)]
    dist, par = _solve(n, edges, False)[1][0][2:]
    assert (dist[6], dist[7]) == (4, 4) and par[7] != 6 and par[6] != 7
    down, up = [6], [7]
    for way in (down, up):
        while way[-1] != 1:
            way.append(par[way[-1]])
    down.reverse()
    share = [v for v in down if v in up]
    ring = down[len(share) - 1:] + up[:up.index(share[-1])]
    value = dist[6] + dist[7] + 1
    assert share == [1, 2, 3] and ring == [3, 4, 6, 7, 5] and _girth(n, edges) == len(ring) == value - 2 * (len(share) - 1) == 5
    s = Scene('自訂的 BFS 樹，根是 s，不在樹上的邊 u-v 兩端的 dist 都是 4。從 s 走到 u、經過 u-v、再從 v 走回 s 的路線長度是 9，其中 s 到 w 的 2 條邊來回各走一次；拿掉這 4 條之後，剩下長度 5 的環')
    X, dx, dy = 118, 62, 72
    pos = {1: (X, 24), 2: (X, 24 + dy), 3: (X, 24 + 2 * dy), 4: (X - dx, 24 + 3 * dy), 5: (X + dx, 24 + 3 * dy), 6: (X - dx, 24 + 4 * dy), 7: (X + dx, 24 + 4 * dy)}
    g = s.graph(pos, edges[:-1], r=20, fs=18, names={1: 's', 2: '', 3: 'w', 4: '', 5: '', 6: 'u', 7: 'v'}, edge='ink')
    extra = g.link(6, 7, 0, 'warm', directed=False)
    tag = {v: g.tag(v, dist[v], 'left' if v in (4, 6) else 'right', fs=17, color=C.MUTED) for v in pos}
    go = [_lane(s, pos[a], pos[b], -8 if b in share else 0, C.V).hide() for a, b in zip(down, down[1:])]
    cross = _lane(s, pos[6], pos[7], 0, C.O).hide()
    back = [_lane(s, pos[a], pos[b], -8 if a in share else 0, C.T).hide() for a, b in zip(up, up[1:])]
    x1, x2, x3, y0, h = 286, 486, 520, 52, 38
    rows = [('從 s 走到 u', dist[6], 'dist[u]', C.V), ('經過 u-v', 1, '不在樹上', C.O), ('從 v 走回 s', dist[7], 'dist[v]', C.T), ('整條路線', value, '', C.INK),
            ('重複的 s 到 w', f'- {2 * (len(share) - 1)}', '2 條，來回各一次', C.R), ('剩下的環', len(ring), '', C.G)]
    line = []
    for k, (a, b, c, color) in enumerate(rows):
        y = y0 + k * h + (12 if k > 2 else 0) + (12 if k > 4 else 0)
        line.append([s.label(x1, y, a, fs=17, fill=C.FAINT, fw=600, anchor='start', op=1 if k < 4 else 0), s.mono(x2, y, b, fs=19, fill=color, fw=700, anchor='end', op=0),
                     s.label(x3, y, c, fs=15, fill=C.MUTED, anchor='start', mono=c.isascii(), op=0)])
    bar = [s.line(x1, y0 + 2.5 * h + 6, x2 + 4, y0 + 2.5 * h + 6, stroke=C.LINE2, sw=1.6), s.line(x1, y0 + 4.5 * h + 18, x2 + 4, y0 + 4.5 * h + 18, stroke=C.LINE2, sw=1.6, op=0)]

    def note(k):
        line[k][0].set(fill=rows[k][3])
        for t in line[k]:
            t.show()

    s.step('自訂的 BFS 樹，根是起點 s，深色是樹邊，點旁的數字是 `dist`。橙色虛線 u-v 不在樹上。右側要算的是從 s 走到 u、經過 u-v、再走回 s 的長度。')
    for a in go:
        a.show()
        s.phase(300)
    note(0)
    s.step('從 s 沿著樹走到 u，走法標成紫色，經過 4 條邊，也就是 `dist[u]`。')
    extra.hide()
    cross.show()
    note(1)
    s.phase(500)
    for a in back:
        a.show()
        s.phase(300)
    note(2)
    note(3)
    s.step('經過 u-v 走到 v，再沿著樹走回 s，回程標成青色，經過 4 條邊。整條路線的長度是 4 + 1 + 4 = 9。')
    for a in go[:2] + back[-2:]:
        a.set(stroke=C.R)
    note(4)
    s.step('s 到 w 的 2 條邊，去程往下走一次，回程往上走一次，標成紅色。這一段重複了，所以整條路線不是環。')
    for a in go[:2] + back[-2:]:
        a.hide()
    for v in (1, 2):
        g[v].style('dim')
        tag[v].set(fill=C.FAINT)
    for e in ((1, 2), (2, 3)):
        g.edge(*e).style('dim')
    for a in go[2:] + [cross] + back[:-2]:
        a.set(stroke=C.G)
    for v in ring:
        g[v].style('ok')
    bar[1].show()
    note(5)
    s.step('拿掉重複的 2 × 2 = 4 條，剩下的路線從 w 出發，經過 u、v 再回到 w，沒有重複的點，是長度 9 - 4 = 5 的環。')
    return s


def exact():
    """以最短環上的一點當起點，算出的值不會超過環的長度。"""
    g0 = 7
    edges = [(k, k % g0 + 1) for k in range(1, g0 + 1)]
    ans, log = _solve(g0, edges, False)
    _, ev, dist, _ = log[0]
    u, v = next((u, w) for u, _, acts, _ in ev for w, kind, _ in acts if kind == 'extra')
    assert {u, v} == {4, 5} and (dist[4], dist[5]) == (3, 3) and ans == _girth(g0, edges) == g0
    s = Scene('長度 7 的最短環，起點 s 在環上。邊 u-v 不在 BFS 樹上，其餘 6 條邊分成 s 到 u 的 3 條與 s 到 v 的 3 條，所以 dist[u] + dist[v] + 1 不超過 7')
    cx, cy, R = 150, 134, 108
    pos = {k: (cx - R * math.sin(math.tau * (k - 1) / g0), cy - R * math.cos(math.tau * (k - 1) / g0)) for k in range(1, g0 + 1)}
    g = s.graph(pos, [e for e in edges if set(e) != {4, 5}], r=20, fs=18, names={1: 's', 4: 'u', 5: 'v', 2: '', 3: '', 6: '', 7: ''})
    left, right = [(1, 2), (2, 3), (3, 4)], [(7, 1), (6, 7), (5, 6)]
    for e in left:
        g.edge(*e).style('on')
    for e in right:
        g.edge(*e).style('teal')
    g.link(4, 5, 0, 'warm', directed=False)
    g[1].style('on')
    s.label(cx, pos[4][1] + 34, '不在樹上', fs=15, fill=C.O, fw=600)
    x1, x2, x3 = 312, 474, 496
    rows = [('左側，s 到 u', len(left), 'dist[u] ≤ 3', C.V), ('右側，s 到 v', len(right), 'dist[v] ≤ 3', C.T), ('邊 u-v', 1, '', C.O), ('整個環 g', g0, '', C.INK)]
    for k, (a, b, c, color) in enumerate(rows):
        y = 44 + k * 38 + (12 if k == 3 else 0)
        s.label(x1, y, a, fs=17, fill=color, fw=600, anchor='start')
        s.mono(x2, y, b, fs=19, fill=color, fw=700, anchor='end')
        s.mono(x3, y, c, fs=16, fill=color, anchor='start', fw=600)
    s.line(x1, 44 + 2.5 * 38 + 6, x2 + 4, 44 + 2.5 * 38 + 6, stroke=C.LINE2, sw=1.6)
    s.mono(x1, 226, 'dist[u] + dist[v] + 1 ≤ 7 = g', fs=17, fw=700, fill=C.G, anchor='start')
    return s


def prune():
    """從 u 算出的值至少是 2 * dist[u]。"""
    s = Scene('u 的 dist 是 4。相鄰的 v 不可能在第 2 層，可能在第 3、4、5 層，算出的值依序是 8、9、10，最小是 2 × 4 = 8')
    d, x0, ux, vx, h = 4, 20, 176, 296, 62
    y = lambda k: 28 + (k - 2) * h
    for k in range(2, 6):
        s.rect(x0, y(k) - 26, 330, 52, fill=C.PAPER2, stroke='none', sw=0, rx=10)
        s.label(x0 + 14, y(k), f'第 {k} 層', fs=15, fill=C.MUTED, anchor='start')
    pos = {'u': (ux, y(d)), 2: (vx, y(2)), 3: (vx, y(3)), 4: (vx, y(4)), 5: (vx, y(5))}
    g = s.graph(pos, [('u', k) for k in (3, 4, 5)], r=19, fs=17, names={k: 'v' for k in range(2, 6)}, edge='ink')
    bad = g.link('u', 2, 0, 'bad', directed=False)
    s.mark(*bad.at(0.56), False, r=10)
    g['u'].style('on')
    g[2].style('dim')
    g[3].style('ok')
    g.edge('u', 3).style('ok')
    x = 374
    s.label(x, y(2) - 11, 'v 如果在第 2 層，再走一步就到 u，', fs=15, fill=C.R, anchor='start')
    s.label(x, y(2) + 11, 'u 會在第 3 層，不會在第 4 層', fs=15, fill=C.R, anchor='start')
    vals = [d + k + 1 for k in (3, 4, 5)]
    assert vals == [8, 9, 10] and min(vals) == 2 * d
    for k, val in zip((3, 4, 5), vals):
        s.mono(x, y(k), f'{d} + {k} + 1 = {val}', fs=18, fw=700, fill=C.G if k == 3 else C.INK3, anchor='start')
    s.label(x + 162, y(3), f'最小，等於 2 × {d}', fs=15, fill=C.G, fw=600, anchor='start')
    return s


POS = {2: (152, 46), 1: (48, 142), 4: (152, 142), 5: (256, 142), 3: (100, 238)}


def run():
    """範例推演：起點 1 與 2 逐步進行，其餘三個起點合成一步。"""
    s = Scene('範例依序以五個點當起點做 BFS。起點 1 算出 4，起點 2 算出 4 與 3，起點 3、4、5 的最小值是 4、3、3，圍長是 3，對應環 2-4-5')
    ring = s.zone([POS[v] for v in (2, 4, 5)], 34, fill=C.GL, stroke=C.GM, op=0)
    g = s.graph(POS, EDGES_IN, r=21, fs=19)
    for e in EDGES_IN:
        g.edge(*e).path.set(dash='none')
    tag = {v: g.tag(v, '', side, fs=18, color=C.V) for v, side in ((2, 'up'), (1, 'left'), (5, 'right'), (3, 'down'))}
    tag[4] = s.mono(POS[4][0] + 22, POS[4][1] + 30, '', fs=18, fill=C.V, fw=600)
    s.mono(74, 318, 'queue', fs=15, fill=C.MUTED, anchor='end')
    q = s.queue(84, 294, 4, w=40, h=34, fs=17)
    x0 = 424
    s.label(x0 - 12, 32, '起點 s', fs=15, fill=C.MUTED, anchor='end')
    s.label(x0 - 12, 80, '最小值', fs=15, fill=C.MUTED, anchor='end')
    head = {v: s.cell(x0 + (v - 1) * 50, 12, 44, 40, v, 'plain', 18) for v in range(1, N + 1)}
    least = {v: s.cell(x0 + (v - 1) * 50, 60, 44, 40, '', 'plain', 18) for v in range(1, N + 1)}
    s.label(x0 - 12, 142, '目前最小', fs=15, fill=C.MUTED, anchor='end')
    best = s.cell(x0, 122, 94, 40, 'INT_MAX', 'plain', 17)
    s.mono(x0 + 106, 142, 'ans', fs=16, fill=C.MUTED, anchor='start')
    eq1 = s.mono(352, 204, '', fs=17, fill=C.O, anchor='start', fw=600)
    eq2 = s.mono(352, 234, '', fs=17, fill=C.O, anchor='start', fw=700)
    state = {'ans': INF, 'dist': {}, 'par': {}}

    def paint(now=None):
        """依照目前的 dist 與 par 還原顏色：樹邊是深色，走過的點是淺紫色。"""
        d, p = state['dist'], state['par']
        for v in POS:
            g[v].style('on' if v == now else 'pale' if v in d else 'plain')
            tag[v].set(text=d.get(v, ''), fill=C.V)
        for a, b in EDGES_IN:
            g.edge(a, b).style('ink' if p.get(a) == b or p.get(b) == a else 'idle')
            g.edge(a, b).path.set(dash='none')
        eq1.set(text='', fill=C.O)
        eq2.set(text='', fill=C.O)
        best.style('plain')

    def begin(st):
        state['dist'], state['par'] = {st: 0}, {st: 0}
        while len(q):
            q.pop()
        for v in head:
            head[v].style('on' if v == st else 'pale' if v < st else 'plain')
        q.push(st)
        paint()

    def take(st, k):
        """取出這次 BFS 的第 k 個點，回傳它的事件。"""
        u, d, acts, rest = LOG[st - 1][1][k]
        assert q.values()[0] == u and state['dist'][u] == d
        q[0].style('on')
        s.phase(420)
        q.pop()
        paint(u)
        return u, d, acts, rest

    def walk(u, acts):
        """走到還沒走過的鄰居。"""
        for v, kind, _ in acts:
            if kind == 'tree':
                state['dist'][v], state['par'][v] = state['dist'][u] + 1, u
        paint(u)
        for v, kind, _ in acts:
            if kind == 'tree':
                g.edge(u, v).style('on')
                q.push(v)

    def value(st, u, v, val):
        """標出不在樹上的邊 u-v，以及從起點走到兩端的樹邊。"""
        paint(u)
        d, p = state['dist'], state['par']
        for x in (u, v):
            while p[x]:
                g.edge(x, p[x]).style('on')
                x = p[x]
        g.edge(u, v).style('warm')
        g.edge(u, v).path.set(dash='7 5')
        eq1.set(text=f'dist[{u}] + dist[{v}] + 1')
        eq2.set(text=f'= {d[u]} + {d[v]} + 1 = {val}')
        assert val == d[u] + d[v] + 1
        s.phase(700)
        better = val < state['ans']
        if better:
            state['ans'] = val
            best.text(val).style('warm')
        old = least[st].t.text
        if old == '' or int(old) > val:
            least[st].text(val).style('warm')

    def stop(st, k):
        u, d, acts, rest = take(st, k)
        assert acts is None and 2 * d >= state['ans'] and q.values() == rest
        eq1.set(text=f'2 * dist[{u}] = {2 * d}', fill=C.R)
        eq2.set(text=f'{2 * d} ≥ ans = {state["ans"]}，結束', fill=C.R)
        for i in range(len(q)):
            q[i].style('dim')
        least[st].style('plain')

    s.step('範例的圖。依序以每個點當起點 s 做 BFS，`ans` 是目前算出的最小值，一開始是 `INT_MAX`，代表還沒算出任何值。')
    begin(1)
    s.phase(600)
    u, d, acts, _ = take(1, 0)
    walk(u, acts)
    s.step('起點 1：點旁的數字是 `dist`，1 自己是 0。取出 1，走到 2 與 3，`dist` 都是 1，紫色的邊成為樹邊。')
    u, d, acts, _ = take(1, 1)
    walk(u, acts)
    assert u == 2 and [a[0] for a in acts] == [1, 4, 5] and acts[0][1] == 'par'
    s.step('取出 2。鄰居 1 就是 `par[2]`，略過；4 與 5 還沒走過，`dist` 都是 1 + 1 = 2。')
    u, d, acts, _ = take(1, 2)
    assert u == 3 and acts == [(1, 'par', None), (4, 'extra', 4)]
    value(1, 3, 4, 4)
    s.step('取出 3。鄰居 4 已經走過，而且不是 `par[3]`，所以邊 3-4 不在樹上，算出 1 + 2 + 1 = 4，`ans` 變成 4。')
    stop(1, 3)
    s.step('取出 4，它的 `dist` 是 2。2 × 2 = 4 不小於 `ans`，之後不可能算出更小的值，起點 1 的 BFS 提早結束。')
    assert len(LOG[0][1]) == 4

    begin(2)
    s.phase(600)
    u, d, acts, _ = take(2, 0)
    walk(u, acts)
    s.step('起點 2：`dist` 全部重設。取出 2，走到 1、4、5，`dist` 都是 1。')
    u, d, acts, _ = take(2, 1)
    walk(u, acts)
    assert u == 1 and acts == [(2, 'par', None), (3, 'tree', None)]
    s.step('取出 1。鄰居 2 就是 `par[1]`，略過；3 還沒走過，`dist` 是 1 + 1 = 2。')
    u, d, acts, _ = take(2, 2)
    assert u == 4 and acts == [(2, 'par', None), (3, 'extra', 4), (5, 'extra', 3)]
    value(2, 4, 3, 4)
    s.step('取出 4，先檢查鄰居 3：它已經走過，而且不是 `par[4]`，算出 1 + 2 + 1 = 4，對應環 2-1-3-4，沒有比 `ans` 小。')
    least[2].style('plain')
    value(2, 4, 5, 3)
    s.step('接著檢查鄰居 5：它已經走過，也不是 `par[4]`，算出 1 + 1 + 1 = 3，對應環 2-4-5，`ans` 變成 3。')
    least[2].style('plain')
    u, d, acts, _ = take(2, 3)
    assert u == 5 and acts == [(2, 'par', None), (4, 'extra', 3)]
    value(2, 5, 4, 3)
    s.step('取出 5。鄰居 4 已經走過，同一條邊 4-5 從另一端再檢查一次，同樣算出 3，`ans` 不變。')
    stop(2, 4)
    s.step('取出 3，它的 `dist` 是 2。2 × 2 = 4 不小於 `ans` 的 3，起點 2 的 BFS 提早結束。')
    assert len(LOG[1][1]) == 5 and state['ans'] == 3

    while len(q):
        q.pop()
    state['dist'], state['par'] = {}, {}
    paint()
    for v in (3, 4, 5):
        least[v].text(LEAST[v]).style('plain')
        head[v].style('pale')
    head[2].style('pale')
    ring.show()
    for v in (2, 4, 5):
        g[v].style('ok')
    for e in ((2, 4), (2, 5), (4, 5)):
        g.edge(*e).style('ok')
    best.style('okfill')
    assert min(LEAST.values()) == OUT
    s.step('起點 3、4、5 的做法相同，算出的最小值依序是 4、3、3，`ans` 仍然是 3。輸出 3，就是綠色的環 2-4-5。')
    return s
