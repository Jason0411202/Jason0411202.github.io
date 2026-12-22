from collections import deque

from viz import *

GRID = ['########', '#.A#...#', '#.##.#B#', '#......#', '########']
DR, DC, DIR = (-1, 1, 0, 0), (0, 0, -1, 1), 'UDLR'
NAME = {'U': '上', 'D': '下', 'L': '左', 'R': '右'}


def _bfs():
    R, Q = len(GRID), len(GRID[0])
    find = lambda ch: next((r, c) for r in range(R) for c in range(Q) if GRID[r][c] == ch)
    a, b = find('A'), find('B')
    dist, frm, q = {a: 0}, {}, deque([a])
    while q:
        r, c = q.popleft()
        for d in range(4):
            v = r + DR[d], c + DC[d]
            if GRID[v[0]][v[1]] != '#' and v not in dist:
                dist[v] = dist[r, c] + 1
                frm[v] = d
                q.append(v)
    path, v = [], b
    while v != a:
        d = frm[v]
        path.append(DIR[d])
        v = v[0] - DR[d], v[1] - DC[d]
    return a, b, dist, frm, ''.join(path)


A, B, DIST, FROM, BACK = _bfs()
assert DIST[B] == 9 and BACK[::-1] == 'LDDRRRRRU'


def run():
    """逐層擴散，最後依照記錄的方向從 B 退回 A。"""
    s = Scene('在範例的迷宮上做 BFS：距離 1、2、3 的格子一層一層被走到，B 在距離 9 時被走到；再依照箭頭從 B 退回 A，得到 LDDRRRRRU')
    t = s.table(0, 0, [['' for _ in row] for row in GRID], w=52, h=42, gap=16, first=(0, 0), fs=19, rx=6)
    for r, row in enumerate(GRID):
        for c, ch in enumerate(row):
            t[r, c].style('wall' if ch == '#' else 'plain')
    la = s.label(t[A].cx - 18, t[A].y + 11, 'A', fs=14, fill=C.WHITE, fw=700)
    lb = s.label(t[B].cx - 18, t[B].y + 11, 'B', fs=14, fill=C.V, fw=700)
    out = s.label(t.x, t.bottom + 30, '', fs=18, anchor='start', mono=True, fw=600)
    t[A].text(0).style('on')
    s.step('深色是牆壁。每一格要填入從 A 走到這一格的最少步數，A 自己是 0。目標是求出 B 的步數，並還原走法。')
    prev = {v: (v[0] - DR[d], v[1] - DC[d]) for v, d in FROM.items()}
    arrows = {}

    def layer(k):
        for v in [v for v in DIST if DIST[v] == k - 1]:
            t[v].style('soft')
        for v in [v for v in DIST if DIST[v] == k]:
            arrows[v] = t.arrow(prev[v], v, stroke=C.V, sw=2.4, inset=0.56)
            t[v].text(k).style('on')

    la.set(fill=C.V)
    layer(1)
    s.step('從 A 往四個方向試，只有左邊不是牆壁，填入 1。兩格之間的箭頭記錄從哪一格走進來。')
    layer(2)
    s.phase(500)
    layer(3)
    s.step('接著從步數 1 的格子走到步數 2 的格子，再走到步數 3 的格子，一層一層往外擴散。')
    for k in range(4, 8):
        layer(k)
        s.phase(420) if k < 7 else None
    same = [v for v in DIST if DIST[v] == 7]
    assert len(same) == 2
    s.step('走到步數 7 時同時有兩格：一格繼續往右，一格轉進上方的通道。同一層的格子步數相同，先處理哪一格都不影響結果。')
    layer(8)
    s.phase(420)
    layer(9)
    t[B].style('okfill')
    lb.set(fill=C.WHITE)
    s.step(f'步數 9 時走到 B。更短的走法會讓 B 更早被填入，所以第一次填入的 {DIST[B]} 就是最短距離。')
    for v in DIST:
        t[v].style('dim')
    for v, a in arrows.items():
        a.set(stroke=C.LINE2)
    t[B].style('okfill')
    v, got = B, ''
    out.set(text='倒著收集：')
    while v != A:
        d = FROM[v]
        got += DIR[d]
        arrows[v].set(stroke=C.G)
        v = prev[v]
        t[v].style('ok')
        if v == A:
            la.set(fill=C.G)
        out.set(text='倒著收集：' + ' '.join(got))
        s.phase(260)
    assert got == BACK
    s.step('還原走法：從 B 開始，沿著箭頭反方向一格一格退回 A，每退一步就記下箭頭的方向，得到 U R R R R R D D L。')
    out.set(text='反轉之後：' + ' '.join(got[::-1]))
    s.step(f'收集到的順序是從終點往起點，反轉之後才是從 A 走到 B 的走法 {got[::-1]}。每退一步步數恰好少 1，因此長度就是 {len(got)}。')
    return s
