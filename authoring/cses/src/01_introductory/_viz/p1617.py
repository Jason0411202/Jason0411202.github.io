from viz import *


def tree():
    s = Scene('每多選一位，每個字串都分成接 0 與接 1 兩種，種數依序是 1、2、4、8')
    W0, x0 = 560, 16
    ys = [20, 86, 152, 218]
    lv, cnt = [], []
    for d in range(4):
        m = 2 ** d
        step = W0 / m
        edges, nodes = [], []
        for i in range(m):
            cx = x0 + step * (i + 0.5)
            if d:
                px = x0 + W0 / (m // 2) * (i // 2 + 0.5)
                edges.append(s.line(px, ys[d - 1] + 15, cx, ys[d] - 15, stroke=C.LINE2, sw=1.6))
            t = format(i, f'0{d}b') if d else '空'
            w = 44 if d < 3 else 48
            nodes.append(s.cell(cx - w / 2, ys[d] - 15, w, 30, t, 'soft' if d == 0 else 'idle', fs=15))
        c = s.mono(x0 + W0 + 24, ys[d], f'{m} 種', fs=17, fw=700, anchor='start', fill=C.V)
        a = None
        if d:
            a = s.g(0, 0)
            a.arrow(x0 + W0 + 32, ys[d - 1] + 14, x0 + W0 + 32, ys[d] - 14, stroke=C.O)
            a.mono(x0 + W0 + 42, (ys[d] + ys[d - 1]) / 2, '× 2', fs=14, fill=C.O, anchor='start', fw=700)
            for e in edges:
                e.hide()
            for q in nodes:
                q.hide()
            c.hide()
            a.hide()
        lv.append((edges, nodes))
        cnt.append((c, a))
    s.step('一開始還沒有選任何一位，只有 1 種可能：空字串。')
    for d in range(1, 4):
        for q in lv[d - 1][1]:
            q.style('idle')
        for e in lv[d][0]:
            e.show()
        cnt[d][1].show()
        s.phase(400)
        for i, q in enumerate(lv[d][1]):
            q.show().style('soft' if i % 2 == 0 else 'teal')
        cnt[d][0].show()
        s.step(f'選第 {d} 位：上一排的每個字串都可以接 0 或接 1，一個變成兩個，共 {2 ** d} 種。'
               + ('最下面一排就是題目列出的 000 到 111。' if d == 3 else ''))
    return s


def mod():
    s = Scene('以 7 為模數比較：上排是真正的 2 的次方，下排是每次乘 2 之後立刻取模的值，每一行上下的餘數都相同')
    x0, dx, w = 118, 86, 50
    s.label(x0 - 18, 53, '真正的值', fs=15, anchor='end', fw=500)
    s.label(x0 - 18, 151, '只留餘數', fs=15, anchor='end', fw=500)
    v = r = 1
    for k in range(7):
        x = x0 + k * dx
        s.mono(x + w / 2, 14, f'2{sup(k)}', fs=15, fill=C.MUTED)
        s.cell(x, 32, w, 42, v, 'idle', fs=17)
        over = k > 0 and (pr * 2 >= 7)
        s.cell(x, 130, w, 42, r, 'warm' if over else 'soft', fs=17)
        s.arrow(x + w / 2, 78, x + w / 2, 126, stroke=C.LINE2)
        s.mono(x + w / 2 + 7, 101, f'{v}%7', fs=12, fill=C.MUTED, anchor='start')
        if k < 6:
            s.arrow(x + w + 3, 53, x + dx - 3, 53)
            s.mono(x + w + 18, 38, '×2', fs=13, fill=C.INK3)
            s.arrow(x + w + 3, 151, x + dx - 3, 151)
            s.mono(x + w + 18, 136, '×2', fs=13, fill=C.INK3)
            if r * 2 >= 7:
                s.mono(x + w + 18, 168, '-7', fs=13, fill=C.O, fw=700)
        pr = r
        v, r = v * 2, r * 2 % 7
    return s
