from viz import *

A, X = [2, 4, 1, 2, 7], 7                   # 範例
NEG = [2, -2, 3, 4]                         # 自訂的例子，含負數


def _hits(a):
    n = len(a)
    return [(l, r) for l in range(n) for r in range(l, n) if sum(a[l:r + 1]) == X]


def left():
    s = Scene('右端點固定時，每個左端點對應的總和：全部是正數時依序是 9、7、3、2，只會越來越小；含有負數時是 7、5、7、4，有兩個等於 7')
    x0, U, cw, h, dy = 262, 29, 34, 28, 38
    y = 12
    spans = []
    for title, a, note in (('全部是正數：左端點往右，總和一定變小', A[:4], None), ('含有負數：左端點往右，總和可能變大', NEG, 1)):
        n = len(a)
        s.label(20, y, title, fs=16, fw=700, anchor='start', fill=C.INK if note is None else C.R)
        y += 26
        sums = [sum(a[l:]) for l in range(n)]
        if note is None:
            assert all(p > q for p, q in zip(sums, sums[1:])) and sums.count(X) == 1
        else:
            assert sums[1] < sums[2] and sums.count(X) == 2
        top = y
        for l in range(n):
            s.mono(20, y + h / 2, f'l = {l}', fs=15, anchor='start', fill=C.MUTED)
            for k in range(n):
                if k >= l:
                    s.cell(82 + k * (cw + 5), y, cw, h, a[k], 'plain', fs=16, rx=5)
                else:
                    s.cell(82 + k * (cw + 5), y, cw, h, '', 'ghost', fs=16, rx=5)
            t = sums[l]
            s.rect(x0, y, t * U, h, rx=3, fill=C.GL if t == X else C.RL if t > X else C.PAPER2, stroke=C.G if t == X else C.R if t > X else C.LINE2, sw=1.6)
            s.mono(x0 + 16, y + h / 2, t, fs=17, fw=700, fill=C.G if t == X else C.R if t > X else C.INK)
            if l:
                up = sums[l] > sums[l - 1]
                s.label(x0 + 9 * U + 16, y + h / 2, f'移出 {a[l - 1]}，{"反而變長" if up else "變短"}', fs=14, anchor='start',
                        fill=C.R if up else C.MUTED, fw=700 if up else 500)
            y += dy
        spans.append((top - 8, y - dy + h + 8))
        y += 22
    for a, b in spans:
        s.line(x0, a, x0, b, stroke=C.INK3, sw=2.2)
        s.line(x0 + X * U, a, x0 + X * U, b, stroke=C.O, sw=2.4, dash='7 5')
        s.mono(x0 + X * U, a - 13, f'x = {X}', fs=16, fill=C.O, fw=700)
    return s


def run():
    n = len(A)
    s = Scene('範例 2 4 1 2 7 找總和 7：每次從右端加入一個數，長條超過 7 就從左端移出，長條剛好是 7 的時候共有 3 次')
    a = s.arr(60, 44, A, size=54, gap=10, first=0, style='dim', fs=22)
    x0, y, h, U = 60, 206, 46, 33
    s.line(x0, y - 10, x0, y + h + 10, stroke=C.INK3, sw=2.2)
    pr = a.pointer(0, 'r', up=False, fs=17, dy=4).hide()
    pl = a.pointer(0, 'l', color=C.T, fs=17, dy=4)
    fr = a.frame(0, 0).hide()
    blk = [s.cell(a[i].x, a.y + 4, 54, h, A[i], 'soft', fs=21, rx=4).hide() for i in range(n)]
    xt = x0 + X * U
    s.line(xt, y - 14, xt, y + h + 14, stroke=C.O, sw=2.4, dash='7 5')
    s.mono(xt, y - 26, f'x = {X}', fs=17, fill=C.O, fw=700)
    gap = s.path(f'M{num(xt)} {y + h + 16} v8 H{num(xt)} v-8', stroke=C.O, sw=2, join='round', op=0)
    gt = s.label(xt, y + h + 38, '', fs=16, fill=C.O, fw=700)
    vs = s.var(420, 34, 'sum', 0, w=58, namew=80)
    vc = s.var(420, 80, 'counter', 0, w=58, namew=80, style='idle')
    s.step('上排是範例的 5 個數，下方的數字是索引。視窗內的數會頭尾相接成一條長條，長度就是 `sum`。要數出長條剛好碰到橙色虛線 x = 7 的次數。')

    def judge(total):
        d = X - total
        if d:
            p, q = sorted((X, total))
            gap.set(d=f'M{num(x0 + p * U)} {y + h + 16} v8 H{num(x0 + q * U)} v-8', stroke=C.O if d > 0 else C.R).show()
            gt.set(f'{"還差" if d > 0 else "超出"} {abs(d)}', x=x0 + (X + total) / 2 * U, fill=C.O if d > 0 else C.R).show()
        else:
            gap.hide()
            gt.set('剛好碰到虛線', x=xt, fill=C.G).show()

    l = total = counter = 0
    found = []
    for r, v in enumerate(A):
        vc.set(style='idle')
        a.point(pr, r).show()
        a[r].style('soft')
        a.fit(fr, l, r)
        for k in range(l, r):
            a[k].style('soft')
            blk[k].style('soft')
        gap.hide()
        gt.hide()
        blk[r].show()
        s.phase(60)
        blk[r].resize(w=v * U).move(x0 + total * U, y)
        total += v
        vs.set(total, 'soft')
        s.phase(520)
        judge(total)
        cap = f'r = {r}：加入 {v}，`sum` 變成 {total}'
        if total > X:
            vs.set(style='bad')
            blk[r].style('bad')
            s.step(cap + ('，長條超過虛線。往右再加正數只會更長，所以要從左端移出。' if l == 0 else
                          f'，超出虛線 {total - X}。從左端移出數，直到長條不超過虛線為止。'))
            blk[r].style('soft')
            out, l0 = [], l
            while total > X:
                gap.hide()
                gt.hide()
                a[l].style('bad')
                blk[l].style('bad')
                s.phase(420)
                blk[l].move(y=y + 74).hide()
                a[l].style('dim')
                total -= A[l]
                out.append(A[l])
                l += 1
                a.point(pl, l)
                a.fit(fr, l, r)
                at = 0
                for k in range(l, r + 1):
                    blk[k].move(x0 + at * U)
                    at += A[k]
                vs.set(total)
                s.phase(460)
            vs.set(style='soft')
            judge(total)
            cap = f'從左端依序移出 {"、".join(map(str, out))}，`sum` 降為 {total}，l 由 {l0} 移到 {l}' if len(out) > 1 else f'從左端移出 {out[0]}，`sum` 降為 {total}，l 移到 {l}'
        assert total <= X and (l == 0 or sum(A[l - 1:r + 1]) > X)
        if total == X:
            counter += 1
            found.append((l, r))
            vc.set(counter, 'warm')
            for k in range(l, r + 1):
                a[k].style('ok')
                blk[k].style('ok')
            cap += f'。長條剛好碰到虛線，`counter` 加一，變成 {counter}。'
        else:
            cap += '，長條還沒碰到虛線，不必移出。'
        s.step(cap)
    assert counter == 3 and found == _hits(A) == [(0, 2), (1, 3), (4, 4)]
    pr.hide()
    pl.hide()
    fr.hide()
    for k in range(n):
        a[k].style('idle')
    vc.set(style='ok')
    for k, (p, q) in enumerate(found):
        a.brace(p, q, color=C.G, dy=[4, 20, 4][k], sw=2.4)
    s.step('5 個數都處理完。長條剛好碰到虛線共 3 次，對應綠色括號標出的 [2, 4, 1]、[4, 1, 2]、[7]，答案是 3。')
    return s
