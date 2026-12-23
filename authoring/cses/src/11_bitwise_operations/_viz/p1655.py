from viz import *

A = [5, 1, 5, 9]
P = [0]
for _v in A:
    P.append(P[-1] ^ _v)
assert P == [0, 5, 4, 1, 8]
B = 4


def _bits(v):
    return [v >> b & 1 for b in range(B - 1, -1, -1)]


def prefix():
    s = Scene('子陣列 1 5 9 的 XOR 和：前綴 P_4 是 5 1 5 9 的 XOR，P_1 是 5，兩者 XOR 之後第 1 個元素 5 出現兩次而抵消，剩下 1 5 9')
    rows = [('P_4 = 8', 4, 24), ('P_1 = 5', 1, 88)]
    for name, k, y in rows:
        s.mono(118, y + 22, name, fs=17, anchor='end', fw=700)
        a = s.cells(140, y, A[:k], size=46, gap=10, style='pale', h=44, fs=20)
        a[0].style('bad')
    y = 176
    s.line(20, 154, 560, 154, stroke=C.LINE, sw=1.4)
    s.mono(118, y + 22, 'XOR', fs=17, anchor='end', fw=700)
    g = s.cells(140, y, A, size=46, gap=10, style='ok', h=44, fs=20)
    g[0].text('0').style('ghost')
    assert P[4] ^ P[1] == A[1] ^ A[2] ^ A[3] == 13
    s.mono(378, y + 22, '8 XOR 5 = 13', fs=18, anchor='start', fw=700, fill=C.G)
    s.label(378, 46, '4 個元素全部 XOR', fs=14, fill=C.INK3, anchor='start')
    s.label(378, 110, '只有第 1 個元素', fs=14, fill=C.INK3, anchor='start')
    s.label(186, 240, '出現兩次，抵消成 0', fs=14, fill=C.R, anchor='end', fw=500)
    s.brace(196, 354, 226, '', color=C.G)
    s.label(196, 250, '只出現一次，留下 1 XOR 5 XOR 9', fs=14, fill=C.G, anchor='start', fw=500)
    return s


def high():
    s = Scene('高位元優先的理由：第 3 個位元單獨的值 8，比較低的三個位元全部加起來的 4 + 2 + 1 = 7 還要大')
    u = 46
    s.mono(98, 38, '1000', fs=20, anchor='end', fw=700)
    s.mono(98, 98, '0111', fs=20, anchor='end', fw=700)
    s.cell(120, 18, 8 * u, 40, '8', 'soft', 19)
    x = 120
    for v in (4, 2, 1):
        s.cell(x, 78, v * u, 40, v, 'plain', 19)
        x += v * u
    s.line(120 + 7 * u, 8, 120 + 7 * u, 128, stroke=C.O, sw=2, dash='5 4')
    s.mono(120 + 8 * u + 12, 38, '= 8', fs=17, anchor='start', fw=600)
    s.mono(120 + 8 * u + 12, 98, '= 7', fs=17, anchor='start', fw=600)
    return s


def run():
    s = Scene('範例 5 1 5 9 的前綴 XOR 依序為 0、5、4、1、8，每個前綴先在二進位 Trie 中由高位往低位查詢，盡量走相反的位元，再插入 Trie；最大值 13 來自 8 XOR 5')
    names = {}
    kids = {}
    for v in sorted(P[:4]):  # 最後一個前綴查詢之後不再有查詢，圖上不畫它的插入
        node = ''
        for c in _bits(v):
            nx = node + str(c)
            if nx not in kids.setdefault(node, []):
                kids[node].append(nx)
            node = nx
    pos = tree_pos(kids, '', x=60, y=112, dx=116, dy=62)
    edges = [(a, b, b[-1]) for a in kids for b in kids[a]]
    prow = s.arr(96, 20, P, size=46, gap=8, first=0, name='P', style='dim', h=40, fs=18)
    va = s.var(440, 23, 'ans', 0, w=52, h=34, style='idle')
    g = s.graph(pos, edges, r=10, fs=12, names={v: '' for v in pos}, wfs=16)
    leaf = {}
    for v in P[:4]:
        k = ''.join(map(str, _bits(v)))
        leaf[k] = s.mono(pos[k][0], pos[k][1] + 25, v, fs=17, fw=700, fill=C.INK3)
    for v in pos:
        if v:
            g[v].hide()
            g.edge(v[:-1], v).hide()
    for t in leaf.values():
        t.hide()
    x0 = 566
    s.label(x0 + 58, 100, '由高位到低位', fs=13, fill=C.MUTED)
    labs = ['P_r', '選的數', 'XOR']
    grid = []
    for i, name in enumerate(labs):
        y = 116 + i * 52
        grid.append(s.cells(x0, y, [''] * B, size=26, gap=4, h=34, style='ghost', fs=17))
        s.label(x0 - 8, y + 17, name, fs=14, fill=C.MUTED, anchor='end')
    tok = g.token('', r=8).hide()
    made = {''}

    def insert(v):
        node = ''
        new = []
        for c in _bits(v):
            node += str(c)
            if node not in made:
                made.add(node)
                g[node].show().style('warm')
                g.edge(node[:-1], node).show().style('warm')
                new.append(node)
        leaf[node].show().set(fill=C.O)
        return new

    def calm(vs):
        for v in vs:
            g[v].style('plain')
            g.edge(v[:-1], v).style('ink')
        for t in leaf.values():
            t.set(fill=C.INK3)

    prow[0].style('soft')
    new = insert(0)
    s.step('上排是前綴 XOR，P_0 = 0。下方是 Trie：從根往下走，邊上的 0 與 1 依序是第 3 到第 0 個位元，葉子下方是存入的數。先插入 P_0 = 0，也就是 0000。')
    ans = 0
    for r in range(1, 5):
        calm(new)
        va.set(style='idle')
        prow[r - 1].style('pale')
        prow[r].style('on')
        v = P[r]
        for k, c in enumerate(_bits(v)):
            grid[0][k].text(c).style('soft')
            grid[1][k].text('').style('ghost')
            grid[2][k].text('').style('ghost')
        tok.move(*g.pos['']).show()
        s.phase(520)
        node, res, path, forced = '', 0, [], []
        for k, c in enumerate(_bits(v)):
            want = node + str(1 - c)
            ok = want in made
            nx = want if ok else node + str(c)
            res = res * 2 + ok
            if not ok:
                forced.append(B - 1 - k)
            g.edge(node, nx).style('on' if ok else 'warm')
            g[nx].style('soft' if ok else 'warm')
            tok.move(*g.pos[nx])
            grid[1][k].text(nx[-1]).style('soft' if ok else 'warm')
            grid[2][k].text(int(ok)).style('okfill' if ok else 'plain')
            path.append(nx)
            node = nx
            s.phase(430)
        pick = int(node, 2)
        assert res == v ^ pick == max(v ^ q for q in P[:r])
        leaf[node].set(fill=C.V)
        old = ans
        ans = max(ans, res)
        if ans > old:
            va.set(ans, 'warm')
        j = max(q for q in range(r) if P[q] == pick)
        sub = A[j:r]
        t = sub[0]
        for q in sub[1:]:
            t ^= q
        assert t == res
        f = '每一位都走得到相反的邊' if not forced else f'第 {"、".join(map(str, forced))} 位沒有相反的邊，只能走相同的（橙色）'
        s.step(f'查詢 P_{r} = {v}：{f}。走到 {pick}，也就是 P_{j}，{v} XOR {pick} = {res}，對應子陣列 {"、".join(map(str, sub))}。' + (f'`ans` 更新為 {ans}。' if ans > old else f'沒有比 {ans} 大，`ans` 不變。'))
        calm(path)
        tok.hide()
        prow[r].style('soft')
        if r < 4:
            va.set(style='idle')
            for q in grid[1] + grid[2]:
                q.text('').style('ghost')
            new = insert(v)
            s.step(f'把 P_{r} = {v} 插入 Trie。' + (f'橙色是新增的 {len(new)} 個節點，前面 {B - len(new)} 層與已有的數共用。' if len(new) < B else '') )
    assert ans == 13
    for v in path:
        g.edge(v[:-1], v).style('ok')
        g[v].style('ok')
    leaf[path[-1]].set(fill=C.G)
    prow[4].style('ok')
    prow[1].style('ok')
    for c in grid[2]:
        c.style('ok')
    va.set(13, 'ok')
    s.step('P_4 是最後一個前綴，查詢全部完成。最大值 13 = P_4 XOR P_1，對應子陣列 1、5、9，與範例的輸出相同。')
    return s
