from viz import *

N = 4
E = [(1, 2, 1), (2, 4, 1), (3, 1, 1), (4, 1, -3), (4, 3, -2)]
POS = {1: (46, 66), 2: (226, 66), 3: (46, 236), 4: (226, 236)}
SIDE = {1: 'up', 2: 'up', 3: 'down', 4: 'down'}


def _plus(a, c):
    """式子 a + c，c 是負數時寫成減法。"""
    return f'{a} + {c}' if c >= 0 else f'{a} - {-c}'


def _solve():
    """與 AC 程式相同：回傳每一輪的鬆弛紀錄、每一輪結束時的 dist、parent、x。"""
    dist, parent = {v: 0 for v in range(1, N + 1)}, {v: 0 for v in range(1, N + 1)}
    rounds, hist, x = [], [dict(dist)], 0
    for _ in range(N):
        x, log = 0, []
        for a, b, c in E:
            ok = dist[a] + c < dist[b]
            log.append((a, b, c, dist[a], dist[b], ok))
            if ok:
                dist[b], parent[b], x = dist[a] + c, a, b
        rounds.append(log)
        hist.append(dict(dist))
    return rounds, hist, parent, x


ROUNDS, HIST, PARENT, LAST = _solve()
assert LAST == 3 and PARENT == {1: 4, 2: 1, 3: 4, 4: 2}


def _walk():
    """往回走 n 步，再繞一圈收集環上的點。"""
    way = [LAST]
    for _ in range(N):
        way.append(PARENT[way[-1]])
    x = way[-1]
    cyc, v = [x], PARENT[x]
    while v != x:
        cyc.append(v)
        v = PARENT[v]
    return way, cyc + [x]


WAY, CYCLE = _walk()
LEN = {(a, b): c for a, b, c in E}
assert WAY == [3, 4, 2, 1, 4] and CYCLE[::-1] == [4, 1, 2, 4]
TOTAL = sum(LEN[a, b] for a, b in zip(CYCLE[::-1], CYCLE[::-1][1:]))
assert TOTAL == -1


def rounds():
    """範例推演一：做滿 n 輪，距離一直變小。"""
    s = Scene('範例的四個點，所有 dist 從 0 開始，依輸入順序鬆弛五條邊。第 1 輪之後 dist 是 -3、0、-2、0，之後每一輪都繼續變小，第 4 輪仍有鬆弛，代表圖中有負環')
    g = s.graph(POS, E, directed=True, r=22, fs=19, edge='ink', wfs=17)
    t = {v: g.tag(v, 0, SIDE[v], fs=18, color=C.V) for v in POS}
    tab = s.table(330, 20, [['' for _ in range(N)] for _ in range(N + 1)], w=54, h=38, gap=6, first=(0, 1),
                  rows=['開始'] + [f'第 {k} 輪' for k in range(1, N + 1)], cols=[f'點 {v}' for v in range(1, N + 1)], headfs=15, fs=18, style='ghost')
    s.label((tab.x + tab.right) / 2, 8, '每一輪結束時的 dist', fs=14, fill=C.MUTED)
    eq = s.mono((tab.x + tab.right) / 2, 296, '', fs=18, fw=700)
    dist, par = dict(HIST[0]), {}

    def fill(k):
        assert dist == HIST[k]
        for v in POS:
            tab[k, v].text(dist[v]).style('soft')
            if k:
                tab[k - 1, v].style('idle')

    def look(a, b, c, da, db, ok, hold=800):
        """檢查一條邊，可以鬆弛時更新 dist 與 parent。"""
        assert dist[a] == da and dist[b] == db
        e = g.edge(a, b)
        e.style('on')
        eq.set(text=f'{_plus(da, c)} = {da + c} {"<" if ok else "≥"} {db}', fill=C.G if ok else C.INK3)
        s.phase(hold)
        if ok:
            dist[b] = da + c
            t[b].set(text=dist[b], fill=C.O)
            par[b] = a
        return e

    def off(a, b, *_):
        g.edge(a, b).style('teal' if par.get(b) == a else 'ink')
        t[b].set(fill=C.V)
        eq.set(text='')

    fill(0)
    s.step('圓圈是點，箭頭上是邊長。點旁的數字是 `dist`，一開始全部是 0，代表可以從任何一點出發。右表記錄每一輪結束時的 `dist`。')
    r = ROUNDS[0]
    for k in range(3):
        look(*r[k])
        if k < 2:
            off(*r[k])
    assert [x[-1] for x in r] == [False, False, False, True, True]
    s.step('第 1 輪依輸入順序檢查五條邊。前三條 1 → 2、2 → 4、3 → 1 的長度都是 1，0 + 1 沒有比 0 小，不更新。')
    off(*r[2])
    look(*r[3])
    s.step('第 4 條邊 4 → 1 的長度是 -3：0 - 3 = -3，比 0 小，`dist[1]` 改成 -3，並記錄 `parent[1] = 4`，代表 1 的距離是從 4 走過來的。')
    off(*r[3])
    look(*r[4])
    fill(1)
    s.phase(700)
    g.edge(4, 3).style('teal')
    s.step('第 5 條邊 4 → 3 的長度是 -2：0 - 2 = -2，比 0 小，`dist[3]` 改成 -2，記錄 `parent[3] = 4`。第 1 輪結束，青色的邊是目前記錄在 `parent` 中的邊。')
    off(*r[4])
    note = [s.label(tab.right + 14, tab[k, 1].cy, '各少 1', fs=15, fill=C.O, anchor='start', fw=600).hide() for k in (3, 4)]
    caps = {2: '第 2 輪：`dist[1]` 變小之後，1 → 2、2 → 4、4 → 1、4 → 3 依序都能鬆弛，只有 3 → 1 不能。四個點的 `dist` 都變小了。',
            3: '第 3 輪：同樣四條邊又能鬆弛，每個點都比上一輪少 1。沿著環 1 → 2 → 4 → 1 走一圈的長度是 1 + 1 - 3 = -1，每多繞一圈就再少 1。',
            4: '第 4 輪仍有鬆弛。n = 4，沒有負環時第 4 輪不會再有變化，所以圖中一定有負環。這一輪最後一個被鬆弛的點是 3，記為 x。'}
    for k in (2, 3, 4):
        for x in ROUNDS[k - 1]:
            look(*x, hold=520)
            off(*x)
            s.phase(180)
        assert [x[-1] for x in ROUNDS[k - 1]] == [True, True, False, True, True]
        fill(k)
        if k > 2:
            assert all(HIST[k][v] == HIST[k - 1][v] - 1 for v in POS) and TOTAL == -1
            note[k - 3].show()
        if k == 4:
            g[LAST].style('warm')
        s.step(caps[k])
    assert par == PARENT
    return s


def back():
    """範例推演二：沿著 parent 往回走，找出負環。"""
    s = Scene('箭頭從每個點指向它的 parent：3 指向 4，4 指向 2，2 指向 1，1 指向 4。從 3 往回走 4 步停在 4，再繞一圈收集 4、2、1、4，反轉後得到負環 4 1 2 4')
    p = s.graph(POS, [(b, a) for b, a in PARENT.items()], directed=True, r=22, fs=19, edge='teal')
    o = s.graph(POS, E, directed=True, r=22, fs=19, edge='dim', wfs=17)
    for a, b, _ in E:
        o.edge(a, b).hide()
    for v in POS:
        o[v].hide()
    w = s.arr(336, 28, [''] * (N + 1), size=46, gap=10, first=0, style='ghost', fs=19)
    s.label(336, 12, '往回走經過的點', fs=15, anchor='start', fw=600)
    s.label(w.cells[-1].x + 60, w.y + 58, '步數', fs=14, fill=C.MUTED, anchor='start')
    c = s.arr(336, 140, [''] * len(CYCLE), size=46, gap=10, style='ghost', fs=19, index=False)
    s.label(336, 124, '繞一圈收集到的點', fs=15, anchor='start', fw=600)
    r = s.arr(336, 238, [''] * len(CYCLE), size=46, gap=10, style='ghost', fs=19, index=False)
    s.label(336, 222, '反轉之後', fs=15, anchor='start', fw=600)
    p[LAST].style('on')
    w[0].text(LAST).style('on')
    s.step('青色箭頭從每個點指向它的 `parent`，方向與原本的邊相反。從第 4 輪最後一個被鬆弛的 x = 3 開始，沿著箭頭往回走 n = 4 步。')

    def move(k):
        a, b = WAY[k - 1], WAY[k]
        p.edge(a, b).style('on')
        p[a].style('soft')
        w[k - 1].style('soft')
        s.phase(450)
        p[b].style('on')
        w[k].text(b).style('on')
        p.edge(a, b).style('teal')

    move(1)
    p[3].style('dim')
    w[0].style('dim')
    assert LAST not in PARENT.values() and LAST not in CYCLE
    s.step('第 1 步走到 4。沒有箭頭指向 3，離開 3 之後就不會再回來，可見 x 不一定在環上，不能直接從 x 開始收集。')
    for k in range(2, N + 1):
        move(k)
        s.phase(450) if k < N else None
    s.step('再走 3 步，依序經過 2、1、4，走滿 4 步，停在 4。走滿 n 步之後，所在的點一定在環上。')
    for v in (1, 2):
        p[v].style('plain')
    for k in range(N + 1):
        w[k].style('dim')
    w[N].style('soft')
    for k, v in enumerate(CYCLE, 1):
        c[k].text(v).style('soft')
        p[v].style('on')
        if k > 1:
            p.edge(CYCLE[k - 2], v).style('on')
            if CYCLE[k - 2] != v and k < len(CYCLE) + 1 and CYCLE[k - 2] != CYCLE[0]:
                p[CYCLE[k - 2]].style('soft')
        s.phase(500)
    s.step('從 4 開始繞一圈，把經過的點依序記下來：4、2、1，回到 4 為止。頭尾都是 4，符合題目要求的輸出方式。')
    for k in range(len(CYCLE)):
        r[k + 1].text(CYCLE[::-1][k]).style('soft')
        c[len(CYCLE) - k].style('dim')
        s.phase(320)
    s.step('箭頭是往回走的方向，收集到的順序與原本的邊相反，因此要反轉，得到 4 1 2 4。')
    for b, a in PARENT.items():
        p.edge(b, a).hide()
    out = CYCLE[::-1]
    for a, b, _ in E:
        o.edge(a, b).show()
    for a, b in zip(out, out[1:]):
        o.edge(a, b).style('ok')
        p[a].style('ok')
    for k in range(1, len(CYCLE) + 1):
        r[k].style('ok')
    s.step('換回原本的邊驗算：4 → 1、1 → 2、2 → 4 的長度是 -3 + 1 + 1 = -1，確實是負環。範例輸出 1 2 4 1 是同一個環，只是起點不同，兩者都合法。')
    return s


def tail():
    """從 x 往回走，不會停在沒有 parent 的點，一定會繞進環。"""
    s = Scene('從 x 沿著 parent 往回走的兩種可能：左圖停在沒有 parent 的點 s，路徑長度是 L，最多 n - 1 條邊，不會發生；右圖走進環之後一直繞圈，走 n 步一定在環上')
    s.label(150, 10, '停在沒有 parent 的點', fs=16, fw=700)
    a = s.graph({'x': (276, 112), 'a': (192, 112), 'b': (108, 112), 's': (24, 112)}, [('x', 'a'), ('a', 'b'), ('b', 's')], directed=True, r=21, fs=18,
                edge='idle', names={'a': '', 'b': ''})
    a['x'].style('on')
    a['s'].style('bad')
    s.label(24, 74, 'dist 仍是 0', fs=14, fill=C.INK3)
    s.label(24, 150, '沒有 parent', fs=14, fill=C.R)
    s.brace(24, 276, 176, '長度 L，最多 n - 1 條邊', fs=15, color=C.INK3)
    s.pill(150, 240, '不會發生', 'bad', fs=16, h=32)
    x = 372
    s.label(x + 160, 10, '走進環，一直繞圈', fs=16, fw=700)
    pos = {'x': (x + 24, 112), 'a': (x + 104, 112), 'p': (x + 184, 112), 'q': (x + 244, 58), 'r': (x + 304, 112), 't': (x + 244, 166)}
    b = s.graph(pos, [('x', 'a'), ('a', 'p'), ('p', 'q'), ('q', 'r'), ('r', 't'), ('t', 'p')], directed=True, r=21, fs=18, edge='idle',
                names={v: '' for v in 'apqrt'})
    b['x'].style('on')
    for v in 'pqrt':
        b[v].style('ok')
    for e in (('p', 'q'), ('q', 'r'), ('r', 't'), ('t', 'p')):
        b.edge(*e).style('ok')
    s.label(x + 160, 204, '全部最多 n 個點，走 n 步一定在環上', fs=14, fill=C.INK3)
    s.pill(x + 160, 240, '一定是這種情況', 'ok', fs=16, h=32)
    s.line(338, 2, 338, 256, stroke=C.LINE, dash='4 5')
    return s
