from viz import *

SAMPLE = [0, 2, 3, 2, 3, 2]
QUERIES = [(1, 2), (1, 3), (1, 4)]
T = [0, 2, 3, 4, 5, 6, 7, 8, 4, 6, 9, 10]  # 自訂的 11 顆星球
LOG = 18


def _solve(t):
    """與 AC 程式相同的找環。回傳（depth, root, cycId, pos, cycLen, 每個起點的過程）。"""
    n = len(t) - 1
    depth, root, cyc, pos, state = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
    lens, log = [], []
    for s in range(1, n + 1):
        if state[s]:
            continue
        path, v = [], s
        while state[v] == 0:
            state[v] = 1
            path.append(v)
            v = t[v]
        full, ring = path[:], []
        if state[v] == 1:
            start = path.index(v)
            ring = path[start:]
            for i, u in enumerate(ring):
                cyc[u], pos[u], root[u], state[u] = len(lens), i, u, 2
            lens.append(len(ring))
            path = path[:start]
        for u in reversed(path):
            depth[u], root[u], state[u] = depth[t[u]] + 1, root[t[u]], 2
        log.append((full, v, ring, path[::-1]))
    return depth, root, cyc, pos, lens, log


def _query(t, info, a, b):
    """與 AC 程式相同的詢問。"""
    depth, root, cyc, pos, lens, _ = info
    if depth[b] == 0:
        r = root[a]
        if cyc[r] != cyc[b]:
            return -1
        size = lens[cyc[r]]
        return depth[a] + (pos[b] - pos[r] + size) % size
    if depth[a] < depth[b]:
        return -1
    x = a
    for _ in range(depth[a] - depth[b]):
        x = t[x]
    return depth[a] - depth[b] if x == b else -1


def _brute(t, a, b):
    """逐步走，找出最少步數。"""
    for k in range(len(t)):
        if a == b:
            return k
        a = t[a]
    return -1


for _t in (SAMPLE, T):
    _info = _solve(_t)
    for _a in range(1, len(_t)):
        for _b in range(1, len(_t)):
            assert _query(_t, _info, _a, _b) == _brute(_t, _a, _b)
assert [_query(SAMPLE, _solve(SAMPLE), a, b) for a, b in QUERIES] == [1, 2, -1]
DEPTH, ROOT, CYC, POS, LENS, LOGS = _solve(T)
assert LENS == [5] and [v for v in range(1, 12) if DEPTH[v] == 0] == [4, 5, 6, 7, 8]

# 自訂例子的座標：環是正五邊形，4 在最左邊，沿著傳送門方向是順時針
RC, RR = (356, 140), 80
PT = {1: (22, 140), 2: (107, 140), 3: (192, 140), 9: (514, 93), 10: (606, 93), 11: (606, 185)}
for _k, _v in enumerate((4, 5, 6, 7, 8)):
    _ang = math.pi + _k * 2 * math.pi / 5
    PT[_v] = (RC[0] + RR * math.cos(_ang), RC[1] + RR * math.sin(_ang))


def _graph(s, edge='ink', style='plain'):
    return s.graph(PT, [(v, T[v]) for v in range(1, 12)], directed=True, r=20, fs=18, edge=edge, style=style)


def _pos_tags(s, color=C.T):
    """環內側的 pos 數字，中央標示名稱。"""
    out = {}
    for v in (4, 5, 6, 7, 8):
        x, y = PT[v]
        k = 1 - 34 / RR
        out[v] = s.mono(RC[0] + (x - RC[0]) * k, RC[1] + (y - RC[1]) * k, POS[v], fs=17, fw=700, fill=color)
    out['name'] = s.mono(*RC, 'pos', fs=15, fw=600, fill=color)
    return out


def find():
    """找環並算出 depth、root、pos。"""
    s = Scene('在自訂的 11 顆星球上找環：從 1 走到 8 之後回到 4，得到環 4、5、6、7、8，再由後往前算出 3、2、1 的 depth 是 1、2、3；從 9、10、11 出發都接上已經算好的星球')
    g = _graph(s)
    s.mono(92, 281, 'path', fs=16, fill=C.MUTED, anchor='end')
    tray = s.tray(106, 256, 8, w=42, h=36)
    s.mono(92, 327, 'state', fs=16, fill=C.MUTED, anchor='end')
    s.legend(110, 327, [('plain', '0 還沒走過'), ('on', '1 在目前的路徑上'), ('ok', '2 已經算好')], fs=15)
    # depth 在上、root 在下，兩行文字都放在星球上方，11 的上方有箭頭，改放在下方
    dt = {v: s.mono(PT[v][0], PT[v][1] + (34 if v == 11 else -52), '', fs=15, fw=600, fill=C.O) for v in (1, 2, 3, 9, 10, 11)}
    rt = {v: s.mono(PT[v][0], PT[v][1] + (52 if v == 11 else -34), '', fs=15, fw=600, fill=C.G) for v in dt}
    cells = []

    def push(v):
        cells.append((v, s.cell(*tray.slot(len(cells)), 42, 36, v, 'on', fs=17)))
        g[v].style('on')

    def settle(v, cap=None):
        dt[v].set(text=f'depth {DEPTH[v]}')
        rt[v].set(text=f'root {ROOT[v]}')
        g[v].style('ok')
        g.edge(v, T[v]).style('dim')

    s.step('自訂 11 顆星球，箭頭是傳送門。要找出環，並算出每顆星球走幾步到環上、從哪裡進入環。`path` 依序記錄目前這條路徑經過的星球，星球的顏色代表 `state` 的三種狀態。')
    path, back, ring, rest = LOGS[0]
    assert path == [1, 2, 3, 4, 5, 6, 7, 8] and back == 4 and ring == [4, 5, 6, 7, 8] and rest == [3, 2, 1]
    for v in path:
        push(v)
        s.phase(300)
        if v != path[-1]:
            g.edge(v, T[v]).style('on')
    s.step('從 1 出發，沿著傳送門一路往前走，經過的星球標成紫色並放進 `path`，走到 8。')
    g.edge(8, 4).style('warm')
    s.step('8 的下一顆是 4，已經是紫色，在目前的路徑上：從 4 出發走了一圈又回到 4，找到一個環。')
    f = s.rect(tray.slot(3)[0] - 4, tray.slot(3)[1] - 4, 5 * 48 - 6 + 8, 44, fill='none', stroke=C.T, sw=2.6, rx=8)
    for v in ring:
        g.edge(v, T[v]).style('teal')
        g[v].style('teal')
        cells[path.index(v)][1].style('teal')
    s.step('環上的星球就是 `path` 中從 4 到結尾的這一段：4、5、6、7、8，環長是 5。')
    f.hide()
    for v in ring:
        cells[path.index(v)][1].hide()
        g[v].style('ok')
    tags = _pos_tags(s)
    s.step('環上的星球 `depth` 是 0，`root` 是自己。環內側的 `pos` 從 4 開始，沿著傳送門方向編號 0 到 4。算好之後從 `path` 移除，標成綠色。')
    g.edge(3, 4).style('warm')
    s.phase(700)
    settle(3)
    cells[2][1].hide()
    g.edge(3, 4).style('warm')
    assert DEPTH[3] == 1 and ROOT[3] == 4
    s.step('`path` 剩下 1、2、3，由後往前算。3 的下一顆是 4，已經算好，所以 `depth[3]` = 0 + 1 = 1，`root[3]` 與 4 相同，是 4。')
    g.edge(3, 4).style('dim')
    for v in (2, 1):
        g.edge(v, T[v]).style('warm')
        s.phase(600)
        settle(v)
        cells[v - 1][1].hide()
        s.phase(500)
    assert [DEPTH[2], DEPTH[1]] == [2, 3] and ROOT[1] == ROOT[2] == 4
    s.step('接著算 2，再算 1。每顆的 `depth` 都是下一顆加 1，得到 2 與 3；`root` 都與下一顆相同，是 4。')
    cells.clear()
    assert LOGS[1] == ([9], 6, [], [9])
    push(9)
    s.phase(600)
    g.edge(9, 6).style('warm')
    s.step('從下一顆還沒走過的 9 出發。9 的下一顆是 6，已經是綠色，代表接上了算好的部分，沒有新的環。')
    settle(9)
    cells[0][1].hide()
    s.phase(500)
    for v, prev in ((10, 9), (11, 10)):
        cells.clear()
        assert LOGS[v - 8] == ([v], prev, [], [v])
        push(v)
        g.edge(v, prev).style('warm')
        s.phase(600)
        settle(v)
        cells[0][1].hide()
        s.phase(400)
    assert [DEPTH[v] for v in (9, 10, 11)] == [1, 2, 3] and {ROOT[v] for v in (9, 10, 11)} == {6}
    s.step('9 的 `depth` 是 0 + 1 = 1，`root` 是 6。從 10、11 出發也一樣，`depth` 是 2 與 3。全部算好，每顆星球只放進 `path` 一次。')
    assert tags
    return s


def ring():
    """b 在環上：先走到環上，再沿著環走。"""
    a, b = 11, 5
    r = ROOT[a]
    steps = (POS[b] - POS[r] + LENS[0]) % LENS[0]
    assert (r, DEPTH[a], POS[b], POS[r], steps, _query(T, _solve(T), a, b)) == (6, 3, 1, 2, 4, 7)
    s = Scene('從 a = 11 走到環上的 b = 5。先走 3 步到環上的 6，再沿著環走 6、7、8、4、5 共 4 步，總共 7 步')
    g = _graph(s, 'dim', 'dim')
    _pos_tags(s, C.MUTED)
    x, k = a, 0
    while x != b:
        g[x].style('soft' if DEPTH[x] else 'teal')
        g.edge(x, T[x]).style('on' if DEPTH[x] else 'teal')
        x, k = T[x], k + 1
    assert k == 7
    g[r].style('tealfill')
    g[b].style('okfill')
    g[a].style('on')
    s.label(PT[a][0] + 30, PT[a][1], 'a = 11', fs=17, fw=700, fill=C.V, anchor='start')
    s.label(PT[b][0], PT[b][1] - 36, 'b = 5', fs=17, fw=700, fill=C.G)
    s.label(PT[r][0] + 6, PT[r][1] - 36, 'r = root[a] = 6', fs=17, fw=700, fill=C.T, anchor='start')
    y = 264
    s.label(24, y, '走到環上', fs=16, fw=600, fill=C.V, anchor='start')
    s.mono(116, y, f'depth[a] = {DEPTH[a]}', fs=17, fw=700, fill=C.V, anchor='start')
    s.label(24, y + 32, '沿著環走', fs=16, fw=600, fill=C.T, anchor='start')
    s.mono(116, y + 32, f'(pos[b] - pos[r] + len) % len = ({POS[b]} - {POS[r]} + {LENS[0]}) % {LENS[0]} = {steps}', fs=17, fw=700, fill=C.T, anchor='start')
    s.label(24, y + 64, '合計', fs=16, fw=600, fill=C.G, anchor='start')
    s.mono(116, y + 64, f'{DEPTH[a]} + {steps} = {DEPTH[a] + steps}', fs=17, fw=700, fill=C.G, anchor='start')
    return s


def tree():
    """b 不在環上：每走一步 depth 減 1，只有一個時刻可能遇到 b。"""
    b = 3
    info = _solve(T)
    assert _query(T, info, 1, b) == 2 and _query(T, info, 11, b) == -1
    s = Scene('星球依 depth 由大到小排成四行，每走一步往右一行。要走到 depth 是 1 的 b = 3，從 1 走 2 步停在 3，答案是 2；從 11 走 2 步停在 9，不是 3，答案是 -1')
    X = {3: 60, 2: 190, 1: 320, 0: 450}
    pos = {v: (X[DEPTH[v]], 92 if ROOT[v] == 4 else 192) for v in (1, 2, 3, 4, 9, 10, 11, 6)}
    s.rect(X[1] - 44, 26, 88, 214, fill=C.OL, stroke=C.O, sw=1.6, rx=10, dash='6 5')
    for d, x in X.items():
        s.label(x, 8, f'depth {d}' if d else 'depth 0（環上）', fs=16, fw=700, fill=C.O if d == 1 else C.INK3)
    s.arrow(X[3], 262, X[0], 262, stroke=C.INK3, sw=2)
    s.label((X[3] + X[0]) / 2, 280, '每走一步，depth 減 1', fs=16, fw=600, fill=C.INK3)
    g = s.graph(pos, [(v, T[v]) for v in pos if T[v] in pos and DEPTH[v]], directed=True, r=21, fs=19, edge='dim')
    for a, st, node in ((1, 'on', 'okfill'), (11, 'bad', 'badfill')):
        x = a
        for _ in range(DEPTH[a] - DEPTH[b]):
            g.edge(x, T[x]).style(st)
            g[x].style('soft' if st == 'on' else 'bad')
            x = T[x]
        g[x].style(node)
        assert (x == b) == (a == 1)
        s.label(pos[a][0], pos[a][1] - 36, f'a = {a}', fs=16, fw=700, fill=C.V if st == 'on' else C.R)
    s.label(X[1], pos[3][1] - 36, 'b = 3', fs=16, fw=700, fill=C.G)
    for y, color, t1, t2 in ((92, C.G, '走 2 步停在 3，就是 b', '答案 2'), (192, C.R, '走 2 步停在 9，不是 b', '答案 -1')):
        s.label(504, y - 13, t1, fs=16, fw=600, fill=color, anchor='start')
        s.label(504, y + 13, t2, fs=16, fw=700, fill=color, anchor='start')
    return s


class _Card:
    """一顆星球的卡片：depth、root，環上的星球再加上 pos。"""

    def __init__(self, s, x, y, rows, w=92, row=23):
        self.g, self.h = s.g(x, y), row * len(rows) + 10
        self.box = self.g.rect(0, 0, w, self.h, rx=8)
        self.t = {}
        for k, (name, v) in enumerate(rows):
            self.g.mono(10, 5 + row * (k + 0.5), name, fs=14, fill=C.MUTED, anchor='start')
            self.t[name] = self.g.mono(w - 12, 5 + row * (k + 0.5), v, fs=16, fw=700, anchor='end')

    def style(self, name, only=(), color=C.V):
        fill, stroke, _, sw = STYLES[name]
        self.box.set(fill=fill, stroke=stroke, sw=sw)
        for k, t in self.t.items():
            t.set(fill=color if k in only else C.INK)
        return self


def run():
    """範例推演：三筆詢問。"""
    info = _solve(SAMPLE)
    depth, root, cyc, pos, lens, _ = info
    assert depth[1:] == [1, 0, 0, 1, 1] and root[1:] == [2, 2, 3, 3, 2] and pos[2:4] == [0, 1] and lens == [2]
    s = Scene('範例的五顆星球，2 與 3 形成環。從 1 到 2 走 1 步；從 1 到 3 先走 1 步到 2，再沿著環走 1 步，共 2 步；4 不在環上，從 1 走 0 步停在 1，不是 4，答案是 -1')
    at = {1: (146, 70), 5: (146, 210), 2: (296, 140), 3: (430, 140), 4: (564, 140)}
    g = s.graph(at, [(v, SAMPLE[v]) for v in range(1, 6)], directed=True, r=22, fs=19, edge='ink', bend={(2, 3): 40, (3, 2): 40})
    place = {1: (20, 42), 5: (20, 182), 2: (250, 10), 3: (384, 10), 4: (600, 112)}
    card = {v: _Card(s, *place[v], [('depth', depth[v]), ('root', root[v])] + ([('pos', pos[v])] if depth[v] == 0 else [])) for v in at}
    s.label(363, 214, '環長 2', fs=15, fw=600, fill=C.T)
    rows = []
    for i, (a, b) in enumerate(QUERIES):
        bx = 24 + i * 226
        rows.append((s.label(bx, 306, f'從 {a} 到 {b}', fs=17, anchor='start', fw=600, fill=C.MUTED), s.cell(bx + 96, 288, 50, 36, '', 'idle', fs=19)))
    eq = s.label(24, 268, '', fs=17, fw=700, anchor='start')

    def clear():
        for v in at:
            g[v].style('plain')
            card[v].style('plain')
        for v in at:
            g.edge(v, SAMPLE[v]).style('ink')
        eq.set(text='')

    for v in (2, 3):
        g[v].style('teal')
        g.edge(v, SAMPLE[v]).style('teal')
        card[v].style('teal')
    s.step('範例的 5 顆星球，卡片已用找環的方法填好。青色的 2 與 3 是長度 2 的環，`pos` 是 0 與 1；1、4、5 都走 1 步就到環上。下方是三筆詢問。')

    def ring_query(i, cap1, cap2):
        a, b = QUERIES[i]
        r = root[a]
        assert depth[b] == 0 and cyc[r] == cyc[b]
        clear()
        rows[i][0].set(fill=C.INK)
        g[a].style('on')
        g[b].style('ok')
        card[b].style('ok', ('depth',), C.G)
        s.phase(800)
        card[a].style('soft', ('depth', 'root'))
        g.edge(a, r).style('on')
        if r != b:
            g[r].style('teal')
        eq.set(text=f'走到環上：depth[{a}] = {depth[a]} 步', fill=C.V)
        s.step(cap1)
        x, k = r, (pos[b] - pos[r] + lens[0]) % lens[0]
        card[r].style('teal' if r != b else 'ok', ('pos',), C.T)
        card[b].style('ok', ('pos',), C.T)
        for _ in range(k):
            g.edge(x, SAMPLE[x]).style('teal')
            x = SAMPLE[x]
        assert x == b
        ans = _query(SAMPLE, info, a, b)
        assert ans == depth[a] + k
        eq.set(text=f'沿著環走：({pos[b]} - {pos[r]} + {lens[0]}) % {lens[0]} = {k} 步，合計 {depth[a]} + {k} = {ans}', fill=C.T)
        s.phase(700)
        g[b].style('okfill')
        rows[i][1].text(ans).style('ok')
        s.step(cap2)

    ring_query(0, '從 1 到 2：2 的 `depth` 是 0，在環上。1 的 `root` 是 2，所以先走 1 步到環上的 2。',
               '走到的 2 就是終點，兩者的 `pos` 都是 0，沿著環要走 (0 - 0 + 2) % 2 = 0 步。合計 1 + 0 = 1，答案是 1。')
    ring_query(1, '從 1 到 3：3 的 `depth` 是 0，也在環上。同樣先走 1 步到環上的 2，2 與 3 在同一個環上，走得到。',
               '沿著環從 `pos` 是 0 的 2 走到 `pos` 是 1 的 3，走 (1 - 0 + 2) % 2 = 1 步。合計 1 + 1 = 2，答案是 2。')
    a, b = QUERIES[2]
    clear()
    rows[2][0].set(fill=C.INK)
    g[a].style('on')
    g[b].style('warm')
    card[b].style('warm', ('depth',), C.O)
    s.phase(800)
    for v in (2, 3):
        g[v].style('dim')
    s.step('從 1 到 4：4 的 `depth` 是 1，不在環上。1 一旦進入環就不會再離開，因此只能在進入環之前遇到 4。')
    card[a].style('soft', ('depth',), C.V)
    d = depth[a] - depth[b]
    assert d == 0 and _query(SAMPLE, info, a, b) == -1
    eq.set(text=f'd = depth[{a}] - depth[{b}] = {depth[a]} - {depth[b]} = {d}', fill=C.V)
    s.phase(900)
    g[a].style('bad')
    rows[2][1].text(-1).style('bad')
    s.step('要與 4 的 `depth` 相同，只能走 d = 1 - 1 = 0 步，停在 1，不是 4，所以走不到，答案是 -1。')
    clear()
    for r in rows:
        r[1].style('okfill')
    s.step('三筆詢問的答案依序是 1、2、-1，與範例相同。')
    return s
