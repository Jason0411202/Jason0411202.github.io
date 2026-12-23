import os
import sys

from viz import *

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1652 import CELL, GAP, N, ROWS, _forest, _Net, _ops, _Sum, _trees  # noqa: E402  方格圖與算式的畫法與題目 1652 相同

OPS, OUT = [(2, 2, 2, 3, 4), (1, 3, 3), (2, 2, 2, 3, 4)], [3, 4]
low = lambda i: i & -i


class Bit2:
    """與 AC 程式相同的二維 BIT，add 與 query 另外回傳依序經過的索引。"""

    def __init__(self, rows):
        self.g = [list(r) for r in rows]
        self.b = [[0] * (N + 1) for _ in range(N + 1)]
        for y in range(1, N + 1):
            for x in range(1, N + 1):
                if self.g[y - 1][x - 1] == '*':
                    self.add(y, x, 1)

    def add(self, y, x, v):
        seen, i = [], y
        while i <= N:
            j = x
            while j <= N:
                self.b[i][j] += v
                seen.append((i, j))
                j += low(j)
            i += low(i)
        return seen

    def query(self, y, x):
        total, seen, i = 0, [], y
        while i > 0:
            j = x
            while j > 0:
                total += self.b[i][j]
                seen.append((i, j))
                j -= low(j)
            i -= low(i)
        return total, seen


def _rect(i, j):
    """bit[i][j] 負責的矩形：(y1, x1, y2, x2)。"""
    return i - low(i) + 1, j - low(j) + 1, i, j


def _inside(i, j, y, x):
    y1, x1, y2, x2 = _rect(i, j)
    return y1 <= y <= y2 and x1 <= x <= x2


def _check():
    t, out = Bit2(ROWS), []
    for op in OPS:
        if op[0] == 1:
            _, y, x = op
            v = -1 if t.g[y - 1][x - 1] == '*' else 1
            seen = t.add(y, x, v)
            t.g[y - 1][x - 1] = '.' if v < 0 else '*'
            # 更新的恰好是所有包含這一格的矩形
            assert sorted(seen) == [(i, j) for i in range(1, N + 1) for j in range(1, N + 1) if _inside(i, j, y, x)]
        else:
            _, y1, x1, y2, x2 = op
            out.append(t.query(y2, x2)[0] - t.query(y1 - 1, x2)[0] - t.query(y2, x1 - 1)[0] + t.query(y1 - 1, x1 - 1)[0])
        for i in range(1, N + 1):
            for j in range(1, N + 1):
                assert t.b[i][j] == _trees(t.g, *_rect(i, j))
                total, seen = t.query(i, j)
                assert total == _trees(t.g, 1, 1, i, j)
                # 取用的矩形互不重疊，恰好拼成前 i 列、前 j 行
                assert all(sum(_inside(*k, y, x) for k in seen) == (y <= i and x <= j) for y in range(1, N + 1) for x in range(1, N + 1))
    assert out == OUT


_check()


def _span(a, b, unit):
    return f'第 {a} {unit}' if a == b else f'第 {a} 到 {b} {unit}'


def rect():
    s = Scene('4 乘 4 的方格中 bit[i][j] 負責的 16 個矩形，每一個都是 i 對應的列範圍與 j 對應的行範圍交出的部分')
    size, step, pitch, x0, y0 = 16, 18, 92, 148, 76
    mid = 2 * step - 1
    pick = (2, 4)
    tiles = {'dim': [], 'soft': [], 'on': []}  # 同一種樣式的小方格合併成一條 path

    def put(x, y, inside, dark):
        tiles['dim' if not inside else 'on' if dark else 'soft'].append(f'M{x} {y}h{size}v{size}h{-size}z')

    for k in range(1, N + 1):
        a, b = k - low(k) + 1, k
        x, y = x0 + (k - 1) * pitch, y0 + (k - 1) * pitch
        # 左側是列的範圍，上方是行的範圍
        s.mono(x0 - 50, y + mid - 10, f'i = {k}', fs=15, fw=700, anchor='end')
        s.label(x0 - 50, y + mid + 10, _span(a, b, '列'), fs=13, fill=C.INK3, anchor='end')
        s.mono(x + mid, y0 - 70, f'j = {k}', fs=15, fw=700)
        s.label(x + mid, y0 - 51, _span(a, b, '行'), fs=13, fill=C.INK3)
        for c in range(1, N + 1):
            put(x0 - 38, y + (c - 1) * step, a <= c <= b, k == pick[0])
            put(x + (c - 1) * step, y0 - 36, a <= c <= b, k == pick[1])
        for j in range(1, N + 1):
            for r in range(1, N + 1):
                for c in range(1, N + 1):
                    put(x0 + (j - 1) * pitch + (c - 1) * step, y + (r - 1) * step, _inside(k, j, r, c), (k, j) == pick)
    for name, d in tiles.items():
        fill, stroke, _, sw = STYLES[name]
        s.path(''.join(d), fill=fill, stroke=stroke, sw=sw, join='round')
    assert _rect(*pick) == (1, 1, 2, 4)
    return s


def run():
    s = Scene('範例的三筆操作：查詢 (2, 2) 到 (3, 4) 得到 3，把 (3, 3) 改成樹時更新四格 bit，再查詢同一個矩形得到 4')
    t = Bit2(ROWS)
    f = _forest(s, 0, 18, ROWS)
    b = s.table(262, 18, [r[1:] for r in t.b[1:]], w=CELL, h=CELL, gap=GAP, fs=18, headfs=13,
                rows=[f'i={i}' for i in range(1, N + 1)], cols=[f'j={j}' for j in range(1, N + 1)])
    s.label((f.x + f.right) / 2, 4, '森林', fs=15, fw=600)
    s.label((b.x + b.right) / 2, 4, 'bit', fs=15, fw=600, mono=True)
    ops = _ops(s, b.right + 26, b.y, OPS, w=100)
    eq = _Sum(s, 84, b.bottom + 36)
    query = f.frame(1, 1, 1, 1, color=C.INK, pad=2, sw=2.6)
    term = {1: f.frame(1, 1, 1, 1, color=C.V, pad=2, sw=2.6), -1: f.frame(1, 1, 1, 1, color=C.R, pad=2, sw=2.6)}
    hits = [f.frame(1, 1, 1, 1, color=C.O, pad=p, sw=2.2) for p in (2, 5.5)]
    for z in (query, *term.values(), *hits):
        z.hide()
    net = _Net(f)
    cells = [(i, j) for i in range(1, N + 1) for j in range(1, N + 1)]
    s.step('左邊的 `*` 是樹。中間的 `bit[i][j]` 已經建立完成，數值是它負責的矩形內有幾棵樹。右側是三筆操作，依序處理。')

    def begin(n):
        for k in cells:
            b[k].style('idle')
            f[k].style('idle')
        for z in (query, *term.values(), *hits):
            z.hide()
        ops[n][0].style('on')
        if n:
            ops[n - 1][0].style('pale')
        eq.clear()
        net.clear()

    def fade():
        for k in cells:
            b[k].style({'on': 'soft', 'tealfill': 'soft', 'badfill': 'bad'}.get(b[k].st, b[k].st))

    def item(k, y, x):
        """算式的第 k 項 query(y, x)：標出取用的 bit 與它涵蓋的矩形。"""
        sign = 1 if k in (0, 3) else -1
        total, seen = t.query(y, x)
        fade()
        for z in term.values():
            z.hide()
        for q in seen:
            b[q].style('on' if sign > 0 else 'badfill')
        if k:
            f.fit(term[sign], 1, 1, y, x)
        net.add(y, x, sign)
        eq.put(k, total, f'query({y}, {x})')
        return total, seen

    def block(q, style, dark):
        """只畫出 bit[i][j] 這一塊。"""
        b[q].style(dark)
        for k in cells:
            if _inside(*q, *k):
                f[k].style(style)

    def whole(y2, x2, k):
        """query(y2, x2) 的第 k 塊，其餘的格子是灰色。"""
        seen = t.query(y2, x2)[1]
        if k == 0:
            for c in cells:
                f[c].style('dim')
        block(seen[k], ('soft', 'teal')[k], ('on', 'tealfill')[k])
        return seen[k]

    # 第一筆查詢
    _, y1, x1, y2, x2 = OPS[0]
    begin(0)
    f.fit(query, y1, x1, y2, x2)
    p = whole(y2, x2, 0)
    v0 = t.b[p[0]][p[1]]
    assert p == (3, 4) and t.query(y2, x2)[1] == [(3, 4), (2, 4)]
    s.step(f'查詢左上角 ({y1}, {x1})、右下角 ({y2}, {x2})，也就是黑框的矩形。先求整塊 `query({y2}, {x2})`：i = 3 時取用 `bit[3][4]` = {v0}，負責淺紫色的第 3 列。')
    p = whole(y2, x2, 1)
    v1 = t.b[p[0]][p[1]]
    a = t.query(y2, x2)[0]
    eq.put(0, a, f'query({y2}, {x2})')
    s.step(f'i 減去 lowbit(3) = 1 變成 2，取用 `bit[2][4]` = {v1}，負責青色的第 1 到 2 列。i 再減去 2 變成 0，結束。兩塊恰好拼成前 3 列，{v0} + {v1} = {a}。')
    net.add(y2, x2, 1)
    c1, seen = item(1, y1 - 1, x2)
    assert seen == [(1, 4)]
    s.step(f'減去上方：`query({y1 - 1}, {x2})` 只取用 `bit[1][4]` = {c1}，也就是紅框的第 1 列，{a} - {c1} = {a - c1}。第 1 列變成灰色，代表沒有計入。')
    c2, seen = item(2, y2, x1 - 1)
    assert seen == [(3, 1), (2, 1)]
    parts = [t.b[i][j] for i, j in seen]
    s.step(f'減去左方：`query({y2}, {x1 - 1})` 取用 `bit[3][1]` 與 `bit[2][1]`，{parts[0]} + {parts[1]} = {c2}，也就是紅框，{a - c1} - {c2} = {a - c1 - c2}。(1, 1) 被減了兩次，變成紅色。')
    c3, seen = item(3, y1 - 1, x1 - 1)
    assert seen == [(1, 1)]
    ans = a - c1 - c2 + c3
    assert ans == OUT[0]
    net.done(y1, x1, y2, x2)
    eq.put(4, ans)
    ops[0][1].set(text=ans)
    s.step(f'加回左上方：`query({y1 - 1}, {x1 - 1})` 取用 `bit[1][1]` = {c3}，(1, 1) 恢復成灰色。綠色的格子恰好是黑框，輸出 {a} - {c1} - {c2} + {c3} = {ans}。')

    # 修改 (3, 3)
    _, y, x = OPS[1]
    begin(1)
    old = {k: t.b[k[0]][k[1]] for k in cells}
    assert t.g[y - 1][x - 1] == '.'
    seen = t.add(y, x, 1)
    t.g[y - 1][x - 1] = '*'
    assert seen == [(3, 3), (3, 4), (4, 3), (4, 4)] and all(_inside(*k, y, x) for k in seen)
    f[y, x].text('*').style('warmfill')
    for part in (seen[:2], seen[2:]):
        for z in hits:
            z.hide()
        for k in cells:
            if b[k].st == 'warm':
                b[k].style('idle')
        for z, k in zip(hits, part):
            s.phase(520)
            b[k].text(t.b[k[0]][k[1]]).style('warm')
            f.fit(z, *_rect(*k))
        show = [f'`bit[{i}][{j}]` 由 {old[i, j]} 變成 {t.b[i][j]}' for i, j in part]
        if part[0][0] == 3:
            s.step(f'(3, 3) 改成樹，呼叫 `add(3, 3, 1)`。i = 3 時，j 依序是 3 與 3 + 1 = 4，{show[0]}，{show[1]}，橙框是它們負責的矩形。')
        else:
            s.step(f'i 加上 lowbit(3) = 1 變成 4，j 同樣依序是 3 與 4，{show[0]}，{show[1]}。這兩個橙框也都包含 (3, 3)。')

    # 再次查詢
    _, y1, x1, y2, x2 = OPS[2]
    begin(2)
    f.fit(query, y1, x1, y2, x2)
    whole(y2, x2, 0)
    s.phase(520)
    whole(y2, x2, 1)
    a = t.query(y2, x2)[0]
    eq.put(0, a, f'query({y2}, {x2})')
    s.phase(620)
    net.add(y2, x2, 1)
    got = []
    for k, (yy, xx) in enumerate(((y1 - 1, x2), (y2, x1 - 1), (y1 - 1, x1 - 1)), 1):
        got.append(item(k, yy, xx)[0])
        assert not (y <= yy and x <= xx)
        s.phase(620)
    fade()
    for z in term.values():
        z.hide()
    net.done(y1, x1, y2, x2)
    ans = a - got[0] - got[1] + got[2]
    assert ans == OUT[1] and got == [c1, c2, c3]
    eq.put(4, ans)
    ops[2][1].set(text=ans)
    s.step(f'再次查詢同一個矩形：`query({y2}, {x2})` 變成 {t.b[3][4]} + {t.b[2][4]} = {a}。上方、左方、左上方都不包含 (3, 3)，維持 {c1}、{c2}、{c3}，輸出 {a} - {c1} - {c2} + {c3} = {ans}。')
    return s
