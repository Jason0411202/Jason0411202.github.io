"""1134 Prüfer Code：由序列還原樹。箭頭由被移除的節點指向被寫下的鄰居，指進來的箭頭數就是出現次數。"""
import heapq
from itertools import combinations, product

from viz import C, Dsu, Scene

N = 5
CODE = [2, 2, 4]
OUT = [(1, 2), (2, 3), (2, 4), (4, 5)]


def _decode(n, code):
    """與 AC 程式相同。回傳 (每一步的 (處理前的 deg, 處理前的堆, leaf, x), 依序輸出的邊)。"""
    deg = {v: 1 + list(code).count(v) for v in range(1, n + 1)}
    leaves = [v for v in deg if deg[v] == 1]
    heapq.heapify(leaves)
    log, out = [], []
    for x in code:
        state = dict(deg), sorted(leaves)
        leaf = heapq.heappop(leaves)
        out.append((leaf, x))
        deg[x] -= 1
        if deg[x] == 1:
            heapq.heappush(leaves, x)
        log.append((*state, leaf, x))
    out.append((heapq.heappop(leaves), heapq.heappop(leaves)))
    assert not leaves
    return log, out


def _nbrs(edges, v):
    return [a + b - v for a, b in edges if v in (a, b)]


def _encode(n, edges):
    """照題目的規則建構序列。回傳 (每一步的 (移除前的葉節點, leaf, 鄰居), 最後剩下的邊)。"""
    edges, log = list(edges), []
    while len(edges) > 1:
        leaves = [v for v in range(1, n + 1) if len(_nbrs(edges, v)) == 1]
        leaf = leaves[0]
        x = _nbrs(edges, leaf)[0]
        log.append((leaves, leaf, x))
        edges = [e for e in edges if leaf not in e]
    return log, edges[0]


def _trees(n):
    """枚舉節點編號為 1 到 n 的所有樹。"""
    out = set()
    for pick in combinations(list(combinations(range(1, n + 1), 2)), n - 1):
        d = Dsu(range(1, n + 1))
        if all([d.unite(*e) for e in pick]):
            out.add(pick)
    return out


def _tree(edges):
    return tuple(sorted(tuple(sorted(e)) for e in edges))


# 對所有的序列核對：還原出來的都是樹、彼此不同、涵蓋所有的樹，而且重新建構會得到原本的序列；
# 每一步的堆都是目前那棵樹的葉節點，deg 都是 1 加上剩下的序列中出現的次數
for _n in (3, 4, 5, 6):
    _seen = set()
    for _code in product(range(1, _n + 1), repeat=_n - 2):
        _log, _out = _decode(_n, _code)
        _seen.add(_tree(_out))
        assert [x for *_, x in _encode(_n, _out)[0]] == list(_code)
        _gone = set()
        for _i, (_deg, _heap, _leaf, _x) in enumerate(_log):
            _rest = [v for v in range(1, _n + 1) if v not in _gone]
            assert all(_deg[v] == 1 + _code[_i:].count(v) == len(_nbrs(_out[_i:], v)) for v in _rest)
            assert _heap == [v for v in _rest if v not in _code[_i:]] == _encode(_n, _out)[0][_i][0] and len(_heap) >= 2
            assert _x not in _gone and _x != _leaf
            _gone.add(_leaf)
    assert len(_seen) == _n ** (_n - 2) and _seen == _trees(_n)

LOG, EDGES = _decode(N, CODE)
STEPS, LAST = _encode(N, OUT)
assert _tree(EDGES) == _tree(OUT) and EDGES == [(1, 2), (3, 2), (2, 4), (4, 5)]
assert [x for *_, x in STEPS] == CODE and [leaf for _, leaf, _ in STEPS] == [1, 3, 2] and LAST == (4, 5)

POS = {1: (62, 40), 3: (62, 190), 2: (202, 115), 4: (342, 115), 5: (482, 115)}
SIDE = {1: 'up', 2: 'up', 3: 'down', 4: 'up', 5: 'up'}


def encode():
    """由範例的樹建構序列，再由箭頭看出度數等於出現次數加 1。"""
    s = Scene('範例的樹依序移除 1、3、2，寫下 2、2、4，最後剩下 4 與 5。每條邊畫成由被移除的節點指向寫下的節點的箭頭，指進節點 2 的箭頭有 2 個，再加上另外一條邊，度數是 3')
    g = s.graph(POS, OUT, r=22, fs=19, edge='ink')
    arrow = {(leaf, x): g.link(leaf, x, 0, 'on', dash=None).hide() for _, leaf, x in STEPS}
    calc = {v: g.tag(v, '', SIDE[v], fs=17, color=C.INK, d=22 if v == 2 else 17) for v in POS}
    s.label(62, 272, '序列', fs=16, fill=C.MUTED)
    tray = s.tray(98, 247, 3, w=44, h=36)
    note = s.label(270, 272, '', fs=16, fw=600, anchor='start', fill=C.O)
    slot = []
    for v in STEPS[0][0]:
        g[v].style('soft')
    s.step('範例的樹。淺紫色是葉節點，也就是只連著一條邊的節點。每一步移除編號最小的葉節點，把這個節點的鄰居寫進下方的序列。')
    say = ['葉節點是 1、3、5，移除最小的 1，把鄰居 2 寫進序列。這條邊改畫成箭頭，由被移除的 1 指向被寫下的 2。',
           '葉節點剩下 3、5，移除較小的 3，再把鄰居 2 寫進序列。這時 2 只剩下連到 4 的一條邊，也成為葉節點。',
           '葉節點是 2、5，移除較小的 2，把鄰居 4 寫進序列。']
    for k, (leaves, leaf, x) in enumerate(STEPS):
        for v in POS:
            if g[v].st != 'dim':
                g[v].style('soft' if v in leaves else 'plain')
        if slot:
            slot[-1].style('pale')
            arrow[STEPS[k - 1][1:]].style('idle')
        g[leaf].style('on')
        s.phase(650)
        g.edge(leaf, x).hide()
        arrow[leaf, x].show()
        c = s.cell(POS[x][0] - 22, POS[x][1] - 18, 44, 36, x, 'on', 18).hide()
        s.phase(500)
        c.show()
        s.phase(120)
        c.move(*tray.slot(k))
        slot.append(c)
        s.phase(600)
        g[leaf].style('dim')
        rest = STEPS[k + 1][0] if k + 1 < len(STEPS) else list(LAST)
        for v in rest:
            g[v].style('soft')
        s.step(say[k])
    slot[-1].style('pale')
    arrow[STEPS[-1][1:]].style('idle')
    g.edge(*LAST).style('warm')
    note.set(text='4-5 沒有寫進序列')
    s.step('只剩下 4 與 5 兩個節點，到此停止。連接這兩個節點的邊沒有寫進序列，標成橙色。')

    def look(v, cap):
        note.set(text='出現次數 + 1 = 度數', fill=C.INK3)
        for u in POS:
            g[u].style('on' if u == v else 'plain')
        for (a, b), e in arrow.items():
            e.style('on' if b == v else 'warm' if a == v else 'idle')
        g.edge(*LAST).style('warm' if v in LAST else 'idle')
        for c, x in zip(slot, CODE):
            c.style('on' if x == v else 'pale')
        into, deg = CODE.count(v), len(_nbrs(OUT, v))
        assert into == sum(b == v for _, b in arrow) and into + 1 == deg
        for u in POS:
            calc[u].set(text=f'{into} + 1 = {deg}' if u == v else '')
        s.step(cap)

    look(2, '看節點 2。紫色箭頭指進來 2 次，所以 2 在序列中出現 2 次；另外還有 2 自己被移除時的橙色箭頭，度數是 2 + 1 = 3。')
    look(4, '再看節點 4。紫色箭頭指進來 1 次，所以 4 出現 1 次；4 留到最後，另外一條是橙色的 4-5，度數是 1 + 1 = 2。')
    for v in POS:
        g[v].style('plain')
        calc[v].set(text=f'{CODE.count(v)} + 1 = {len(_nbrs(OUT, v))}')
    for e in arrow.values():
        e.style('ink')
    g.edge(*LAST).style('ink')
    for c in slot:
        c.style('pale')
    s.step('五個節點都一樣：指進來的箭頭數是出現次數，加上另外的一條邊，就是度數。沒有出現的 1、3、5 度數是 1。')
    return s


def leaf():
    """移除 1 之後：樹上的葉節點，與沒有在剩下的序列中出現的節點相同。"""
    deg, heap, out, x = LOG[1]
    rest = [v for v in range(1, N + 1) if v != LOG[0][2]]
    assert STEPS[1] == (heap, out, x) == ([3, 5], 3, 2)
    s = Scene('左邊是移除節點 1 之後的樹，葉節點是 3 與 5；右邊是剩下的序列 2 4，沒有出現的節點同樣是 3 與 5，其中最小的 3 就是這一步被移除的節點')
    k = 0.62
    pos = {v: (12 + a * k, 42 + b * k) for v, (a, b) in POS.items()}
    s.label(168, 8, '建構時：移除 1 之後的樹', fs=16, fw=700)
    g = s.graph(pos, OUT, r=18, fs=17, edge='ink')
    g[1].style('dim')
    g.edge(1, 2).style('dim')
    for v in heap:
        g[v].style('ok')
    s.label(168, 232, '葉節點是 3、5', fs=17, fw=700, fill=C.G)
    s.line(354, 0, 354, 244, stroke=C.LINE, dash='4 5')
    s.label(540, 8, '還原時：剩下的序列', fs=16, fw=700)
    row = s.cells(468, 34, CODE, 42, 6, 'plain', 18, 34)
    row[0].style('dim')
    s.brace(row[1].x, row[2].x + 42, 74, '還沒處理', fs=14)
    t = s.table(400, 114, [[CODE[1:].count(v) for v in rest], [deg[v] for v in rest]], w=48, h=32, gap=5, fs=17, style='plain',
                rows=['出現次數', '度數'], cols=rest, corner='節點', headfs=15)
    for j, v in enumerate(rest, 1):
        if v in heap:
            t[1, j].style('ok')
            t[2, j].style('ok')
            t.cols[j - 1].set(fill=C.G)
    s.label(540, 232, '沒有出現的是 3、5', fs=17, fw=700, fill=C.G)
    return s


def run():
    """範例：由序列 2 2 4 還原出四條邊。"""
    s = Scene('由序列 2 2 4 還原樹：依序取出葉節點 1、3、2，連上邊 1-2、3-2、2-4，堆中最後剩下 4 與 5，再連上 4-5')
    row = s.arr(98, 34, CODE, size=44, h=36, first=0, name='code', style='plain', fs=18)
    p = row.pointer(0, 'i', up=False)
    p.hide()
    q = s.queue(338, 34, 3, w=44, h=36, key=lambda v: v, fs=18)
    s.mono(326, 60, 'leaves', fs=15, fill=C.MUTED, anchor='end')
    s.label(q.tray.x + q.tray.width / 2, 100, '最左邊的編號最小', fs=14, fill=C.MUTED)
    pos = {v: (a - 12, b + 118) for v, (a, b) in POS.items()}
    g = s.graph(pos, OUT, r=22, fs=19, edge='on')
    for e in OUT:
        g.edge(*e).hide()
    deg = dict(LOG[0][0])
    tag = {v: g.tag(v, f'deg {deg[v]}', SIDE[v], fs=16, color=C.INK3, d=16) for v in pos}
    s.label(560, 98, '輸出', fs=14, fill=C.MUTED)
    out = [s.cell(526, 114 + 44 * k, 68, 36, '', 'ghost', 17) for k in range(N - 1)]
    s.step('`code` 是輸入的序列，下方是還沒有連上邊的五個節點。節點旁的 `deg` 是出現次數加 1，例如 2 出現兩次，`deg` 是 3。')
    for v in LOG[0][1]:
        q.push(v)
        g[v].style('soft')
    s.step('`deg` 是 1 的 1、3、5 是葉節點，標成淺紫色並放進 `leaves`。每次都從最左邊取出編號最小的一個。')

    cap = [('`x` = `code[0]` = 2。取出最小的葉節點 1，1 的鄰居就是 `x`，連上邊 1-2。1 已經移除，標成灰色。',
            '處理完這個 2，`deg[2]` 由 3 減為 2。後面的 `code[1]` 還有一個 2，所以 2 還不是葉節點。'),
           ('`x` = `code[1]` = 2。取出最小的葉節點 3，連上邊 3-2。',
            '`deg[2]` 由 2 減為 1，後面只剩一個 4，2 不會再出現。2 成為新的葉節點，放進 `leaves`。'),
           ('`x` = `code[2]` = 4。2 雖然較晚放進 `leaves`，編號卻比 5 小，所以先取出 2，連上邊 2-4。',
            '`deg[4]` 由 2 減為 1，4 成為葉節點，放進 `leaves`。序列處理完畢，還沒移除的節點只剩 4 與 5。')]

    def connect(a, b, k):
        g.edge(a, b).style('on').show()
        out[k].text(f'{a} {b}').style('soft')

    for i, (d, heap, u, x) in enumerate(LOG):
        assert d == deg and q.values() == heap
        for v in pos:
            tag[v].set(fill=C.FAINT if g[v].st == 'dim' else C.INK3)
        if i:
            g.edge(*EDGES[i - 1]).style('ok')
            out[i - 1].style('ok')
            row[i - 1].style('dim')
        row.point(p, i).show()
        row[i].style('on')
        q[0].style('on')
        g[u].style('on')
        s.phase(700)
        assert q.pop() == u
        connect(u, x, i)
        s.phase(600)
        g[u].style('dim')
        tag[u].set(fill=C.FAINT)
        s.step(cap[i][0])
        deg[x] -= 1
        tag[x].set(text=f'deg {deg[x]}', fill=C.O)
        row[i].style('dim')
        g.edge(u, x).style('ok')
        out[i].style('ok')
        if deg[x] == 1:
            s.phase(600)
            q.push(x)
            g[x].style('soft')
        s.step(cap[i][1])
    a, b = EDGES[-1]
    p.hide()
    assert q.values() == [a, b]
    for v in pos:
        tag[v].set(fill=C.FAINT if g[v].st == 'dim' else C.INK3)
    for v in (a, b):
        g[v].style('on')
        q[0].style('on')
        s.phase(400)
        q.pop()
    connect(a, b, N - 2)
    s.step('建構時最後剩下的兩個節點由一條邊相連，這條邊沒有寫進序列。取出 `leaves` 中的 4 與 5，補上邊 4-5。')
    for v in pos:
        g[v].style('ok')
        tag[v].set(text='')
    for e in OUT:
        g.edge(*e).style('ok')
    out[-1].style('ok')
    s.step('四條邊連成原本的樹。程式的第二行是 `3 2`，範例寫成 `2 3`，是同一條邊，順序不影響答案。')
    return s


def pairs():
    """n = 4 的 16 種序列與還原出的 16 棵樹。"""
    s = Scene('節點數是 4 時，長度 2 的序列共有 16 種，逐一還原得到 16 棵互不相同的樹，恰好是節點編號為 1 到 4 的所有樹')
    w, h, seen = 168, 112, set()
    for a, b in product(range(1, 5), repeat=2):
        x, y = (b - 1) * w, (a - 1) * h
        _, edges = _decode(4, (a, b))
        seen.add(_tree(edges))
        s.rect(x, y, w - 8, h - 8, fill=C.WHITE, stroke=C.LINE, rx=8)
        for k, v in enumerate((a, b)):
            s.cell(x + 8 + k * 27, y + 9, 24, 26, v, 'soft', 15, 4)
        pos = {1: (x + 86, y + 26), 2: (x + 138, y + 26), 3: (x + 86, y + 78), 4: (x + 138, y + 78)}
        g = s.graph(pos, edges, r=12, fs=14, edge='ink')
        for v in pos:
            if len(_nbrs(edges, v)) > 1:
                g[v].style('teal')
    assert len(seen) == 16 == len(_trees(4))
    return s
