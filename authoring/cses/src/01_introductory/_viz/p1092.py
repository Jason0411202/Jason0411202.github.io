from viz import *


def fill():
    n, U = 7, 33
    half = n * (n + 1) // 4
    s = Scene('1 到 7 由大到小考慮，放得進第一個集合的空位就放，放不下的放進第二個集合')
    x0, h = 104, 30
    ya, yb = 20, 74
    top = 128
    s.label(x0 - 12, ya + 17, '第一個集合', fs=14, anchor='end', fw=500)
    s.label(x0 - 12, yb + 17, '第二個集合', fs=14, anchor='end', fw=500)
    box = s.rect(x0, ya, half * U, 34, fill=C.WHITE, stroke=C.INK3, sw=2)
    s.rect(x0, yb, half * U, 34, fill=C.WHITE, stroke=C.LINE2, sw=1.4)
    need_b = s.brace(x0, x0 + half * U, ya - 4, '', down=False, color=C.O, sw=1.8)
    need_t = s.mono(x0 + half * U / 2, ya - 24, f'need = {half}', fs=16, fill=C.O, fw=700)
    blk = {}
    for i in range(n, 0, -1):
        blk[i] = s.cell(x0, top + (n - i) * 26, i * U, 22, i, 'idle', fs=14, rx=3)
    s.step(f'每個數畫成一條長度等於自己的長條。1 到 7 的總和是 28，一半是 14，所以第一個集合的長度是 {half}，要剛好填滿。')
    need, usedb = half, 0

    def show_need():
        l = x0 + (half - need) * U
        need_b.p.set(d=f'M{num(l)} {ya - 4} v-8 H{num(x0 + half * U)} v8')
        need_t.set(text=f'need = {need}', x=l + need * U / 2)

    for i in range(n, 0, -1):
        l = x0 + (half - need) * U
        blk[i].style('on')
        s.phase(260)
        blk[i].move(l, ya + 6)
        if i <= need:
            s.phase(500)
            blk[i].style('ok')
            old, need = need, need - i
            show_need()
            if need == 0:
                need_b.hide()
                need_t.set(x=x0 + half * U - 40)
            s.step(f'{i} 不超過 `need` = {old}，放進第一個集合，`need` 剩下 {need}。'
                   + ('第一個集合剛好填滿。' if need == 0 else ''))
        else:
            blk[i].style('bad')
            if usedb == 0:
                s.step(f'輪到 {i}。空位只剩 `need` = {need}，{i} 放進去會超出框外，所以不能放。')
                blk[i].move(x0 + usedb * U, yb + 6).style('teal')
                usedb += i
                s.step(f'放不下的 {i} 改放第二個集合，`need` 維持 {need}。')
                continue
            s.phase(700)
            blk[i].move(x0 + usedb * U, yb + 6).style('teal')
            usedb += i
            s.step(f'{i} 也比 `need` = {need} 大，超出框外，改放第二個集合。')
    box.set(stroke=C.G)
    s.step('兩個集合都填滿了：{7, 6, 1} 與 {5, 4, 3, 2}，總和都是 14。')
    return s


def gap():
    n, U = 11, 14.5
    half = n * (n + 1) // 4
    s = Scene('n = 11 時，放入 11、10、9 之後剩下長度 3 的空位，而還沒考慮的 1 到 8 之中必定有一個 3')
    x0, ya = 104, 34
    s.label(x0 - 12, ya + 17, '第一個集合', fs=14, anchor='end', fw=500)
    s.rect(x0, ya, half * U, 34, fill=C.WHITE, stroke=C.INK3, sw=2)
    x = x0
    for i in (11, 10, 9):
        s.cell(x, ya + 5, i * U, 24, i, 'ok', fs=14, rx=3)
        x += i * U
    s.rect(x, ya + 2, 3 * U, 30, fill=C.OL, stroke='none', sw=0)
    s.mono(x + 1.5 * U, ya - 14, 'need = 3', fs=15, fill=C.O, fw=700)
    top = 96
    for k, i in enumerate(range(8, 0, -1)):
        y = top + k * 25
        q = s.cell(x, y, i * U, 21, i, 'okfill' if i == 3 else 'teal', fs=13, rx=3)
        if i > 3:
            q.t.set(x=1.5 * U)
    s.line(x, ya + 34, x, top + 8 * 25, stroke=C.O, sw=1.5, dash='4 4')
    s.line(x + 3 * U, ya + 34, x + 3 * U, top + 8 * 25, stroke=C.O, sw=1.5, dash='4 4')
    r = x - 18
    s.label(r, top + 2.5 * 25 - 2, '8 到 4 都比空位長，放進第二個集合', fs=14, anchor='end', fill=C.T)
    s.label(r, top + 5.5 * 25 - 2, '3 剛好填滿空位', fs=15, anchor='end', fill=C.G, fw=700)
    s.label(r, top + 7 * 25 - 2, '空位已經是 0，剩下的都放進第二個集合', fs=14, anchor='end', fill=C.T)
    return s
