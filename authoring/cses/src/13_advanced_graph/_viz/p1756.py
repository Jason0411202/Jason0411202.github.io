"""1756 Acyclic Graph Edges：把點排成一列，每條邊都由左指向右，就不會有環。"""
from itertools import combinations, permutations

from viz import C, Scene

N, EDGES = 3, [(1, 2), (2, 3), (3, 1)]
SAMPLE, OTHER = [(1, 2), (3, 2), (3, 1)], [3, 1, 2]


def _orient(edges):
    """與 AC 程式相同：a 大於 b 就交換。"""
    return [(b, a) if a > b else (a, b) for a, b in edges]


def _cyclic(n, arcs):
    """反覆移除沒有入邊的點，移除不完就有環。"""
    left = set(range(1, n + 1))
    while left:
        free = {v for v in left if not any(b == v and a in left for a, b in arcs)}
        if not free:
            return True
        left -= free
    return False


# 對 5 個點以內的所有圖核對：由小指向大沒有環；4 個點以內再核對每一種排列
for _n in range(2, 6):
    _all = list(combinations(range(1, _n + 1), 2))
    for _k in range(len(_all) + 1):
        for _e in combinations(_all, _k):
            assert not _cyclic(_n, _orient(_e))
            for _q in permutations(range(1, _n + 1)) if _n < 5 else ():
                assert not _cyclic(_n, [(a, b) if _q.index(a) < _q.index(b) else (b, a) for a, b in _e])
PLAN = _orient(EDGES)
assert PLAN == [(1, 2), (2, 3), (1, 3)] and not _cyclic(N, PLAN) and not _cyclic(N, SAMPLE)
assert all(OTHER.index(a) < OTHER.index(b) for a, b in SAMPLE) and [set(e) for e in SAMPLE] == [set(e) for e in EDGES]


def line():
    """自訂的 5 個點：沿著箭頭只能往右，回到出發點需要往左的邊。"""
    arcs = _orient([(2, 1), (1, 3), (4, 2), (3, 4), (5, 3), (4, 5)])
    walk = [1, 2, 4, 5]
    steps = list(zip(walk, walk[1:]))
    assert all(e in arcs for e in steps) and not _cyclic(5, arcs) and _cyclic(5, arcs + [(5, 1)])
    s = Scene('五個點依編號由左到右排成一列，每條邊都由編號小的點指向編號大的點。沿著 1、2、4、5 前進只會往右，要從 5 回到 1 需要一條往左的邊，這種邊不存在')
    pos = {v: (40 + 138 * (v - 1), 96) for v in range(1, 6)}
    g = s.graph(pos, arcs, directed=True, r=24, fs=20, bend={(1, 3): 78, (2, 4): 78, (3, 5): 78})
    for v in walk:
        g[v].style('soft')
    for e in steps:
        g.edge(*e).style('on')
    back = g.link(5, 1, 170, 'bad', dash='8 6', head=11)
    x, y = back.at(0.5)
    s.mark(x, y, ok=False, r=13)
    s.label(x, y + 32, '回到 1 需要一條往左的邊，不存在', fs=16, fw=600, fill=C.R)
    return s


def run():
    """範例：逐條讀入三條邊，再把範例的輸出畫在另一種排列上。"""
    s = Scene('範例的三條邊依序定成 1 到 2、2 到 3、1 到 3，點依 1、2、3 排列時箭頭都往右；範例的輸出則是點依 3、1、2 排列時箭頭都往右')
    ops = s.ops(24, 46, [f'{a} {b}' for a, b in EDGES], w=66, h=36, gap=12, fs=18, heads=('輸入', ''), style='ok')
    head = s.label(ops.right, 31, '輸出', fs=13, fill=C.MUTED, anchor='start')
    xs, y, r = (258, 398, 538), 120, 26
    pos = {v: (xs[v - 1], y) for v in range(1, N + 1)}
    pos2 = {v: (xs[OTHER.index(v)], y) for v in range(1, N + 1)}
    h = s.graph(pos2, SAMPLE, directed=True, r=r, edge='ok', bend={(3, 2): 96})
    for v in h:
        h[v].hide()
    for e in SAMPLE:
        h.edge(*e).hide()
    g = s.graph(pos, PLAN, directed=True, r=r, fs=21, edge='on', bend={(1, 3): 96})
    for e in PLAN:
        g.edge(*e).hide()
    wrong = {(a, b): g.link(a, b, -96, 'bad', dash=None).hide() for a, b in EDGES if a > b}
    s.step('左邊是範例的三條邊，右邊把點依編號由左到右排成一列。每讀入一條邊，就畫出由編號小的點指向編號大的點的箭頭。')
    say = ['讀入 1 2。1 比 2 小，直接輸出 1 2，箭頭由 1 指向 2。',
           '讀入 2 3。2 比 3 小，直接輸出 2 3，箭頭由 2 指向 3。',
           '讀入 3 1。3 比 1 大，照原本的順序會指向左邊，所以交換兩者，輸出 1 3，箭頭由 1 指向 3。']
    for k, ((a, b), e) in enumerate(zip(EDGES, PLAN)):
        ops.now(k)
        for v in g:
            g[v].style('soft' if v in e else 'plain')
        if k:
            g.edge(*PLAN[k - 1]).style('ink')
        s.phase(600)
        if (a, b) != e:
            wrong[a, b].show()
            s.phase(1100)
            wrong[a, b].hide()
        g.edge(*e).show()
        ops.out(k, f'{e[0]} {e[1]}')
        s.step(say[k])
    for k in range(N):
        ops[k].style('pale')
    for v in g:
        g[v].style('ok')
    for e in PLAN:
        g.edge(*e).style('ok')
    s.step('三條箭頭都由左指向右。沿著箭頭走只會愈來愈右邊，不可能回到出發點，所以沒有環。')
    for e in PLAN:
        g.edge(*e).hide()
    for k in range(N):
        ops.out(k, '')
    s.phase(400)
    for v in g:
        g[v].move(pos2[v][0] - r, y - r)
    s.phase(800)
    head.set(text='範例輸出')
    for k, e in enumerate(SAMPLE):
        h.edge(*e).show()
        ops.out(k, f'{e[0]} {e[1]}')
    s.step('範例的輸出是 1 2、3 2、3 1，與程式不同。把點改排成 3、1、2，三條箭頭同樣都由左指向右，也是合法的答案。')
    return s
