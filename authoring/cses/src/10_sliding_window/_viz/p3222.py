from viz import *

X, K = [1, 2, 3, 2, 5, 2, 2, 2], 3
N = len(X)
ANS = [3, 2, 3, 2, 2, 1]
VALS = sorted(set(X))
RANK = {v: r for r, v in enumerate(VALS)}
assert VALS == [1, 2, 3, 5]


def cross():
    s = Scene('次數改變的四種情況：0 變成 1 時種類數加一，1 變成 0 時種類數減一；1 變成 2 與 2 變成 1 都不影響種類數')
    U, W = 34, 46
    cases = [[(0, 1), (1, 2)], [(1, 0), (2, 1)]]
    s.label(214, 14, '跨過 0：種類數改變', fs=16, fw=700)
    s.label(512, 14, '沒有跨過 0：種類數不變', fs=16, fw=700)
    s.line(363, 4, 363, 306, stroke=C.LINE, dash='4 5')
    for r, row in enumerate(cases):
        base = 128 + r * 144
        s.label(20, base - 34, '加入' if r == 0 else '移除', fs=16, anchor='start', fw=700, fill=C.O if r == 0 else C.R)
        for c, (p, q) in enumerate(row):
            x = 130 + c * 298
            for k, v in enumerate((p, q)):
                bx = x + k * 122
                s.line(bx - 12, base, bx + W + 12, base, stroke=C.LINE2, sw=2)
                for u in range(v):
                    new = k == 1 and u >= p
                    s.rect(bx, base - (u + 1) * U + 2, W, U - 4, fill=C.OL if new else C.VL, stroke=C.O if new else C.VM, sw=1.6, rx=4)
                if k == 0 and v > q:
                    s.rect(bx, base - v * U + 2, W, U - 4, fill=C.RL, stroke=C.R, sw=1.6, rx=4)
                s.mono(bx + W / 2, base + 16, v, fs=17, fw=700)
            s.arrow(x + W + 22, base - 34, x + 122 - 22, base - 34, stroke=C.O if r == 0 else C.R, sw=2)
            d = (q > 0) - (p > 0)
            assert d == ([1, 0], [-1, 0])[r][c]
            t = {1: '多一種，distinct + 1', -1: '少一種，distinct - 1', 0: '仍然有這種值'}[d]
            s.label(x + 84, base + 40, t, fs=14, fw=600, fill=C.G if d else C.MUTED)
    return s


def run():
    s = Scene('範例 1 2 3 2 5 2 2 2、k = 3 的不同值個數：每一步先加入右邊的元素、再移除左邊的元素，某一疊方塊由無到有或由有到無時，種類數才改變，答案依序是 3 2 3 2 2 1')
    a = s.arr(84, 42, X, size=50, gap=8, first=0, name='x', style='dim', fs=21)
    p = a.pointer(0, 'i', up=False, dy=2).hide()
    f = a.frame(0, 0).hide()
    out = s.arr(84, 124, [''] * N, size=50, gap=8, h=34, first=0, style='ghost', fs=18, index=False)
    s.label(72, 141, '輸出', fs=14, anchor='end', fill=C.MUTED)
    for i in range(K - 1):
        out[i].hide()
    base, U, W = 330, 34, 54
    sx = {v: 112 + r * 82 for v, r in RANK.items()}
    s.line(98, base, sx[5] + W + 14, base, stroke=C.LINE2, sw=2)
    blk = {v: [s.rect(sx[v], base - (u + 1) * U + 2, W, U - 4, fill=C.VL, stroke=C.VM, sw=1.6, rx=4, op=0) for u in range(K)] for v in VALS}
    hole = {v: s.rect(sx[v], base - U + 2, W, U - 4, fill='none', stroke=C.R, sw=1.6, rx=4, dash='5 4', op=0) for v in VALS}
    top = {v: s.mono(sx[v] + W / 2, base - 14, 0, fs=17, fw=700, fill=C.FAINT) for v in VALS}
    name = {v: s.label(sx[v] + W / 2, base + 18, f'值 {v}', fs=16, fw=700, fill=C.FAINT) for v in VALS}
    for v in VALS:
        s.mono(sx[v] + W / 2, base + 42, RANK[v], fs=14, fill=C.MUTED)
    s.label(98, base + 42, '壓縮後', fs=14, anchor='end', fill=C.MUTED)
    vd = s.var(446, 262, 'distinct', 0, w=52, h=40, namew=84)
    cnt = {v: 0 for v in VALS}

    def draw(v, text=None, new=False, gone=False, out_=False):
        """重畫值 v 的那一疊。new：最上面一塊是剛加入的；out_：最下面一塊即將離開；gone：剛移除一塊。"""
        c = cnt[v]
        for u, r in enumerate(blk[v]):
            fill, stroke = (C.VL, C.VM)
            if new and u == c - 1:
                fill, stroke = C.OL, C.O
            if out_ and u == 0:
                fill, stroke = C.RL, C.R
            r.set(fill=fill, stroke=stroke, opacity=1 if u < c else 0)
        hole[v].set(y=base - (c + 1) * U + 2, opacity=1 if gone else 0)
        h = c + (1 if gone else 0)
        top[v].set(text=c if text is None else text, y=base - h * U - 14,
                   fill=C.R if gone or out_ else C.O if new else C.INK if c else C.FAINT)
        name[v].set(fill=C.V if c else C.FAINT)

    s.step('上排是範例的元素，之後以紫框標出視窗。下方每一疊是一種值，一個方塊代表視窗內的一個元素，方塊的個數就是 `counter`。`distinct` 是有方塊的疊數。')
    distinct, res = 0, []
    for i, v in enumerate(X):
        if i:
            for u in VALS:
                draw(u)
            a[i - 1].style('soft')
            if i > K:
                a[i - 1 - K].style('dim')
            if i >= K:
                out[i - 1].style('pale')
            vd.set(style='soft')
            s.phase(260)
        # 加入 x[i]
        a.point(p, i).show()
        a[i].style('warm')
        a.fit(f, max(0, i - K), i)
        cnt[v] += 1
        draw(v, f'{cnt[v] - 1}→{cnt[v]}', new=True)
        d0 = distinct
        if cnt[v] == 1:
            distinct += 1
            vd.set(distinct, 'warm')
        t = '多一種值' if cnt[v] == 1 else '種類數不變'
        cap = f'加入 {v}，次數由 {cnt[v] - 1} 變成 {cnt[v]}，{t}'
        # 移除 x[i - k]
        if i >= K:
            s.phase(760)
            y = X[i - K]
            a[i - K].style('bad')
            draw(y, f'{cnt[y] - 1}→{cnt[y]}' if y == v else None, new=y == v, out_=True)
            s.phase(620)
            cnt[y] -= 1
            draw(y, f'{cnt[y]}→{cnt[y] + 1}→{cnt[y]}' if y == v else f'{cnt[y] + 1}→{cnt[y]}', new=y == v, gone=True)
            a.fit(f, i - K + 1, i)
            if cnt[y] == 0:
                distinct -= 1
                vd.set(distinct, 'warm')
            t = '少一種值' if cnt[y] == 0 else '種類數不變'
            if y == v:
                cap = f'加入與移除的都是 {v}，次數由 {cnt[v]} 變成 {cnt[v] + 1}，再變回 {cnt[v]}，種類數不變'
            else:
                cap += f'。移除 {y}，次數由 {cnt[y] + 1} 變成 {cnt[y]}，{t}'
        win = X[max(0, i - K + 1):i + 1]
        assert distinct == len(set(win)) and all(cnt[u] == win.count(u) for u in VALS)
        cap = f'i = {i}：{cap}，`distinct` = {distinct}'
        if i >= K - 1:
            s.phase(520)
            out[i].text(distinct).style('ok')
            res.append(distinct)
            cap += f'，輸出 {distinct}。' if i >= K else f'。視窗第一次湊滿 3 個元素，輸出 {distinct}。'
        else:
            cap += '。視窗還沒湊滿 3 個元素。' if i == 0 else '。'
        s.step(cap)
    assert res == ANS
    p.hide()
    f.hide()
    for c in a:
        c.style('dim')
    for u in VALS:
        draw(u)
    vd.set(style='soft')
    for i in range(K - 1, N):
        out[i].style('ok')
    s.step('六個視窗的答案依序是 3、2、3、2、2、1，與範例的輸出相同。')
    return s
