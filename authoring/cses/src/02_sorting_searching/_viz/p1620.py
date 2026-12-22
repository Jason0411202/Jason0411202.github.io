from viz import *

K, NEED = [3, 2, 5], 7
HI = min(K) * NEED
f = lambda T: sum(T // k for k in K)


def count():
    s = Scene('三台機器在時間軸上的產品：8 秒內分別完成 2、4、1 個，共 7 個；第 2 台的第 4 個產品恰好在第 8 秒完成')
    T, last = 8, 11
    ax = s.axis(150, 634, 170, 0, last, name='秒')
    for i, k in enumerate(K):
        y = 26 + i * 46
        s.label(20, y + 16, f'第 {i + 1} 台', fs=15, anchor='start')
        s.label(76, y + 16, f'{k} 秒/個', fs=13, fill=C.MUTED, anchor='start')
        for j in range(math.ceil(last / k)):
            a, b = j * k, min((j + 1) * k, last)
            done = (j + 1) * k <= T
            ax.bar(a, b, y, j + 1 if done else '', 'ok' if done else 'dim', h=32, fs=17, rx=3)
        s.label(ax.x1 + 14, y + 16, f'{T // k} 個', fs=16, fill=C.G, fw=700, anchor='start')
    ax.vline(T, 8, 166, stroke=C.V, sw=2.6)
    s.mono(ax.at(T), -4, 'T = 8', fs=16, fill=C.V, fw=700)
    return s


def mono():
    s = Scene('T 從 0 到 14 秒時能做的產品總數 f(T) 只增不減，T = 7 以前都不到 7 個，從 T = 8 開始都達到 7 個')
    v = [f(T) for T in range(HI + 1)]
    assert all(a <= b for a, b in zip(v, v[1:])) and v[7] == 6 and v[8] == 7
    b = s.bars(20, 226, v, unit=14, w=32, gap=8, first=0, fs=15)
    for T, q in enumerate(v):
        b[T].style('ok' if q >= NEED else 'bad')
        if 1 < q < NEED:
            b[T].t.set(y=b[T].top + 14)  # 數字寫在柱子裡，避免被虛線穿過
    b.level(NEED, 't = 7')
    s.label(8, 240, 'T', fs=13, fill=C.MUTED, anchor='end')
    s.brace(b[0].x, b[7].x + 32, 254, '做不完', color=C.R, fs=15, fw=600)
    s.brace(b[8].x, b[14].x + 32, 254, '做得完', color=C.G, fs=15, fw=600)
    return s


def run():
    s = Scene('在 0 到 14 秒之間二分搜：mid 依序是 7、10、8，每一輪把做不完或做得完的秒數一次排除，最後 lo = 7、hi = 8')
    U = 18
    a = s.arr(20, 194, list(range(HI + 1)), size=36, gap=6, first=0, index=False, fs=16)
    base = a.y - 12
    y7 = base - NEED * U
    s.line(a.x - 6, y7, a.cx(HI) + 24, y7, stroke=C.O, sw=2.2, dash='7 5')
    s.mono(a.cx(HI) + 32, y7, 't = 7', fs=15, fill=C.O, anchor='start', fw=700)
    s.label(a.x - 6, 10, '長條：mid 秒內各台機器能做的產品數', fs=14, fill=C.MUTED, anchor='start')
    lo, hi = 0, HI
    a[0].style('bad')
    a[HI].style('ok')
    pl = a.pointer(0, 'lo', color=C.R)
    ph = a.pointer(HI, 'hi', color=C.G)
    pm = a.pointer(0, 'mid').hide()
    s.step('下排每一格是一個秒數。紅色確定做不完，綠色確定做得完，灰色還不知道。一開始 `lo` = 0，0 秒做不出產品；`hi` = 2 × 7 = 14，最快的機器獨自就做得完。')
    old = []
    while hi - lo > 1:
        mid = (lo + hi) // 2
        for g in old:
            g.hide()
        a.point(pm, mid).show()
        a[mid].style('on')
        s.phase(420)
        made, parts, old = 0, [], []
        for i, k in enumerate(K):
            if made >= NEED:
                break
            q = mid // k
            c = s.cell(a[mid].x, base - (made + q) * U, 36, q * U, q, 'pale', fs=14, rx=3).hide()
            s.phase(30)
            c.show()
            s.phase(320)
            old.append(c)
            made += q
            parts.append(q)
        expr = ' + '.join(map(str, parts))
        ok = made >= NEED
        for c in old:
            c.style('ok' if ok else 'bad')
        head = f'`mid` = ({lo} + {hi}) / 2 = {mid}。'
        if len(parts) < len(K):
            s.step(head + f'前兩台機器在 {mid} 秒內就能做 {expr} = {made} 個，已經超過橙色虛線的 7 個，不必再算第三台。')
        else:
            s.step(head + f'三台機器在 {mid} 秒內能做 {expr} = {made} 個，{"剛好達到" if made == NEED else "沒有達到"}橙色虛線的 7 個。')
        a.point(pm, mid).hide()
        if ok:
            a.style(mid, HI, 'ok')
            hi = mid
            a.point(ph, hi)
            s.step(f'{mid} 秒做得完，更長的時間也一定做得完。{mid} 以上都標成綠色，`hi` 移到 {mid}。')
        else:
            a.style(0, mid, 'bad')
            lo = mid
            a.point(pl, lo)
            s.step(f'{mid} 秒做不完，更短的時間只會做得更少。{mid} 以下都標成紅色，`lo` 移到 {mid}。')
    assert (lo, hi) == (7, 8) and f(hi) >= NEED > f(lo)
    for g in old:
        g.hide()
    a[hi].style('okfill')
    s.step('紅色與綠色已經相鄰，沒有不知道的秒數了。`hi` = 8 是第一個做得完的秒數，答案就是 8。')
    return s
