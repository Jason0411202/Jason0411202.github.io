"""1136 Counting Paths：每條路徑只放四個標記，子樹的標記總和就是節點被經過的次數。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (1, 3), (3, 4), (3, 5)]
PATHS = [(1, 3), (2, 5), (1, 4)]
OUT = [3, 1, 3, 1, 1]


def _chain(par, v):
    """v 到根的路徑，由下往上。"""
    out = [v]
    while par[out[-1]]:
        out.append(par[out[-1]])
    return out


def _lca(par, a, b):
    up = _chain(par, a)
    return next(v for v in _chain(par, b) if v in up)


def marks():
    edges = [(1, 2), (1, 3), (2, 4), (4, 5), (4, 6), (5, 7), (6, 8)]
    kids, par = rooted(edges)
    a, b = 7, 6
    c = _lca(par, a, b)
    top = par[c]
    way = [v for v in _chain(par, a) if v not in _chain(par, top)] + [v for v in _chain(par, b) if v not in _chain(par, c)]
    assert (c, top) == (4, 2) and way == [7, 5, 4, 6]
    s = Scene('自訂的樹，路徑 7–5–4–6 依序放上四個標記：7 加 1、6 加 1、LCA 4 減 1、4 的父節點 2 減 1，最後只有路徑上的節點是 1 次')
    pos = tree_pos(kids, 1, 80, 30, 116, 66)
    pts = [pos[v] for v in way]
    s.path('M' + ' L'.join(f'{x} {y}' for x, y in pts), stroke=C.GL, sw=54, cap='round', join='round')
    g = s.graph(pos, edges)
    left = {7, 5, 4, 2, 1}
    tags = {v: g.tag(v, '0 次', 'left' if v in left else 'right', fs=15, color=C.MUTED, d=20) for v in g}
    for v in g:
        tags[v].set(x=pos[v][0] + (-36 if v in left else 36))
    for v, dx, name in ((a, 33, 'a'), (b, -33, 'b'), (c, 33, 'c')):
        s.mono(pos[v][0] + dx, pos[v][1], name, fs=16, fill=C.V, fw=700)
    diff, badge = dict.fromkeys(g, 0), {}
    plan = [(a, 1, f'a = {a}'), (b, 1, f'b = {b}'), (c, -1, f'c = {c}'), (top, -1, f'c 的父節點 {top}')]
    x0 = 430
    s.label(x0, 30, '四個標記', fs=14, fill=C.MUTED, anchor='start')
    rows = []
    for k, (v, d, name) in enumerate(plan):
        y = 50 + 48 * k
        rows.append((s.cell(x0, y, 48, 36, f'{d:+d}', 'dim', 17), s.label(x0 + 62, y + 18, name, fs=16, anchor='start', fw=500, fill=C.FAINT)))
    s.label(x0, 266, '次數 = 子樹中標記的總和', fs=15, fill=C.INK3, anchor='start', fw=500)

    def total(v):
        return diff[v] + sum(total(u) for u in kids[v])

    def paint(hot=()):
        for v in g:
            t = total(v)
            tags[v].set(text=f'{t} 次', fill=C.G if t == (v in way) and t else C.R if t > (v in way) else C.MUTED)
            g[v].style('ok' if t and v in way and t == 1 else 'bad' if t > (v in way) else 'plain')
        for p, q in edges:
            g.edge(p, q).style('on' if p in hot and q in hot else 'idle')

    paint()
    s.step(f'自訂例子：淺綠色的帶子是 a = {a} 到 b = {b} 的路徑，LCA 是 c = {c}。目標是讓帶子上的 4 個節點都是 1 次，其餘節點都是 0 次。')
    caps = [f'a = {a} 加 1。子樹包含 {a} 的節點，就是沿紫線由 {a} 往上到根的 7、5、4、2、1，次數都加 1。紅色的 2 與 1 不在帶子上，多算了 1 次。',
            f'b = {b} 加 1。由 {b} 往上到根的 6、4、2、1 再加 1。兩條往上的路線在 c = {c} 會合，所以 c 與它上方的節點都變成 2 次。',
            f'c = {c} 減 1。由 {c} 往上的 4、2、1 各少 1 次。{c} 變成正確的 1 次，但上方的 2 與 1 仍然多算 1 次。',
            f'c 的父節點 {top} 減 1。由 {top} 往上的 2、1 再少 1 次，變成 0 次。現在只有帶子上的 4 個節點是 1 次。']
    want = [{7: 1, 5: 1, 4: 1, 2: 1, 1: 1}, {7: 1, 5: 1, 6: 1, 4: 2, 2: 2, 1: 2}, {7: 1, 5: 1, 6: 1, 4: 1, 2: 1, 1: 1}, {7: 1, 5: 1, 6: 1, 4: 1}]
    for k, (v, d, _) in enumerate(plan):
        for i, (box, name) in enumerate(rows):
            box.style(('warmfill' if d > 0 else 'tealfill') if i == k else ('warm' if plan[i][1] > 0 else 'teal') if i < k else 'dim')
            name.set(fill=C.INK if i <= k else C.FAINT)
        x, y = pos[v]
        badge[v] = s.cell(x + (6 if v in (6,) else -36), y - 38, 30, 22, f'{d:+d}', 'warmfill' if d > 0 else 'tealfill', 14, 11)
        s.phase(650)
        diff[v] += d
        paint(_chain(par, v))
        assert {u: total(u) for u in g if total(u)} == want[k]
        s.step(caps[k])
    assert all(total(v) == (v in way) for v in g)
    return s


def run():
    kids, par = rooted(EDGES)
    n = len(EDGES) + 1
    order = [1]
    for v in order:
        order += kids[v]
    assert order == [1, 2, 3, 4, 5]
    s = Scene('範例的三條路徑各放四個標記，再依 BFS 順序倒序把每個節點的值加到父節點，得到 3 1 3 1 1')
    pos = tree_pos(kids, 1, 60, 92, 108, 78)
    pos[0] = (pos[1][0], 18)
    g = s.graph(pos, EDGES)
    g[0].style('dim')
    side = {0: 'right', 1: 'right', 2: 'down', 3: 'right', 4: 'down', 5: 'down'}
    tags = {v: g.tag(v, '0', side[v], fs=16, color=C.MUTED) for v in g}
    x0, w, step = 420, 46, 52
    s.label(x0 - 14, 24, '路徑', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, 66, 'LCA', fs=14, fill=C.MUTED, anchor='end')
    ask = [s.cell(x0 + 88 * k, 6, 76, 36, f'{a} {b}', 'plain', 17) for k, (a, b) in enumerate(PATHS)]
    top = [s.cell(x0 + 88 * k, 50, 76, 32, '', 'plain', 16) for k in range(len(PATHS))]
    s.mono(x0 - 14, 137, 'order', fs=15, fill=C.MUTED, anchor='end')
    seq = [s.cell(x0 + step * k, 118, w, 38, v, 'plain', 17) for k, v in enumerate(order)]
    ptr = s.pointer(seq[-1].cx, 162, 'i').hide()
    s.label(x0 - 14, 227, '答案', fs=14, fill=C.MUTED, anchor='end')
    out = [s.cell(x0 + step * k, 208, w, 38, '', 'plain', 17) for k in range(n)]
    for k in range(n):
        s.mono(out[k].cx, 258, k + 1, fs=13, fill=C.MUTED)
    diff, badges = [0] * (n + 1), []

    def edges_on(path, name):
        for p, q in EDGES:
            g.edge(p, q).style(name if p in path and q in path else 'idle')

    def mark(v, d, k=0):
        x, y = pos[v]
        badges.append(s.cell(x - 60 - 36 * k, y - 11, 32, 22, f'{d:+d}', 'warmfill' if d > 0 else 'tealfill', 14, 11))

    s.step('範例的樹以節點 1 為根，根的上方是虛擬節點 0。節點旁的數字是標記值 `diff`，一開始都是 0。右側的 `order` 是 BFS 的拜訪順序。')
    for k, (a, b) in enumerate(PATHS):
        for q in badges:
            q.hide()
        badges.clear()
        c = _lca(par, a, b)
        way = [v for v in _chain(par, a) + _chain(par, b) if v == c or v not in _chain(par, c)]
        for i, q in enumerate(ask):
            q.style('on' if i == k else 'plain')
        for v in g:
            g[v].style('okfill' if v == c else 'on' if v in (a, b) else 'pale' if v in way else 'plain' if v else 'dim')
            tags[v].set(fill=C.MUTED)
        edges_on(way, 'on')
        top[k].text(c).style('ok')
        s.phase(600)
        plan = [(a, 1), (b, 1), (c, -1), (par[c], -1)]
        for i, (v, d) in enumerate(plan):
            mark(v, d, sum(u == v for u, _ in plan[i + 1:]))
            diff[v] += d
            tags[v].set(text=diff[v], fill=C.INK)
        assert c == 1 and par[c] == 0
        s.step(f'路徑 {a} 到 {b} 的 LCA 是節點 {c}：`diff[{a}]`、`diff[{b}]` 各加 1，`diff[{c}]` 與父節點的 `diff[0]` 各減 1。' +
               (f'a 就是 LCA，節點 {a} 的加 1 與減 1 抵銷。' if a == c else f'`diff[{c}]` 由 {diff[c] + 1} 變成 {diff[c]}。'))
    assert diff == [-3, -1, 1, 1, 1, 1]
    for q in badges:
        q.hide()
    for q in ask:
        q.style('plain')
    ptr.show()
    done = set()
    for i in range(n - 1, 0, -1):
        v = order[i]
        p = par[v]
        for u in g:
            g[u].style('dim' if u == 0 else 'on' if u == v else 'ok' if u in done else 'plain')
            tags[u].set(fill=C.G if u in done else C.FAINT if u == 0 else C.INK)
        for x, q in EDGES:
            g.edge(x, q).style('warm' if q == v else 'idle')
        for k, q in enumerate(seq):
            q.style('on' if k == i else 'dim' if k > i else 'plain')
        ptr.move(seq[i].cx)
        out[v - 1].text(diff[v]).style('ok')
        fly = s.cell(pos[v][0] - 16, pos[v][1] - 11, 32, 22, f'{diff[v]:+d}', 'warmfill', 14, 11).hide()
        s.phase(30)
        fly.show()
        s.phase(450)
        fly.move(pos[p][0] - 60, pos[p][1] - 11)
        s.phase(500)
        old = diff[p]
        diff[p] += diff[v]
        done.add(v)
        g[p].style('warm')
        tags[p].set(text=diff[p], fill=C.O)
        tags[v].set(fill=C.G)
        lead = '全部標記完後依 `order` 倒序處理。' if i == n - 1 else ''
        why = ' 沒有子節點' if not kids[v] else f' 的子節點 {"、".join(map(str, kids[v]))} 都已經加進來'
        s.step(f'{lead}節點 {v}{why}，答案是 {diff[v]}。把它加到父節點 {p}，`diff[{p}]` = {old} + {diff[v]} = {diff[p]}。')
        fly.hide()
    assert diff[1:] == OUT and diff[0] == -3
    for u in g:
        g[u].style('ok' if u else 'dim')
        tags[u].set(fill=C.G if u else C.FAINT)
    edges_on((), 'idle')
    for k, q in enumerate(seq):
        q.style('dim')
    ptr.hide()
    out[0].text(diff[1]).style('ok')
    s.step(f'節點 1 是根，不必再往上加，答案是 {diff[1]}。輸出 3 1 3 1 1。`diff[0]` 是 {diff[0]}，它是虛擬節點，不會輸出。')
    return s
