"""2415 Functional Graph Distribution：函數圖拆成環上節點的排列與以它們為根的森林，兩部分相乘後依環數加總。"""
from collections import Counter
from itertools import combinations, permutations, product
from math import comb

from viz import C, Scene

F9 = {1: 3, 2: 5, 3: 7, 4: 6, 5: 2, 6: 2, 7: 1, 8: 6, 9: 3}


def _cycles(f):
    """函數圖的環，每個環由最小的節點開始。"""
    seen, out = {}, []
    for s in f:
        v = s
        while v not in seen:
            seen[v] = s
            v = f[v]
        if seen[v] == s:
            cyc, u = [v], f[v]
            while u != v:
                cyc.append(u)
                u = f[u]
            i = cyc.index(min(cyc))
            out.append(tuple(cyc[i:] + cyc[:i]))
    return sorted(out)


def _comps(f):
    """忽略方向的連通分量數。"""
    par = {v: v for v in f}

    def find(v):
        while par[v] != v:
            v = par[v]
        return v
    for a, b in f.items():
        par[find(a)] = find(b)
    return len({find(v) for v in f})


def _stir(n):
    s = [[0] * (n + 1) for _ in range(n + 1)]
    s[0][0] = 1
    for j in range(1, n + 1):
        for k in range(1, j + 1):
            s[j][k] = s[j - 1][k - 1] + (j - 1) * s[j - 1][k]
    return s


ST = _stir(6)


def _w(n, j):
    return comb(n - 1, j - 1) * n ** (n - j)


def _forests(n, roots):
    """n 個節點中以 roots 為根的全部有根森林，每一個是 {節點: 父節點}。"""
    rest = [v for v in range(1, n + 1) if v not in roots]
    for ps in product(range(1, n + 1), repeat=len(rest)):
        p = dict(zip(rest, ps))
        ok = True
        for v in rest:
            u, k = v, 0
            while u in p and k <= n:
                u, k = p[u], k + 1
            ok &= u not in p
        if ok:
            yield p


def _code(p):
    """每次刪除編號最大的非根葉節點，記下父節點。"""
    p, out = dict(p), []
    while p:
        v = max(x for x in p if x not in p.values())
        out.append((v, p.pop(v)))
    return out


for _n in range(1, 6):
    _c, _by = Counter(), Counter()
    for _t in product(range(1, _n + 1), repeat=_n):
        _f = dict(enumerate(_t, 1))
        _cy = _cycles(_f)
        assert len(_cy) == _comps(_f)
        _c[len(_cy)] += 1
        _by[sum(map(len, _cy)), len(_cy)] += 1
    for _k in range(1, _n + 1):
        assert _c[_k] == sum(_w(_n, _j) * ST[_j][_k] for _j in range(_k, _n + 1))
    for _j in range(1, _n + 1):
        _fs = list(_forests(_n, set(range(1, _j + 1))))
        _codes = {tuple(b for _, b in _code(p)) for p in _fs}
        assert len(_fs) == len(_codes) == (1 if _j == _n else _j * _n ** (_n - _j - 1))
        assert all(not c or c[-1] <= _j for c in _codes)
        assert comb(_n, _j) * len(_fs) == _w(_n, _j) and all(_by[_j, _k] == _w(_n, _j) * ST[_j][_k] for _k in range(1, _j + 1))
for _j in range(1, 6):
    _c = Counter(len(_cycles(dict(enumerate(p, 1)))) for p in permutations(range(1, _j + 1)))
    assert [_c[k] for k in range(1, _j + 1)] == ST[_j][1:_j + 1]

CYC = _cycles(F9)
ON = sorted(v for c in CYC for v in c)
assert CYC == [(1, 3, 7), (2, 5)] and _comps(F9) == 2 and len(ON) == 5
TREE = {v: F9[v] for v in F9 if v not in ON}


def example():
    """題目中 9 個節點的函數圖，兩個連通分量各有一個環。"""
    s = Scene('9 個節點的函數圖：左邊的連通分量有環 1、3、7 與接在 3 的節點 9，右邊的連通分量有環 2、5 與節點 6、4、8')
    for x, w, t in ((0, 300, '環 1 → 3 → 7 → 1'), (320, 390, '環 2 → 5 → 2')):
        s.rect(x, 26, w, 172, fill=C.PAPER, stroke=C.LINE2, sw=1.4, rx=14, dash='6 5')
        s.label(x + w / 2, 10, t, fs=16, fill=C.V, fw=700)
    pos = {1: (46, 70), 3: (152, 70), 7: (99, 156), 9: (252, 70), 5: (366, 112), 2: (476, 112), 6: (576, 112), 4: (668, 66), 8: (668, 158)}
    g = s.graph(pos, sorted(F9.items()), directed=True, r=19, fs=18, edge='ink', head=9)
    for v in F9:
        g[v].style('pale' if v in ON else 'teal')
        if v in ON:
            g.edge(v, F9[v]).style('on')
    s.legend(200, 226, [('pale', '環上節點'), ('teal', '其餘節點')], fs=15)
    return s


def _forest(s, x, y, dx=1.0, r=18, dy=76, fs=17):
    """以環上節點為根的森林，根在最上面一列。回傳 graph。"""
    X = {1: 0, 3: 74, 7: 148, 2: 244, 5: 340, 9: 74, 6: 244, 4: 204, 8: 284}
    D = {9: 1, 6: 1, 4: 2, 8: 2}
    g = s.graph({v: (x + X[v] * dx, y + D.get(v, 0) * dy) for v in X}, sorted(TREE.items()), directed=True, r=r, fs=fs, edge='teal', head=8)
    for v in X:
        g[v].style('pale' if v in ON else 'teal')
    return g


def decompose():
    """選出環上節點、環上節點的排列、其餘節點的森林，三個因子相乘。"""
    s = Scene('同一張函數圖拆成三部分：選出 5 個環上節點 C(9, 5) = 126，排成 2 個環 s(5, 2) = 50，其餘 4 個節點接成森林 F(9, 5) = 3645')
    heads = ((62, '選出環上節點', C.INK), (246, '環上節點的排列', C.V), (536, '以環上節點為根的森林', C.T))
    for x, t, col in heads:
        s.label(x, 8, t, fs=16, fill=col, fw=700)
    for v in range(1, 10):
        x, y = 18 + (v - 1) % 3 * 44, 62 + (v - 1) // 3 * 50
        s.cell(x - 17, y - 17, 34, 34, v, 'pale' if v in ON else 'idle', fs=17, rx=17)
    pos = {1: (206, 62), 3: (286, 62), 7: (246, 126), 5: (206, 186), 2: (286, 186)}
    g = s.graph(pos, [(v, F9[v]) for v in ON], directed=True, r=17, fs=17, edge='on', head=8, style='pale')
    _forest(s, 374, 62, dx=.95, r=17, dy=62)
    c, t, f = comb(9, 5), ST[5][2], 5 * 9 ** 3
    y = 238
    for x, a, b, st in ((62, 'C(9, 5)', c, 'plain'), (246, 's(5, 2)', t, 'pale'), (536, 'F(9, 5)', f, 'teal')):
        s.cell(x - 44, y, 88, 38, b, st, fs=19)
        s.mono(x, y + 56, a, fs=16, fill=C.INK3, fw=600)
    for x in (154, 391):
        s.mono(x, y + 19, '×', fs=20, fill=C.INK3)
    for x in (154, 340):
        s.line(x, 26, x, 212, stroke=C.LINE, sw=1.2)
    return s


def cycles():
    """由 2 個元素的排列加入元素 3：自成一環，或接在 1、2 的後面。"""
    s = Scene('在 (1 2) 與 (1)(2) 中加入元素 3：自成一環時環數加 1，接在 1 或 2 後面時環數不變，合計 1 個環 2 種、2 個環 3 種、3 個環 1 種')
    X, Y = (190, 370, 560), (46, 190)
    s.label(56, 8, '原本的排列', fs=15, fill=C.INK3, fw=700)
    for x, t, col in zip(X, ('3 自成一環', '3 接在 1 後面', '3 接在 2 後面'), (C.O, C.V, C.V)):
        s.label(x + 48, 8, t, fs=16, fill=col, fw=700)
    cnt = Counter()
    for y, sg in zip(Y, ({1: 2, 2: 1}, {1: 1, 2: 2})):
        def draw(x, p, src):
            pos = {1: (x + 16, y + 34), 2: (x + 88, y + 34), 3: (x + 52, y + 88)}
            pos = {v: pos[v] for v in p}
            side = {1: 'up', 2: 'up', 3: 'right'}
            g = s.graph(pos, sorted(p.items()), directed=True, r=15, fs=16, edge='on', style='pale', head=7, bend={(v, v): side[v] for v in p if p[v] == v})
            if 3 in p:
                g[3].style('warmfill')
            k = len(_cycles(p))
            s.label(x + 52, y + (118 if 3 in p else 78), f'{k} 個環', fs=15, fill=C.INK3 if src else C.G, fw=700)
            return k
        draw(4, sg, True)
        s.arrow(118, y + 48, 164, y + 48, stroke=C.INK3, sw=2.2, head=9)
        res = [{**sg, 3: 3}]
        for i in (1, 2):
            res.append({**sg, 3: sg[i], i: 3})
        for x, p in zip(X, res):
            cnt[draw(x, p, False)] += 1
    assert [cnt[k] for k in (1, 2, 3)] == ST[3][1:4] == [2, 3, 1]
    s.line(0, 178, 676, 178, stroke=C.LINE, sw=1.2)
    s.line(344, 22, 344, 316, stroke=C.LINE, sw=1.2, dash='5 5')
    s.mono(338, 342, 's(3, 1) = 2，s(3, 2) = 3，s(3, 3) = 1', fs=17, fill=C.G, fw=700)
    return s


def prufer():
    """逐一刪除編號最大的非根葉節點並記下父節點，得到長度 4 的序列。"""
    s = Scene('以 1、3、7、2、5 為根的森林，依序刪除 9、8、4、6，記下父節點得到序列 3、6、6、2')
    code = _code(TREE)
    assert code == [(9, 3), (8, 6), (4, 6), (6, 2)]
    s.label(0, 30, '根', fs=16, fill=C.V, anchor='start', fw=700)
    g = _forest(s, 52, 30, dx=1.0, r=19, dy=70, fs=18)
    X, y = 446, 30
    s.label(X, y - 4, '記下的父節點', fs=15, fill=C.INK, anchor='start', fw=700)
    slot = [s.cell(X + i * 66, y + 40, 56, 44, '', 'ghost', fs=20) for i in range(4)]
    for i in range(4):
        s.mono(slot[i].cx, y + 26, i + 1, fs=14, fill=C.MUTED)
    cnt = [s.label(slot[i].cx, y + 104, '9 種' if i < 3 else '5 種', fs=15, fill=C.INK3 if i < 3 else C.V, fw=700, op=1) for i in range(4)]
    tot = s.mono(X + 127, y + 140, f'9 × 9 × 9 × 5 = {5 * 9 ** 3}', fs=17, fill=C.G, fw=700, op=1)
    for c in cnt + [tot]:
        c.hide()

    def leaves(p):
        return [v for v in p if v not in p.values()]

    p = dict(TREE)
    for v in leaves(p):
        g[v].style('ok')
    s.step('紫色是根，箭頭指向父節點。綠色的 4、8、9 是目前的葉節點，它們沒有子節點，也不是根。每次刪除編號最大的葉節點。')
    for i, (v, a) in enumerate(code):
        for u in g:
            if u in p:
                g[u].style('ok' if u in leaves(p) else 'teal')
            elif u in ON:
                g[u].style('pale')
        if i:
            slot[i - 1].style('plain')
        assert v == max(leaves(p))
        others = [u for u in leaves(p) if u != v]
        g[v].style('warmfill')
        g.edge(v, a).style('warm')
        g[a].style('on')
        s.phase(800)
        slot[i].text(a)
        slot[i].style('on')
        p.pop(v)
        s.phase(700)
        g[v].hide()
        g.edge(v, a).hide()
        for u in leaves(p):
            g[u].style('ok')
        if a in leaves(p):
            g[a].style('ok')
        s.step([
            '最大的葉節點是 9，父節點是 3，記下 3，再刪除 9。',
            '剩下的葉節點是 4、8，刪除較大的 8，記下父節點 6。',
            '刪除 4，同樣記下 6。6 的子節點都刪除之後，6 也變成葉節點。',
            '只剩 6，父節點是根 2，記下 2。其他非根節點都已刪除，所以最後一項一定是根。',
        ][i])
    slot[3].style('plain')
    g[2].style('pale')
    for c in cnt + [tot]:
        c.show()
    s.step('前 3 項可以是任何節點，各有 9 種；最後一項必須是 5 個根之一。所以這 5 個根共有 9 × 9 × 9 × 5 = 3645 種森林。')
    return s


def run():
    """n = 3：Stirling 數逐列更新，每一列乘上權重 w 後累加到答案。"""
    n = 3
    s = Scene('n = 3：左邊是 s(j, k)，中間是權重 9、6、1，右邊是兩者的乘積，直的相加得到 17、9、1')
    cw, ch, gap, gy = 46, 40, 16, 36
    t = s.table(0, 24, [[''] * (n + 1) for _ in range(n + 1)], w=cw, h=ch, gap=gap, gapy=gy, first=0, rows=[f'j = {j}' for j in range(n + 1)], cols=[f'k = {k}' for k in range(n + 1)], style='idle', fs=18)
    for j in range(n + 1):
        for k in range(n + 1):
            if k > j:
                t[j, k].hide()
    s.label((t.x + t.right) / 2, 4, 'j 個元素、k 個環的排列數', fs=14, fill=C.V, fw=700)
    wx = t.right + 34
    s.label(wx + 34, 4, '權重 w', fs=14, fill=C.O, fw=700)
    ww, wt = {}, {}
    for j in range(1, n + 1):
        ww[j] = s.cell(wx, t[j, 0].y, 68, ch, '', 'idle', fs=18)
        wt[j] = s.mono(wx + 34, t[j, 0].y - 14, f'C(2, {j - 1}) × 3{"²¹⁰"[j - 1]}', fs=14, fill=C.INK3, fw=600, op=1)
        wt[j].hide()
    cx = wx + 68 + 48
    p = [[s.cell(cx + (k - 1) * 66, t[j, 0].y, 58, ch, '', 'idle', fs=18) for k in range(1, n + 1)] for j in range(1, n + 1)]
    s.label(cx + 95, 4, 'w × s(j, k)', fs=14, fill=C.T, fw=700)
    for k in range(1, n + 1):
        for j in range(1, n + 1):
            if k > j:
                p[j - 1][k - 1].hide()
    ay = t.bottom + 20
    s.line(cx - 6, ay - 9, cx + 3 * 66 - 2, ay - 9, stroke=C.INK3, sw=1.6)
    s.label(cx - 16, ay + 20, '答案', fs=15, fill=C.INK, anchor='end', fw=700)
    ans = [s.cell(cx + (k - 1) * 66, ay, 58, ch, 0, 'soft', fs=18) for k in range(1, n + 1)]
    for k in range(1, n + 1):
        s.mono(ans[k - 1].cx, t[0, 0].cy, f'k = {k}', fs=14, fill=C.MUTED)
    ex = s.mono(0, ay + 20, '', fs=16, fill=C.INK, anchor='start', fw=700)
    ar = {}
    for j in range(1, n + 1):
        for k in range(1, j + 1):
            a, b = t[j - 1, k - 1], t[j, k]
            lst = [s.arrow(a.x + cw - 2, a.y + ch + 3, b.x + 5, b.y - 3, stroke=C.O, sw=2.2, head=7, op=1)]
            if k <= j - 1:
                u = t[j - 1, k]
                lst += [s.arrow(u.cx, u.y + ch + 3, b.cx, b.y - 3, stroke=C.G, sw=2.2, head=7, op=1),
                        s.mono(b.cx + 7, b.y - gy / 2 + 1, f'×{j - 1}', fs=14, fill=C.G, anchor='start', fw=700, op=1)]
            for x in lst:
                x.hide()
            ar[j, k] = lst
    t[0, 0].text(1)
    t[0, 0].style('on')
    s.step('左邊是 s(j, k)，每一列乘上中間的權重 w，寫在右邊；右邊每一行加起來就是答案。起點是 s(0, 0) = 1。')
    cap = {
        (1, 1): 'j = 1：元素 1 自成一環，s(1, 1) = 1。w = 1 × 9 = 9，k = 1 的答案加 9。',
        (2, 2): 'j = 2、k = 2：元素 2 自成一環，來自左上方的 1。w = 2 × 3 = 6，k = 2 的答案加 6。',
        (2, 1): 'j = 2、k = 1：左上方是 0，上方的 1 乘上 j - 1 = 1，得到 1。k = 1 的答案加 6，變成 15。',
        (3, 3): 'j = 3、k = 3：三個元素各自成環，只有 1 種。j = 3 的權重是 1，k = 3 的答案是 1。',
        (3, 2): 'j = 3、k = 2：左上方的 1 加上 2 × 1，等於 3。k = 2 的答案是 6 + 3 = 9。',
        (3, 1): 'j = 3、k = 1：0 + 2 × 1 = 2。k = 1 的答案是 9 + 6 + 2 = 17。',
    }
    tot, old, prev = [0] * (n + 1), [], None
    for j in range(1, n + 1):
        for k in range(j, 0, -1):
            for x in old:
                x.hide()
            for a in range(n + 1):
                for b in range(a + 1):
                    if a < j or a == j and b > k:
                        t[a, b].style('plain')
            for a in range(1, n + 1):
                for b in range(1, a + 1):
                    if a < j or a == j and b > k:
                        p[a - 1][b - 1].style('plain')
            for c in ans:
                c.style('soft')
            for a in ww:
                if a < j:
                    ww[a].style('plain')
            if k == j:
                ww[j].text(_w(n, j))
                ww[j].style('warm')
                wt[j].show()
                if j > 1:
                    t[j - 1, 0].text(0)
            old = ar[j, k]
            for x in old:
                x.show()
            t[j - 1, k - 1].style('warm')
            if k <= j - 1:
                t[j - 1, k].style('ok')
            v = ST[j][k]
            part = f'{ST[j - 1][k - 1]}' + (f' + {j - 1} × {ST[j - 1][k]}' if k <= j - 1 else '')
            ex.set(text=f's({j}, {k}) = {part}' + (f' = {v}' if k <= j - 1 else ''))
            s.phase(700)
            t[j, k].text(v)
            t[j, k].style('on')
            s.phase(600)
            c = _w(n, j) * v
            tot[k] += c
            p[j - 1][k - 1].text(c)
            p[j - 1][k - 1].style('teal')
            ans[k - 1].text(tot[k])
            ans[k - 1].style('warm')
            s.step(cap[j, k])
    for x in old:
        x.hide()
    for a in range(n + 1):
        for b in range(a + 1):
            t[a, b].style('plain')
    t[3, 0].text(0)
    for a in range(1, n + 1):
        ww[a].style('plain')
        for b in range(1, a + 1):
            p[a - 1][b - 1].style('plain')
    assert tot[1:] == [17, 9, 1] and sum(tot) == 27
    for c in ans:
        c.style('okfill')
    ex.set(text='17 + 9 + 1 = 27', fill=C.G)
    s.step('答案是 17、9、1，與範例輸出相同。合計 27 = 3 × 3 × 3，每一張函數圖恰好算到一次。')
    return s
