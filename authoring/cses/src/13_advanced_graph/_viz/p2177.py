"""2177 Strongly Connected Edges：樹邊往下、回邊往上。沒有橋時，每個點都能沿著箭頭走回根。"""
from itertools import product

from viz import C, Scene, hull

N = 3
EDGES_IN = [(1, 2), (1, 3), (2, 3)]
OUT = {(1, 2), (2, 3), (3, 1)}


def _solve(n, edges):
    """與 AC 程式相同。回傳每條邊的方向 way、tin、low、橋的清單，以及逐步的事件 log。"""
    adj = {v: [] for v in range(1, n + 1)}
    for i, (a, b) in enumerate(edges):
        adj[a].append((b, i))
        adj[b].append((a, i))
    way, tin, low, bridge, log = {}, {}, {}, [], []

    def dfs(u):
        tin[u] = low[u] = len(tin) + 1
        log.append(('walk', u, None, None, low[u]))
        for v, i in adj[u]:
            if i in way:
                log.append(('skip', u, v, i, low[u]))
                continue
            way[i] = (u, v)
            if v not in tin:
                log.append(('tree', u, v, i, low[u]))
                dfs(v)
                low[u] = min(low[u], low[v])
                if low[v] > tin[u]:
                    bridge.append((u, v))
                log.append(('leave', u, v, i, low[u]))
            else:
                low[u] = min(low[u], tin[v])
                log.append(('back', u, v, i, low[u]))

    dfs(1)
    return way, tin, low, bridge, log


def _strong(n, arrows):
    """暴力檢查：每個點都能沿著箭頭抵達所有的點。"""
    for s in range(1, n + 1):
        seen, st = {s}, [s]
        while st:
            u = st.pop()
            for a, b in arrows:
                if a == u and b not in seen:
                    seen.add(b)
                    st.append(b)
        if len(seen) < n:
            return False
    return True


WAY, TIN, LOW, BRIDGE, LOG = _solve(N, EDGES_IN)
assert set(WAY.values()) == OUT and _strong(N, WAY.values()) and not BRIDGE and len(TIN) == N

# 自訂的圖：點的編號恰好是走到的順序，樹邊與回邊合起來沒有橋
TREE = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (4, 7)]
UP = [(3, 1), (6, 4), (7, 2)]
_way, _tin, _, _bridge, _ = _solve(7, TREE + UP)
assert [_way[i] for i in sorted(_way)] == TREE + UP and all(v == t for v, t in _tin.items()) and not _bridge and _strong(7, TREE + UP)


def _below(tree, v):
    """v 的子樹。"""
    out = [v]
    for u in out:
        out += [b for a, b in tree if a == u]
    return sorted(out)


def _key(s, x, y, color, text, dash=None, sw=3):
    """圖例：一小段箭頭與說明。"""
    s.arrow(x, y, x + 30, y, stroke=color, sw=sw, head=8, dash=dash)
    s.label(x + 42, y, text, fs=15, fill=C.INK3, anchor='start')


def bridge():
    """無解的兩種情況：有橋、不連通。"""
    left, right = [(1, 2), (1, 3), (2, 3)], [(4, 5), (4, 6), (5, 6)]
    edges = left + right + [(3, 4)]
    assert _solve(6, edges)[3] == [(3, 4)]
    assert not any(_strong(6, [e if x else e[::-1] for e, x in zip(edges, pick)]) for pick in product((0, 1), repeat=len(edges)))
    s = Scene('左圖的左右兩塊只靠一條橋相連，橋定成由左往右之後，右邊的點走不回左邊。右圖的兩塊之間沒有邊，任何定向都無法互相抵達')
    for ox, linked in ((0, True), (384, False)):
        pos = {1: (ox + 34, 72), 2: (ox + 34, 168), 3: (ox + 106, 120), 4: (ox + 214, 120), 5: (ox + 286, 72), 6: (ox + 286, 168)}
        s.zone([pos[v] for v in (1, 2, 3)], 32)
        s.zone([pos[v] for v in (4, 5, 6)], 32, fill=C.OL, stroke=C.OM)
        g = s.graph(pos, left + right, r=17, fs=16, names=dict.fromkeys(pos, ''), edge='ink')
        s.label(ox + 160, 12, '有橋' if linked else '不連通', fs=17, fw=700)
        if linked:
            g.link(3, 4, 0, 'warm', dash=None)
            s.label(ox + 160, 98, '橋', fs=16, fill=C.O, fw=700)
        for x1, x2, y in ((206, 114, 172),) if linked else ((116, 204, 160), (206, 114, 184)):     # 走不通的方向
            s.arrow(ox + x1, y, ox + x2, y, stroke=C.FAINT, sw=2, head=8, dash='6 5')
            s.mark(ox + 160, y, False, r=8)
        s.label(ox + 160, 232, '從右邊沒有別的邊可以走回左邊' if linked else '兩塊之間沒有任何邊', fs=16, fill=C.R, fw=600)
    return s


CPOS = {**{v: (96, 24 + 62 * (v - 1)) for v in range(1, 7)}, 7: (196, 24 + 62 * 4)}
CBEND = {(3, 1): 62, (6, 4): 62, (7, 2): -52}


def climb():
    """每個點都能走回根：子樹裡一定有回邊通往更上方。"""
    # 停留的點與每一次往上的走法，全部由圖算出
    stops, hops = [max(TREE, key=lambda e: CPOS[e[1]][1])[1]], []
    while stops[-1] != 1:
        v = stops[-1]
        inside = _below(TREE, v)
        ways = [(x, w) for x, w in UP if x in inside and w not in inside]
        assert len(ways) == 1 and all(w < v for _, w in ways)      # 編號就是 tin
        x, w = ways[0]
        down = [x]
        while down[-1] != v:
            down.append(next(a for a, b in TREE if b == down[-1]))
        hops.append((v, inside, down[::-1], (x, w)))
        stops.append(w)
    assert stops == [6, 4, 2, 1] and [h[2] for h in hops] == [[6], [4, 7], [2, 3]]

    s = Scene('自訂的 DFS 樹，點 1 到 7 依走到的順序編號。從最深的 6 出發：沿回邊到 4；從 4 往下到 7，沿回邊到 2；從 2 往下到 3，沿回邊到根 1')
    zone = s.zone([CPOS[6]], 40, op=0)
    g = s.graph(CPOS, TREE, directed=True, r=19, fs=18, edge='ink')
    back = {e: g.link(*e, CBEND[e], 'on') for e in UP}
    x0 = 300
    s.label(x0, 18, '停留的點', fs=16, fill=C.MUTED, anchor='start')
    seat = [s.cell(x0 + 76 * k, 38, 46, 42, v, 'on', 19) for k, v in enumerate(stops)]
    more = [s.mono(x0 + 76 * k + 61, 59, '>', fs=20, fill=C.G, fw=700) for k in range(len(stops) - 1)]
    note = s.label(x0, 108, 'tin 每次都變小', fs=16, fill=C.G, fw=700, anchor='start', op=0)
    for c in seat + more:
        c.hide()
    _key(s, x0, 186, C.INK3, '樹邊，由父節點往下', sw=2)
    _key(s, x0, 216, C.V, '回邊，由子孫往上', '6 5')
    s.rect(x0, 239, 30, 16, fill=C.TL, stroke=C.TM, sw=1.8, rx=5)
    s.label(x0 + 42, 247, '停留的點的子樹', fs=15, fill=C.INK3, anchor='start')
    _key(s, x0, 278, C.O, '離開子樹的回邊', '6 5')
    _key(s, x0, 308, C.G, '走過的路線')
    g[6].style('on')
    seat[0].show()
    s.step('自訂的 DFS 樹，點的編號就是走到的順序 `tin`。目標是從最深的 6 沿著箭頭走回根 1。紫色是目前的位置，右側記錄起點，以及每次沿回邊抵達的點。')

    see = {
        6: '6 的子樹只有 6 自己。5-6 不是橋，所以一定還有另一條邊離開青色範圍，也就是橙色的回邊 6 → 4。',
        4: '4 的子樹是 4、5、6、7。3-4 不是橋，所以還有另一條邊離開青色範圍，這次是從 7 出發的回邊 7 → 2。',
        2: '2 的子樹是 2 到 7。1-2 不是橋，所以還有另一條邊離開青色範圍，這次是從 3 出發的回邊 3 → 1。',
    }
    walk = {
        4: '橙色的回邊從 7 出發，所以先沿著樹邊由 4 往下走到 7。',
        2: '橙色的回邊從 3 出發，所以先沿著樹邊由 2 往下走到 3。',
    }
    jump = {
        6: '沿著 6 → 4 往上走到 4。4 比 6 更早走到，`tin` 由 6 變小成 4。',
        4: '沿著 7 → 2 往上走到 2。雖然中間往下走過一次，和原本停留的 4 相比，還是走到了更上方的 2。',
        2: '沿著 3 → 1 往上走到 1，抵達根。',
    }
    for k, (v, inside, down, exit_) in enumerate(hops):
        zone.set(d=hull([CPOS[u] for u in inside], 40)).show()
        back[exit_].style('warm')
        s.step(see[v])
        cur = v
        for a, b in zip(down, down[1:]):
            g[a].style('ok')
            g.edge(a, b).style('ok')
            g[b].style('on')
            cur = b
            seat[k].style('ok')
            s.step(walk[v])
        g[cur].style('ok')
        back[exit_].style('ok')
        zone.hide()
        g[exit_[1]].style('on')
        seat[k].style('ok')
        seat[k + 1].show()
        more[k].show()
        s.step(jump[v])
    g[1].style('okfill')
    seat[-1].style('okfill')
    note.show()
    route = [v for _, _, down, _ in hops for v in down] + [1]
    assert route == [6, 4, 7, 2, 3, 1] and all(e in TREE + UP for e in zip(route, route[1:]))
    s.step('停留的點依序是 6、4、2、1，`tin` 每次都變小。還沒到根就一定能再往上，所以最後一定停在根。')
    return s


def low():
    """low[v] 與 tin[u] 的三種大小關係。"""
    s = Scene('樹邊 u-v 的三種情況，tin[u] 都是 2。v 的子樹中的回邊最高到 u 的上方時 low[v] 是 1，到 u 時是 2，都不是橋；只到 v 自己時是 3，u-v 是橋')
    chain = [(1, 2), (2, 3), (3, 4), (4, 5)]
    heads = {1: '回邊到 u 的上方', 2: '回邊恰好到 u', 3: '回邊到不了 u'}
    for k, top in enumerate((1, 2, 3)):
        _, tin, lo, br, _ = _solve(5, chain + [(5, top)])
        cut = (2, 3) in br
        assert lo[3] == top and tin[2] == 2 and cut == (lo[3] > tin[2]) == (top == 3)
        x = 96 + 244 * k
        pos = {v: (x, 58 + 58 * (v - 1)) for v in range(1, 6)}
        s.label(x + 6, 10, heads[top], fs=17, fw=700)
        s.zone([pos[v] for v in (3, 4, 5)], 34)
        g = s.graph(pos, chain, r=17, fs=17, names={1: '', 2: 'u', 3: 'v', 4: '', 5: ''}, edge='ink')
        g.edge(2, 3).style('bad' if cut else 'ok')
        g.link(5, top, {1: 104, 2: 84, 3: 52}[top], 'on')
        for v in pos:
            s.mono(x + 46, pos[v][1], tin[v], fs=15, fill=C.MUTED, anchor='start')
        y = 348
        s.mono(x + 6, y, f'low[v] = {lo[3]}', fs=17, fw=600, fill=C.V)
        s.mono(x + 6, y + 28, f'tin[u] = {tin[2]}', fs=17, fw=600, fill=C.INK3)
        s.mark(x - 38, y + 62, not cut, r=9)
        s.label(x - 22, y + 62, 'u-v 是橋' if cut else 'u-v 不是橋', fs=17, fw=700, fill=C.R if cut else C.G, anchor='start')
    return s


POS = {1: (92, 26), 2: (92, 126), 3: (92, 226)}


def run():
    """範例推演：每條邊第一次檢查到的時候定向。"""
    s = Scene('範例的三個點從 1 開始 DFS，依序走到 2 與 3，邊依序定成 1 到 2、2 到 3、3 到 1，三個點的 low 都是 1，沒有橋')
    bend = {1: 92}
    g = s.graph(POS, [e for i, e in enumerate(EDGES_IN) if i != 1], r=22, fs=19)
    plain = {1: g.link(3, 1, bend[1], 'idle', dash=None, directed=False)}
    plain.update({i: g.edge(*EDGES_IN[i]) for i in (0, 2)})
    kind = {i: 'back' if any(e[0] == 'back' and e[3] == i for e in LOG) else 'tree' for i in WAY}
    arrow = {i: g.link(*WAY[i], bend.get(i, 0), 'on' if kind[i] == 'back' else 'ink', dash='6 5' if kind[i] == 'back' else None) for i in WAY}
    for e in arrow.values():
        e.hide()
    t = s.table(190, 14, [['', ''] for _ in range(N)], w=60, h=40, gap=6, rows=[f'點 {v}' for v in range(1, N + 1)], cols=['tin', 'low'], style='plain', fs=18)
    x = 440
    way = s.table(x, 14, [[f'{a}-{b}', ''] for a, b in EDGES_IN], w=92, h=40, gap=6, rows=[f'邊 {i}' for i in range(N)], cols=['兩端', '方向'], style='plain', fs=17)
    now = s.label(190, 206, '', fs=17, fw=700, anchor='start')
    s.step('範例的圖，點 1 畫在最上方。右側記錄每個點的 `tin` 與 `low`，以及每條邊的方向。邊依輸入的順序編號，從 0 開始。')

    seen = {}

    def paint(u, i=None, tone='on'):
        """目前的點與正在檢查的邊標成紫色，其餘恢復。"""
        for v in POS:
            g[v].style('on' if v == u else 'pale' if v in seen else 'plain')
            for j in (1, 2):
                t[v, j].style('plain')
        for k in range(N):
            for j in (1, 2):
                way[k + 1, j].style('plain')
            if k == i:
                way[k + 1, 1].style(tone)

    def put(v, j, val):
        t[v, j].text(val).style('warm')

    def orient(i):
        plain[i].hide()
        arrow[i].show()
        way[i + 1, 2].text(f'{WAY[i][0]} → {WAY[i][1]}').style('warm')

    val = {}
    steps = iter(LOG)
    kind_, u, *_ = next(steps)
    assert (kind_, u) == ('walk', 1)
    seen[1] = True
    paint(1)
    put(1, 1, TIN[1])
    put(1, 2, TIN[1])
    val[1] = TIN[1]
    now.set(text='走到 1', fill=C.V)
    s.step('從 1 開始 DFS，`tin[1]` 是 1。`low` 先等於自己的 `tin`，之後遇到通往上方的回邊才會變小。')

    say = {
        ('tree', 1, 0): '1 檢查邊 0，還沒定向，定成 1 → 2。2 還沒走過，所以這是樹邊，走到 2，`tin[2]` 是 2。',
        ('skip', 2, 0): '2 檢查邊 0，已經定向，直接跳過。它是從 1 走過來的樹邊，不能當成回邊。',
        ('tree', 2, 2): '2 檢查邊 2，還沒定向，定成 2 → 3。3 還沒走過，也是樹邊，走到 3，`tin[3]` 是 3。',
        ('back', 3, 1): '3 檢查邊 1，還沒定向，定成 3 → 1。1 已經走過，所以這是回邊，`low[3]` 變成 `tin[1]` = 1。',
        ('skip', 3, 2): '3 檢查邊 2，已經定向，跳過。3 的邊全部檢查完，準備退回 2。',
        ('leave', 2, 2): '退回 2，用 `low[3]` = 1 更新 `low[2]`，由 2 變成 1。`low[3]` = 1 沒有大於 `tin[2]` = 2，所以 2-3 不是橋。',
        ('leave', 1, 0): '退回 1。`low[2]` = 1 沒有大於 `tin[1]` = 1，所以 1-2 不是橋。',
        ('skip', 1, 1): '1 檢查邊 1。3 已經走過，但是這條邊在 3 那一端就已經定向，必須跳過，否則方向會被改掉。',
    }
    for ev in steps:
        what, a, b, i, lo = ev
        if what == 'walk':
            continue
        if what == 'tree':
            paint(a, i)
            now.set(text=f'{a} 檢查邊 {i}', fill=C.V)
            orient(i)
            s.phase(700)
            seen[b] = True
            paint(b, i)
            way[i + 1, 2].style('warm')
            put(b, 1, TIN[b])
            put(b, 2, TIN[b])
            val[b] = TIN[b]
        elif what == 'back':
            paint(a, i)
            now.set(text=f'{a} 檢查邊 {i}', fill=C.V)
            orient(i)
            s.phase(700)
            put(a, 2, lo)
            val[a] = lo
        elif what == 'skip':
            paint(a, i, 'dim')
            way[i + 1, 2].style('dim')
            now.set(text=f'{a} 檢查邊 {i}，跳過', fill=C.MUTED)
        else:
            paint(a)
            now.set(text=f'退回 {a}', fill=C.V)
            t[b, 2].style('soft')
            if val[a] != lo:
                s.phase(700)
                put(a, 2, lo)
                val[a] = lo
                s.phase(900)
            t[a, 1].style('soft')
            assert LOW[b] <= TIN[a]
        s.step(say[what, a, i])
    assert val == LOW == dict.fromkeys(POS, 1)
    paint(None)
    for v in POS:
        g[v].style('ok')
    for i in range(N):
        way[i + 1, 2].style('ok')
    now.set(text='連通，而且沒有橋', fill=C.G)
    assert [WAY[i] for i in range(N)] == [(1, 2), (3, 1), (2, 3)]
    s.step('三個點都走到了，也沒有橋。依邊的編號輸出 `1 2`、`3 1`、`2 3`，與範例的三條邊相同，只是順序不同。')
    return s
