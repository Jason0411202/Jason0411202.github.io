from viz import *

X = 10
BOOKS = [(4, 5), (8, 12), (5, 8), (3, 1)]


def _rows():
    """rows[i][j]：考慮完前 i 本書、總價格不超過 j 時的最多頁數。"""
    dp = [0] * (X + 1)
    rows = [dp[:]]
    for p, g in BOOKS:
        for j in range(X, p - 1, -1):
            dp[j] = max(dp[j], dp[j - p] + g)
        rows.append(dp[:])
    return rows


ROWS = _rows()
assert ROWS[-1][X] == 13


def choice():
    """總價格上限 10，考慮第 3 本書的兩種選擇。"""
    i, j = 3, 10
    p, g = BOOKS[i - 1]
    no, yes = ROWS[i - 1][j], ROWS[i - 1][j - p] + g
    assert max(no, yes) == ROWS[i][j] == 13
    s = Scene('總價格上限 10 元，考慮第 3 本書：不買時 10 元都留給前 2 本書，最多 12 頁；買時先花 5 元得到 8 頁，剩下 5 元留給前 2 本書，最多 5 頁，合計 13 頁')
    u, h, x0 = 36, 46, 96
    s.label(x0 - 14, 23, '不買', fs=17, anchor='end', fw=700)
    s.cell(x0, 0, j * u, h, f'{j} 元留給前 2 本書', 'soft', 15, 6)
    s.mono(x0 + j * u + 20, 23, f'{no} 頁', fs=17, anchor='start', fw=600)
    y = 74
    s.label(x0 - 14, y + 23, '買', fs=17, anchor='end', fw=700)
    s.cell(x0, y, (j - p) * u - 4, h, f'{j - p} 元留給前 2 本書', 'soft', 15, 6)
    s.cell(x0 + (j - p) * u, y, p * u, h, f'第 3 本書 {p} 元', 'warm', 15, 6)
    s.mono(x0 + j * u + 20, y + 23, f'{ROWS[i - 1][j - p]} + {g} = {yes} 頁', fs=17, anchor='start', fw=700, fill=C.G)
    s.brace(x0, x0 + j * u, y + h + 12, f'總價格上限 {j} 元', color=C.MUTED, fs=14)
    return s


def run():
    s = Scene('依序考慮四本書，每一格是總價格不超過 j 時的最多頁數；每本書取不買與買的較大值，右下角得到 13 頁')
    names = ['還沒有書'] + [f'{p} 元 {g} 頁' for p, g in BOOKS]
    t = s.table(0, 0, [[''] * (X + 1) for _ in range(len(BOOKS) + 1)], w=44, h=38, gap=7, gapy=30, first=(0, 0), style='ghost', fs=17,
                headfs=14, rows=names, cols=list(range(X + 1)))
    s.label(t.x - 10, -4, '總價格上限 j', fs=14, anchor='end', fill=C.MUTED)
    mid, ye = (t.x + t.right) / 2, t.bottom + 28
    no_t = s.label(mid - 40, ye, '', fs=16, fw=700, fill=C.V, anchor='end')
    yes_t = s.label(mid + 0, ye, '', fs=16, fw=700, fill=C.O, anchor='start')
    for j in range(X + 1):
        t[0, j].text(0).style('plain')
    s.step('每一列是考慮完一本書之後的 `dp`，第 j 格是總價格不超過 j 元時最多能買到的頁數。還沒有書時，全部是 0。')
    note = {1: '不買是 0 頁，買是前面的 0 頁加 5 頁',
            2: '不買是 5 頁，買之後只剩 2 元，是 0 + 12 = 12 頁',
            3: '不買是 12 頁，買之後剩 5 元可以買第 1 本書，是 5 + 8 = 13 頁',
            4: '不買是 13 頁，買之後剩 7 元，是 8 + 1 = 9 頁'}
    for i, (p, g) in enumerate(BOOKS, 1):
        old, new = ROWS[i - 1], ROWS[i]
        up = t.elbow((i - 1, X), (i, X)).hide()
        take = t.elbow((i - 1, X - p), (i, X), stroke=C.O).hide()
        t[i, X].style('on').text('?')
        t[i - 1, X].style('soft')
        t[i - 1, X - p].style('warm')
        up.show()
        take.show()
        no, yes = old[X], old[X - p] + g
        no_t.set(text=f'不買：{no} 頁')
        yes_t.set(text=f'買：{old[X - p]} + {g} = {yes} 頁')
        s.phase(1000)
        assert new[X] == max(no, yes)
        t[i, X].text(new[X]).style('ok' if yes > no else 'plain')
        if i in (1, 3):
            s.step(f'第 {i} 本書 {p} 元、{g} 頁，先看上限 10 元：{note[i]}，' + ('較大的是 5。' if i == 1 else '較大的是 13，比不買更好。'))
        else:
            s.phase(700)
        for a in (up, take):
            a.hide()
        t[i - 1, X].style('plain')
        t[i - 1, X - p].style('plain')
        no_t.set(text='')
        yes_t.set(text='')
        for j in range(X - 1, -1, -1):
            if j >= p:
                t[i, j].text(new[j]).style('ok' if new[j] > old[j] else 'plain')
                s.phase(110)
            else:
                t[i, j].text(new[j]).style('dim')
        for r in range(i):
            for j in range(X + 1):
                t[r, j].style('plain')
        if i == 1:
            s.step('其他格子由右往左計算。綠色的格子買了這本書之後頁數變多；上限不到 4 元的灰色格子買不起，保留上一列的值。')
        elif i == 2:
            s.step(f'第 2 本書 {p} 元、{g} 頁：上限 10 元時{note[2]}。只有上限 8 元以上的格子買得起。')
        elif i == 3:
            s.step('同一列的其他格子也取兩者的較大值。上限 8 元的格子維持 12：只剩 3 元，買這本書只有 0 + 8 = 8 頁。')
        else:
            t[i, X].style('okfill')
            s.step(f'第 4 本書 {p} 元、{g} 頁：上限 10 元時{note[4]}，較大的仍是 13。右下角的 13 就是答案。')
    assert ROWS[3][8] == 12 and ROWS[2][3] == 0
    return s


def order():
    """只有第 1 本書時，兩種更新方向的結果。"""
    p, g = BOOKS[0]
    s = Scene('只考慮第 1 本書 4 元 5 頁：由大到小更新時，第 8 格讀到第 4 格的舊值 0，結果是 5；由小到大更新時讀到新值 5，結果變成 10，等於同一本書買了兩次')
    down, up = [0] * (X + 1), [0] * (X + 1)
    for j in range(X, p - 1, -1):
        down[j] = max(down[j], down[j - p] + g)
    for j in range(p, X + 1):
        up[j] = max(up[j], up[j - p] + g)
    assert down[8] == 5 and up[8] == 10
    for k, (name, final, seen, ok) in enumerate((('j 由大到小', down, 0, True), ('j 由小到大', up, up[4], False))):
        y = 34 + k * 132
        a = s.arr(110, y, [''] * (X + 1), size=42, gap=8, h=38, first=0, style='ghost', fs=17)
        s.label(96, y + 19, name, fs=15, anchor='end', fw=600)
        for j in range(X + 1):
            if ok and j < 8:
                a[j].text(0).style('plain')
            elif ok:
                a[j].text(final[j]).style('ok' if j == 8 else 'plain')
            else:
                a[j].text(final[j] if j <= 8 else 0).style('bad' if j == 8 else 'plain')
        a[4].style('warm')
        s.path(f'M{num(a.cx(4))} {y - 3} V{y - 16} H{num(a.cx(8))} V{y - 4} m-4 -7 l4 7 l4 -7', stroke=C.G if ok else C.R, sw=2, cap='round', join='round')
        s.label((a.cx(4) + a.cx(8)) / 2, y - 27, f'{seen} + {g} = {final[8]}', fs=15, fw=700, fill=C.G if ok else C.R, mono=True)
        s.label(a.cx(4), y + 72, '舊值，還沒買這本書' if ok else '新值，已經買過這本書', fs=14, fill=C.O)
        s.arrow(a.cx(10) if ok else a.cx(6), y + 72, a.cx(8) if ok else a.cx(10), y + 72, stroke=C.MUTED, sw=1.8)
    return s
