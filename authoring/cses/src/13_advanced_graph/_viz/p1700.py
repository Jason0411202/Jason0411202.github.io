"""1700 Tree Isomorphism I：由下往上替每一種子樹形狀編號，兩棵樹共用同一個 map，最後比較兩個根的編號。"""
from itertools import permutations

from viz import C, Scene, rooted, tree_pos

TESTS = [([(1, 2), (2, 3)], [(1, 2), (1, 3)]), ([(1, 2), (2, 3)], [(1, 3), (3, 2)])]
OUT = ['NO', 'YES']
# 自訂的兩棵樹，子樹的左右順序不同
A = [(1, 2), (1, 3), (1, 4), (2, 5), (2, 6), (3, 7)]
B = [(1, 2), (1, 3), (1, 4), (2, 5), (4, 6), (4, 7)]


def _ahu(edges, ids):
    """與 AC 程式相同，回傳 {點: 編號}，以及依完成順序排列的 [(點, 排序前的串列, 是不是新的編號), …]。"""
    kids, _ = rooted(edges)
    num, log = {}, []

    def dfs(u):
        raw = [dfs(v) for v in kids.get(u, [])]
        key = tuple(sorted(raw))
        log.append((u, raw, key not in ids))
        num[u] = ids.setdefault(key, len(ids))
        return num[u]

    dfs(1)
    return num, log


def _same(e, f):
    """枚舉第一棵樹的重新編號（根固定是 1），判斷兩棵有根樹是否同構。"""
    n = len(e) + 1
    want = {frozenset(x) for x in f}
    return any({frozenset({1: 1, **dict(zip(range(2, n + 1), p))}[v] for v in x) for x in e} == want for p in permutations(range(2, n + 1)))


def _solve(e, f):
    ids = {}
    x, lx = _ahu(e, ids)
    y, ly = _ahu(f, ids)
    assert (x[1] == y[1]) == _same(e, f)
    return ids, x, lx, y, ly


for _t, _o in zip(TESTS, OUT):
    _r = _solve(*_t)
    assert ('YES' if _r[1][1] == _r[3][1] else 'NO') == _o


def _tree(s, edges, x, y, dx, dy, r, edge='ink'):
    kids, _ = rooted(edges)
    pos = tree_pos(kids, 1, x, y, dx, dy)
    return s.graph(pos, edges, r=r, fs=17, edge=edge, names={v: '' for v in pos}), pos


def _book(s, x, y, rows, w=92, h=32, gap=8):
    """map 的表格：左邊是排序後的串列，右邊是編號。回傳寫入一列的函式與每一列的方格。"""
    s.label(x, y - 32, 'map', fs=15, fill=C.MUTED, mono=True, anchor='start')
    s.label(x + w / 2, y - 12, '串列', fs=15, fill=C.MUTED)
    s.label(x + w + 46, y - 12, '編號', fs=15, fill=C.MUTED)
    out = []
    for i in range(rows):
        yy = y + 2 + i * (h + gap)
        key = s.cell(x, yy, w, h, '', 'idle', 15)
        val = s.cell(x + w + 28, yy, 36, h, '', 'idle', 16)
        out.append((key, val))
    return out


def _key(key):
    return ', '.join(map(str, key)) if key else '空'


def order():
    """交換左右子樹，形狀不變；排序後的串列相同。"""
    e, f = [(1, 2), (1, 3), (2, 4)], [(1, 2), (1, 3), (3, 4)]
    ids = {(): 0, (0, 0): 1, (0,): 2}  # 與自訂例子的編號一致
    s = Scene('左邊的根由左到右有編號 2 與 0 的子樹，右邊的根由左到右有編號 0 與 2 的子樹，排序後都是 0、2，代表同一種形狀')
    for k, edges in enumerate((e, f)):
        num, log = _ahu(edges, ids)
        raw = log[-1][1]
        assert raw == [[2, 0], [0, 2]][k] and num[1] == 3 and _same(e, f)
        g, pos = _tree(s, edges, 110 + k * 380, 28, 100, 72, 22)
        for v in pos:
            g[v].text('u' if v == 1 else num[v])
            g[v].style('plain' if v == 1 else 'on' if v in (2, 3) else 'soft')
        cx = 160 + k * 380
        for i, v in enumerate(raw):
            s.cell(cx - 124 + i * 46, 222, 40, 38, v, 'soft', 17)
        s.arrow(cx - 26, 241, cx + 26, 241, stroke=C.INK3, sw=2, head=8)
        for i, v in enumerate(sorted(raw)):
            s.cell(cx + 38 + i * 46, 222, 40, 38, v, 'ok', 17)
        s.label(cx - 81, 282, '由左到右', fs=15, fill=C.INK3)
        s.label(cx + 81, 282, '排序後', fs=15, fill=C.G, fw=600)
    s.arrow(326, 100, 374, 100, stroke=C.INK3, sw=2.2, head=9)
    s.arrow(374, 100, 326, 100, stroke=C.INK3, sw=2.2, head=9)
    s.label(350, 76, '左右交換', fs=15, fw=600)
    return s


def pairing():
    """兩個根的子樹依編號一一配對。"""
    ids, x, lx, y, ly = _solve(A, B)
    left, right = lx[-1][1], ly[-1][1]
    assert left == [1, 2, 0] and right == [2, 0, 1]
    col = {0: (C.TL, C.TM, 'teal', C.T), 1: (C.VL, C.VM, 'soft', C.V), 2: (C.OL, C.OM, 'warm', C.O)}
    s = Scene('根 u 的三棵子樹編號是 1、2、0，根 w 的三棵子樹編號是 2、0、1，編號相同的子樹兩兩配對')
    at = {}
    for k, (name, raw) in enumerate((('u', left), ('w', right))):
        cx = 172 + k * 376
        for i, v in enumerate(raw):
            tx = cx + (i - 1) * 104
            fill, stroke, st, _ = col[v]
            s.line(cx, 40, tx, 104, stroke=C.INK3, sw=2)
            s.zone([(tx, 116), (tx - 26, 168), (tx + 26, 168)], 14, fill=fill, stroke=stroke)
            s.mono(tx, 152, v, fs=20, fw=700, fill=col[v][3])
            at[k, v] = tx
        s.cell(cx - 23, 17, 46, 46, name, 'plain', 20, rx=23)
    deep = {1: 74, 2: 24, 0: 46}
    for v in (1, 0, 2):
        x1, x2, y0 = at[0, v], at[1, v], 190
        d = deep[v]
        s.path(f'M{x1} {y0}V{y0 + d}H{x2}V{y0}', stroke=col[v][3], sw=2.2)
    return s


def run():
    """自訂的兩棵樹：由下往上編號，map 由兩棵樹共用。"""
    ids, x, lx, y, ly = _solve(A, B)
    assert x == {5: 0, 6: 0, 2: 1, 7: 0, 3: 2, 4: 0, 1: 3} and y[1] == 3
    s = Scene('自訂的兩棵樹各有 7 個節點。第一棵樹依序得到編號 0、1、2、3，第二棵樹的每一種串列都已經出現過，根的編號也是 3，所以同構')
    s.label(116, 14, '第一棵樹', fs=16, fw=600)
    s.label(368, 14, '第二棵樹', fs=16, fw=600)
    ga, _ = _tree(s, A, 32, 54, 56, 68, 20, 'idle')
    gb, _ = _tree(s, B, 284, 54, 56, 68, 20, 'idle')
    book = _book(s, 530, 50, 4)
    say = s.label(242, 248, '', fs=16, fw=600)
    s.step('自訂的兩棵樹，各有 7 個節點。每個節點都要等所有子節點編好號碼，所以由下往上處理。`map` 一開始是空的。')
    keys = list(ids)
    marked = []

    def clear():
        for cell, st in marked:
            cell.style(st)
        marked.clear()

    def give(g, num, nodes, main):
        """nodes 是這一步得到編號的節點，main 是主要說明的節點，串列與對應的那一列一起上色。"""
        clear()
        for v in nodes:
            g[v].text(num[v])
            g[v].style('on' if v == main else 'soft')
            marked.append((g[v], 'soft'))
        i = num[main]
        k, v = book[i]
        k.text(_key(keys[i]))
        v.text(i)
        for c in (k, v):
            c.style('on')
            marked.append((c, 'plain'))

    raw = {u: r for u, r, _ in lx}
    give(ga, x, [5, 6], 6)
    ga[5].style('on')
    say.set(text='葉節點：空串列 → 0')
    s.step('先走到最左邊的兩個葉節點。它們沒有子節點，串列是空的。空串列第一次出現，編號是 0。')
    give(ga, x, [2], 2)
    assert raw[2] == [0, 0]
    say.set(text='子節點編號 0, 0 → 新編號 1')
    s.step('它們的父節點有兩個編號 0 的子節點，串列是 0, 0。`map` 目前有 1 筆資料，所以新的編號是 1。')
    give(ga, x, [7, 3], 3)
    assert raw[3] == [0]
    say.set(text='子節點編號 0 → 新編號 2')
    s.step('中間的子樹：葉節點沿用編號 0。它的父節點的串列只有一個 0，與 0, 0 不同，得到新的編號 2。')
    give(ga, x, [4, 1], 1)
    assert raw[1] == [1, 2, 0]
    say.set(text='子節點編號 1, 2, 0 → 排序成 0, 1, 2 → 新編號 3')
    s.step('根由左到右的子節點編號是 1、2、0，排序後是 0, 1, 2，第一次出現，得到編號 3。')
    raw = {u: r for u, r, new in ly}
    assert not any(new for _, _, new in ly)
    give(gb, y, [5, 2], 2)
    say.set(text='子節點編號 0 → 沿用編號 2')
    s.step('第二棵樹使用同一個 `map`。最左邊的葉節點是 0，它的父節點的串列是 0，已經出現過，沿用編號 2。')
    give(gb, y, [3, 6, 7, 4], 4)
    say.set(text='子節點編號 0, 0 → 沿用編號 1')
    s.step('中間的葉節點是 0。右邊的子樹有兩個葉節點，串列 0, 0 出現過，沿用編號 1。')
    give(gb, y, [1], 1)
    assert raw[1] == [2, 0, 1]
    say.set(text='子節點編號 2, 0, 1 → 排序成 0, 1, 2 → 沿用編號 3')
    s.step('根由左到右的子節點編號是 2、0、1，順序與第一棵樹不同，但排序後同樣是 0, 1, 2，沿用編號 3。')
    clear()
    for g in (ga, gb):
        g[1].style('ok')
    say.set(text='兩個根的編號都是 3，同構', fill=C.G)
    s.step('兩個根的編號相同，所以兩棵樹同構。')
    return s


def sample():
    """範例的兩筆測資。"""
    s = Scene('範例第一筆測資的兩個根編號是 2 與 3，輸出 NO。第二筆測資先清空 map，兩個根編號都是 2，輸出 YES')
    part = []
    for k, (e, f) in enumerate(TESTS):
        x0 = k * 378
        ids, x, lx, y, ly = _solve(e, f)
        s.label(x0 + 84, 14, f'第{"一二"[k]}筆測資', fs=16, fw=600)
        ga, pa = _tree(s, e, x0 + 32, 58, 60, 62, 19, 'idle')
        gb, pb = _tree(s, f, x0 + (102 if k == 0 else 124), 58, 50, 62, 19, 'idle')
        for g, p in ((ga, pa), (gb, pb)):
            for v in p:
                g.tag(v, v, 'left' if v == 1 or len(p) and p[v][0] <= p[1][0] else 'right', 15, C.MUTED)
        book = _book(s, x0 + 200, 62, len(ids), w=64)
        ans = s.label(x0 + 84, 222, '', fs=17, fw=700)
        part.append((ga, gb, book, ans, list(ids), x, lx, y, ly))
    s.line(357, 6, 357, 236, stroke=C.LINE2, sw=1.4, dash='5 5')
    s.step('範例的兩筆測資。圓圈旁的灰色數字是節點編號，圓圈中要填入形狀編號，每筆測資各有自己的 `map`。')

    def fill(k, side, new):
        ga, gb, book, ans, keys, x, lx, y, ly = part[k]
        g, num = (ga, x) if side == 0 else (gb, y)
        for v in num:
            g[v].text(num[v])
            g[v].style('on' if v == 1 else 'soft')
        if side:
            ga[1].style('soft')
        for i, (a, b) in enumerate(book):
            if i in new:
                a.text(_key(keys[i]))
                b.text(i)
            for c in (a, b):
                c.style('soft' if i in new else 'plain' if a.t.text else 'idle')

    def fresh(log, num):
        return [num[u] for u, _, new in log if new]

    def judge(k):
        ga, gb, book, ans, keys, x, lx, y, ly = part[k]
        good = x[1] == y[1]
        for g in (ga, gb):
            g[1].style('ok' if good else 'bad')
        for a, b in book:
            a.style('plain')
            b.style('plain')
        ans.set(text=f'{x[1]} {"=" if good else "≠"} {y[1]}，輸出 {OUT[k]}', fill=C.G if good else C.R)
        assert ('YES' if good else 'NO') == OUT[k]

    for k in range(2):
        ga, gb, book, ans, keys, x, lx, y, ly = part[k]
        fill(k, 0, fresh(lx, x))
        assert (x[3], x[2], x[1]) == (0, 1, 2)
        s.step(['第一棵樹是一條鏈，由下往上依序得到 0、1、2，根的編號是 2。', '第二筆測資重新開始編號，`map` 是空的。第一棵樹是同樣的鏈，根的編號是 2。'][k])
        fill(k, 1, fresh(ly, y))
        assert y == [{2: 0, 3: 0, 1: 3}, {2: 0, 3: 1, 1: 2}][k]
        s.step(['第二棵樹的根有兩個葉節點，串列 0, 0 第一次出現，根的編號是 3。', '第二棵樹的中間節點是 3，形狀仍然是一條鏈，每個串列都出現過，根的編號也是 2。'][k])
        judge(k)
        s.step(['兩個根的編號 2 與 3 不同，形狀不同，輸出 `NO`。', '兩個根的編號相同，輸出 `YES`。'][k])
    return s
