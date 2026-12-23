from viz import *

X, K = [1, 2, 1, 0, 5, 1, 1, 0], 3
N = len(X)
ANS = [0, 3, 2, 2, 0, 2]


def _mex(w):
    v = 0
    while v in w:
        v += 1
    return v


def bound():
    s = Scene('k = 3 的三個視窗把元素放到 0 到 3 的格子：2 1 0 填滿前三格，最左邊的空格是 3；1 0 5 的 5 沒有放入，最左邊的空格是 2；3 0 1 的 3 也沒有放入，最左邊的空格仍是 2')
    W, G, H, base = 46, 8, 42, 118
    cases = [([2, 1, 0], '3 個元素最多填滿 3 格'), ([1, 0, 5], '5 不小於 3，略過'), ([3, 0, 1], '3 也不小於 3，略過')]
    assert X[1:4] == cases[0][0] and X[2:5] == cases[1][0]
    for q, (win, note) in enumerate(cases):
        x = q * 246
        s.label(x + 54, 18, '視窗', fs=15, anchor='end', fw=600)
        for j, v in enumerate(win):
            s.cell(x + 64 + j * 42, 0, 36, 36, v, 'pale' if v < K else 'dim', fs=18)
        s.line(x - 6, base, x + 4 * (W + G) - G + 6, base, stroke=C.LINE2, sw=2)
        filled = {v for v in win if v < K}
        m = min(v for v in range(K + 1) if v not in filled)
        assert m == _mex(win)  # 略過不小於 k 的值，答案不變
        for v in range(K + 1):
            cx = x + v * (W + G)
            if v in filled:
                s.rect(cx, base - H, W, H - 2, fill=C.VL, stroke=C.V, sw=1.6, rx=5)
            else:
                s.rect(cx, base - H, W, H - 2, fill=C.GL if v == m else 'none', stroke=C.G if v == m else C.LINE2, sw=1.8 if v == m else 1.4, rx=5, dash='5 4')
            if v == m:
                s.mono(cx + W / 2, base - H / 2 - 1, 'mex', fs=15, fw=700, fill=C.G)
            s.mono(cx + W / 2, base + 18, v, fs=18, fw=700, fill=C.G if v == m else C.INK if v in filled else C.MUTED)
        s.label(x + 2 * (W + G) - G / 2, base + 50, note, fs=15, fw=600, fill=C.V if q == 0 else C.MUTED)
        if q:
            s.line(x - 21, 0, x - 21, base + 58, stroke=C.LINE, dash='4 5')
    return s


def run():
    s = Scene('範例 1 2 1 0 5 1 1 0、k = 3 的 mex：視窗內小於 3 的元素落在各自的數字上，missing 保留沒有方塊的數，其中最小的就是 mex，答案依序是 0 3 2 2 0 2')
    a = s.arr(84, 42, X, size=50, gap=8, first=0, name='x', style='dim', fs=21)
    p = a.pointer(0, 'i', up=False, dy=2).hide()
    f = a.frame(0, 0).hide()
    out = s.arr(84, 124, [''] * N, size=50, gap=8, h=34, first=0, style='ghost', fs=18, index=False)
    s.label(72, 141, '輸出', fs=14, anchor='end', fill=C.MUTED)
    for i in range(K - 1):
        out[i].hide()
    base, U, W, P = 268, 32, 56, 88
    sx = [112 + v * P for v in range(K + 1)]
    s.line(98, base, sx[K - 1] + W + 14, base, stroke=C.LINE2, sw=2)
    s.line(sx[K] - 14, base, sx[K] + W + 14, base, stroke=C.LINE2, sw=2, dash='5 5')
    s.mono(88, base - 14, 'counter', fs=14, anchor='end', fill=C.MUTED)
    blk = [[s.rect(sx[v], base - (u + 1) * U + 2, W, U - 4, fill=C.VL, stroke=C.VM, sw=1.6, rx=4, op=0) for u in range(K)] for v in range(K)]
    hole = [s.rect(sx[v], base - U + 2, W, U - 4, fill='none', stroke=C.R, sw=1.6, rx=4, dash='5 4', op=0) for v in range(K)]
    top = [s.mono(sx[v] + W / 2, base - 14, 0, fs=17, fw=700, fill=C.FAINT) for v in range(K)]
    s.label(sx[K] + W / 2, base - 14, '不計數', fs=14, fill=C.MUTED)
    name = [s.mono(sx[v] + W / 2, base + 18, v, fs=18, fw=700, fill=C.MUTED) for v in range(K + 1)]
    ty = base + 40
    s.rect(98, ty, sx[K] + W + 14 - 98, 54, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=10)
    s.mono(88, ty + 27, 'missing', fs=14, anchor='end', fill=C.MUTED)
    mis = [s.cell(sx[v], ty + 8, W, 38, v, 'plain', fs=19) for v in range(K + 1)]
    pm = s.pointer(sx[0] + W / 2, ty + 58, 'mex', color=C.G, fs=15).hide()
    cnt, missing = [0] * K, set(range(K + 1))

    def draw(v, text=None, new=False, gone=False, leave=False):
        """重畫數字 v 的方塊。new：最上面一塊剛加入；leave：最下面一塊即將離開；gone：剛移除一塊。"""
        c = cnt[v]
        for u, r in enumerate(blk[v]):
            fill, stroke = C.VL, C.VM
            if new and u == c - 1:
                fill, stroke = C.OL, C.O
            if leave and u == 0:
                fill, stroke = C.RL, C.R
            r.set(fill=fill, stroke=stroke, opacity=1 if u < c else 0)
        hole[v].set(y=base - (c + 1) * U + 2, opacity=1 if gone else 0)
        top[v].set(text=c if text is None else text, y=base - (c + gone) * U - 14,
                   fill=C.R if gone or leave else C.O if new else C.INK if c else C.FAINT)

    s.step('上排是範例的元素，之後以紫框標出視窗。視窗內小於 3 的元素會在下方疊成方塊，個數就是 `counter`。`missing` 保留沒有方塊的數，一開始 0 到 3 都在。')
    res = []
    for i, v in enumerate(X):
        if i:
            for u in range(K):
                draw(u)
            for u in missing:
                mis[u].style('plain')
            a[i - 1].style('soft' if X[i - 1] < K else 'black')
            if i > K:
                a[i - 1 - K].style('dim')
            if i >= K:
                out[i - 1].style('pale')
            pm.hide()
            s.phase(260)
        cap = []
        # 加入 x[i]
        a.point(p, i).show()
        a[i].style('warm')
        a.fit(f, max(0, i - K), i)
        if v < K:
            if cnt[v] == 0:
                s.phase(300)
                mis[v].style('bad')
            cnt[v] += 1
            draw(v, f'{cnt[v] - 1}→{cnt[v]}', new=True)
            if cnt[v] == 1:
                s.phase(560)
                missing.discard(v)
                mis[v].hide()
                cap.append(f'加入 {v}，次數由 0 變成 1，從 `missing` 刪除 {v}')
            else:
                cap.append(f'加入 {v}，次數由 {cnt[v] - 1} 變成 {cnt[v]}，`missing` 不變')
        else:
            s.phase(420)
            a[i].style('black')
            cap.append(f'加入的 {v} 不小於 3，略過')
        # 移除 x[i - k]
        if i >= K:
            s.phase(620)
            y = X[i - K]
            a[i - K].style('bad')
            if y < K:
                same = y == v
                draw(y, f'{cnt[y] - 1}→{cnt[y]}' if same else None, new=same, leave=True)
                s.phase(560)
                cnt[y] -= 1
                draw(y, f'{cnt[y]}→{cnt[y] + 1}→{cnt[y]}' if same else f'{cnt[y] + 1}→{cnt[y]}', new=same, gone=True)
                if cnt[y] == 0:
                    missing.add(y)
                    mis[y].style('warm').show()
                    cap.append(f'移除 {y}，次數由 1 變成 0，把 {y} 放回 `missing`')
                elif same:
                    cap = [f'加入與移除的都是 {y}，次數由 {cnt[y]} 變成 {cnt[y] + 1}，再變回 {cnt[y]}，`missing` 不變']
                else:
                    cap.append(f'移除 {y}，次數由 {cnt[y] + 1} 變成 {cnt[y]}，`missing` 不變')
            else:
                cap.append(f'移除的 {y} 加入時就沒有計數，同樣略過')
            a.fit(f, i - K + 1, i)
        win = X[max(0, i - K + 1):i + 1]
        assert cnt == [win.count(u) for u in range(K)]
        assert missing == {u for u in range(K) if u not in win} | {K}
        text = f'i = {i}：{"。".join(cap)}。'
        if i >= K - 1:
            m = min(missing)
            assert m == _mex(win)
            res.append(m)
            s.phase(520)
            mis[m].style('ok')
            pm.move(sx[m] + W / 2).show()
            out[i].text(m).style('ok')
            if i == K - 1:
                text += '視窗第一次湊滿 3 個元素，'
            text += f'`missing` 只剩 {m}，mex 是 {m}。' if len(missing) == 1 else f'`missing` 的最小值 {m} 就是 mex。'
        elif i == 0:
            text += '視窗還沒湊滿 3 個元素。'
        s.step(text)
    assert res == ANS
    p.hide()
    f.hide()
    pm.hide()
    for c in a:
        c.style('dim')
    for u in range(K):
        draw(u)
    for u in missing:
        mis[u].style('plain')
    for i in range(K - 1, N):
        out[i].style('ok')
    s.step('六個視窗的 mex 依序是 0、3、2、2、0、2，與範例的輸出相同。3 從頭到尾都留在 `missing` 裡，所以 `missing` 不會是空的。')
    return s
