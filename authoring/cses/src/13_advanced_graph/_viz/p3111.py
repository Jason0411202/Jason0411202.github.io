"""3111 Transfer Speeds Sum：連線依速度由大到小加回去，兩塊之間第一次連通的配對，速度恰好是新連線的速度。"""
from itertools import combinations

from viz import C, Dsu, Scene, hull

N = 4
EDGES = [(1, 2, 5), (2, 3, 1), (2, 4, 2)]
ANS = 12
POS = {1: (52, 128), 2: (196, 128), 3: (326, 48), 4: (326, 208)}


def _solve(n, edges):
    """與 AC 程式相同：依速度由大到小合併。回傳每條連線的 (速度, a, b, a 的塊, b 的塊) 與總和。"""
    d, log, ans = Dsu(range(1, n + 1)), [], 0
    for x, a, b in sorted(((x, a, b) for a, b, x in edges), reverse=True):
        ra, rb = d.find(a), d.find(b)
        part = [tuple(v for v in range(1, n + 1) if d.find(v) == r) for r in (ra, rb)]
        assert ra != rb and [len(p) for p in part] == [d.sz[ra], d.sz[rb]]
        ans += x * d.sz[ra] * d.sz[rb]
        log.append((x, a, b, *part))
        d.unite(a, b)
    return log, ans


def _slowest(n, edges):
    """逐對沿著路線找最慢的連線。"""
    adj = {v: [] for v in range(1, n + 1)}
    for a, b, x in edges:
        adj[a].append((b, x))
        adj[b].append((a, x))
    out = {}
    for s in adj:
        best, todo = {s: 10 ** 9}, [s]
        for v in todo:
            for u, x in adj[v]:
                if u not in best:
                    best[u] = min(best[v], x)
                    todo.append(u)
        out.update({(s, t): best[t] for t in adj if s < t})
    return out


LOG, TOTAL = _solve(N, EDGES)
SPEED = _slowest(N, EDGES)
assert TOTAL == ANS == sum(SPEED.values())
assert [(x, x * len(p) * len(q)) for x, _, _, p, q in LOG] == [(5, 5), (2, 4), (1, 3)]


def run():
    """範例推演：依速度 5、2、1 加回連線，逐一確定六個配對的速度。"""
    s = Scene('範例的三條連線依速度 5、2、1 加回去，依序確定 1、2、3 個配對的傳輸速度，貢獻是 5、4、3，總和是 12')
    parts = [{(v,) for v in POS}]
    for x, a, b, p, q in LOG:
        parts.append(parts[-1] - {p, q} | {tuple(sorted(p + q))})
    blob = {g: s.zone([POS[v] for v in g], 36, op=1 if len(g) == 1 else 0) for g in sorted(set().union(*parts), key=len, reverse=True)}
    g = s.graph(POS, EDGES, r=22, fs=19, edge='dim', wfs=18)
    for a, b, _ in EDGES:
        g.edge(a, b).path.set(dash='6 6')
    ans = s.var(536, 30, 'ans', 0, w=70, h=38, fs=18, namew=60)
    s.label(476, 100, '這一步的貢獻', fs=15, fill=C.MUTED, anchor='start')
    calc = s.mono(476, 130, '', fs=20, fw=700, anchor='start')
    size = s.label(476, 164, '', fs=15, fill=C.INK3, anchor='start')

    pairs = list(combinations(POS, 2))
    x0, y0, w, gap = 104, 306, 74, 8
    cell = {p: s.cell(x0 + k * (w + gap), y0, w, 38, '?', 'dim', 19) for k, p in enumerate(pairs)}
    for p in pairs:
        s.mono(cell[p].cx, y0 - 16, f'{p[0]}-{p[1]}', fs=16, fill=C.INK3)
    s.label(x0 - 16, y0 - 16, '配對', fs=15, fill=C.MUTED, anchor='end')
    s.label(x0 - 16, y0 + 19, '速度', fs=15, fill=C.MUTED, anchor='end')
    s.step('線上的數字是速度。先拿掉所有連線（灰色虛線），每台電腦各自一個青框，再依速度由大到小加回去。下方是六個配對，傳輸速度都還沒確定。')

    total, prev = 0, None
    for k, (x, a, b, p, q) in enumerate(LOG):
        if prev:
            g.edge(*prev[0]).style('idle')
            for c in prev[1]:
                cell[c].style('idle')
        now = [c for c in pairs if (c[0] in p) != (c[1] in p) and set(c) <= set(p + q)]
        assert len(now) == len(p) * len(q) and all(SPEED[c] == x for c in now)
        g.edge(a, b).path.set(dash='none')
        g.edge(a, b).style('on')
        blob[p].set(fill=C.VL, stroke=C.VM)
        blob[q].set(fill=C.OL, stroke=C.OM)
        for c in now:
            cell[c].text(x)
            cell[c].style('warm')
        calc.set(text=f'{x} × {len(p)} × {len(q)} = {x * len(p) * len(q)}', fill=C.O)
        size.set(text=f'紫框 {len(p)} 台、橙框 {len(q)} 台')
        names = '、'.join(f'{c[0]}-{c[1]}' for c in now)
        s.step([
            f'加入速度 5 的連線 1-2。紫框與橙框之間只有 {names} 這個配對，它第一次連通，速度是 5。',
            f'加入速度 2 的連線 2-4。紫框有 2 台、橙框有 1 台，2 × 1 = 2 個配對 {names} 第一次連通，速度都是 2。',
            f'加入速度 1 的連線 2-3。橙框的 1 台與紫框的 3 台形成 3 個配對 {names}，速度都是 1。',
        ][k])
        total += x * len(p) * len(q)
        blob[p].hide()
        blob[q].hide()
        blob[tuple(sorted(p + q))].show()
        g.edge(a, b).style('ok')
        ans.set(total, style='okfill' if k == len(LOG) - 1 else 'warm')
        for c in now:
            cell[c].style('ok')
        s.step([
            '兩塊合併成一個青框，`ans` 加上 5。配對 1-2 已經確定，之後再加入連線也不會改變。',
            '合併成 1、2、4 一個框，`ans` 加上 4，變成 5 + 4 = 9。',
            f'四台電腦都在同一個框裡，六個配對都確定了。`ans` 加上 3，答案是 5 + 4 + 3 = {total}。',
        ][k])
        ans.set(style='soft')
        prev = ((a, b), now)
    return s


def slowest():
    """自訂的例子：加入速度 4 的連線之後，跨越兩塊的路線最慢的一定是這條新連線。"""
    edges, new = [(1, 3, 9), (2, 3, 7), (4, 5, 6)], (3, 4, 4)
    left, right = (1, 2, 3), (4, 5)
    speed = _slowest(5, edges + [new])
    pairs = [(a, b) for a in left for b in right]
    assert all(speed[p] == 4 for p in pairs) and min(x for *_, x in edges) > 4
    assert _solve(5, edges + [new])[0][-1] == (4, 3, 4, left, right)
    s = Scene('自訂的例子：左塊是電腦 1、2、3，右塊是 4、5，加入速度 4 的連線 3-4。1 到 5 的路線經過速度 9、4、6 的連線，最慢的是新加入的 4，跨越兩塊的六個配對速度都是 4')
    pos = {1: (52, 48), 2: (52, 168), 3: (196, 108), 4: (366, 108), 5: (510, 108)}
    s.zone([pos[v] for v in left], 34, fill=C.VL, stroke=C.VM)
    s.zone([pos[v] for v in right], 34, fill=C.OL, stroke=C.OM)
    g = s.graph(pos, edges + [new], r=21, fs=18, edge='idle', wfs=18)
    for a, b in ((1, 3), (3, 4), (4, 5)):
        g.edge(a, b).path.set(sw=4)
        g.edge(a, b).style('on' if (a, b) != new[:2] else 'warm')
    s.label(281, 58, '新加入的連線', fs=15, fill=C.O, fw=600)
    s.label(570, 74, '1 到 5 的路線', fs=15, fill=C.MUTED, anchor='start')
    s.mono(570, 104, '9、4、6', fs=20, fw=700, anchor='start', fill=C.V)
    s.label(570, 136, '最慢的是 4', fs=16, fw=600, anchor='start', fill=C.O)
    w, gap, x0 = 66, 8, 142
    for k, (a, b) in enumerate(pairs):
        s.mono(x0 + k * (w + gap) + w / 2, 236, f'{a}-{b}', fs=16, fill=C.INK3)
        s.cell(x0 + k * (w + gap), 250, w, 36, speed[a, b], 'warm', 18)
    s.label(x0 - 14, 236, '跨越兩塊的配對', fs=15, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, 268, '速度', fs=15, fill=C.MUTED, anchor='end')
    return s
