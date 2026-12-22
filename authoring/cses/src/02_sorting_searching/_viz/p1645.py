from viz import *

X = [2, 5, 1, 4, 8, 3, 2, 5]
ANS = [0, 1, 0, 3, 4, 3, 3, 7]


def block():
    s = Scene('位置 j 比 i 遠而且比 i 高。右邊的位置往左找較矮的柱子時，不是停在 i，就是連 i 與 j 都不是答案')
    for q, (p, title) in enumerate([(5, '之後的位置比 i 高'), (3, '之後的位置不比 i 高')]):
        x = 20 + q * 364
        b = s.bars(x, 206, [6, 4, p], unit=22, w=58, gap=44, index=False)
        s.label(x + 131, 12, title, fs=15, fw=700)
        b[1].style('dim')
        b[2].style('soft')
        for k, name in enumerate(('j', 'i', '之後的位置'), 1):
            s.label(b.cx(k), 224, name, fs=16 if k < 3 else 14, fw=600, mono=k < 3, fill=C.V if k == 2 else C.INK)
        y = b.base - p * b.unit
        # 在這根柱子的高度往左看
        s.arrow(b[3].x, y, b[2].x + 10 if q == 0 else b[1].x - 16, y, stroke=C.O, sw=2.2)
        s.label(x + 131, 250, '往左看，先停在較矮的 i，看不到 j' if q == 0 else 'i 比較高，更高的 j 也不是答案', fs=14, fill=C.INK3, fw=500)
        if q:
            s.line(x - 32, 4, x - 32, 254, stroke=C.LINE, dash='4 5')
    return s


def gap():
    s = Scene('處理位置 7 時頂端是位置 3，中間的位置 4、5 被位置 6 彈出，位置 6 被位置 7 彈出，所以它們的值都不比位置 7 小')
    b = s.bars(90, 214, X[2:7], unit=17, w=60, gap=52, first=3)
    for k in (4, 5, 6):
        b[k].style('dim')
    b[3].style('okfill')
    b[7].style('soft')
    for k, by, top in ((4, 6, 34), (5, 6, 50), (6, 7, 96)):
        x1, x2 = b.cx(k) + 8, b.cx(by) - (8 if k == 5 else 0)
        y1, y2 = b[k].top - 26, b[by].top - 26
        s.path(f'M{x1} {y1} C{x1 + 14} {top - 24} {x2 - 14} {top - 24} {x2} {y2}', stroke=C.R, sw=1.8)
        s.path(f'M{x2 - 5} {y2 - 8} L{x2} {y2} L{x2 + 5} {y2 - 8}', stroke=C.R, sw=1.8, cap='round', join='round')
    s.label(b.cx(3), 252, '頂端', fs=14, fill=C.G, fw=600)
    s.label(b.cx(7), 252, '目前的位置', fs=14, fill=C.V, fw=600)
    s.brace(b[4].x, b[6].x + 60, 240, '都已彈出，紅線指向彈出它的位置', fs=14, color=C.R)
    return s


def equal():
    s = Scene('陣列 1 3 3 處理位置 3 時：條件寫成大於等於會彈出位置 2，得到答案 1；寫成大於則位置 2 留在頂端，得到錯誤的答案 2')
    for q, (op, ok) in enumerate((('>=', True), ('>', False))):
        x = 20 + q * 364
        s.label(x, 12, '彈出條件寫成', fs=15, fw=700, anchor='start')
        s.mono(x + 100, 12, op, fs=17, fw=700, anchor='start', fill=C.G if ok else C.R)
        b = s.bars(x + 10, 150, [1, 3, 3], unit=28, w=46, gap=18)
        b[3].style('soft')
        b[1].style('okfill' if ok else 'teal')
        b[2].style('dim' if ok else 'badfill')
        tray = s.tray(x + 216, 40, 2, w=96, h=34, gap=6, vertical=True, title='')
        s.cell(*tray.slot(0), 96, 34, 'x[1]=1', 'okfill' if ok else 'teal', fs=16)
        if not ok:
            s.cell(*tray.slot(1), 96, 34, 'x[2]=3', 'badfill', fs=16)
        s.mark(x + 20, 196, ok, r=10)
        s.label(x + 38, 196, '頂端是位置 1，值 1 比 3 小' if ok else '頂端是位置 2，值 3 並不比 3 小', fs=14, anchor='start', fill=C.G if ok else C.R, fw=500)
    return s


def run():
    n = len(X)
    s = Scene('範例 2 5 1 4 8 3 2 5 的單調堆疊：先彈出值不小於目前位置的位置，剩下的頂端就是答案')
    b = s.bars(20, 208, X, unit=19, w=40, gap=14)
    s.label(b.x - 14, b.base + 14, '位置', fs=13, fill=C.MUTED, anchor='end')
    out = [s.cell(b[i].x, 276, 40, 36, '', 'ghost', fs=17) for i in range(1, n + 1)]
    s.label(b.x - 14, 294, '答案', fs=13, fill=C.MUTED, anchor='end')
    tray = s.tray(520, 34, 5, w=104, h=34, gap=6, vertical=True, title='堆疊 st')
    p = b.pointer(1, 'i')
    p.hide()
    s.step('柱子的高度是每個位置的值。堆疊保存之後仍可能成為答案的位置，由底到頂值越來越大。每個位置的答案，是左邊最近一根比它矮的柱子。')
    st, item = [], {}
    for i in range(1, n + 1):
        for k in st:
            b[k].style('teal')
        b.point(p, i).show()
        b[i].style('soft')
        s.phase(420)
        popped = []
        while st and X[st[-1] - 1] >= X[i - 1]:
            j = st.pop()
            popped.append(j)
            b[j].style('bad')
            item[j].style('bad')
            s.phase(520)
            item[j].move(tray.x + 130)
            item[j].hide()
            b[j].style('dim')
            s.phase(360)
        ans = st[-1] if st else 0
        assert ans == ANS[i - 1]
        assert all(X[a - 1] < X[c - 1] for a, c in zip(st, st[1:]))
        if st:
            b[ans].style('okfill')
            item[ans].style('okfill')
        out[i - 1].text(ans).style('ok' if ans else 'idle')
        s.phase(620)
        cap = f'位置 {i} 的值是 {X[i - 1]}。'
        if popped:
            cap += '、'.join(f'位置 {j}' for j in popped) + f' 的值不比它小，{"依序" if len(popped) > 1 else ""}彈出。'
        cap += (f'{"剩下的" if popped else ""}頂端位置 {ans} 比它小，答案是 {ans}。' if ans else
                ('堆疊空了，' if popped else '堆疊是空的，') + '左邊沒有比它小的值，答案是 0。')
        cap += f'最後推入位置 {i}。'
        st.append(i)
        x, y = tray.slot(len(st) - 1)
        c = s.cell(x + 130, y, 104, 34, f'x[{i}]={X[i - 1]}', 'soft', fs=17).hide()
        item[i] = c
        s.phase(30)
        c.show()
        c.move(x)
        if ans:
            item[ans].style('teal')
        s.step(cap)
        item[i].style('teal')
    p.hide()
    for i in range(1, n + 1):
        b[i].style('teal' if i in st else 'dim')
    s.step('8 個位置都處理完，下方就是輸出 0 1 0 3 4 3 3 7。灰色的柱子都曾被右邊某個不比它高的位置彈出。')
    return s
