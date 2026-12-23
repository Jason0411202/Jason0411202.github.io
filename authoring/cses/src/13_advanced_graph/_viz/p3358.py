"""3358 Split into Two Paths：依拓撲順序決定每個點接在哪一條路徑後面，只記錄另一條路徑的結尾位置 j。"""
from itertools import product

from viz import C, Scene

N = 5
EDGES = [(1, 2), (1, 4), (3, 4), (4, 5)]
OUT = [[1, 2], [3, 4, 5]]
EDGES2 = [(1, 2), (1, 3), (1, 4), (1, 5)]


def _topo(n, edges):
    """反向的 Kahn 演算法，回傳 t（t[0] 是 0）。"""
    out, radj = {v: 0 for v in range(1, n + 1)}, {v: [] for v in range(1, n + 1)}
    for a, b in edges:
        out[a] += 1
        radj[b].append(a)
    q = [v for v in out if out[v] == 0]
    for u in q:
        for v in radj[u]:
            out[v] -= 1
            if out[v] == 0:
                q.append(v)
    return [0] + q[::-1]


def _solve(n, edges):
    """與 AC 程式相同。log 的每一項是加入 t[i+1] 時的 (linked, sw, 處理後的 S)，
    way[i] 是處理完前 i 個點時，每個 j 對應的一種分法 (以 i 結尾的那條, 另一條)，內容都是位置。"""
    t = _topo(n, edges)
    pos = {v: k for k, v in enumerate(t)}
    S, frm, log, way = [0], [0] * (n + 1), [], {1: {0: ([1], [])}}
    for i in range(1, n):
        ins = [pos[a] for a, b in edges if b == t[i + 1]]
        linked, sw = i in ins, 0 if 0 in S else -1
        for p in ins:
            if p in S:
                sw = p
        new = {j: (way[i][j][0] + [i + 1], way[i][j][1]) for j in S} if linked else {}
        S = list(S) if linked else []
        if sw != -1:
            frm[i + 1] = sw
            S.append(i)
            new[i] = (way[i][sw][1] + [i + 1], way[i][sw][0])
        log.append((linked, sw, S))
        way[i + 1] = new
        if not S:
            return t, log, way, frm, None
    pre, j = [0] * (n + 1), S[-1]
    ends = [t[n], t[j]]
    for i in range(n, 1, -1):
        if j == i - 1:
            pre[t[i]] = t[frm[i]]
            j = frm[i]
        else:
            pre[t[i]] = t[i - 1]
    paths = []
    for v in ends:
        path = []
        while v:
            path.append(v)
            v = pre[v]
        paths.append(path[::-1])
    return t, log, way, frm, paths


def _brute(n, edges):
    """枚舉每個點屬於哪一條路徑，回傳能不能分成兩條。"""
    t = _topo(n, edges)[1:]
    for pick in product((0, 1), repeat=n):
        parts = [[v for v, p in zip(t, pick) if p == k] for k in (0, 1)]
        if all((a, b) in edges for part in parts for a, b in zip(part, part[1:])):
            return True
    return False


T, LOG, WAY, FROM, PATHS = _solve(N, EDGES)
T2, LOG2, WAY2, _, PATHS2 = _solve(N, EDGES2)
assert T == [0, 3, 1, 4, 5, 2] and PATHS == OUT and _brute(N, EDGES)
assert [x[2] for x in LOG] == [[1], [1, 2], [1, 2], [4]]
assert T2 == [0, 1, 5, 4, 3, 2] and PATHS2 is None and not _brute(N, EDGES2)
assert [x[2] for x in LOG2] == [[0, 1], [2], []]


def order():
    """範例一：依拓撲順序排成一列之後，兩條路徑都由左往右走。"""
    s = Scene('範例一的圖依拓撲順序 3、1、4、5、2 排成一列，每條邊都由左指向右。路徑 3 到 4 到 5 與路徑 1 到 2 包含所有點，邊 1 到 4 沒有使用')
    s.label(92, 10, '範例一的圖', fs=16, fw=700)
    pos = {1: (36, 66), 2: (148, 66), 3: (36, 186), 4: (92, 126), 5: (148, 186)}
    s.graph(pos, EDGES, directed=True, r=18, fs=17, edge='ink')
    s.arrow(196, 126, 244, 126, stroke=C.INK3, sw=2.2, head=9)
    s.label(500, 10, '依拓撲順序排成一列', fs=16, fw=700)
    a = s.arr(282, 104, T[1:], size=44, gap=46, name='t', fs=19)
    for path, st in ((PATHS[1], 'soft'), (PATHS[0], 'teal')):
        for v in path:
            a[T.index(v)].style(st)
    for x, y in EDGES:
        i, j = T.index(x), T.index(y)
        assert i < j
        if any((x, y) in zip(p, p[1:]) for p in PATHS):
            on = x in PATHS[1]
            a.arc(i, j, 'on' if on else 'teal', up=on, head=8, h=None if on else 44)
        else:
            a.arc(i, j, 'idle', head=7, dash='5 5', h=20)
    return s


def state():
    """兩種接法：接在 t[i] 後面，j 不變；接在 t[j] 後面，另一條的結尾變成 i。"""
    s = Scene('處理完 5 個點時，一條路徑以位置 5 結尾，另一條以位置 3 結尾。位置 6 接在 5 後面時 j 仍是 3；接在 3 後面時另一條的結尾變成 5，j 變成 5')
    cur, oth = [1, 4, 5], [2, 3]
    for k, (title, tail, j) in enumerate((('接在 t[i] 後面', 5, 3), ('接在 t[j] 後面', 3, 5))):
        x = 16 + k * 380
        s.label(x + 168, 10, title, fs=17, fw=700)
        a = s.arr(x, 104, [''] * 6, size=42, gap=16)
        for path, st, up in ((cur, 'soft', True), (oth, 'teal', False)):
            for p in path:
                a[p].style(st)
            for p, q in zip(path, path[1:]):
                a.arc(p, q, 'on' if up else 'teal', up=up, head=7)
        a[6].style('warm')
        s.mono(a.cx(6), 125, 'i+1', fs=14, fw=700, fill=C.O)
        a.arc(tail, 6, 'warm', up=k == 0, head=9, sw=3)
        s.mono(a.cx(5), 125, 'i', fs=17, fw=700, fill=C.V)
        s.mono(a.cx(3), 125, 'j', fs=17, fw=700, fill=C.T)
        s.label(x + 168, 236, f'另一條的結尾是位置 {j}，' + ('j 不變' if k == 0 else 'j 變成 i'), fs=16, fw=600, fill=C.INK3)
    return s


class _Board:
    """拓撲順序的一列、S 的標記，以及每個 j 對應的一種分法。欄的位置都對齊，第 0 欄代表另一條是空的。"""

    def __init__(self, s, n, edges, t, way, rows):
        self.s, self.t, self.pos = s, t, {v: k for k, v in enumerate(t)}
        self.a = a = s.arr(180, 84, t[1:], size=40, gap=44, name='', index=False, fs=18, style='plain')
        self.cx = a.cx
        s.mono(100, 104, 't', fs=16, fill=C.MUTED, anchor='end')
        s.label(82, 142, '位置', fs=15, fill=C.MUTED, anchor='end')
        self.S = []
        for p in range(n + 1):
            s.mono(a.cx(p), 142, p, fs=15, fill=C.INK3)
            if p < n:
                self.S.append(s.cell(a.cx(p) - 20, 156, 40, 30, '', 'dim', 15, rx=6))
        s.mono(82, 171, 'S', fs=16, fill=C.MUTED, anchor='end')
        self.arc = {(x, y): a.arc(self.pos[x], self.pos[y], 'idle', head=7, h=10 + 13 * (self.pos[y] - self.pos[x])) for x, y in edges}
        self.linked = s.var(586, 84, 'linked', '', w=62, h=32, fs=15, style='idle', namew=66)
        self.sw = s.var(586, 128, 'sw', '', w=62, h=32, fs=15, style='idle', namew=66)
        self.block = {(i, j): self._block(k, w) for i, ways in way.items() for k, (j, w) in enumerate(sorted(ways.items()))}
        self.empty = s.label(a.cx(2), 250, 'S 是空的，沒有任何分法', fs=17, fw=700, fill=C.R, op=1)
        self.empty.hide()
        s.rect(0, 204 + rows * 98, 10, 1, fill='none', stroke='none', sw=0)

    def _block(self, k, w):
        cur, oth = w
        s, j = self.s, oth[-1] if oth else 0
        g = s.g(0, 208 + k * 98, op=1)
        g.rect(30, 0, 632, 86, fill=C.PAPER2, stroke=C.LINE2, sw=1, rx=8)
        g.mono(44, 43, f'j = {j}', fs=17, fw=700, fill=C.T, anchor='start')
        for path, y, st, e in ((cur, 23, 'soft', 'on'), (oth, 62, 'teal', 'teal')):
            col = C.V if e == 'on' else C.T
            for p, q in zip(path, path[1:]):
                g.arrow(self.cx(p) + 19, y, self.cx(q) - 19, y, stroke=col, sw=2.4, head=8)
            for p in path:
                last = p == path[-1]
                g.cell(self.cx(p) - 16, y - 16, 32, 32, self.t[p], ('on' if e == 'on' else 'tealfill') if last else st, 16, rx=16)
        if not oth:
            g.label(self.cx(0), 62, '空的', fs=15, fill=C.T, fw=600)
        g.label(652, 23, '目前這條', fs=15, fill=C.V, anchor='end')
        g.label(652, 62, '另一條', fs=15, fill=C.T, anchor='end')
        g.hide()
        return g

    def mark(self, S, i=None):
        """標出 S 的內容，i 不是 None 時顯示這時候的分法。"""
        for p, c in enumerate(self.S):
            c.style('teal' if p in S else 'dim')
            c.text(p if p in S else '')
        if i is not None:
            for (a, _), g in self.block.items():
                g.show() if a == i else g.hide()


def _play(s, n, edges, t, log, way, rows, first, look, done):
    b = _Board(s, n, edges, t, way, rows)
    S = [0]
    b.a[1].style('on')
    b.mark(S, 1)
    s.step(first)
    for i, (linked, sw, after) in enumerate(log, 1):
        v = t[i + 1]
        for p, c in enumerate(b.a, 1):
            c.style('soft' if p <= i else 'warm' if p == i + 1 else 'plain')
        for (x, y), e in b.arc.items():
            p = b.pos[x]
            e.style('idle' if y != v else 'on' if p == i else 'teal' if p in S else 'bad')
        b.linked.set('true' if linked else 'false', style='soft' if linked else 'bad')
        b.sw.set(sw, style='teal' if sw != -1 else 'bad')
        if look[i - 1]:
            s.step(look[i - 1])
        else:
            s.phase(900)
        S = after
        b.mark(S, i + 1)
        if not S:
            b.empty.show()
        s.step(done[i - 1])
    return b


def run():
    """範例一：每加入一個點，S 與對應的分法怎麼變化。"""
    s = Scene('範例一依拓撲順序 3、1、4、5、2 加入每個點。S 依序是 0、1、1 與 2、1 與 2、4，最後不是空的，兩條路徑是 1 到 2 與 3 到 4 到 5')
    b = _play(s, N, EDGES, T, LOG, WAY, 2,
              '範例一依拓撲順序排成一列。處理完位置 1 的點 3：3 自成一條，另一條是空的，記成 j = 0。',
              [
                  '加入點 1。沒有邊指向它，不能接在 3 後面，`linked` 是 false。0 在 `S` 中，1 可以當另一條的開頭，`sw` = 0。',
                  '加入點 4。有邊 1 → 4，可以接在目前這條後面。也有邊 3 → 4，3 的位置 1 在 `S` 中，可以接在另一條後面。',
                  '加入點 5。有邊 4 → 5，可以接在目前這條後面。它沒有別的入邊，不能接在另一條後面，`sw` = -1。',
                  '加入點 2。沒有邊 5 → 2，不能接在 5 後面。有邊 1 → 2，1 的位置 2 在 `S` 中，可以接在另一條後面。',
              ],
              [
                  '清掉原有的 0，加入 1。現在以點 1 結尾的是目前這條，原本的 3 變成另一條，它的結尾在位置 1。',
                  '兩種接法都保留。4 接在 1 後面時 j 仍是 1；接在 3 後面時，點 1 變成另一條的結尾，加入 j = 2。',
                  '兩種分法都把 5 接在 4 後面，另一條不變，`S` 仍然是 1 與 2。',
                  '清掉 1 與 2。2 接在點 1 後面，3、4、5 變成另一條，加入 j = 4。所有點都處理完，`S` 不是空的，答案是 YES。',
              ])
    assert b
    return s


def fail():
    """範例二：S 變成空的，答案是 NO。"""
    s = Scene('範例二的拓撲順序是 1、5、4、3、2，只有點 1 指向其他點。S 依序是 0、0 與 1、2，加入點 3 時兩種接法都不行，S 變成空的，答案是 NO')
    _play(s, N, EDGES2, T2, LOG2, WAY2, 2,
          '範例二只有點 1 指向其他四個點，拓撲順序是 1、5、4、3、2。處理完點 1 時，另一條是空的，j = 0。',
          [None, None, None],
          [
              '加入點 5。有邊 1 → 5，可以接在點 1 後面，j 仍是 0；也可以當另一條的開頭，加入 j = 1。',
              '加入點 4。沒有邊 5 → 4，只能接在另一條後面。當它的開頭或接在點 1 後面都可以，結果都是 j = 2，圖中畫出後者。',
              '加入點 3。沒有邊 4 → 3，原有的 2 被清掉。3 只有來自點 1 的入邊，位置 1 不在 `S` 中。`S` 變成空的，答案是 NO。',
          ])
    return s


def restore():
    """範例一：由最後的狀態往回推，用 from 找出每個點在路徑上的前一個點。"""
    s = Scene('範例一由 j = 4 往回推。點 2 接在點 1 後面、點 5 接在點 4 後面、點 4 接在點 3 後面、點 1 是開頭，得到 1 到 2 與 3 到 4 到 5')
    a = s.arr(120, 84, T[1:], size=46, gap=58, name='', index=False, fs=19, style='plain')
    s.mono(66, 107, 't', fs=16, fill=C.MUTED, anchor='end')
    s.label(66, 146, '位置', fs=15, fill=C.MUTED, anchor='end')
    s.mono(66, 180, 'from', fs=16, fill=C.MUTED, anchor='end')
    used = [i + 1 for i, (_, sw, _) in enumerate(LOG, 1) if sw != -1]
    frm = {}
    for p in range(1, N + 1):
        s.mono(a.cx(p), 146, p, fs=15, fill=C.INK3)
        frm[p] = s.cell(a.cx(p) - 23, 162, 46, 34, FROM[p] if p in used else '-', 'idle' if p in used else 'dim', 17)
    j, walk = LOG[-1][2][-1], []
    lane = {N: 'on', j: 'teal'}
    for i in range(N, 1, -1):
        sw = j == i - 1
        prev = FROM[i] if sw else i - 1
        j = FROM[i] if sw else j
        lane.setdefault(prev, lane[i])
        walk.append((i, sw, prev, j))
    assert [[T[i], T[p]] for i, _, p, _ in walk] == [[2, 1], [5, 4], [4, 3], [1, 0]]
    arc = {i: a.arc(p, i, lane[i], head=8, h=14 + 12 * (i - p)).hide() for i, _, p, _ in walk if p}
    j = LOG[-1][2][-1]
    ptr = s.pointer(a.cx(j), 210, 'j', up=True, color=C.T, fs=17)
    a[N].style('soft')
    a[j].style('teal')
    s.step('`S` 的最後一個元素是 4，所以 j = 4：兩條路徑的結尾是位置 5 的點 2，以及位置 4 的點 5。`from` 是當時記下的接法。')
    say = {
        5: '看位置 5 的點 2。j = 4 恰好是前一個位置，代表它接在另一條後面，接的位置是 `from[5]` = 2，也就是點 1。j 改成 2。',
        4: '看位置 4 的點 5。j = 2 不是前一個位置 3，代表它接在前一個位置的點 4 後面，j 不變。',
        3: '看位置 3 的點 4。j = 2 恰好是前一個位置，它接在 `from[3]` = 1 後面，也就是點 3。j 改成 1。',
        2: '看位置 2 的點 1。j = 1 恰好是前一個位置，而 `from[2]` = 0，代表它是開頭，沒有前一個點。兩條路徑還原完成。',
    }
    for i, sw, prev, j in walk:
        for p in used:
            frm[p].style('warm' if sw and p == i else 'idle')
        if prev:
            arc[i].show()
            a[prev].style('soft' if lane[prev] == 'on' else 'teal')
        if j:
            ptr.move(a.cx(j))
        else:
            ptr.hide()
        s.step(say[i])
    return s
