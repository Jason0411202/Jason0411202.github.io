"""3407 MST Edge Check：依權重分段，先用較輕的邊形成的連通塊判斷整段，再一起合併。"""
from itertools import combinations, groupby

from viz import C, Dsu, Scene, hull

N = 5
EDGES = [(1, 2, 4), (1, 3, 2), (2, 4, 2), (3, 4, 1), (3, 5, 3), (4, 5, 3)]
OUT = ['NO', 'YES', 'YES', 'YES', 'YES', 'YES']
POS = {1: (60, 52), 3: (240, 52), 4: (240, 212), 2: (60, 212), 5: (396, 132)}


def _solve(n, edges, merge_first=False):
    """與 AC 程式相同：每段先判斷、後合併。回傳每段 (權重, 邊的編號, 判斷前的連通塊) 與每條邊的結果。
    merge_first=True 是錯誤的寫法：判斷完一條就立刻合併。"""
    d, ok, log = Dsu(range(1, n + 1)), [None] * len(edges), []
    order = sorted(range(len(edges)), key=lambda e: edges[e][2])
    for w, seg in groupby(order, key=lambda e: edges[e][2]):
        seg = list(seg)
        log.append((w, seg, d.groups()))
        for e in seg:
            ok[e] = d.find(edges[e][0]) != d.find(edges[e][1])
            if merge_first:
                d.unite(*edges[e][:2])
        for e in seg:
            d.unite(*edges[e][:2])
    return log, ok, d.groups()


def _brute(n, edges):
    """枚舉所有生成樹，取總權重最小的，回傳每條邊是否出現在其中一棵。"""
    trees = []
    for pick in combinations(range(len(edges)), n - 1):
        d = Dsu(range(1, n + 1))
        if all([d.unite(*edges[e][:2]) for e in pick]):
            trees.append((sum(edges[e][2] for e in pick), pick))
    best = min(t for t, _ in trees)
    return [any(e in p for t, p in trees if t == best) for e in range(len(edges))], best


LOG, OK, LAST = _solve(N, EDGES)
BEST = _brute(N, EDGES)[1]
assert ['YES' if x else 'NO' for x in OK] == OUT and OK == _brute(N, EDGES)[0]
assert [(w, [EDGES[e][:2] for e in seg]) for w, seg, _ in LOG] == [(1, [(3, 4)]), (2, [(1, 3), (2, 4)]), (3, [(3, 5), (4, 5)]), (4, [(1, 2)])]
assert _solve(N, EDGES, True)[1] == [False, True, True, True, True, False]


def _blob(s, pos, group, d=36, **kw):
    return s.zone([pos[v] for v in group], d, **kw)


def run():
    """範例推演：四段邊依序判斷、合併。"""
    s = Scene('範例的六條邊依權重分成四段：權重 1、2、3 的邊判斷時兩端都在不同的框，答案是 YES；權重 4 的邊 1-2 兩端已經在同一個框，答案是 NO')
    states = [g for *_, g in LOG] + [LAST]
    groups = {g for st in states for g in st}
    blob = {g: _blob(s, POS, g, op=1 if len(g) == 1 else 0) for g in sorted(groups, key=len, reverse=True)}
    shown = set(states[0])
    g = s.graph(POS, EDGES, r=22, fs=19, edge='ink', wfs=18)
    s.legend(470, 60, [('teal', '只用較輕的邊連通的點')], fs=14)
    now = s.label(470, 108, '', fs=16, fill=C.V, fw=700, anchor='start')

    x, y, w, gap = 76, 312, 78, 8
    cell, tag, mid = {}, {}, {}
    for wt, seg, _ in LOG:
        x0 = x
        for e in seg:
            cell[e] = s.cell(x, y, w, 40, f'{EDGES[e][0]}-{EDGES[e][1]}', 'plain', 17)
            tag[e] = s.mono(x + w / 2, y + 62, '', fs=16, fw=700)
            x += w + gap
        mid[wt] = s.brace(x0 + 4, x - gap - 4, y - 8, f'{wt}', down=False, fs=17, mono=True)
        x += 20
    s.label(62, y - 28, '權重', fs=15, fill=C.MUTED, anchor='end')
    s.label(62, y + 20, '邊', fs=15, fill=C.MUTED, anchor='end')
    s.label(62, y + 62, '答案', fs=15, fill=C.MUTED, anchor='end')
    s.step('線上的數字是權重。六條邊依權重由小到大排在下方，權重相同的是同一段。一開始沒有更輕的邊可用，每個點各自一個框。')

    say = {
        1: ('權重 1 只有 3-4。沒有比它更輕的邊，兩端在不同的框，所以是 `YES`。',
            '判斷完這一段才合併：3 與 4 進入同一個框。'),
        2: ('權重 2 有 1-3 與 2-4。只用權重 1 的邊，這兩條的兩端都還沒連通，都是 `YES`。',
            '合併整段：1、2、3、4 進入同一個框，點 5 還是單獨一個。'),
        3: ('權重 3 有 3-5 與 4-5。兩條都連接大框與點 5，兩端在不同的框，都是 `YES`。',
            '合併整段：五個點都在同一個框裡。'),
        4: ('權重 4 只有 1-2。兩端已經在同一個框裡，只走較輕的 1-3-4-2 就能連通，所以是 `NO`。', None),
    }
    prev = []
    for k, (wt, seg, _) in enumerate(LOG):
        for e in prev:
            g.edge(*EDGES[e][:2]).style('idle')
            cell[e].style('dim')
        for e in seg:
            g.edge(*EDGES[e][:2]).style('on')
            cell[e].style('on')
        now.set(text=f'判斷權重 {wt} 的邊')
        s.phase(700)
        for e in seg:
            tag[e].set(text='YES' if OK[e] else 'NO', fill=C.G if OK[e] else C.R)
            if not OK[e]:
                g.edge(*EDGES[e][:2]).style('bad')
                cell[e].style('badfill')
        s.step(say[wt][0])
        if say[wt][1]:
            now.set(text=f'合併權重 {wt} 的邊')
            nxt = set(states[k + 1])
            for b in shown - nxt:
                blob[b].hide()
            for b in nxt - shown:
                blob[b].show()
            shown = nxt
            for e in seg:
                g.edge(*EDGES[e][:2]).style('ok')
                cell[e].style('ok')
            s.step(say[wt][1])
        prev = seg
    return s


def swap():
    """NO 的理由：含 1-2 的生成樹，換成較輕的跨越邊之後總權重更小。"""
    s = Scene('一棵包含邊 1-2 的生成樹，總權重 11。拿掉 1-2 之後分成 1、3 與 2、4、5 兩部分，路線 1-3-4-2 上的 3-4 跨越兩部分，換上它之後總權重是 8')
    tree = [(1, 2), (1, 3), (2, 4), (4, 5)]
    wt = {(a, b): w for a, b, w in EDGES}
    total = sum(wt[e] for e in tree)
    d = Dsu(POS)
    for e in tree[1:]:
        d.unite(*e)
    parts = d.groups()
    route = [(1, 3), (3, 4), (2, 4)]
    cross = [e for e in route if d.find(e[0]) != d.find(e[1])]
    assert parts == [(1, 3), (2, 4, 5)] and cross == [(3, 4)] and all(wt[e] < wt[1, 2] for e in route)
    after = total - wt[1, 2] + wt[cross[0]]
    assert (total, after) == (11, 8) and after == BEST
    blob = [_blob(s, POS, p, fill=f, stroke=k, op=0) for p, f, k in zip(parts, (C.TL, C.OL), (C.TM, C.OM))]
    g = s.graph(POS, EDGES, r=22, fs=19, edge='dim', wfs=18)
    g.edge(1, 2).path.set(dash='none')
    s.label(470, 60, '生成樹的總權重', fs=15, fill=C.MUTED, anchor='start')
    val = s.mono(470, 90, str(total), fs=20, fw=700, anchor='start')
    for e in tree:
        g.edge(*e).style('ink')
        g.edge(*e).path.set(sw=3.2)
    g.edge(1, 2).style('bad')
    s.step(f'深色與紅色的四條邊是一棵包含 1-2 的生成樹，總權重是 4 + 2 + 2 + 3 = {total}。淺灰色是沒有用到的邊。')
    g.edge(1, 2).path.set(dash='6 6')
    for b in blob:
        b.show()
    val.set(text=f'{total} - 4 = {total - 4}')
    s.step('拿掉 1-2，樹分成兩個部分，1 與 2 分別在不同的部分裡。')
    for e in route:
        g.edge(*e).style('on')
    s.step('較輕的邊組成的路線 1-3-4-2 由 1 走到 2，兩端在不同的部分，途中一定有一條邊跨過去，這裡是 3-4。')
    for e in tree[1:]:
        g.edge(*e).style('ink')
        g.edge(*e).path.set(sw=3.2)
    g.edge(3, 4).style('ok')
    g.edge(1, 2).style('dim')
    g.edge(1, 2).path.set(dash='none')
    val.set(text=f'{total} - 4 + 1 = {after}', fill=C.G)
    s.step(f'接上 3-4，五個點又全部連通，總權重變成 {after}。換上的邊比 1-2 輕，總權重一定變小，所以原本的樹不是 MST。')
    return s


def order():
    """同權重的邊：先判斷整段再合併，與判斷一條就合併的差別。"""
    s = Scene('判斷權重 3 的 4-5：左圖先判斷整段再合併，5 還在自己的框裡，答案是 YES；右圖判斷完 3-5 就立刻合併，4 與 5 已經在同一個框，誤判為 NO')
    before = LOG[2][2]
    d = Dsu(POS)
    for a, b, w in EDGES:
        if w < 3:
            d.unite(a, b)
    assert d.groups() == before == [(1, 2, 3, 4), (5,)]
    d.unite(3, 5)
    wrong = d.groups()
    assert wrong == [(1, 2, 3, 4, 5)]
    k = 0.72
    for dx, title, groups, good in ((0, '判斷完整段，再一起合併', before, True), (366, '判斷完 3-5 就立刻合併', wrong, False)):
        pos = {v: (dx + x * k + 6, 44 + y * k) for v, (x, y) in POS.items()}
        s.label(dx + 12, 16, title, fs=16, fw=700, fill=C.INK, anchor='start')
        for q in groups:
            _blob(s, pos, q, 28)
        g = s.graph(pos, EDGES, r=17, fs=16, edge='idle', wfs=15)
        g.edge(3, 5).style('on' if good else 'ok')
        g.edge(4, 5).style('on' if good else 'bad')
        y = 250
        s.mark(dx + 24, y, good, r=9)
        s.label(dx + 40, y, '3-5 與 4-5 都是 YES' if good else '4-5 的兩端在同一個框，誤判為 NO', fs=15, fill=C.G if good else C.R, fw=600, anchor='start')
    return s
