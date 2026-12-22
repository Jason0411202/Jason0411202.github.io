from viz import *

ASK = (16, 17, 18)
ANS = (5, 2, 6)


def _hop(s, x1, x2, y, color, dash=None):
    """由 (x1, y) 跳到 (x2, y) 的弧線箭頭。"""
    top, mx = y - 55, (x1 + x2) / 2
    s.path(f'M{num(x1)} {num(y)} Q{num(mx)} {num(top)} {num(x2)} {num(y)}', stroke=color, sw=2.2, dash=dash).tight = True
    t = math.atan2(y - top, x2 - mx)
    p = [(x2 - 10 * math.cos(t + d), y - 10 * math.sin(t + d)) for d in (0.45, -0.45)]
    s.path(f'M{num(p[0][0])} {num(p[0][1])} L{num(x2)} {num(y)} L{num(p[1][0])} {num(p[1][1])}', stroke=color, sw=2.2, cap='round', join='round')


def hop():
    s = Scene('從 0 開始每次前進 i：i = 6 依序停在 6、12、18，所以 6 是 18 的因數；i = 4 停在 16 之後跳到 20，越過 18，所以 4 不是 18 的因數')
    X = 18
    for q, (i, ok) in enumerate(((6, True), (4, False))):
        assert (X % i == 0) == ok
        y = 74 + q * 128
        ax = s.axis(92, 640, y, 0, 20, ticks=[0] + list(range(i, 21, i)) + ([] if ok else [X]), fs=15)
        s.mono(66, y - 26, f'i = {i}', fs=17, fw=700, anchor='end')
        for a in range(0, X if ok else 20, i):
            last = not ok and a + i > X
            col = C.R if last else C.G if ok else C.INK3
            _hop(s, ax.at(a), ax.at(a + i), y - 8, col, '6 4' if last else None)
            ax.dot(a + i, color=col, r=5)
        ax.ticks[X].set(fill=C.G if ok else C.R)
        ax.ticks[X].a['font-weight'] = 700
        s.mark(ax.at(X), y + 40, ok, r=10)
        s.label(ax.at(X) - 18, y + 40, '停在 18，6 是 18 的因數' if ok else '越過 18，4 不是 18 的因數', fs=15, fill=C.G if ok else C.R, fw=600, anchor='end')
    return s


def run():
    N = 18
    s = Scene('對 i = 1 到 18，在 i 的每個倍數上放一塊寫著 i 的方塊；最後 16、17、18 上方各有 5、2、6 塊，方塊上的數字就是它們的因數')
    w, gap, bh, x0, base = 32, 5, 25, 40, 182
    X = lambda j: x0 + (j - 1) * (w + gap)
    s.line(x0 - 6, base, X(N) + w + 6, base, stroke=C.LINE2, sw=2)
    s.mono(x0 - 12, base + 17, 'j', fs=15, fill=C.MUTED, anchor='end')
    for j in range(1, N + 1):
        ask = j in ASK
        s.mono(X(j) + w / 2, base + 17, j, fs=17 if ask else 15, fill=C.V if ask else C.MUTED, fw=700 if ask else 500)
    cnt = [s.cell(X(j), base + 34, w, 30, 0, 'soft' if j in ASK else 'plain', 17) for j in range(1, N + 1)]
    s.label(x0 - 12, base + 49, '塊數', fs=13, fill=C.MUTED, anchor='end')
    s.label(x0, base + 82, '下排是 counter[j]，也就是 j 上方的塊數；紫色是範例要查詢的數', fs=14, fill=C.MUTED, anchor='start')
    now = s.mono(x0, 10, '', fs=18, fill=C.O, fw=700, anchor='start')
    counter, stack, hot = [0] * (N + 1), {j: [] for j in range(1, N + 1)}, []
    s.step('每一行代表一個數 j。i 從 1 開始，每次在 i 的倍數上方各放一塊寫著 i 的方塊，也就是把 `counter[j]` 加一，橙色是剛放上的方塊。要看的是 16、17、18 最後有幾塊。')

    def drop(i, ms):
        """在 i、2i、3i、… 各放一塊。"""
        for j in range(i, N + 1, i):
            y = base - (counter[j] + 1) * bh + 1
            c = s.cell(X(j), y - 26, w, bh - 3, i, 'warm', 16, 4).hide()
            s.phase(24)
            c.show()
            c.move(y=y)
            counter[j] += 1
            cnt[j - 1].text(counter[j])
            stack[j].append((i, c))
            hot.append(c)
            s.phase(ms)

    def cool():
        for c in hot:
            c.style('idle')
        hot.clear()

    for i in range(1, 7):
        cool()
        now.set(text=f'i = {i}')
        drop(i, {1: 70, 2: 130}.get(i, 200))
        k = N // i
        hit = '、'.join(map(str, range(i, N + 1, i)))
        if i == 1:
            s.step(f'i = 1：每個數都是 1 的倍數，各放一塊，共放 {k} 塊。')
        elif i == 2:
            s.step(f'i = 2：在 2、4、6、…、18 各放一塊，共 {k} 塊。17 不是 2 的倍數，沒有變高。')
        else:
            s.step(f'i = {i}：在 {hit} 各放一塊，共 {k} 塊。')
    cool()
    now.set(text='i = 7、8、9')
    for i in (7, 8, 9):
        assert N // i == 2
        drop(i, 200)
    s.step('i = 7、8、9：每個 i 在 18 以內只有 2 個倍數。8 落在 8 與 16，9 落在 9 與 18。')
    cool()
    now.set(text='i = 10 到 18')
    for i in range(10, N + 1):
        assert N // i == 1
        drop(i, 130)
    s.step('i = 10 到 18：2 倍就超過 18，每個 i 只在自己上方放一塊。17 直到這時才得到第 2 塊。')
    cool()
    now.set(text='')
    for j in stack:
        assert [d for d, _ in stack[j]] == [d for d in range(1, j + 1) if j % d == 0]
        for _, c in stack[j]:
            c.style('ok' if j in ASK else 'dim')
        cnt[j - 1].style('okfill' if j in ASK else 'dim')
    assert tuple(counter[x] for x in ASK) == ANS
    s.step('16 上方是 1、2、4、8、16，17 上方是 1、17，18 上方是 1、2、3、6、9、18，恰好是它們的因數。塊數 5、2、6 就是答案。')
    return s
