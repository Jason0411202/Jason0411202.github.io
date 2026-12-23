"""1701 Tree Isomorphism II：以重心為根求形狀編號，有兩個重心時切開中間的邊，兩半的編號排序後成對。"""
from itertools import permutations

from viz import C, Scene, rooted, sub, tree_pos

TESTS = [([(1, 2), (2, 3)], [(1, 2), (1, 3)]), ([(1, 2), (2, 3)], [(1, 3), (3, 2)])]
OUT = ['YES', 'YES']
# 自訂的兩棵樹，形狀相同，都有兩個重心
A = [(1, 2), (2, 3), (3, 4), (4, 5), (4, 6)]
B = [(1, 2), (2, 3), (2, 4), (4, 5), (5, 6)]


def _adj(edges):
    adj = {v: [] for v in range(1, len(edges) + 2)}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def _blocks(edges, u):
    """拿掉 u 之後每個連通塊的節點，直接走訪求出。"""
    adj, seen, out = _adj(edges), {u}, []
    for v in adj[u]:
        todo, part = [v], {v}
        seen.add(v)
        for x in todo:
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    part.add(y)
                    todo.append(y)
        out.append(part)
    return out


def _cent(edges):
    """與 AC 程式的 dfsSize 相同，回傳 (依加入順序排列的重心, 子樹大小, 最大的一塊)。"""
    adj, n = _adj(edges), len(edges) + 1
    cent, size, big = [], {}, {}

    def dfs(u, p):
        sz, mx = 1, 0
        for v in adj[u]:
            if v != p:
                k = dfs(v, u)
                sz, mx = sz + k, max(mx, k)
        size[u], big[u] = sz, max(mx, n - sz)
        if big[u] <= n // 2:
            cent.append(u)
        return sz

    dfs(1, 0)
    assert all(big[v] == max(map(len, _blocks(edges, v))) for v in adj)
    return cent, size, big


def _shape(edges, u, p, ids):
    """與 AC 程式的 dfs 相同，回傳 (形狀編號, {點: 編號})。"""
    adj, num = _adj(edges), {}

    def dfs(x, f):
        key = tuple(sorted(dfs(v, x) for v in adj[x] if v != f))
        num[x] = ids.setdefault(key, len(ids))
        return num[x]

    return dfs(u, p), num


def _pair(edges, ids):
    """回傳 (整棵樹的一對編號, 重心, 排序前的編號, {點: 編號})。"""
    cent = _cent(edges)[0]
    if len(cent) == 1:
        a, num = _shape(edges, cent[0], 0, ids)
        return (a, -1), cent, [a], num
    a, x = _shape(edges, cent[0], cent[1], ids)
    b, y = _shape(edges, cent[1], cent[0], ids)
    return (min(a, b), max(a, b)), cent, [a, b], {**x, **y}


def _same(e, f):
    """枚舉重新編號，判斷兩棵無根樹是否同構。"""
    want = {frozenset(x) for x in f}
    n = len(e) + 1
    return any({frozenset(p[v - 1] for v in x) for x in e} == want for p in permutations(range(1, n + 1)))


for _t, _o in zip(TESTS, OUT):
    _ids = {}
    assert ('YES' if _pair(_t[0], _ids)[0] == _pair(_t[1], _ids)[0] else 'NO') == _o and _same(*_t)


def root():
    """範例第一筆：同樣是三個節點的鏈，都以 1 為根時形狀不同。"""
    e, f = TESTS[0]
    ids = {}
    a, b = _shape(e, 1, 0, ids)[0], _shape(f, 1, 0, ids)[0]
    assert (a, b) == (2, 3) and _same(e, f)
    s = Scene('範例第一筆的兩棵樹都是三個節點連成的鏈。都以節點 1 為根時，第一棵是一條往下的鏈，編號是 2，第二棵的根有兩個子節點，編號是 3')
    s.label(0, 26, '無根樹', fs=16, fw=600, anchor='start')
    s.label(0, 128, '以 1 為根', fs=16, fw=600, anchor='start')
    for k, (edges, line, num) in enumerate(((e, (1, 2, 3), a), (f, (2, 1, 3), b))):
        x0 = 130 + k * 300
        pos = {v: (x0 + i * 74, 26) for i, v in enumerate(line)}
        g = s.graph(pos, edges, r=20, fs=17, edge='ink')
        g[1].style('on')
        kids, _ = rooted(edges)
        pos = tree_pos(kids, 1, x0 + (74 if k == 0 else 28), 128, 92, 64)
        g = s.graph(pos, edges, r=20, fs=17, edge='ink')
        g[1].style('on')
        s.label(x0 + (106 if k == 0 else 136), 128, f'根的編號 {num}', fs=16, fw=600, fill=C.R, anchor='start')
    s.line(0, 77, 690, 77, stroke=C.LINE2, sw=1.4, dash='5 5')
    return s


def centroid():
    """只有一個重心的樹，與有兩個重心的樹。"""
    e = [(1, 2), (2, 3), (2, 4), (1, 5), (5, 6), (1, 7)]
    assert _cent(e)[0] == [1] and sorted(map(len, _blocks(e, 1))) == [1, 2, 3]
    assert sorted(_cent(A)[0]) == [3, 4]
    s = Scene('左邊的樹有 7 個節點，拿掉重心 c 之後的三塊各有 3、2、1 個節點，都不超過 3。右邊的樹有 6 個節點，重心 c1 與 c2 相鄰，切開中間的邊後兩側各有 3 個節點')
    pos = {1: (164, 118), 2: (88, 118), 3: (24, 76), 4: (24, 160), 5: (232, 72), 6: (296, 40), 7: (232, 172)}
    for part, (lx, ly, anchor) in zip(_blocks(e, 1), ((56, 202, 'middle'), (308, 100, 'middle'), (274, 172, 'start'))):
        s.zone([pos[v] for v in part], 26, fill=C.VL, stroke=C.VM)
        s.label(lx, ly, f'{len(part)} 個', fs=16, fw=600, fill=C.V, anchor=anchor)
    g = s.graph(pos, e, r=17, fs=16, edge='ink', names={v: 'c' if v == 1 else '' for v in pos})
    g[1].style('on')
    s.label(160, 238, '一個重心，⌊7/2⌋ = 3', fs=16, fw=600)
    pos = {1: (404, 118), 2: (462, 118), 3: (520, 118), 4: (620, 118), 5: (684, 76), 6: (684, 160)}
    for part, x in (((1, 2, 3), 462), ((4, 5, 6), 662)):
        s.zone([pos[v] for v in part], 26, fill=C.VL, stroke=C.VM)
        s.label(x, 202, '3 個', fs=16, fw=600, fill=C.V)
    g = s.graph(pos, A, r=17, fs=16, edge='ink', names={v: 'c' + sub(v - 2) if v in (3, 4) else '' for v in pos})
    for v in (3, 4):
        g[v].style('on')
    s.line(570, 60, 570, 178, stroke=C.R, sw=2, dash='6 5')
    s.label(560, 238, '兩個重心，⌊6/2⌋ = 3', fs=16, fw=600)
    return s


def _key(key):
    return ', '.join(map(str, key)) if key else '空'


def _book(s, x, y, rows, w, h=32, gap=8):
    """map 的表格，左邊是排序後的串列，右邊是編號。"""
    s.label(x, y - 34, 'map', fs=15, fill=C.MUTED, mono=True, anchor='start')
    s.label(x + w / 2, y - 12, '串列', fs=15, fill=C.MUTED)
    s.label(x + w + 40, y - 12, '編號', fs=15, fill=C.MUTED)
    return [(s.cell(x, y + 2 + i * (h + gap), w, h, '', 'idle', 15), s.cell(x + w + 22, y + 2 + i * (h + gap), 36, h, '', 'idle', 16)) for i in range(rows)]


def _write(book, keys, use):
    """寫入並標出這一步用到的編號 use，其餘已經有內容的改回普通樣式。"""
    for i, row in enumerate(book):
        if i in use:
            row[0].text(_key(keys[i]))
            row[1].text(i)
        for c in row:
            c.style('soft' if i in use else 'plain' if c.t.text else 'idle')


def two():
    """自訂的兩棵樹都有兩個重心，DFS 給出的 c1 分別在不同形狀的那一半。"""
    ids = {}
    p, cp, rp, np = _pair(A, ids)
    size = len(ids)
    q, cq, rq, nq = _pair(B, ids)
    assert (cp, rp, cq, rq) == ([4, 3], [1, 3], [4, 2], [3, 1]) and p == q == (1, 3) and size == len(ids) == 4 and _same(A, B)
    assert np == {5: 0, 6: 0, 4: 1, 1: 0, 2: 2, 3: 3} and nq == {6: 0, 5: 2, 4: 3, 1: 0, 3: 0, 2: 1}
    s = Scene('自訂的兩棵樹各有 6 個節點與兩個重心。第一棵樹兩半的編號依序是 1、3，第二棵樹依序是 3、1，排序後都是 1、3，所以同構')
    keys, ya, yb = list(ids), 84, 236
    pa = {1: (24, ya), 2: (84, ya), 3: (144, ya), 4: (232, ya), 5: (292, ya - 34), 6: (292, ya + 34)}
    pb = {1: (24, yb - 34), 3: (24, yb + 34), 2: (84, yb), 4: (172, yb), 5: (232, yb), 6: (292, yb)}
    halves = [[(5, 6, 4), (1, 2, 3)], [(6, 5, 4), (1, 3, 2)]]
    trees = []
    for k, (e, pos) in enumerate(((A, pa), (B, pb))):
        s.label(0, (ya, yb)[k] - 68, f'第{"一二"[k]}棵樹', fs=16, fw=600, anchor='start')
        g = s.graph(pos, e, r=18, fs=16, edge='idle', names={v: '' for v in pos})
        for v in pos:
            g.tag(v, v, 'right' if pos[v][0] == 292 else 'left' if pos[v][0] == 24 and k else 'up', 15, C.MUTED)
        a, b = (cp, cq)[k]
        gap = g.link(a, b, style='bad', dash='6 5', directed=False).hide()
        word = s.label((pos[a][0] + pos[b][0]) / 2, pos[a][1] - 16, '切開', fs=15, fw=600, fill=C.R).hide()
        trees.append((g, pos, gap, word))
    name = [[s.mono(0, 0, '', fs=16, fw=700, fill=C.O) for _ in range(2)] for _ in range(2)]
    cells = []
    for y in (ya, yb):
        s.mono(352, y - 23, f'c{sub(1)}, c{sub(2)}', fs=16, fill=C.INK3, anchor='start')
        s.label(352, y + 25, '排序後', fs=15, fill=C.INK3, anchor='start')
        cells.append([[s.cell(420 + i * 44, y - 42 + j * 48, 38, 38, '', 'idle', 17) for i in range(2)] for j in range(2)])
    book = _book(s, 566, 74, 4, 76)
    s.step('自訂的兩棵樹，各有 6 個節點。灰色數字是節點編號，圓圈中要填入形狀編號。重心拿掉後，每一塊都不超過 3 個節點。')

    def cut(k, cent):
        g, pos, gap, word = trees[k]
        g.edge(*sorted(cent)).hide()
        gap.show()
        word.show()
        for i, v in enumerate(cent):
            g[v].style('warm')
            name[k][i].set(x=pos[v][0], y=pos[v][1] + 34, text=f'c{sub(i + 1)}')

    def half(k, i, num, val):
        g = trees[k][0]
        for v in halves[k][i]:
            g[v].text(num[v])
            g[v].style('soft')
        g[halves[k][i][-1]].style('on')
        cells[k][0][i].text(val)
        cells[k][0][i].style('on')
        _write(book, keys, {num[v] for v in halves[k][i]})

    def rest(k, i):
        trees[k][0][halves[k][i][-1]].style('soft')
        cells[k][0][i].style('soft')

    cut(0, cp)
    s.step('第一棵樹的重心是 4 與 3。DFS 先處理完節點 4，所以它是 c1。切開中間的邊，兩半各有 3 個節點。')
    half(0, 0, np, rp[0])
    s.step('以 c1 為根。節點 5 與 6 是葉節點，編號 0。節點 4 的串列是 0, 0，得到編號 1。')
    rest(0, 0)
    half(0, 1, np, rp[1])
    s.step('以 c2 為根。節點 1 是 0，節點 2 的串列是 0，得到編號 2。節點 3 的串列是 2，得到編號 3。')
    rest(0, 1)
    for c, v in zip(cells[0][1], p):
        c.text(v)
        c.style('ok')
    _write(book, keys, set())
    cut(1, cq)
    s.step('第一棵樹排序後是 1、3。第二棵樹的重心是 4 與 2，也是先處理完節點 4，但這次 c1 在鏈狀的那一半。')
    half(1, 0, nq, rq[0])
    s.step('以 c1 為根。節點 6、5、4 依序得到 0、2、3，每個串列都已經出現過，沿用原本的編號。')
    rest(1, 0)
    half(1, 1, nq, rq[1])
    s.step('以 c2 為根。節點 1 與 3 是 0，節點 2 的串列是 0, 0，沿用編號 1。兩半的編號依序是 3、1，與第一棵樹相反。')
    rest(1, 1)
    for c, v in zip(cells[1][1], q):
        c.text(v)
        c.style('ok')
    _write(book, keys, set())
    s.step('排序後兩棵樹都是 1、3，所以同構。')
    return s


def find():
    """以節點 1 為根，用子樹大小算出拿掉 u 之後每一塊的大小。"""
    cent, size, big = _cent(A)
    n = len(A) + 1
    s = Scene('自訂的第一棵樹有 6 個節點，以節點 1 為根。u = 4 的子樹大小是 3，拿掉之後往下的兩塊各 1 個，上方有 3 個，最大是 3，是重心。u = 2 的子樹大小是 5，往下的一塊有 4 個，上方有 1 個，最大是 4，不是重心')
    for k, u in enumerate((4, 2)):
        x0 = 28 + k * 382
        pos = {1: (x0, 92), 2: (x0 + 68, 92), 3: (x0 + 136, 92), 4: (x0 + 204, 92), 5: (x0 + 272, 50), 6: (x0 + 272, 134)}
        up = [v for v in range(1, u)]
        s.zone([pos[v] for v in up], 27, fill=C.OL, stroke=C.OM)
        assert n - size[u] == len(up)
        parts = [b for b in _blocks(A, u) if 1 not in b]
        for b in parts:
            s.zone([pos[v] for v in b], 27, fill=C.TL, stroke=C.TM)
        g = s.graph(pos, A, r=18, fs=16, edge='ink')
        g[u].style('on')
        s.label(x0 + 122, 14, f'u = {u}，子樹大小 {size[u]}', fs=16, fw=600)
        ux = sum(pos[v][0] for v in up) / len(up)
        s.label(ux if len(up) > 1 else x0 - 26, 40, f'上方 {n} − {size[u]} = {n - size[u]}', fs=15, fw=600, fill=C.O, anchor='middle' if len(up) > 1 else 'start')
        if len(parts) == 2:
            for v in (5, 6):
                s.label(pos[v][0], pos[v][1] + (-40 if v == 5 else 40), '1 個', fs=15, fw=600, fill=C.T)
        else:
            s.label(x0 + 204, 184, f'往下 {len(parts[0])} 個', fs=15, fw=600, fill=C.T)
        good = big[u] <= n // 2
        assert good == (u in cent)
        s.label(x0 + 122, 216, f'最大 {big[u]} {"≤" if good else ">"} {n // 2}，{"是" if good else "不是"}重心', fs=16, fw=700, fill=C.G if good else C.R)
    s.line(355, 4, 355, 226, stroke=C.LINE2, sw=1.4, dash='5 5')
    return s


def run():
    """範例的兩筆測資。"""
    s = Scene('範例兩筆測資的四棵樹都是三個節點的鏈，重心依序是節點 2、1、2、3，以重心為根的編號都是 1，兩筆都輸出 YES')
    rows = []
    for k, (e, f) in enumerate(TESTS):
        ids, y = {}, 66 + k * 152
        s.label(0, y - 54, f'第{"一二"[k]}筆測資', fs=16, fw=600, anchor='start')
        part = []
        for i, edges in enumerate((e, f)):
            pair, cent, raw, num = _pair(edges, ids)
            assert pair == (1, -1) and len(cent) == 1
            line = [v for v in num if v != cent[0]]
            line = [line[0], cent[0], line[1]]
            pos = {v: (24 + i * 196 + j * 60, y) for j, v in enumerate(line)}
            g = s.graph(pos, edges, r=18, fs=16, edge='idle', names={v: '' for v in pos})
            for v in pos:
                g.tag(v, v, 'up', 15, C.MUTED)
            box = [s.cell(40 + i * 196 + j * 48, y + 32, 40, 34, '', 'idle', 16) for j in range(2)]
            part.append((g, cent[0], num, pair, box))
        book = _book(s, 424, y - 18, 2, 68)
        out = s.label(590, y + 22, '', fs=17, fw=700, fill=C.G, anchor='start')
        rows.append((part, book, list(ids), out))
    s.line(0, 145, 700, 145, stroke=C.LINE2, sw=1.4, dash='5 5')
    s.step('範例的兩筆測資。灰色數字是節點編號，圓圈中要填入形狀編號，下方兩格是整棵樹的編號。n = 3，重心拿掉後每一塊最多 1 個節點。')
    assert [r[0][i][1] for r in rows for i in range(2)] == [2, 1, 2, 3]

    def give(k, i):
        part, book, keys, out = rows[k]
        g, c, num, pair, box = part[i]
        for v in num:
            g[v].text(num[v])
            g[v].style('on' if v == c else 'soft')
        for b, v in zip(box, pair):
            b.text(v)
            b.style('soft')
        _write(book, keys, {0, 1})

    def judge(k):
        part, book, keys, out = rows[k]
        for g, c, num, pair, box in part:
            for b in box:
                b.style('ok')
            g[c].style('soft')
        _write(book, keys, set())
        out.set(text=f'相同，輸出 {OUT[k]}')

    rows[0][0][0][0][2].style('warm')
    s.step('第一棵樹拿掉 2 之後，剩下 1 與 3 兩塊，各 1 個節點，所以 2 是重心。拿掉 1 或 3 會留下 2 個節點的一塊。')
    give(0, 0)
    s.step('以 2 為根，1 與 3 是葉節點，編號 0。2 的串列是 0, 0，得到編號 1。只有一個重心，第二項是 -1。')
    give(0, 1)
    s.step('第二棵樹的重心是 1，2 與 3 是葉節點，1 的串列也是 0, 0，沿用編號 1。')
    judge(0)
    s.step('兩棵樹的編號都是 (1, -1)，輸出 `YES`。以節點 1 為根會得到不同的形狀，以重心為根就不會。')
    give(1, 0)
    s.step('第二筆測資先清空 `map`。第一棵樹與前一筆相同，重心是 2，編號是 (1, -1)。')
    give(1, 1)
    s.step('第二棵樹的邊是 1–3 與 3–2，重心是中間的 3，編號也是 (1, -1)。')
    judge(1)
    s.step('編號相同，輸出 `YES`。')
    return s
