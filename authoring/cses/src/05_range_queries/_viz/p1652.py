from viz import *

ROWS = ['.*..', '*.**', '**..', '****']
N = len(ROWS)
QS, OUT = [(2, 2, 3, 4), (3, 1, 3, 1), (1, 1, 2, 2)], [3, 1, 2]


def _prefix(rows):
    """與 AC 程式相同：由上方、左方、左上方與這一格算出，第 0 列與第 0 行是 0。"""
    pre = [[0] * (N + 1) for _ in range(N + 1)]
    for y in range(1, N + 1):
        for x in range(1, N + 1):
            pre[y][x] = pre[y - 1][x] + pre[y][x - 1] - pre[y - 1][x - 1] + (rows[y - 1][x - 1] == '*')
    return pre


def _trees(rows, y1, x1, y2, x2):
    """直接數出矩形內有幾棵樹，用來核對。"""
    return sum(rows[y - 1][x - 1] == '*' for y in range(y1, y2 + 1) for x in range(x1, x2 + 1))


PRE = _prefix(ROWS)
assert all(PRE[y][x] == _trees(ROWS, 1, 1, y, x) for y in range(1, N + 1) for x in range(1, N + 1))
assert OUT == [_trees(ROWS, *q) for q in QS] == [PRE[y2][x2] - PRE[y1 - 1][x2] - PRE[y2][x1 - 1] + PRE[y1 - 1][x1 - 1] for y1, x1, y2, x2 in QS]

# ── 以下的畫法與題目 1739 共用 ──
CELL, GAP = 40, 8


def _forest(s, x, y, rows):
    """森林的方格圖，t[y, x] 是第 y 列第 x 行。"""
    return s.table(x, y, [['*' if c == '*' else '' for c in r] for r in rows], w=CELL, h=CELL, gap=GAP, fs=24, headfs=13,
                   rows=[f'y={i}' for i in range(1, N + 1)], cols=[f'x={j}' for j in range(1, N + 1)])


def _mini(s, x, y, rows, style, size=24, gap=2, fs=15):
    """小的方格圖，style(y, x) 是每一格的樣式。回傳邊長。"""
    for i in range(1, N + 1):
        for j in range(1, N + 1):
            s.cell(x + (j - 1) * (size + gap), y + (i - 1) * (size + gap), size, size, '*' if rows[i - 1][j - 1] == '*' else '', style(i, j), fs, 3)
    return N * (size + gap) - gap


class _Net:
    """森林中每一格目前計入幾次：淺紫是 1 次，灰色是 0 次，紅色是多減了 1 次。"""

    def __init__(self, t):
        self.t = t
        self.clear()

    def clear(self):
        self.c = {(y, x): 0 for y in range(1, N + 1) for x in range(1, N + 1)}

    def add(self, y2, x2, sign):
        for y in range(1, y2 + 1):
            for x in range(1, x2 + 1):
                self.c[y, x] += sign
        for k, v in self.c.items():
            self.t[k].style({1: 'soft', 0: 'dim', -1: 'bad'}[v])

    def done(self, y1, x1, y2, x2):
        """剩下的恰好是查詢的矩形，各算一次。"""
        for (y, x), v in self.c.items():
            assert v == (y1 <= y <= y2 and x1 <= x <= x2)
            if v:
                self.t[y, x].style('ok')


class _Sum:
    """下方的算式：整塊 - 上方 - 左方 + 左上方 = 答案，數值逐項填入。"""
    PARTS = [('整塊', C.V), ('上方', C.R), ('左方', C.R), ('左上方', C.V), ('答案', C.G)]

    def __init__(self, s, x, y, step=112):
        self.v, self.n = [], []
        for k, (name, color) in enumerate(self.PARTS):
            cx = x + k * step
            s.label(cx, y, name, fs=14, fill=color, fw=600)
            self.v.append(s.mono(cx, y + 25, '', fs=21, fw=700, fill=color))
            self.n.append(s.mono(cx, y + 49, '', fs=13, fill=C.INK3))
            if k:
                s.mono(cx - step / 2, y + 25, '--+='[k - 1], fs=20, fw=700, fill=C.INK3)

    def put(self, k, value, name=''):
        self.v[k].set(text=value)
        self.n[k].set(text=name)

    def clear(self):
        for k in range(len(self.PARTS)):
            self.put(k, '')


def _ops(s, x, y, ops, w=84):
    """右側的操作清單。回傳 [(方塊, 輸出的文字)]。"""
    return [(s.cell(x, y + i * 40, w, 32, ' '.join(map(str, op)), 'dim', 15),
             s.mono(x + w + 10, y + i * 40 + 16, '', fs=17, fw=700, anchor='start', fill=C.G)) for i, op in enumerate(ops)]


def build():
    y, x = 4, 3
    s = Scene('pre[4][3] 等於上方 pre[3][3] 加左方 pre[4][2]，減去重複的左上方 pre[3][2]，再加上第 4 列第 3 行這一格')
    box = lambda a, b, name: (lambda i, j: name if i <= a and j <= b else 'dim')
    here = ROWS[y - 1][x - 1] == '*'
    parts = [('整塊', f'pre[{y}][{x}]', PRE[y][x], lambda i, j: 'warmfill' if (i, j) == (y, x) else box(y, x, 'ok')(i, j), C.G, ''),
             ('上方', f'pre[{y - 1}][{x}]', PRE[y - 1][x], box(y - 1, x, 'soft'), C.V, '='),
             ('左方', f'pre[{y}][{x - 1}]', PRE[y][x - 1], box(y, x - 1, 'soft'), C.V, '+'),
             ('左上方', f'pre[{y - 1}][{x - 1}]', PRE[y - 1][x - 1], box(y - 1, x - 1, 'bad'), C.R, '-'),
             ('這一格', f'({y}, {x})', int(here), lambda i, j: 'warmfill' if (i, j) == (y, x) else 'dim', C.O, '+')]
    assert PRE[y][x] == PRE[y - 1][x] + PRE[y][x - 1] - PRE[y - 1][x - 1] + here == 8
    px, op = 0, 36
    for name, code, v, style, color, sign in parts:
        w = _mini(s, px, 24, ROWS, style)
        m = px + w / 2
        s.label(m, 6, name, fs=15, fw=600, fill=color)
        s.mono(m, 24 + w + 22, v, fs=22, fw=700, fill=color)
        s.mono(m, 24 + w + 46, code, fs=14, fill=C.INK3)
        if sign:
            for yy in (24 + w / 2, 24 + w + 22):
                s.mono(px - op / 2, yy, sign, fs=20, fw=700, fill=C.INK3)
        px += w + op
    return s


def run():
    s = Scene('範例的三筆查詢：每筆由整塊減去上方與左方，再加回左上方，答案是 3、1、2')
    p = s.table(262, 18, PRE, w=CELL, h=CELL, gap=GAP, first=0, fs=18, headfs=13,
                rows=[f'y={i}' for i in range(N + 1)], cols=[f'x={j}' for j in range(N + 1)])
    t = _forest(s, 0, 18 + CELL + GAP, ROWS)
    assert t[1, 1].y == p[1, 1].y
    s.label((t.x + t.right) / 2, 18 + CELL + GAP - 14, '森林', fs=15, fw=600)
    s.label((p.x + p.right) / 2, 4, 'pre', fs=15, fw=600, mono=True)
    edge = [(0, j) for j in range(N + 1)] + [(i, 0) for i in range(1, N + 1)]
    for k in edge:
        p[k].style('black')
    ops = _ops(s, p.right + 26, p.y, QS)
    eq = _Sum(s, 96, p.bottom + 36)
    query = t.frame(1, 1, 1, 1, color=C.INK, pad=2, sw=2.6)
    query.hide()
    term = {1: t.frame(1, 1, 1, 1, color=C.V, pad=2, sw=2.6), -1: t.frame(1, 1, 1, 1, color=C.R, pad=2, sw=2.6)}
    for f in term.values():
        f.hide()
    net = _Net(t)
    s.step('左邊的 `*` 是樹。中間是算好的 `pre[y][x]`，代表前 y 列、前 x 行內有幾棵樹，灰色的第 0 列與第 0 行都是 0。右側是三筆查詢，依序是左上角的列與行、右下角的列與行。')

    def begin(n):
        for i in range(N + 1):
            for j in range(N + 1):
                p[i, j].style('black' if (i, j) in edge else 'idle')
        ops[n][0].style('on')
        if n:
            ops[n - 1][0].style('pale')
        net.clear()
        eq.clear()
        t.fit(query, *QS[n])

    def fade():
        """前一項改成淺色。"""
        for a in range(N + 1):
            for b in range(N + 1):
                if p[a, b].st in ('on', 'badfill'):
                    p[a, b].style('soft' if p[a, b].st == 'on' else 'bad')

    def item(k, y, x):
        """算式的第 k 項：pre[y][x]，也就是前 y 列、前 x 行。"""
        sign = 1 if k in (0, 3) else -1
        fade()
        p[y, x].style('on' if sign > 0 else 'badfill')
        for f in term.values():
            f.hide()
        if k and y and x:
            t.fit(term[sign], 1, 1, y, x)
        net.add(y, x, sign)
        eq.put(k, PRE[y][x], f'pre[{y}][{x}]')
        return PRE[y][x]

    def finish(n, total):
        assert total == OUT[n]
        net.done(*QS[n])
        eq.put(4, total)
        ops[n][1].set(text=total)

    y1, x1, y2, x2 = QS[0]
    begin(0)
    a = item(0, y2, x2)
    s.step(f'查詢左上角 ({y1}, {x1})、右下角 ({y2}, {x2})，也就是黑框的矩形。先取整塊 `pre[{y2}][{x2}]` = {a}，淺紫色的前 {y2} 列、前 {x2} 行各計入一次，比黑框多出上方與左方。')
    b = item(1, y1 - 1, x2)
    s.step(f'減去上方 `pre[{y1 - 1}][{x2}]` = {b}，也就是紅框的第 1 列，{a} - {b} = {a - b}。第 1 列變成灰色，代表沒有計入。')
    c = item(2, y2, x1 - 1)
    assert net.c[1, 1] == -1
    s.step(f'減去左方 `pre[{y2}][{x1 - 1}]` = {c}，也就是紅框的第 1 行前 {y2} 列，{a - b} - {c} = {a - b - c}。左上方的 (1, 1) 在第 3 步已經減過，這次又減一次，變成紅色。')
    d = item(3, y1 - 1, x1 - 1)
    finish(0, a - b - c + d)
    s.step(f'加回左上方 `pre[{y1 - 1}][{x1 - 1}]` = {d}，(1, 1) 恢復成灰色。剩下的綠色格子恰好是黑框，每格各計入一次，輸出 {a} - {b} - {c} + {d} = {OUT[0]}。')
    text = ['', '查詢 (3, 1) 這一格，矩形貼齊左邊界。左方 `pre[3][0]` 與左上方 `pre[2][0]` 都在第 0 行，值是 0，',
            '查詢左上角 (1, 1)、右下角 (2, 2)，矩形貼齊上邊界與左邊界。後三項都落在第 0 列或第 0 行，值是 0，']
    for n in (1, 2):
        y1, x1, y2, x2 = QS[n]
        begin(n)
        got = [item(0, y2, x2)]
        for k, (y, x) in enumerate(((y1 - 1, x2), (y2, x1 - 1), (y1 - 1, x1 - 1)), 1):
            s.phase(620)
            got.append(item(k, y, x))
        s.phase(620)
        fade()
        for f in term.values():
            f.hide()
        finish(n, got[0] - got[1] - got[2] + got[3])
        assert got[2] == got[3] == 0 and (n == 1 or got[1] == 0)
        s.step(text[n] + f'輸出 {got[0]} - {got[1]} - {got[2]} + {got[3]} = {OUT[n]}。')
    return s
