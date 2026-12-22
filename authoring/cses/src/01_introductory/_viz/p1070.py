from viz import *


def _gap(s, x, y, d, r=13):
    """兩格之間的差：1 是衝突。"""
    g = s.g(x, y)
    bad = d == 1
    g.circle(0, 0, r, fill=C.RL if bad else C.GL, stroke=C.R if bad else C.G, sw=1.6)
    g.mono(0, 0, d, fs=14, fill=C.R if bad else C.G, fw=700)
    return g


def nosol():
    s = Scene('n = 2 與 n = 3 無解：數字 2 放在任何位置，都會與 1 或 3 相鄰')
    s.label(95, 16, 'n = 2', fs=16, fw=700)
    s.cell(30, 74, 50, 50, 1, 'idle')
    s.cell(110, 74, 50, 50, 2, 'soft')
    _gap(s, 95, 99, 1)
    s.line(212, 6, 212, 196, stroke=C.LINE, dash='4 5')
    s.label(440, 16, 'n = 3：2 放在哪一格都不行', fs=16, fw=700)
    for k in range(3):
        y = 36 + k * 56
        for j in range(3):
            s.cell(260 + j * 80, y, 50, 44, 2 if j == k else '?', 'soft' if j == k else 'ghost', fs=18)
        for j in range(2):
            if k in (j, j + 1):
                _gap(s, 325 + j * 80, y + 22, 1)
        s.label(486, y + 22, ['右邊是 1 或 3', '兩邊是 1 與 3', '左邊是 1 或 3'][k] + '，都差 1', fs=14, anchor='start', fill=C.R)
    return s


def split():
    n = 5
    s = Scene('把 1 到 5 分成偶數與奇數兩組，重新排成 2 4 1 3 5')
    X = lambda i: 60 + i * 92
    y = 96
    cells = {v: s.cell(X(v - 1), y, 58, 58, v, 'idle', fs=24) for v in range(1, n + 1)}
    g0 = [_gap(s, X(i) + 75, y + 29, 1) for i in range(n - 1)]
    s.step('照順序排 1 2 3 4 5 時，每一對相鄰的數都相差 1，全部不合法。')
    new = [2, 4, 1, 3, 5]
    for g in g0:
        g.hide()
    for v in cells:
        cells[v].style('soft' if v % 2 == 0 else 'teal')
        if v % 2 == 0:
            cells[v].move(y=10)
    s.phase(500)
    for i, v in enumerate(new):
        if v % 2:
            cells[v].move(X(i))
    s.phase(600)
    for i, v in enumerate(new[:2]):
        cells[v].move(X(i))
    s.phase(500)
    for v in new[:2]:
        cells[v].move(y=y)
    be = s.brace(X(0), X(1) + 58, y + 70, '偶數', fs=15, color=C.V, fw=500)
    bo = s.brace(X(2), X(4) + 58, y + 70, '奇數', fs=15, color=C.T, fw=500)
    s.step('把偶數挑出來放在左邊，奇數放在右邊，兩組各自由小到大。')
    diffs = [abs(new[i] - new[i + 1]) for i in range(n - 1)]
    g1 = [_gap(s, X(i) + 75, y + 29, d) for i, d in enumerate(diffs)]
    g1[1].hide()
    s.step('同一組裡相鄰的數都相差 2，不會相差 1，合法。')
    g1[1].show()
    cells[4].style('on')
    cells[1].style('tealfill')
    s.step('兩組只有一個交界：最後一個偶數 4 接第一個奇數 1，相差 3，也合法。輸出就是 2 4 1 3 5。')
    return s


def junction():
    s = Scene('先偶數再奇數時，n = 4、5、6 的交界相差 3 以上；先奇數再偶數時，n = 4 的交界只差 1')
    rows = [(4, True), (5, True), (6, True), (4, False)]
    for k, (n, even) in enumerate(rows):
        y = 34 + k * 58 + (44 if k == 3 else 0)
        ev, od = list(range(2, n + 1, 2)), list(range(1, n + 1, 2))
        a = ev + od if even else od + ev
        cut = len(ev) if even else len(od)
        s.label(20, y + 21, f'n = {n}', fs=15, fw=700, anchor='start', mono=True)
        for i, v in enumerate(a):
            x = 96 + i * 76 + (24 if i >= cut else 0)
            s.cell(x, y, 44, 42, v, 'soft' if v % 2 == 0 else 'teal', fs=18)
            if i:
                d = abs(a[i] - a[i - 1])
                _gap(s, x - 16 - (12 if i == cut else 0), y + 21, d, r=12)
    s.label(96, 14, '先偶數、再奇數：交界至少相差 3', fs=15, fill=C.G, fw=700, anchor='start')
    s.line(20, 212, 640, 212, stroke=C.LINE, dash='4 5')
    s.label(96, 234, '對調成先奇數、再偶數：n = 4 的交界是 3 接 2，只差 1', fs=15, fill=C.R, fw=700, anchor='start')
    return s
