"""3357 Fixed Length Walk Queries：偶數步與奇數步分開記，拆點後對每個起點做分層 BFS，再加上兩項加速。"""
import math

from viz import C, Scene

N = 4
EDGES_IN = [(1, 2), (2, 3), (1, 3), (2, 4), (3, 4)]
ASK = [(1, 2, 2), (1, 4, 1), (1, 4, 5), (2, 2, 1), (2, 2, 2), (3, 4, 8)]
OUT = ['YES', 'NO', 'YES', 'NO', 'YES', 'YES']
INF = float('inf')


def _csr():
    """與 AC 程式相同的連續陣列：start[v] 是點 v 的鄰居在 to 中的起始位置。"""
    start = [0] * (N + 2)
    for a, b in EDGES_IN:
        start[a + 1] += 1
        start[b + 1] += 1
    for v in range(1, N + 2):
        start[v] += start[v - 1]
    pos, to, log = start[:N + 1], [None] * (2 * len(EDGES_IN)), []
    for a, b in EDGES_IN:
        to[pos[a]], to[pos[b]] = b, a
        log.append(((a, b), (pos[a], pos[b])))
        pos[a] += 1
        pos[b] += 1
    return start, to, log


START, TO, FILL = _csr()
assert START[1:] == [0, 2, 5, 8, 10] and TO == [2, 3, 1, 3, 4, 2, 1, 4, 2, 3]


def _adj(v):
    return TO[START[v]:START[v + 1]]


def _bfs(s):
    """分層 BFS，與 AC 程式相同。layers[t - 1] 是第 t 層的 [(v, u, 是否第一次抵達), …]。"""
    d = [{v: INF for v in range(1, N + 1)} for _ in (0, 1)]
    d[0][s] = 0
    cur, t, layers = [s], 0, []
    while cur:
        t += 1
        nxt, acts = [], []
        for v in cur:
            for u in _adj(v):
                fresh = d[t % 2][u] == INF
                acts.append((v, u, fresh))
                if fresh:
                    d[t % 2][u] = t
                    nxt.append(u)
        layers.append(acts)
        cur = nxt
    return d, layers


def _walks(a, most):
    """暴力：恰好走 0 到 most 步能停在哪些點。"""
    at = [{a}]
    for _ in range(most):
        at.append({u for v in at[-1] for u in _adj(v)})
    return at


BEST = {s: _bfs(s) for s in range(1, N + 1)}
for _s in BEST:
    for _x, _at in enumerate(_walks(_s, 12)):
        for _b in range(1, N + 1):
            assert (_b in _at) == (BEST[_s][0][_x % 2][_b] <= _x)
assert ['YES' if BEST[a][0][x % 2][b] <= x else 'NO' for a, b, x in ASK] == OUT


def back():
    """能走 k 步，就能走 k + 2 步。"""
    s = Scene('範例的圖中，從 1 到 4 可以走 3 步 1→2→3→4；到了 4 之後再走 4→3→4，總共 5 步，仍然停在 4')
    pos = {1: (36, 96), 2: (106, 30), 3: (106, 162), 4: (176, 96)}
    g = s.graph(pos, EDGES_IN, r=20, fs=18)
    for a, b in ((1, 2), (2, 3), (3, 4)):
        g.edge(a, b).style('on')
    (x1, y1), (x2, y2) = pos[3], pos[4]
    L = math.hypot(x2 - x1, y2 - y1)
    dx, dy = (x2 - x1) / L, (y2 - y1) / L
    for sign in (1, -1):
        ox, oy = -dy * 9 * sign, dx * 9 * sign
        p, q = (x1 + dx * 24 + ox, y1 + dy * 24 + oy), (x2 - dx * 24 + ox, y2 - dy * 24 + oy)
        if sign < 0:
            p, q = q, p
        s.arrow(*p, *q, stroke=C.O, sw=2.4, head=7)
    walk, x0, gap = [1, 2, 3, 4, 3, 4], 330, 70
    assert all(b in _adj(a) for a, b in zip(walk, walk[1:]))
    for steps, y in ((3, 60), (5, 134)):
        s.label(x0 - 34, y, f'走 {steps} 步', fs=16, fw=600, fill=C.INK3, anchor='end')
        g = s.graph({k: (x0 + k * gap, y) for k in range(steps + 1)}, [(k, k + 1) for k in range(steps)], directed=True, r=20, fs=18, names=dict(enumerate(walk)))
        for k in range(steps + 1):
            g[k].style('warm' if k > 3 else 'pale')
        for k in range(steps):
            g.edge(k, k + 1).style('warm' if k > 2 else 'on')
    s.brace(x0 + 3 * gap + 24, x0 + 5 * gap + 20, 162, '走出去再走回來，加 2 步', color=C.O, fs=15)
    return s


def parity():
    """偶數步與奇數步要分開記。"""
    s = Scene('左表是從 1 走到 4：偶數步由 2 開始可行，奇數步由 3 開始可行。右表是從 2 走回 2：偶數步由 0 開始可行，奇數步由 3 開始可行，x = 1 走不到')
    size, gap = 42, 5
    for a, b, x0 in ((1, 4, 72), (2, 2, 430)):
        at = _walks(a, 9)
        s.label(x0 + 2.5 * size + 2 * gap, 14, f'從 {a} 到 {b}' if a != b else f'從 {a} 回到 {b}', fs=17, fw=700, fill=C.INK)
        for p, name in enumerate(('偶數步', '奇數步')):
            y = 40 + p * 84
            s.label(x0 - 12, y + size / 2, name, fs=15, fill=C.MUTED, anchor='end')
            first = min(x for x in range(p, 10, 2) if b in at[x])
            assert first == BEST[a][0][p][b]
            for k, x in enumerate(range(p, 10, 2)):
                ok = b in at[x]
                assert ok == (x >= first)
                s.cell(x0 + k * (size + gap), y, size, size, x, 'okfill' if x == first else 'ok' if ok else 'bad', 18)
                if x == first:
                    s.label(x0 + k * (size + gap) + size / 2, y + size + 14, '最短', fs=14, fill=C.G, fw=600)
    return s


ROWS = ('偶數步', '奇數步')


def _split(s, x0, gap, ys, r=20, fs=18, band=None):
    """拆點後的圖：上排是偶數步的狀態，下排是奇數步的狀態。點的名稱是 (v, 奇偶性)。"""
    pos = {(v, p): (x0 + (v - 1) * gap, ys[p]) for v in range(1, N + 1) for p in (0, 1)}
    if band:
        for p in (0, 1):
            s.rect(band[0], ys[p] - band[2] / 2, band[1] - band[0], band[2], fill=C.PAPER2 if p == 0 else C.TL, stroke='none', sw=0, rx=12)
            s.label(band[0] + 12, ys[p], ROWS[p], fs=15, fill=C.INK3 if p == 0 else C.T, fw=600, anchor='start')
    edges = [((a, p), (b, 1 - p)) for a, b in EDGES_IN for p in (0, 1)]
    return s.graph(pos, edges, r=r, fs=fs, names={(v, p): v for v, p in pos})


def split():
    """原圖的一條邊變成兩條跨排的邊。"""
    s = Scene('左邊是範例的圖，標出邊 1-2。右邊每個點拆成偶數步與奇數步兩個狀態，邊 1-2 變成上排的 1 連到下排的 2、下排的 1 連到上排的 2')
    g = s.graph({1: (36, 106), 2: (106, 40), 3: (106, 172), 4: (176, 106)}, EDGES_IN, r=20, fs=18)
    g.edge(1, 2).style('on')
    for v in (1, 2):
        g[v].style('pale')
    s.arrow(228, 106, 276, 106, stroke=C.MUTED, sw=2, head=9)
    h = _split(s, 420, 76, (40, 172), band=(300, 686, 64))
    for a, b in (((1, 0), (2, 1)), ((1, 1), (2, 0))):
        h.edge(a, b).style('on')
        h[a].style('pale')
        h[b].style('pale')
    return s


def offline():
    """存成整張表格與離線處理的記憶體用量。"""
    s = Scene('左圖把每個起點的結果各存一塊 20 KB，2500 個起點共 50 MB。右圖所有起點輪流使用同一塊 20 KB 的 dist，做完一個起點就回答它的詢問')
    n, one = 2500, 2 * 2501 * 4  # dist[2][n + 1]，每個 int 佔 4 個位元組
    assert round(one / 1000) == 20 and round(one * n / 10 ** 6) == 50
    names, ys, h = ('起點 1', '起點 2', '起點 3', f'起點 {n}'), (62, 102, 142, 206), 32
    s.label(4, 16, '每個起點各存一塊', fs=17, fw=700, fill=C.R, anchor='start')
    for name, y in zip(names, ys):
        s.label(82, y, name, fs=15, fill=C.INK3, anchor='end')
        s.cell(94, y - h / 2, 130, h, '20 KB', 'bad', 16)
    s.label(159, 174, '⋮', fs=18, fill=C.MUTED)
    x = 240
    s.path(f'M{x - 6} {ys[0] - h / 2} H{x} V{ys[-1] + h / 2} H{x - 6}', stroke=C.R, sw=1.6, join='round')
    s.label(x + 10, 124, '共', fs=15, fill=C.R, anchor='start')
    s.label(x + 10, 146, '50 MB', fs=18, fw=700, fill=C.R, anchor='start')
    x0, y0 = 366, 134
    s.label(x0, 16, '所有起點共用一塊', fs=17, fw=700, fill=C.G, anchor='start')
    s.cell(x0 + 136, y0 - 26, 86, 52, '20 KB', 'ok', 17)
    s.mono(x0 + 179, y0 - 42, 'dist', fs=16, fw=600, fill=C.G)
    for name, y in zip(names, ys):
        s.label(x0 + 78, y, name, fs=15, fill=C.INK3, anchor='end')
        s.arrow(x0 + 86, y, x0 + 130, y0 + (y - y0) * 0.24, stroke=C.G, sw=1.8, head=8)
    s.label(x0 + 48, 174, '⋮', fs=18, fill=C.MUTED)
    s.arrow(x0 + 228, y0, x0 + 260, y0, stroke=C.G, sw=1.8, head=8)
    s.label(x0 + 268, y0 - 11, '回答這個', fs=15, fill=C.INK3, anchor='start')
    s.label(x0 + 268, y0 + 11, '起點的詢問', fs=15, fill=C.INK3, anchor='start')
    return s


def run():
    """範例推演：起點 1 逐層進行並回答三筆詢問，起點 2、3 直接列出結果。"""
    s = Scene('範例從起點 1 做分層 BFS：偶數步的最短步數依序是 0、2、2、2，奇數步依序是 3、1、1、3，再依起點回答六筆詢問')
    ys = (66, 184)
    g = _split(s, 128, 84, ys, r=21, fs=19, band=(14, 412, 58))
    tag = {(v, p): g.tag((v, p), '', 'up' if p == 0 else 'down', fs=19, color=C.V, d=19) for v, p in g.pos}
    begin = s.label(14, 18, '起點 1', fs=17, fill=C.V, fw=700, anchor='start')
    yb = 254
    work = s.g(0, yb)
    work.mono(20, 22, 't =', fs=17, fill=C.MUTED, anchor='start')
    clock = work.mono(56, 22, '0', fs=19, fw=700, fill=C.V, anchor='start')
    kind = work.label(74, 22, '偶數步', fs=15, fill=C.INK3, anchor='start')
    work.mono(168, 22, 'cur', fs=15, fill=C.MUTED, anchor='end')
    cur = work.queue(178, 0, 3, w=36, h=30, gap=5, fs=17)
    work.mono(364, 22, 'nxt', fs=15, fill=C.MUTED, anchor='end')
    nxt = work.queue(374, 0, 3, w=36, h=30, gap=5, fs=17)
    now = s.label(20, yb + 22, '', fs=18, fill=C.INK, fw=600, anchor='start')
    ops = s.ops(452, 34, ['{} {} {}'.format(*q) for q in ASK], w=92, h=28, gap=7, fs=17, heads=('', '輸出'))
    for k, name in enumerate('abx'):
        s.mono(ops[0].cx + (k - 1) * 20.4, 19, name, fs=15, fill=C.MUTED)
    note = [s.mono(612, c.cy, '', fs=16, fill=C.INK3, anchor='start', fw=600) for c in ops.cells]

    def paint(d, fresh=()):
        for (v, p), node in g.nodes.items():
            got = d[p][v] < INF
            node.style('warm' if (v, p) in fresh else 'pale' if got else 'plain')
            tag[v, p].set(text=d[p][v] if got else '', fill=C.O if (v, p) in fresh else C.V)
        for a, b in EDGES_IN:
            for p in (0, 1):
                g.edge((a, p), (b, 1 - p)).style('idle')

    def answer(k):
        """回答第 k 筆詢問，標出查詢的狀態。"""
        a, b, x = ASK[k]
        best = BEST[a][0][x % 2][b]
        ops.now(k)
        paint(BEST[a][0])
        begin.set(text=f'起點 {a}')
        now.set(text=f'從 {a} 到 {b}，恰好走 {x} 步' if a != b else f'從 {a} 回到 {b}，恰好走 {x} 步')
        g[b, x % 2].style('on')
        s.phase(600)
        good = best <= x
        assert OUT[k] == ('YES' if good else 'NO')
        g[b, x % 2].style('okfill' if good else 'badfill')
        note[k].set(text=f'{best} {"≤" if good else ">"} {x}', fill=C.G if good else C.R)
        ops.out(k, OUT[k], C.G if good else C.R)

    d = [{v: INF for v in range(1, N + 1)} for _ in (0, 1)]
    d[0][1] = 0
    cur.push(1)
    paint(d, {(1, 0)})
    s.step('上排是偶數步的狀態，下排是奇數步的狀態。起點是 1，走了 0 步，所以上排的 1 記為 0。目標是填好其餘 7 個狀態的最短步數。')
    say = ['t = 1，奇數步。從上排的 1 走一步，到下排的 2 與 3，都是第一次抵達，記為 1，並放進 `nxt`。',
           't = 2，偶數步。從下排的 2 與 3 走到上排，第一次抵達的 3、4、2 記為 2；1 已經是 0，保持不變。',
           't = 3，奇數步。從上排的 3、4、2 走到下排，第一次抵達的只有 1 與 4，記為 3；2 與 3 已經是 1，保持不變。',
           't = 4，偶數步。從下排的 1 與 4 只能走到上排的 2 與 3，都已經抵達過。`nxt` 是空的，這次 BFS 結束。']
    layers = BEST[1][1]
    assert len(layers) == len(say)
    for t, acts in enumerate(layers, 1):
        if t > 1:
            while len(cur):
                cur.pop()
            for v in nxt.values():
                cur.push(v)
            while len(nxt):
                nxt.pop()
        clock.set(text=t)
        kind.set(text=ROWS[t % 2])
        paint(d)
        froms = list(dict.fromkeys(v for v, _, _ in acts))
        assert cur.values() == froms
        for v in froms:
            for w in froms:
                g[w, 1 - t % 2].style('on' if w == v else 'soft')
            cur[froms.index(v)].style('on')
            for u, new in [(u, new) for a, u, new in acts if a == v]:
                g.edge((v, 1 - t % 2), (u, t % 2)).style('warm' if new else 'ink')
                if new:
                    d[t % 2][u] = t
                    g[u, t % 2].style('warm')
                    tag[u, t % 2].set(text=t, fill=C.O)
                    nxt.push(u, style='warm')
            s.phase(700)
        for w in froms:
            g[w, 1 - t % 2].style('on')
        s.step(say[t - 1])
    assert d == BEST[1][0]
    assert d[0] == {1: 0, 2: 2, 3: 2, 4: 2} and d[1] == {1: 3, 2: 1, 3: 1, 4: 3}

    work.hide()
    answer(0)
    s.step('回答起點是 1 的詢問。第一筆到 2，x = 2 是偶數，看上排的 2：最短是 2 步，2 ≤ 2，輸出 `YES`。')
    answer(1)
    s.step('第二筆到 4，x = 1 是奇數，看下排的 4：最短是 3 步，比 1 大，輸出 `NO`。')
    answer(2)
    s.step('第三筆同樣到 4，x = 5 是奇數，最短的 3 步不超過 5，輸出 `YES`。例如 1→2→3→4 之後再走 4→3→4。')
    assert BEST[2][0] == [{1: 2, 2: 0, 3: 2, 4: 2}, {1: 1, 2: 3, 3: 1, 4: 1}]
    answer(3)
    s.step('起點換成 2，重做一次 BFS，結果如圖。第四筆回到 2，x = 1 是奇數，看下排的 2：最短是 3 步，比 1 大，輸出 `NO`。')
    answer(4)
    s.step('第五筆同樣回到 2，x = 2 是偶數，看上排的 2：起點自己是 0 步，0 ≤ 2，輸出 `YES`。')
    assert BEST[3][0] == [{1: 2, 2: 2, 3: 0, 4: 2}, {1: 1, 2: 1, 3: 3, 4: 1}]
    answer(5)
    s.step('起點換成 3，重做一次 BFS。第六筆到 4，x = 8 是偶數，看上排的 4：2 ≤ 8，輸出 `YES`。起點 4 沒有詢問，直接跳過。')
    return s


def branchless():
    """不用 if 的內層迴圈：一律先寫入，再由 nxtSize 決定要不要留下。"""
    s = Scene('第 2 層依序檢查鄰居 1、3、4、2、1、4。每個都先寫進 nxt，只有第一次抵達的 3、4、2 會讓 nxtSize 加 1，最後留下前 3 格')
    t, d = 2, {1: 0, 2: INF, 3: INF, 4: INF}
    seq = [(v, u) for v in (2, 3) for u in _adj(v)]
    assert BEST[1][1][t - 1] == [(2, 1, False), (2, 3, True), (2, 4, True), (3, 2, True), (3, 1, False), (3, 4, False)]
    x0, size, gap = 78, 44, 6
    show = lambda v: 'INF' if v == INF else v
    s.label(x0 + 1.5 * size + gap, 12, '點 2 的鄰居', fs=14, fill=C.MUTED)
    s.label(x0 + 4.5 * size + 4 * gap + 12, 12, '點 3 的鄰居', fs=14, fill=C.MUTED)
    s.mono(x0 - 14, 48, 'u', fs=16, fill=C.MUTED, anchor='end')
    near = [s.cell(x0 + k * (size + gap) + (12 if k > 2 else 0), 26, size, size, u, 'plain', 18) for k, (_, u) in enumerate(seq)]
    da = s.arr(x0, 104, [show(d[v]) for v in d], size=size, gap=gap, style='plain', fs=16, name='d')
    na = s.arr(x0, 198, [''] * (N + 1), size=size, gap=gap, style='plain', fs=18, first=0, name='nxt')
    size_at = na.pointer(0, 'nxtSize = 0')
    xc, ycode = 420, 48
    code = ['old = d[u]', 'd[u] = min(old, t)', 'nxt[nxtSize] = u', 'nxtSize += (old == INF)']
    val = []
    for k, line in enumerate(code):
        y = ycode + k * 58
        s.mono(xc, y, line, fs=16, fill=C.INK3, anchor='start', fw=600)
        val.append(s.label(xc + 16, y + 24, '', fs=16, fill=C.MUTED, anchor='start', mono=False, fw=600))
    nxt, k = [None] * (N + 1), 0
    s.step('第 2 層，t = 2。上一層的點是 2 與 3，鄰居依序是上方的 6 個。`nxtSize` 是目前留下的個數，一開始是 0。')
    say = ['u 是 1，`old` 是 0，代表早已抵達。1 照樣寫進 `nxt[0]`，但是 `nxtSize` 加 0，沒有留下。',
           'u 是 3，`old` 是 `INF`，代表第一次抵達，`d[3]` 變成 2。3 蓋掉 `nxt[0]` 的 1，`nxtSize` 加 1，3 就留下了。',
           'u 是 4，同樣是第一次抵達，`d[4]` 變成 2。4 寫進 `nxt[1]`，`nxtSize` 加 1。',
           'u 是 2，也是第一次抵達，`d[2]` 變成 2。2 寫進 `nxt[2]`，`nxtSize` 變成 3。',
           'u 是 1，`old` 是 0，早已抵達。1 寫進 `nxt[3]`，`nxtSize` 加 0，仍然是 3。',
           'u 是 4，`old` 是 2，剛才已經抵達，`min(2, 2)` 還是 2。4 蓋掉 `nxt[3]` 的 1，`nxtSize` 仍然是 3。']
    for j, (_, u) in enumerate(seq):
        for i, c in enumerate(near):
            c.style('dim' if i < j else 'on' if i == j else 'plain')
        for v in d:
            da[v].style('plain')
        for i in range(N + 1):
            na[i].style('pale' if i < k else 'plain' if nxt[i] is None else 'dim')
        old = d[u]
        fresh = old == INF
        for v in val:
            v.set(text='')
        da[u].style('soft')
        val[0].set(text=f'old 是 {show(old)}', fill=C.O if fresh else C.MUTED)
        s.phase(600)
        d[u] = min(old, t)
        da[u].text(show(d[u])).style('warm' if fresh else 'soft')
        val[1].set(text=f'd[{u}] {"變成" if fresh else "仍然是"} {d[u]}', fill=C.O if fresh else C.MUTED)
        nxt[k] = u
        na[k].text(u).style('soft')
        val[2].set(text=f'{u} 寫進 nxt[{k}]', fill=C.V)
        s.phase(600)
        if fresh:
            na[k].style('warm')
        else:
            na[k].style('dim')
        k += fresh
        na.point(size_at, k)
        size_at.t.set(text=f'nxtSize = {k}')
        val[3].set(text=f'加 {int(fresh)}，{"留下" if fresh else "沒有留下"}', fill=C.O if fresh else C.MUTED)
        s.step(say[j])
    keep = nxt[:k]
    assert keep == [3, 4, 2] == [u for _, u, new in BEST[1][1][t - 1] if new] and k == 3 and nxt == [3, 4, 2, 4, None]
    for c in near:
        c.style('dim')
    for v in d:
        da[v].style('pale')
    for v in val:
        v.set(text='')
    na.style(0, k - 1, 'ok')
    s.step('`nxtSize` 是 3，下一層只會讀取 `nxt` 的前 3 格，也就是第一次抵達的 3、4、2。`nxt[3]` 的 4 沒有留下，不會用到。')
    return s


def csr():
    """把所有鄰居存成一個連續陣列 to，用 start 記錄每個點的起始位置。"""
    s = Scene('範例的鄰居數依序是 2、3、3、2，前綴和得到 start 為 0、2、5、8、10；依序放入五條邊之後，to 是 2 3、1 3 4、2 1 4、2 3 四段')
    size, gap = 42, 5
    s.label(48, 14, '輸入的邊', fs=14, fill=C.MUTED)
    rows = [s.cell(14, 30 + k * 40, 68, 32, f'{a}-{b}', 'dim', 17) for k, (a, b) in enumerate(EDGES_IN)]
    x0 = 168
    deg = {v: START[v + 1] - START[v] for v in range(1, N + 1)}
    assert list(deg.values()) == [2, 3, 3, 2] and sum(deg.values()) == len(TO)
    s.arr(x0, 6, [deg[v] for v in deg], size=size, gap=gap, h=36, style='plain', fs=18, index=False)
    s.label(x0 - 12, 24, '鄰居數', fs=15, fill=C.MUTED, anchor='end')
    st = s.arr(x0, 50, [''] * (N + 1), size=size, gap=gap, h=36, style='plain', fs=18, name='start')
    kinds = {1: 'teal', 2: 'soft', 3: 'teal', 4: 'soft'}
    color = {1: C.T, 2: C.V, 3: C.T, 4: C.V}
    owner = lambda q: next(v for v in deg if START[v] <= q < START[v + 1])
    ta = s.arr(x0, 156, [''] * len(TO), size=size, gap=gap, style='plain', fs=18, first=0, name='to')
    seg = {v: s.brace(ta.cx(START[v]) - size / 2, ta.cx(START[v + 1] - 1) + size / 2, 148, f'點 {v}', down=False, color=color[v], fs=15, fw=600) for v in deg}
    ptr = {v: ta.pointer(START[v], f'pos[{v}]', color=color[v], fs=13, dy=2) for v in deg}
    for v in deg:
        seg[v].hide()
        ptr[v].hide()
    s.step('先數每個點有幾個鄰居，範例依序是 2、3、3、2，合計 10 個。`to` 用 10 格存放全部的鄰居，每個點分到連續的一段。')
    for v in range(1, N + 2):
        st[v].text(START[v]).style('warm')
        s.phase(260)
    for v in deg:
        seg[v].show()
        for i in range(START[v], START[v + 1]):
            ta[i].style(kinds[v])
    s.step('`start[v]` 是排在點 v 前面的鄰居總數，也就是點 v 這一段的開頭，例如 `start[3]` 是 2 + 3 = 5。這種累加的結果稱為前綴和。')
    for v in range(1, N + 2):
        st[v].style('plain')
    for v in deg:
        ptr[v].show()
    s.phase(700)
    at = {v: START[v] for v in deg}
    done = [None] * len(TO)

    def put(k):
        (a, b), (i, j) = FILL[k]
        for r, c in enumerate(rows):
            c.style('on' if r == k else 'pale' if r < k else 'dim')
        for q in range(len(TO)):
            if done[q] is not None:
                ta[q].style(kinds[owner(q)])
        for v, w, q in ((a, b, i), (b, a, j)):
            assert at[v] == q and TO[q] == w
            done[q] = w
            ta[q].text(w).style('warm')
            at[v] += 1
            ta.point(ptr[v], at[v])

    put(0)
    s.step('`pos[v]` 是點 v 下一個鄰居要放的位置，一開始等於 `start[v]`。讀到邊 1-2，把 2 放進點 1 的一段，把 1 放進點 2 的一段，兩個 `pos` 各加 1。')
    put(1)
    s.step('讀到邊 2-3，把 3 放進點 2 的一段，把 2 放進點 3 的一段。')
    for k in (2, 3, 4):
        put(k)
        s.phase(800)
    assert done == TO
    s.step('依序放入 1-3、2-4、3-4 之後，10 格剛好放滿，每個 `pos[v]` 都停在下一段的開頭。')
    for c in rows:
        c.style('pale')
    for q in range(len(TO)):
        ta[q].style('dim')
    for v in deg:
        ptr[v].hide()
    for q in range(START[2], START[3]):
        ta[q].style('okfill')
    st[2].style('ok')
    st[3].style('ok')
    seg[2].p.set(stroke=C.G)
    seg[2].t.set(fill=C.G)
    assert TO[START[2]:START[3]] == [1, 3, 4] and (START[2], START[3]) == (2, 5)
    s.step('要列出點 2 的鄰居，從 `to[start[2]]` 讀到 `to[start[3] - 1]`，也就是索引 2 到 4 的 1、3、4，在記憶體中是連續的一段。')
    return s
