from viz import *


def scan():
    t = 'ATTCGGGA'
    s = Scene('由左往右掃描 ATTCGGGA，柱子高度是 counter，虛線是 ans')
    X = lambda i: 40 + i * 58
    base, U = 252, 38
    cells = [s.cell(X(i), 20, 48, 48, ch, 'idle', fs=20) for i, ch in enumerate(t)]
    for i in range(len(t)):
        s.mono(X(i) + 24, 80, i, fs=13, fill=C.FAINT)
    s.line(30, base, X(7) + 58, base, stroke=C.LINE2, sw=2)
    bars = [s.rect(X(i), base, 48, 0, fill=C.VL, stroke=C.V, sw=1.6, rx=3, op=0) for i in range(len(t))]
    tops = [s.mono(X(i) + 24, base - 14, '', fs=17, fw=700, fill=C.V) for i in range(len(t))]
    hi = s.line(30, base, X(7) + 58, base, stroke=C.O, sw=2, dash='7 5', op=0)
    vc = s.var(536, 124, 'counter', '', w=52, namew=78)
    va = s.var(536, 176, 'ans', '', w=52, namew=78, style='warm')
    s.step('上排是字串。下方每個位置會長出一根柱子，高度是掃描到該處時的 `counter`；橘色虛線是 `ans`，也就是柱子到過的最高點。')
    counter = ans = 1
    for i, ch in enumerate(t):
        same = i > 0 and t[i] == t[i - 1]
        old = ans
        if i:
            counter = counter + 1 if same else 1
            ans = max(ans, counter)
        for j in range(len(t)):
            cells[j].style('on' if j == i else 'soft' if j == i - 1 else 'idle')
            if j < i:
                bars[j].set(fill=C.PAPER3, stroke=C.LINE2)
                tops[j].set(fill=C.MUTED)
        bars[i].set(op=1, y=base - counter * U, height=counter * U)
        tops[i].set(text=counter, y=base - counter * U - 14)
        vc.set(counter)
        va.set(ans)
        hi.set(op=1, y1=base - ans * U, y2=base - ans * U)
        if i == 0:
            s.step('第一個字元自己就是長度 1 的一段，所以 `counter` 與 `ans` 都從 1 開始。')
        elif same:
            s.step(f'{ch} 與前一個 {t[i-1]} 相同，這一段變長，`counter` 加 1 變成 {counter}。'
                   + (f'柱子超過虛線，`ans` 更新成 {ans}。' if ans > old else f'沒有超過虛線，`ans` 維持 {ans}。'))
        else:
            s.step(f'{ch} 與前一個 {t[i-1]} 不同，上一段到此結束，`counter` 從 1 重新開始。`ans` 維持 {ans}。')
    for j in range(len(t)):
        best = 4 <= j <= 6
        cells[j].style('ok' if best else 'idle')
        bars[j].set(fill=C.GL if best else C.PAPER3, stroke=C.G if best else C.LINE2)
        tops[j].set(fill=C.G if best else C.MUTED)
    s.step('掃描結束，最高的柱子是 3，對應索引 4 到 6 的 `GGG`，答案就是 3。')
    return s
