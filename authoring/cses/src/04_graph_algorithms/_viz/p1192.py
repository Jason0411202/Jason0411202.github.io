from collections import deque

from viz import *

GRID = ['########', '#..#...#', '####.#.#', '#..#...#', '########']
DR, DC = (-1, 1, 0, 0), (0, 0, -1, 1)


def _rooms():
    """與 AC 程式相同的掃描與 BFS。回傳每個房間的 (起點, 每一層的格子, 每一格的來源)。"""
    g = [list(row) for row in GRID]
    R, Q = len(g), len(g[0])
    out = []
    for i in range(R):
        for j in range(Q):
            if g[i][j] != '.':
                continue
            g[i][j] = '#'
            dist, src, q = {(i, j): 0}, {}, deque([(i, j)])
            while q:
                r, c = q.popleft()
                for d in range(4):
                    v = r + DR[d], c + DC[d]
                    if not (0 <= v[0] < R and 0 <= v[1] < Q) or g[v[0]][v[1]] != '.':
                        continue
                    g[v[0]][v[1]] = '#'
                    dist[v], src[v] = dist[r, c] + 1, (r, c)
                    q.append(v)
            layers = [[v for v in dist if dist[v] == k] for k in range(max(dist.values()) + 1)]
            out.append(((i, j), layers, src))
    return out


ROOMS = _rooms()
assert len(ROOMS) == 3


def run():
    """逐格掃描，遇到新的房間就用 BFS 走遍。"""
    s = Scene('在範例的地圖上逐格掃描：依序在左上、右側、左下遇到還沒走過的地板，每次都以 BFS 走遍整個房間並標上編號，共 3 個房間')
    R, Q = len(GRID), len(GRID[0])
    t = s.table(0, 0, [['' for _ in row] for row in GRID], w=52, h=42, gap=16, first=(0, 0), fs=19, rx=6)
    for r, row in enumerate(GRID):
        for c, ch in enumerate(row):
            t[r, c].style('wall' if ch == '#' else 'plain')
    counter = s.var(t.right + 34, t[2, 0].y + 1, 'counter', 0, w=48, h=40, fs=16, namew=78, style='idle')
    eye = t.frame(0, 0, 0, 0, color=C.O, pad=5, sw=3.4)
    s.step('深色是牆壁，白色是還沒走過的地板。橙框由上往下、由左往右逐格掃描，每遇到一格白色，就代表找到一個新的房間。')
    at, seen = 0, set()

    def scan(to):
        """橙框逐格移到第 to 格，沿途都不是還沒走過的地板。"""
        nonlocal at
        while at < to:
            at += 1
            r, c = divmod(at, Q)
            assert at == to or GRID[r][c] == '#' or (r, c) in seen
            t.fit(eye, r, c, r, c)
            if at < to:
                s.phase(110)

    def found(k, cap):
        start = ROOMS[k][0]
        scan(start[0] * Q + start[1])
        s.phase(260)
        t[start].style('on')
        t[start].text(k + 1)
        counter.set(k + 1, 'warm')
        seen.add(start)
        s.step(cap)
        counter.set(style='idle')

    arrows = {}

    def spread(k, a, b):
        """第 k 個房間的第 a 到 b 層。"""
        _, layers, src = ROOMS[k]
        for d in range(a, b + 1):
            for v in layers[d - 1]:
                t[v].style('soft')
            for v in layers[d]:
                arrows[v] = t.arrow(src[v], v, stroke=C.V, sw=2.4, inset=0.56)
                t[v].style('on').text(k + 1)
                seen.add(v)
            if d < b:
                s.phase(520)

    def done(k):
        s.phase(520)
        for v in sum(ROOMS[k][1], []):
            t[v].style('ok')
            if v in arrows:
                arrows[v].set(stroke=C.G)

    size = [sum(map(len, r[1])) for r in ROOMS]
    assert size == [2, 8, 2]
    found(0, '橙框略過牆壁，停在第一格還沒走過的地板，找到新的房間。`counter` 加一變成 1，這一格標上房間編號 1。')
    spread(0, 1, 1)
    done(0)
    s.step('從這一格做 BFS，走遍彼此相連的地板。箭頭代表從哪一格走過來。這個房間只有 2 格，全部走完後變成綠色。')
    found(1, '繼續掃描：右邊一格已經標上 1，屬於算過的房間，直接略過。再往右遇到還沒走過的地板，是第二個房間，`counter` 變成 2。')
    spread(1, 1, 2)
    s.step('BFS 一層一層往外走，深紫色是最新走到的格子。房間中央是牆壁，所以分成往下與往右兩個方向前進。')
    spread(1, 3, 4)
    assert ROOMS[1][1][4] == [(3, 6)]
    done(1)
    s.step('兩個方向在右下角會合，這 8 格都走完了。它們彼此相連，屬於同一個房間，全部標上 2。')
    found(2, '接下來掃描到的格子不是牆壁，就是已經標上 2，全部略過。直到左下方又遇到還沒走過的地板：第三個房間，`counter` 變成 3。')
    spread(2, 1, 1)
    done(2)
    s.step('BFS 走遍這個房間的 2 格，標上 3。')
    scan(R * Q - 1)
    s.phase(300)
    eye.hide()
    assert seen == {(r, c) for r in range(R) for c in range(Q) if GRID[r][c] == '.'}
    counter.set(style='okfill')
    s.step('掃描完剩下的格子，沒有白色的地板了。`counter` 是 3，這張地圖有 3 個房間，與範例相同。')
    return s


def _pushes(n, early):
    """n × n 的空地從左上角做 BFS，每一格放進 queue 的次數。early=True 在放入時標記，否則等到取出時才標記。"""
    vis, put, src = set(), {}, []
    q = deque([(0, 0)])
    put[0, 0] = 1
    if early:
        vis.add((0, 0))
    while q:
        r, c = q.popleft()
        vis.add((r, c))
        for d in range(4):
            v = r + DR[d], c + DC[d]
            if 0 <= v[0] < n and 0 <= v[1] < n and v not in vis:
                if early:
                    vis.add(v)
                put[v] = put.get(v, 0) + 1
                src.append(((r, c), v))
                q.append(v)
    return put, src


def mark():
    """標記的時機：放入時標記，每格只放一次；取出時才標記，次數是上面與左邊的和。"""
    n = 4
    s = Scene('4 × 4 空地上每一格放進 queue 的次數：放入時就標記時每格都是 1 次，共 16 次；取出時才標記時，每一格的次數是上面與左邊兩格的和，右下角多達 20 次，共 69 次')
    for q, early in enumerate((True, False)):
        put, src = _pushes(n, early)
        assert all(put[r, c] == (1 if early else math.comb(r + c, r)) for r in range(n) for c in range(n))
        x = 20 + q * 372
        s.label(x + 136, 12, '放入時就標記' if early else '取出時才標記', fs=16, fw=700, fill=C.G if early else C.R)
        t = s.table(x, 36, [[put[r, c] for c in range(n)] for r in range(n)], w=52, h=44, gap=20, first=(0, 0), fs=19, rx=6)
        for a, b in dict.fromkeys(src):
            t.arrow(a, b, stroke=C.G if early else C.R if put[b] > 1 else C.MUTED, sw=2, inset=0.6, head=6)
        for v, k in put.items():
            t[v].style('ok' if early else 'bad' if k > 1 else 'plain')
        total = sum(put.values())
        assert total == (16 if early else 69)
        s.label(x + 136, t.bottom + 26, f'共放入 {total} 次', fs=16, fw=700, fill=C.G if early else C.R)
    s.line(20 + 372 - 48, 4, 20 + 372 - 48, 320, stroke=C.LINE, dash='4 5')
    return s
