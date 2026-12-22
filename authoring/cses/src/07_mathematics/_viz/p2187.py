from itertools import combinations

from viz import *

N, PRE, ANS = 6, '(()', 2           # 範例
H2, R2, FILL2 = 2, 6, ')))(()'      # 自訂的例子：前綴走到高度 2，剩下 6 個位置
SWAP = str.maketrans('()', ')(')


def _heights(seq, h=0):
    out = [h]
    for c in seq:
        out.append(out[-1] + (1 if c == '(' else -1))
    return out


def _first(seq, h=0):
    """第一次走到 −1 的步數。"""
    return _heights(seq, h).index(-1)


def _flip(seq, h=0):
    k = _first(seq, h)
    return seq[:k] + seq[k:].translate(SWAP)


def _fills(r, u):
    """r 個位置恰好放 u 個左括號的全部填法，依左括號的位置排列。"""
    return [''.join('(' if i in c else ')' for i in range(r)) for c in combinations(range(r), u)]


class _Plane:
    """折線圖：橫軸是第幾步，縱軸是高度。(x, y) 是起點，也就是高度 0。"""

    def __init__(self, s, x, y, ux, uy):
        self.s, self.x, self.y, self.ux, self.uy = s, x, y, ux, uy

    def at(self, i, h):
        return self.x + i * self.ux, self.y - h * self.uy

    def d(self, hs, i0=0, upto=None):
        """upto 之後的點全部疊在第 upto 個點上，折線就能一段一段畫出來。"""
        last = len(hs) - 1 if upto is None else upto
        pts = [self.at(i0 + min(j, last), hs[min(j, last)]) for j in range(len(hs))]
        return 'M' + ' L'.join(f'{num(x)} {num(y)}' for x, y in pts)

    def line(self, hs, i0=0, color=C.INK3, sw=3.4, upto=None, **kw):
        return self.s.path(self.d(hs, i0, upto), stroke=color, sw=sw, cap='round', join='round', **kw)

    def level(self, h, n, name, soft=False):
        (x1, y), (x2, _) = self.at(0, h), self.at(n, h)
        red = h == -1
        self.s.line(x1 - 8, y, x2 + 8, y, stroke=C.R if red else C.PAPER3 if soft else C.LINE2, sw=1.4 if soft else 2, dash='6 5' if red else None)
        self.s.mono(x1 - 18, y, name, fs=15, fill=C.R if red else C.MUTED, anchor='end', fw=600)

    def dot(self, i, h, r=7, color=C.R):
        x, y = self.at(i, h)
        return self.s.circle(x, y, r, fill=color, stroke=C.WHITE, sw=1.6)


def remain():
    s = Scene('剩下的位置先放 h 個右括號抵銷高度，其餘的位置左右括號各半；位置不夠或其餘的位置是奇數個時無解')
    S, G, X, ROW = 40, 6, 116, 104
    rows = ((H2, R2, '可以回到高度 0', None), (3, 2, '無解：h > r', '全部放右括號仍然不夠'), (2, 5, '無解：r − h 是奇數', '左右括號無法各半'))
    for q, (h, r, title, why) in enumerate(rows):
        y = q * ROW
        at = lambda i: X + i * (S + G) + (10 if i >= h else 0)
        s.label(X - 20, y + 12, f'h = {h}', fs=16, anchor='end', fw=600)
        s.label(X - 20, y + 33, f'r = {r}', fs=16, anchor='end', fw=600)
        for i in range(min(h, r)):
            s.cell(at(i), y, S, S, ')', 'warm', fs=20)
        s.brace(at(0) + 2, at(min(h, r) - 1) + S - 2, y + S + 6, f'抵銷高度 {min(h, r)}', color=C.O, fs=14)
        ok = h <= r and (r - h) % 2 == 0
        if h > r:
            for i in range(r, h):
                s.cell(at(i), y, S, S, ')', 'bad', fs=20).r.set(dash='5 4')
            s.label(at(r) + S + 10, y + S / 2, f'還差 {h - r} 個，沒有位置', fs=14, fill=C.R, anchor='start')
        else:
            pairs, odd = divmod(r - h, 2)
            for j in range(pairs):
                i = h + 2 * j
                s.rect(at(i) - 4, y - 4, 2 * S + G + 8, S + 8, fill=C.TL, stroke='none', rx=9)
                s.cell(at(i), y, S, S, '(', 'teal', fs=20)
                s.cell(at(i + 1), y, S, S, ')', 'teal', fs=20)
            if odd:
                x = at(r - 1) + 14
                s.cell(x, y, S, S, '?', 'bad', fs=20)
                s.brace(x + 2, x + S - 2, y + S + 6, '多出 1 個', color=C.R, fs=14)
            s.brace(at(h) + 2, at(h + 2 * pairs - 1) + S - 2, y + S + 6, f'左右各 {pairs} 個', color=C.T, fs=14)
        x = 452
        s.mark(x, y + S / 2, ok)
        if ok:
            u, d = (r - h) // 2, (r + h) // 2
            assert u + d == r and h + u - d == 0
            why = f'左括號 u = {u} 個、右括號 d = {d} 個'
        s.label(x + 18, y + 9, title, fs=16, fw=700, anchor='start', fill=C.G if ok else C.R)
        s.label(x + 18, y + 32, why, fs=14, anchor='start', fill=C.INK3)
    return s


def run():
    s = Scene('範例的前綴走到高度 1，剩下 3 步要回到高度 0，共有 3 種填法，其中 1 種途中走到高度負 1，扣掉後剩下 2 種')
    K = len(PRE)
    r, h = N - K, _heights(PRE)[-1]
    u, d = (r - h) // 2, (r + h) // 2
    fills = _fills(r, u)
    assert (h, r, u, d) == (1, 3, 1, 2) and fills == ['())', ')()', '))('] and _heights(PRE) == [0, 1, 2, 1]
    good = [f for f in fills if min(_heights(f, h)) >= 0]
    assert [PRE + f for f in good] == ['(()())', '(())()'] and len(good) == ANS
    assert _flip(fills[2], h) == ')))' and math.comb(r, u - 1) == 1
    p = _Plane(s, 46, 116, 50, 42)
    for lv in (2, 1, 0, -1, -2):
        p.level(lv, N, str(lv).replace('-', '−'), soft=lv not in (0, -1))
    s.label(p.x - 18, 4, '高度', fs=14, anchor='end', fill=C.MUTED)
    s.brace(p.x + 3, p.at(K, 0)[0] - 3, 214, f'前綴 {K} 步', fs=14)
    s.brace(p.at(K, 0)[0] + 3, p.at(N, 0)[0] - 3, 214, f'剩下 r = {r} 步', color=C.V, fs=14)
    p.line(_heights(PRE), color=C.FAINT, sw=4)
    lines = [p.line(_heights(f, h), K, upto=0, color=C.G).hide() for f in fills[:2]]
    k = _first(fills[2], h)
    head = p.line(_heights(fills[2], h)[:k + 1], K, upto=0, color=C.INK3).hide()
    tail = p.line(_heights(fills[2], h)[k:], K + k, upto=0, color=C.R).hide()
    red = p.dot(K + k, -1).hide()
    p.dot(K, h, r=7, color=C.V)
    ex, ey = p.at(N, 0)
    end = s.circle(ex, ey, 9, fill='none', stroke=C.G, sw=2.4).hide()
    # 右側：每一列是一個完整序列，前 3 格是固定的前綴
    X, S, G, ROW = 420, 34, 5, 46
    rows = []
    for q in range(4):
        y = 10 + q * ROW
        rows.append([s.cell(X + i * (S + G), y, S, S, PRE[i] if i < K else '', 'dim' if i < K else 'ghost', fs=19) for i in range(N)])
        for c in rows[q][:K]:
            c.t.set(fill=C.INK3)
        if q:
            for c in rows[q]:
                c.hide()
    s.label(X, -12, '完整序列', fs=14, fill=C.MUTED, anchor='start')
    marks = [s.mark(X + N * (S + G) + 16, 10 + q * ROW + S / 2, q < 2).hide() for q in range(3)]
    swap = s.label(X - 10, 10 + 3 * ROW + S / 2, '互換後', fs=14, fill=C.T, anchor='end', fw=600).hide()
    # 第 2 步：剩下 3 步的組成
    need, xs = s.g(0, 0), (X + 19, X + 98, X + 98 + S + G)
    for x, c, st in zip(xs, ')()', ('warm', 'teal', 'teal')):
        need.cell(x, 74, S, S, c, st, fs=19)
    need.brace(xs[0] + 1, xs[0] + S - 1, 114, f'抵銷高度 {h}', color=C.O, fs=14)
    need.brace(xs[1] + 1, xs[2] + S - 1, 114, f'左右各 {u} 個', color=C.T, fs=14)
    need.label(X, 166, f'往上 u = {u} 步', fs=16, anchor='start', fw=700, fill=C.INK)
    need.label(X, 190, f'往下 d = {d} 步', fs=16, anchor='start', fw=700, fill=C.INK)
    need.hide()
    # 下方：扣除的算式
    Y = 284
    eq = [s.pill(x + w / 2, Y, t, st, fs=16, w=w, h=32).hide() for x, w, t, st in (
        (46, 176, f'全部 C({r}, {u}) = {len(fills)}', 'plain'), (272, 192, f'不合法 C({r}, {u - 1}) = {math.comb(r, u - 1)}', 'bad'),
        (514, 170, f'合法 {len(fills)} − {math.comb(r, u - 1)} = {ANS}', 'okfill'))]
    signs = [s.mono(x, Y, t, fs=20, fw=700, fill=C.INK3).hide() for x, t in ((247, '−'), (489, '='))]

    def fill(q, style):
        for i, c in enumerate(fills[q]):
            rows[q][K + i].text(c).style(style)

    def grow(line, hs, i0):
        line.show()
        for j in range(1, len(hs)):
            line.set(d=p.d(hs, i0, j))
            s.phase(320)

    s.step('灰色折線是已經固定的前綴 `(()`，高度依序是 1、2、1，途中沒有低於 0，前綴合法。走完前綴的高度是 h = 1，也就是紫點。')
    end.show()
    need.show()
    s.step(f'還有 r = 6 − 3 = 3 步，要從高度 1 走到高度 0（綠圈）。1 步往下抵銷高度 1，其餘 2 步往上、往下各半，所以 u = {u}、d = {d}。')
    need.hide()
    eq[0].show()
    grow(lines[0], _heights(fills[0], h), K)
    fill(0, 'ok')
    marks[0].show()
    s.step('從 3 步中選 1 步往上，共有 C(3, 1) = 3 種填法。第一種在第 1 步往上，高度是 2、1、0，途中不低於 0，合法。')
    lines[0].set(stroke=C.GM)
    for c in rows[1]:
        c.show()
    grow(lines[1], _heights(fills[1], h), K)
    fill(1, 'ok')
    marks[1].show()
    s.step('第二種在第 2 步往上，高度是 0、1、0，途中同樣不低於 0，合法。')
    lines[1].set(stroke=C.GM)
    for c in rows[2]:
        c.show()
    grow(head, _heights(fills[2], h)[:k + 1], K)
    red.show()
    grow(tail, _heights(fills[2], h)[k:], K + k)
    fill(2, 'bad')
    marks[2].show()
    s.step('第三種在第 3 步往上，高度是 0、−1、0。第 2 步走到 −1（紅點），不合法，要扣掉。')
    tail.set(stroke=C.T)
    s.phase(250)
    tail.set(d=p.d(_heights(_flip(fills[2], h), h)[k:], K + k))
    s.phase(700)
    swap.show()
    for i, c in enumerate(rows[3]):
        c.show()
        if i >= K:
            c.text(_flip(fills[2], h)[i - K]).style('teal' if i - K >= k else 'plain')
    signs[0].show()
    eq[1].show()
    s.step('把紅點之後的 `(` 換成 `)`，終點由 0 變成 −2，填法變成 `)))`，左括號由 1 個變成 0 個，這樣的填法有 C(3, 0) = 1 種。')
    for x in (head, tail):
        x.set(stroke=C.LINE2)
    red.set(fill=C.RM)
    for i, l in enumerate(lines):
        l.set(stroke=C.G)
        for c in rows[i][K:]:
            c.style('okfill')
    for q in (2, 3):
        for c in rows[q]:
            c.style('dim')
    marks[2].show(0.35)
    swap.show(0.35)
    signs[1].show()
    eq[2].show()
    s.step('全部 3 種扣掉不合法的 1 種，剩下兩條綠色折線。答案是 3 − 1 = 2，就是題目列出的 `(()())` 與 `(())()`。')
    return s


def reflect():
    s = Scene('前綴走到高度 2，剩下 6 步的填法 )))(() 在第 3 步第一次走到高度負 1，之後的部分左右括號互換，終點由 0 變成負 2，左括號由 2 個變成 1 個')
    h, r, a = H2, R2, FILL2
    b, k = _flip(a, h), _first(a, h)
    u = (r - h) // 2
    ha, hb = _heights(a, h), _heights(b, h)
    assert k == 3 and (a.count('('), b.count('(')) == (u, u - 1) == (2, 1) and (ha[-1], hb[-1]) == (0, -2) and b == ')))))('
    n = h + r
    p = _Plane(s, 96, 84, 50, 36)
    for lv in (2, 1, 0, -1, -2, -3):
        p.level(lv, n, str(lv).replace('-', '−'), soft=lv not in (0, -1))
    p.line(list(range(h + 1)), color=C.FAINT, sw=4)
    p.line(hb[k:], h + k, color=C.T, sw=3.4, dash='1 7')
    p.line(ha[:k + 1], h)
    p.line(ha[k:], h + k, color=C.V)
    p.dot(h + k, -1, r=8)
    x, y = p.at(h + k, -1)
    s.label(x - 14, y + 20, '第一次走到 −1', fs=14, fill=C.R, anchor='end', fw=600)
    for hh, color in ((0, C.V), (-2, C.T)):
        x, y = p.at(n, hh)
        s.circle(x, y, 7, fill=color, stroke=C.WHITE, sw=1.6)
        s.label(x + 18, y, f'終點 {hh}'.replace('-', '−'), fs=16, fill=color, anchor='start', fw=700)
    for q, (name, seq, st, cnt) in enumerate((('原本', a, 'soft', f'左括號 u = {u} 個'), ('互換後', b, 'teal', f'左括號 u − 1 = {u - 1} 個'))):
        y = 214 + q * 44
        s.label(p.x - 18, y + 18, name, fs=15, anchor='end', fw=600)
        for i, c in enumerate('(' * h + seq):
            j = i - h
            cell = s.cell(p.at(i + 0.5, 0)[0] - 21, y, 42, 36, c, 'dim' if j < 0 else st if j >= k else 'plain', fs=20)
            if j < 0:
                cell.t.set(fill=C.INK3)
        s.label(p.at(n, 0)[0] + 18, y + 18, cnt, fs=15, anchor='start', fw=600, fill=C.V if q == 0 else C.T)
    s.brace(p.at(0, 0)[0] + 5, p.at(h, 0)[0] - 5, 300, '前綴', fs=14)
    s.brace(p.at(h, 0)[0] + 5, p.at(n, 0)[0] - 5, 300, f'剩下的 r = {r} 個位置', fs=14)
    return s
