"""3408 MST Edge Set Check：用較輕的邊縮點，組內同權重的邊在縮點之間不能形成環。"""
from itertools import combinations, groupby

from viz import C, Dsu, Scene, hull

N = 5
EDGES = {1: (1, 2, 4), 2: (1, 3, 2), 3: (2, 4, 2), 4: (3, 4, 1), 5: (3, 5, 3), 6: (4, 5, 3)}
SETS = [[2, 3, 4], [1], [2, 6], [5, 6]]
OUT = ['YES', 'NO', 'YES', 'NO']
POS = {1: (60, 52), 3: (240, 52), 4: (240, 212), 2: (60, 212), 5: (396, 132)}
W = {e: w for e, (_, _, w) in EDGES.items()}


def _segments(es):
    es = sorted(es, key=lambda e: W[e])
    return [(w, list(g)) for w, g in groupby(es, key=lambda e: W[e])]


def _phase1():
    """與 AC 程式相同：每段先記錄 ra、rb，再合併。回傳每段 (權重, 邊, 合併前的塊) 與 ra、rb。"""
    d, log, ra, rb = Dsu(range(1, N + 1)), [], {}, {}
    for w, seg in _segments(EDGES):
        roots = {g: d.find(g[0]) for g in d.groups()}
        for e in seg:
            ra[e], rb[e] = d.find(EDGES[e][0]), d.find(EDGES[e][1])
        log.append((w, seg, roots))
        for e in seg:
            d.unite(*EDGES[e][:2])
    log.append((None, [], {g: d.find(g[0]) for g in d.groups()}))
    return log, ra, rb


LOG, RA, RB = _phase1()


def _phase2(es):
    """與 AC 程式相同：逐段在 tmp 上合併縮點。回傳每一段的 (權重, [(邊, 是否合併成功)]) 與結果。"""
    out = []
    for w, seg in _segments(es):
        tmp, row = Dsu(range(1, N + 1)), []
        for e in seg:
            row.append((e, tmp.unite(RA[e], RB[e])))
            if not row[-1][1]:
                break
        out.append((w, row))
        if not row[-1][1]:
            return out, False
    return out, True


def _brute(es):
    """枚舉所有最小的生成樹，看有沒有一棵包含整組邊。"""
    trees = []
    for pick in combinations(EDGES, N - 1):
        d = Dsu(range(1, N + 1))
        if all([d.unite(*EDGES[e][:2]) for e in pick]):
            trees.append((sum(W[e] for e in pick), set(pick)))
    best = min(t for t, _ in trees)
    return any(t == best and set(es) <= p for t, p in trees)


for _es, _ans in zip(SETS, OUT):
    assert _phase2(_es)[1] == _brute(_es) == (_ans == 'YES')
for _k in range(1, len(EDGES) + 1):
    for _es in combinations(EDGES, _k):
        assert _phase2(_es)[1] == _brute(_es)
assert _brute([5]) and _brute([6]) and not _brute([5, 6])
assert {e: (RA[e], RB[e]) for e in EDGES} == {4: (3, 4), 2: (1, 3), 3: (2, 3), 5: (3, 5), 6: (3, 5), 1: (3, 3)}


def _pair(s, dx, dy, w, es, k=0.74):
    """左邊是原圖與較輕的邊形成的框，回傳座標。"""
    roots = next(r for x, _, r in LOG if x == w)
    pos = {v: (dx + x * k, dy + y * k) for v, (x, y) in POS.items()}
    for g in roots:
        s.zone([pos[v] for v in g], 26)
    g = s.graph(pos, [(a, b, e) for e, (a, b, _) in EDGES.items()], r=17, fs=16, edge='dim', wfs=15)
    for e, (a, b, x) in EDGES.items():
        if x < w:
            g.edge(a, b).style('ink')
        elif e in es:
            g.edge(a, b).style('on')
    return roots


def contract():
    """兩個例子：較輕的邊縮點之後，組內的邊有沒有形成環。"""
    s = Scene('範例的兩個例子。權重 2 的邊 2 與邊 3，在縮點 1、縮點 2 與縮點 3 4 之間沒有形成環；權重 3 的邊 5 與邊 6，都連接縮點 1 2 3 4 與點 5，形成環')
    s.label(150, 0, '原圖，青框是較輕的邊連通的點', fs=15, fw=600)
    s.label(530, 0, '每個青框縮成一點', fs=15, fw=600)
    for y, w, es, name in ((14, 2, (2, 3), '第一組，權重 2 的邊 2、3'), (226, 3, (5, 6), '第四組，權重 3 的邊 5、6')):
        _pair(s, 0, y, w, es)
        s.arrow(338, y + 98, 384, y + 98, sw=2, head=9)
        if w == 2:
            pos = {'1': (430, y + 42), '2': (430, y + 154), '3 4': (560, y + 98), '5': (660, y + 98)}
            edges = [('1', '3 4', 2), ('2', '3 4', 3)]
        else:
            pos = {'1 2 3 4': (460, y + 98), '5': (640, y + 98)}
            edges = [('1 2 3 4', '5', 5), ('1 2 3 4', '5', 6)]
        ok = w == 2
        g = s.graph(pos, edges, r=20, fs=16, edge='on' if ok else 'bad', wfs=15, style='teal')
        for v, c in g.nodes.items():
            if len(v) > 1:
                m = 26 if len(v) == 3 else 44
                c.move(pos[v][0] - m)
                c.resize(w=2 * m)
        s.mark(420, y + 196, ok, r=9)
        s.label(436, y + 196, '沒有形成環，可以同時出現' if ok else '兩條邊形成環，不能同時出現', fs=15, fw=600, fill=C.G if ok else C.R, anchor='start')
        s.label(150, y + 196, name, fs=15, fill=C.V, fw=600)
    return s


def inside():
    """任何一棵 MST 中，較輕的邊已經把每個縮點的內部連通。"""
    tree = [('u', 'p', 1), ('p', 'q', 6), ('q', 'v', 2)]
    light, w = 3, 5
    before = sum(x for *_, x in tree)
    after = before - 6 + light
    assert light < w <= max(x for *_, x in tree) and after < before
    s = Scene('自訂的例子，w 是 5。左邊的樹從 u 到 v 要經過權重 6 的邊，總和是 9；右邊換成權重 3 的邊 u-v，總和變成 6')
    for dx, title, total, good in ((0, '假設的 MST', before, False), (380, '換掉權重 6 的邊', after, True)):
        pos = {'u': (dx + 40, 60), 'p': (dx + 40, 168), 'q': (dx + 220, 168), 'v': (dx + 220, 60)}
        s.label(dx + 130, 10, title, fs=16, fw=700)
        g = s.graph(pos, tree + [('u', 'v', light)], r=20, fs=17, edge='ink', wfs=17)
        for v in 'uv':
            g[v].style('soft')
        g.edge('u', 'v').path.set(dash='none' if good else '6 6')
        g.edge('p', 'q').path.set(dash='6 6' if good else 'none')
        g.edge('u', 'v').style('ok' if good else 'warm')
        g.edge('p', 'q').style('dim' if good else 'bad')
        parts = [1, 2, light] if good else [1, 6, 2]
        s.mono(dx + 130, 222, ' + '.join(map(str, parts)) + f' = {total}', fs=17, fw=700, fill=C.G if good else C.INK)
    s.arrow(284, 114, 336, 114, sw=2, head=9)
    return s


def back():
    """縮點之間的環，放回原圖仍然是環。"""
    s = Scene('自訂的例子。左邊是縮點 X 與 Y 之間的兩條同權重邊，形成環；右邊把縮點展開，兩條邊與 X、Y 內部較輕的邊連成一個環')
    s.label(96, 8, '縮點之間', fs=16, fw=700)
    g = s.graph({'X': (36, 118), 'Y': (176, 118)}, [('X', 'Y', 5), ('X', 'Y', 5)], r=24, fs=19, edge='on', wfs=17, style='teal')
    s.arrow(230, 118, 282, 118, sw=2, head=9)
    s.label(475, 8, '放回原圖', fs=16, fw=700)
    pos = {'a': (370, 56), 'b': (330, 118), 'c': (370, 180), 'd': (580, 70), 'e': (580, 166)}
    s.zone([pos[v] for v in 'abc'], 34)
    s.zone([pos[v] for v in 'de'], 34)
    cyc = [('a', 'd', 5), ('d', 'e', 1), ('c', 'e', 5), ('b', 'c', 2), ('a', 'b', 1)]
    d = Dsu('abcde')
    assert [d.unite(*e[:2]) for e in cyc] == [True] * 4 + [False]
    h = s.graph(pos, cyc, r=19, fs=17, edge='ink', wfs=17)
    for a, b in (('a', 'd'), ('c', 'e')):
        h.edge(a, b).style('on')
    s.label(424, 118, 'X', fs=18, fw=700, fill=C.T)
    s.label(634, 118, 'Y', fs=18, fw=700, fill=C.T)
    s.label(475, 244, '環：a → d → e → c → b → a', fs=16, fw=600, fill=C.R)
    return s


def _sheet(s, x, y, filled):
    """邊的表格，依權重排列。回傳 (各列的格子)。"""
    w, gap = 76, 8
    rows, order = {}, []
    names = ('編號', '兩端', 'ra', 'rb')
    for k, n in enumerate(names):
        s.label(x - 14, y + k * 38 + 16, n, fs=15, fill=C.MUTED, anchor='end', mono=n.isascii())
    s.label(x - 14, y - 20, '權重', fs=15, fill=C.MUTED, anchor='end')
    x0 = x
    for wt, seg in _segments(EDGES):
        a = x0
        for e in seg:
            vals = (e, f'{EDGES[e][0]}-{EDGES[e][1]}', RA[e] if filled else '', RB[e] if filled else '')
            rows[e] = [s.cell(x0, y + k * 38, w, 32, v, 'plain' if k == 0 or filled else 'idle', 17) for k, v in enumerate(vals)]
            x0 += w + gap
            order.append(e)
        s.brace(a + 4, x0 - gap - 4, y - 8, str(wt), down=False, fs=17, mono=True)
        x0 += 14
    return rows


def _zones(s, op):
    """所有階段出現過的框。"""
    seen = sorted({g for _, _, r in LOG for g in r}, key=len, reverse=True)
    return {g: s.zone([POS[v] for v in g], 36, op=op if len(g) == 1 else 0) for g in seen}


def phase1():
    """第一階段：依權重分段，先記錄兩端的樹根，再合併。"""
    s = Scene('第一階段依權重 1、2、3、4 分段處理範例的六條邊：每段先把兩端所在框的樹根填進 ra 與 rb，再把整段的邊合併')
    blob = _zones(s, 1)
    g = s.graph(POS, [(a, b, e) for e, (a, b, _) in EDGES.items()], r=22, fs=19, edge='idle', wfs=17)
    rows = _sheet(s, 92, 326, False)
    s.legend(470, 60, [('tealfill', '框的樹根')], fs=15)
    now = s.label(470, 104, '', fs=16, fill=C.V, fw=700, anchor='start')
    shown = set(LOG[0][2])

    def state(roots):
        nonlocal shown
        for q in shown - set(roots):
            blob[q].hide()
        for q in set(roots) - shown:
            blob[q].show()
        shown = set(roots)
        for v in POS:
            g[v].style('tealfill' if v in roots.values() else 'plain')

    state(LOG[0][2])
    s.step('線上是邊的編號，下表依權重由小到大排列。青框是目前連通的點，每個框以樹根代表。一開始每個點各自一個框，樹根是自己。')
    say = {
        1: ('權重 1 只有邊 4。兩端 3 與 4 各自是樹根，填入 `ra` = 3、`rb` = 4。', '合併這一段，3 與 4 進入同一個框，樹根是 3。'),
        2: ('權重 2 有邊 2 與邊 3。邊 3 的兩端是 2 與 4，4 所在的框以 3 為樹根，所以 `rb` = 3。', '兩條都記錄完才合併，1、2、3、4 進入同一個框，樹根是 3。'),
        3: ('權重 3 有邊 5 與邊 6。兩條的兩端都在樹根 3 與樹根 5 的框裡，記錄的內容相同。', '合併這一段，五個點都在同一個框裡，樹根是 3。'),
        4: ('權重 4 只有邊 1。兩端已經在同一個框裡，`ra` 與 `rb` 都是 3。六條邊都記錄完了。', None),
    }
    prev = []
    for k, (wt, seg, _) in enumerate(LOG[:-1]):
        for e in prev:
            g.edge(*EDGES[e][:2]).style('dim')
            for c in rows[e]:
                c.style('dim')
        now.set(text=f'權重 {wt}：記錄樹根')
        for e in seg:
            g.edge(*EDGES[e][:2]).style('on')
            rows[e][0].style('on')
            rows[e][2].text(RA[e])
            rows[e][3].text(RB[e])
            rows[e][2].style('warm')
            rows[e][3].style('warm')
        s.step(say[wt][0])
        if say[wt][1]:
            now.set(text=f'權重 {wt}：合併整段')
            for e in seg:
                g.edge(*EDGES[e][:2]).style('ok')
                rows[e][2].style('ok')
                rows[e][3].style('ok')
            state(LOG[k + 1][2])
            s.step(say[wt][1])
        prev = seg
    return s


def phase2():
    """第二階段：四組詢問，逐段在縮點之間連線。"""
    s = Scene('第二階段逐組檢查範例的四組邊：第一組與第三組在每種權重都沒有形成環，第二組的兩端在同一個縮點，第四組的兩條邊連接同樣的兩個縮點')
    blob = _zones(s, 0)
    for q in blob.values():
        q.hide()
    links = {4: (3, 4), 2: (1, 3), 3: (2, 3), 5: (3, 5), 6: (3, 5), 1: (3, 3)}
    assert all(set(links[e]) == {RA[e], RB[e]} for e in EDGES)
    g = s.graph(POS, [(a, b, e) for e, (a, b) in sorted(links.items(), key=lambda t: t[0])], r=22, fs=19, edge='on', wfs=17, bend={(3, 3): 'up'})
    edge = {e: g.edge(*links[e], 1 if e == 6 else 0) for e in links}
    for x in edge.values():
        x.hide()
    q = s.ops(520, 44, [' '.join(map(str, es)) for es in SETS], w=92, h=34, gap=10, fs=17, heads=('組內的邊', '輸出'))
    now = s.label(520, 246, '', fs=16, fill=C.V, fw=700, anchor='start')
    rows = _sheet(s, 92, 326, True)
    s.step('下表是第一階段的結果。每一組的邊依權重分段檢查，把編號 e 的邊畫在 `ra[e]` 與 `rb[e]` 之間，深青色是這個權重的縮點。')

    def scene(wt, es):
        roots = next(r for x, _, r in LOG if x == wt)
        for z, b in blob.items():
            b.show() if z in roots else b.hide()
        for v in POS:
            g[v].style('tealfill' if v in roots.values() else 'dim')
        for e, x in edge.items():
            x.hide()
        for e, cs in rows.items():
            for i, c in enumerate(cs):
                c.style('dim' if e not in es else 'on' if i == 0 else 'soft')

    say = {
        (0, 1): '第一組依權重排成 4、2、3。先看權重 1 的邊 4：連接 3 與 4，沒有形成環。',
        (0, 2): '換到權重 2，先清空剛才的連線。邊 2 連接 1 與 3，邊 3 連接 2 與 3，沒有形成環。兩段都通過，輸出 `YES`。',
        (1, 4): '第二組只有邊 1，權重 4。`ra` 與 `rb` 都是 3，兩端是同一個縮點，連線繞回自己，輸出 `NO`。',
        (2, 2): '第三組先看權重 2 的邊 2：連接 1 與 3，沒有形成環。',
        (2, 3): '再看權重 3 的邊 6：1、2、3、4 已經縮成一點，邊 6 連接 3 與 5，沒有形成環，輸出 `YES`。',
    }
    for k, es in enumerate(SETS):
        q.now(k)
        res, ok = _phase2(es)
        for j, (wt, row) in enumerate(res):
            now.set(text=f'權重 {wt}')
            scene(wt, [e for e, _ in row])
            last = j == len(res) - 1
            if k == 3:
                edge[5].style('ok').show()
                for c in rows[6]:
                    c.style('dim')
                s.step('第四組的兩條邊權重都是 3。先看邊 5：連接 3 與 5，兩個縮點還沒有連通，合併成功。')
                for i, c in enumerate(rows[6]):
                    c.style('on' if i == 0 else 'soft')
                edge[6].style('bad').show()
                q.out(k, 'NO', C.R)
                s.step('再看邊 6：同樣連接 3 與 5，這兩個縮點剛才已經由邊 5 連通，形成環，輸出 `NO`。')
                continue
            for e, good in row:
                edge[e].style('ok' if good else 'bad').show()
            if last:
                q.out(k, 'YES' if ok else 'NO', C.G if ok else C.R)
            s.step(say[k, wt])
    assert [c for c in OUT] == ['YES', 'NO', 'YES', 'NO']
    return s
