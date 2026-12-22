from viz import *

N = 4
ROADS = [(1, 2, 5), (1, 3, 9), (2, 3, 3)]
ASK, ANS = [(1, 2), (2, 1), (1, 3), (1, 4), (3, 2)], [5, 5, 8, -1, 3]
INF = 10 ** 18


def _init(n, roads):
    d = {(i, j): 0 if i == j else INF for i in range(1, n + 1) for j in range(1, n + 1)}
    for a, b, c in roads:
        d[a, b] = d[b, a] = min(d[a, b], c)
    return d


def _show(v):
    return '∞' if v >= INF else v


def run():
    """範例推演：左邊是道路圖，右邊是距離表，依序開放四座城市當中繼點。"""
    s = Scene('在範例的四座城市上執行 Floyd-Warshall：開放城市 2 之後，城市 1 與 3 之間的距離由 9 變成 5 + 3 = 8；開放其他城市都沒有變化，最後查表回答五筆詢問')
    pos = {1: (34, 186), 2: (128, 52), 3: (222, 186), 4: (128, 254)}
    g = s.graph(pos, ROADS, r=22, fs=19, edge='ink', wfs=17)
    d = _init(N, ROADS)
    t = s.table(330, 26, [['' for _ in range(N)] for _ in range(N)], w=58, h=44, gap=6, rows=range(1, N + 1), cols=range(1, N + 1), headfs=16, fs=19)
    s.label((t.x + t.right) / 2, 14, '抵達的城市 j', fs=14, fill=C.MUTED)
    s.label(t.x - 28, (t.y + t.bottom) / 2 - 10, '出發的', fs=14, fill=C.MUTED, anchor='end')
    s.label(t.x - 28, (t.y + t.bottom) / 2 + 10, '城市 i', fs=14, fill=C.MUTED, anchor='end')
    eq = s.mono(310, 304, '', fs=18, fw=700)
    s.label(66, 352, '詢問', fs=14, fill=C.MUTED, anchor='end')
    s.label(66, 386, '輸出', fs=14, fill=C.MUTED, anchor='end')
    ask = [s.cell(80 + k * 96, 336, 86, 30, f'{a} 到 {b}', 'plain', fs=15) for k, (a, b) in enumerate(ASK)]
    out = [s.cell(80 + k * 96, 370, 86, 32, '', 'ghost', fs=18) for k in range(len(ASK))]
    for i in range(1, N + 1):
        for j in range(1, N + 1):
            t[i, j].text(0 if i == j else '∞')
    s.step('左圖是範例的 4 座城市與 3 條道路。右表第 i 列第 j 行是目前已知從 i 到 j 的最短距離 `dist[i][j]`：自己到自己是 0，其他先填 ∞，代表還沒有路線。')
    for a, b, c in ROADS:
        g.edge(a, b).style('on')
        for i, j in ((a, b), (b, a)):
            t[i, j].text(d[i, j]).style('soft')
        s.phase(700)
        g.edge(a, b).style('ink')
        t[a, b].style('idle')
        t[b, a].style('idle')
    s.step('填入每條道路的長度。道路是雙向的，1 與 2 之間的長度 5 要同時填入 `dist[1][2]` 與 `dist[2][1]`。這時的距離都只走一條道路，中途不經過其他城市。')
    assert [[_show(d[i, j]) for j in range(1, 5)] for i in range(1, 5)] == [[0, 5, 9, '∞'], [5, 0, 3, '∞'], [9, 3, 0, '∞'], ['∞', '∞', '∞', 0]]
    fc, fr = t.frame(1, 1, N, 1, sw=2.4), t.frame(1, 1, 1, N, sw=2.4)
    fc.hide()
    fr.hide()

    def release(k):
        """開放城市 k：第 k 行與第 k 列加上紫框。"""
        for v in range(1, N + 1):
            g[v].style('on' if v == k else 'teal' if v < k else 'plain')
        t.fit(fc, 1, k, N, k)
        t.fit(fr, k, 1, k, N)

    def check(i, k, j):
        """檢查 i 經過 k 到 j，回傳是否變短。"""
        a, b, old = d[i, k], d[k, j], d[i, j]
        for c in ((i, k), (k, j)):
            t[c].style('on')
        t[i, j].style('warm')
        ok = a + b < old
        eq.set(text=f'dist[{i}][{k}] + dist[{k}][{j}] = {a} + {b} = {a + b} {"<" if ok else "≥"} {old}', fill=C.G if ok else C.INK3)
        if ok:
            s.phase(1000)
            d[i, j] = a + b
            t[i, j].text(a + b)
        return ok

    def clean(i, k, j):
        for c in ((i, k), (k, j), (i, j)):
            t[c].style('idle')
        eq.set(text='')

    def changed(k):
        """開放 k 會變短的組合，順序與程式相同；同時確認第 k 行與第 k 列不會改變。"""
        e, res = dict(d), []
        for i in range(1, N + 1):
            if e[i, k] == INF:
                continue
            for j in range(1, N + 1):
                if e[i, k] + e[k, j] < e[i, j]:
                    e[i, j] = e[i, k] + e[k, j]
                    res.append((i, j))
        assert all(e[v, k] == d[v, k] and e[k, v] == d[k, v] for v in range(1, N + 1))
        return res

    assert changed(1) == []
    release(1)
    s.step('開放城市 1（紫色）當中繼點。直的紫框是第 1 行，存放各城市到 1 的距離；橫的紫框是第 1 列，存放 1 到各城市的距離。')
    check(2, 1, 3)
    s.step('從 2 經過 1 到 3，是直框的 5 加上橫框的 9，得到 14，沒有比原本的 3 短（橙色），不更新。反方向的 3 到 2 相同，其他組合也沒有變短。')
    clean(2, 1, 3)
    assert changed(2) == [(1, 3), (3, 1)]
    release(2)
    s.phase(700)
    g.edge(1, 2).style('on')
    g.edge(2, 3).style('on')
    check(1, 2, 3)
    g.edge(1, 3).style('dim')
    s.step('接著開放城市 2，先前開放的城市 1 標成青色。從 1 經過 2 到 3 是 5 + 3 = 8，比直接走道路的 9 短，`dist[1][3]` 改成 8，變淡的道路不再是最短路線。')
    clean(1, 2, 3)
    check(3, 2, 1)
    s.step('反方向的 3 到 1 相同，3 + 5 = 8 比 9 短，`dist[3][1]` 也改成 8。')
    clean(3, 2, 1)
    g.edge(1, 2).style('ink')
    g.edge(2, 3).style('ink')
    assert changed(3) == []
    release(3)
    s.phase(700)
    check(1, 3, 2)
    s.step('開放城市 3。從 1 經過 3 到 2 用到剛才改成 8 的 `dist[1][3]`，8 + 3 = 11，沒有比 5 短，不更新。其他組合也沒有變短。')
    clean(1, 3, 2)
    assert changed(4) == [] and all(d[i, 4] == INF for i in (1, 2, 3))
    release(4)
    for i in (1, 2, 3):
        t[i, 4].style('dim')
    s.step('開放城市 4。直框裡 1、2、3 到 4 都是 ∞，沒有城市走得到 4，經過 4 不可能更短，直接跳過。')
    fc.hide()
    fr.hide()
    for v in range(1, N + 1):
        g[v].style('teal')
        t[v, 4].style('idle')
    for k, (a, b) in enumerate(ASK):
        ask[k].style('soft')
        t[a, b].style('soft')
        s.phase(450)
        v = -1 if d[a, b] >= INF else d[a, b]
        assert v == ANS[k]
        out[k].text(v).style('ok')
        s.phase(450)
        ask[k].style('plain')
        t[a, b].style('idle')
    for a, b in ASK:
        t[a, b].style('ok')
    s.step('四座城市都開放之後，表中就是最短距離，每筆詢問查一格即可。1 到 4 查到 ∞，代表沒有路線，輸出 -1，其餘依序是 5、5、8、3，與範例相同。')
    return s


def split():
    """開放 k 之後，i 到 j 的最短路線只有兩種可能。"""
    s = Scene('開放城市 k 之後的兩種路線：不經過 k 的路線只在已開放的城市中轉乘，距離是原本的 dist[i][j]；經過 k 的路線切成 i 到 k 與 k 到 j 兩段，兩段中途也只經過先前開放的城市')
    for q in range(2):
        x = q * 372
        s.label(x + 160, 12, ('不經過 k', '經過 k')[q], fs=17, fw=700)
        s.rect(x + 62, 104, 196, 104, fill=C.TL, stroke=C.T, sw=1.6, rx=22)
        s.label(x + 160, 190, '已開放的 1 到 k - 1', fs=14, fill=C.T, fw=600)
        pos = {'i': (x + 20, 146), 'a': (x + 104, 146), 'b': (x + 216, 146), 'j': (x + 300, 146), 'k': (x + 160, 58)}
        E = [('i', 'a'), ('a', 'b'), ('b', 'j')] if q == 0 else [('i', 'a'), ('a', 'k'), ('k', 'b'), ('b', 'j')]
        g = s.graph(pos, E, directed=True, r=20, fs=19, names={'a': '', 'b': ''}, edge='ink')
        for v in 'ab':
            g[v].style('teal')
        if q == 0:
            g['k'].style('dim')
            s.mono(x + 160, 240, 'dist[i][j]', fs=18, fw=700, fill=C.INK3)
            s.label(x + 160, 268, '開放 k 之前的最短距離', fs=14, fill=C.MUTED)
        else:
            g['k'].style('on')
            for e in E[:2]:
                g.edge(*e).style('on')
            for e in E[2:]:
                g.edge(*e).style('warm')
            s.mono(x + 62, 240, 'dist[i][k]', fs=18, fw=700, fill=C.V)
            s.mono(x + 160, 240, '+', fs=18, fw=700, fill=C.INK3)
            s.mono(x + 258, 240, 'dist[k][j]', fs=18, fw=700, fill=C.O)
            s.label(x + 160, 268, '兩段都是開放 k 之前的最短距離', fs=14, fill=C.MUTED)
    s.line(346, 4, 346, 278, stroke=C.LINE, dash='4 5')
    return s


CHAIN = [(1, 3, 1), (3, 4, 1), (4, 2, 1)]


def _floyd(order):
    """回傳 dist[1][2] 的計算過程與最後的表。order 是三層迴圈由外到內的順序。"""
    d, log = _init(4, CHAIN), []
    for x in range(1, 5):
        for y in range(1, 5):
            for z in range(1, 5):
                m = dict(zip(order, (x, y, z)))
                i, j, k = m['i'], m['j'], m['k']
                if (i, j) in ((1, 2), (1, 4)) and k in (3, 4) and k != j:
                    log.append((i, k, j, d[i, k], d[k, j]))
                d[i, j] = min(d[i, j], d[i, k] + d[k, j])
    return d, log


def order():
    """k 放在最內層會得到錯誤的答案。"""
    bad, lb = _floyd('ijk')
    good, lg = _floyd('kij')
    assert bad[1, 2] == INF and good[1, 2] == 3
    assert lb[:2] == [(1, 3, 2, 1, INF), (1, 4, 2, INF, 1)]
    assert lg[1] == (1, 3, 4, 1, 1) and lg[-1] == (1, 4, 2, 2, 1)
    s = Scene('四座城市排成一條線 1、3、4、2，每段長度 1：k 放在最內層時先算 1 到 2，需要的 dist[3][2] 與 dist[1][4] 還是 ∞，得到錯誤的 ∞；k 放在最外層時先得到 dist[1][4] = 2，再得到正確的 3')

    def arc(x1, x2, y, h, text, color, dash=None, down=False):
        """連接兩座城市的弧線，代表表中的一格。"""
        k = 1 if down else -1
        s.path(f'M{num(x1)} {num(y)} C{num(x1 + 8)} {num(y + k * h * 1.34)} {num(x2 - 8)} {num(y + k * h * 1.34)} {num(x2)} {num(y)}', stroke=color, sw=2.6, dash=dash).tight = True
        w = tw(text, 15) + 10
        m = (x1 + x2) / 2
        s.rect(m - w / 2, y + k * h - 11, w, 22, fill=C.PAPER, stroke='none', sw=0, rx=4)
        s.mono(m, y + k * h, text, fs=15, fill=color, fw=700)

    for q in range(2):
        x = q * 372
        s.label(x + 150, 10, ('k 在最內層', 'k 在最外層')[q], fs=17, fw=700, fill=(C.R, C.G)[q])
        y = 154
        pos = {v: (x + 20 + 87 * p, y) for p, v in enumerate((1, 3, 4, 2))}
        g = s.graph(pos, CHAIN, r=20, fs=18, edge='ink', wfs=16)
        g[1].style('soft')
        g[2].style('soft')
        X = lambda v: pos[v][0]
        if q == 0:
            arc(X(1), X(4), y - 24, 44, 'dist[1][4]=∞', C.R, '6 5')
            arc(X(3), X(2), y + 24, 44, 'dist[3][2]=∞', C.R, '6 5', down=True)
            s.label(x + 150, 256, '先算 1 到 2，虛線的距離還沒算好', fs=15, fill=C.INK3, fw=500)
            s.label(x + 60, 288, '經過 3', fs=15, fill=C.INK3)
            s.mono(x + 96, 288, '1 + ∞', fs=17, anchor='start', fw=600, fill=C.R)
            s.label(x + 60, 316, '經過 4', fs=15, fill=C.INK3)
            s.mono(x + 96, 316, '∞ + 1', fs=17, anchor='start', fw=600, fill=C.R)
            s.pill(x + 236, 302, '得到 ∞', 'bad', fs=16, h=32)
        else:
            arc(X(1), X(4), y - 24, 44, 'dist[1][4]=2', C.T)
            arc(X(1), X(2), y - 30, 88, 'dist[1][2]=3', C.G)
            s.label(x + 150, 256, '每開放一座城市，就更新整張表', fs=15, fill=C.INK3, fw=500)
            s.label(x + 52, 288, '開放 3', fs=15, fill=C.INK3)
            s.mono(x + 86, 288, '1 + 1 = 2', fs=17, anchor='start', fw=600, fill=C.T)
            s.label(x + 52, 316, '開放 4', fs=15, fill=C.INK3)
            s.mono(x + 86, 316, '2 + 1 = 3', fs=17, anchor='start', fw=600, fill=C.G)
            s.pill(x + 246, 302, '得到 3', 'ok', fs=16, h=32)
    s.line(336, 2, 336, 328, stroke=C.LINE, dash='4 5')
    return s
