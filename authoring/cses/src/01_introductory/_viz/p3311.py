from viz import *


def color():
    g0 = ['AAAA', 'BBBB', 'CCDD']
    n, m, sz = 3, 4, 58
    s = Scene('範例的 3×4 方格表先像棋盤一樣分成黑白兩色，白格改成 A 或 B，黑格改成 C 或 D')
    x0, y0 = 30, 16
    cell = [[s.cell(x0 + j * (sz + 4), y0 + i * (sz + 4), sz, sz, g0[i][j], 'idle', fs=24, rx=5) for j in range(m)] for i in range(n)]
    old = [[cell[i][j].g.mono(12, 13, g0[i][j], fs=13, op=0, fill=C.MUTED) for j in range(m)] for i in range(n)]
    lw = s.g(330, 40, op=0)
    lw.cell(0, 0, 34, 34, '', 'plain', rx=5).r.set(stroke=C.INK3)
    lw.label(46, 17, '白格：i+j 是偶數', fs=15, anchor='start', fw=600)
    lw2 = s.label(376, 82, '只能用 A 或 B', fs=15, anchor='start', op=0)
    lb = s.g(330, 122, op=0)
    lb.cell(0, 0, 34, 34, '', 'wall', rx=5)
    lb.label(46, 17, '黑格：i+j 是奇數', fs=15, anchor='start', fw=600)
    lb2 = s.label(376, 164, '只能用 C 或 D', fs=15, anchor='start', op=0)
    s.step('範例的方格表。每一格都要換成不同的字母，而且相鄰的兩格不能相同。')
    for i in range(n):
        for j in range(m):
            c = cell[i][j].style('wall' if (i + j) % 2 else 'plain')
            if (i + j) % 2 == 0:
                c.r.set(stroke=C.INK3)
    lw.show()
    lb.show()
    s.step('先不管字母，依 i+j 的奇偶分成黑白兩色。任何一格的上、下、左、右都是另一種顏色。')
    lw2.show()
    lb2.show()
    s.step('白格規定只能用 A 或 B，黑格規定只能用 C 或 D。相鄰的兩格顏色不同，可用的字母就完全不同，不可能相同。')
    res = [list(r) for r in g0]
    for col, cap in ((0, '白格：原本是 A 就改成 B，否則改成 A。左上角的小字是原本的字母。'),
                     (1, '黑格：原本是 C 就改成 D，否則改成 C。每一格都有兩個字母可以選，一定能避開原本的字母。')):
        for i in range(n):
            for j in range(m):
                if (i + j) % 2 != col:
                    continue
                a, b = 'AB' if col == 0 else 'CD'
                res[i][j] = b if g0[i][j] == a else a
                assert res[i][j] != g0[i][j]
                cell[i][j].text(res[i][j])
                cell[i][j].t.set(fill=C.G if col == 0 else C.GM)
                old[i][j].set(op=1, fill=C.MUTED if col == 0 else C.LINE2)
                s.phase(240)
        s.step(cap)
    assert [''.join(r) for r in res] == ['BCBC', 'CACA', 'ADAC']
    s.step('改完的結果是 BCBC、CACA、ADAC。每一格都與原本不同，相鄰的兩格也都不同。')
    return s


def parity():
    n, m, sz = 4, 6, 46
    s = Scene('每一格標出 i+j：相鄰兩格的 i+j 剛好差 1，奇偶不同，所以顏色不同')
    x0, y0 = 40, 34
    for j in range(m):
        s.mono(x0 + j * sz + sz / 2, y0 - 14, j, fs=13, fill=C.MUTED)
    for i in range(n):
        s.mono(x0 - 14, y0 + i * sz + sz / 2, i, fs=13, fill=C.MUTED)
    c0 = (1, 2)
    for i in range(n):
        for j in range(m):
            c = s.cell(x0 + j * sz + 1.5, y0 + i * sz + 1.5, sz - 3, sz - 3, i + j, 'wall' if (i + j) % 2 else 'plain', fs=17, rx=4)
            if (i + j) % 2 == 0:
                c.r.set(stroke=C.INK3)
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        i, j = c0[0] + di, c0[1] + dj
        s.rect(x0 + j * sz + 1.5, y0 + i * sz + 1.5, sz - 3, sz - 3, fill='none', stroke=C.O, sw=3.5, rx=4)
    s.rect(x0 + c0[1] * sz + 1.5, y0 + c0[0] * sz + 1.5, sz - 3, sz - 3, fill='none', stroke=C.V, sw=4, rx=4)
    s.label(346, 74, '格內的數字是 i+j', fs=15, anchor='start', fw=600)
    s.label(346, 112, '紫框的格子：1 + 2 = 3', fs=15, anchor='start', fill=C.V, fw=500)
    s.label(346, 138, '四個鄰居（橙框）：2 或 4', fs=15, anchor='start', fill=C.O, fw=500)
    s.label(346, 176, '剛好差 1，奇偶一定不同', fs=15, anchor='start')
    return s
