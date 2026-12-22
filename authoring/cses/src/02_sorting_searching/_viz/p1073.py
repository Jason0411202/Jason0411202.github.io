from bisect import bisect_right

from viz import *

K = [3, 8, 2, 1, 5]


def _side(k):
    """立方體的邊長。大小每多 1，邊長就多 10，最小的立方體仍放得下數字。"""
    return 14 + 10 * k


def _cube(s, cx, base, k, style='idle', fs=17):
    """水平中心在 cx、底邊在 base 的立方體。"""
    a = _side(k)
    return s.cell(cx - a / 2, base - a, a, a, k, style, fs=fs, rx=4)


def _stack(ks, choose=None):
    """依序放完 ks，回傳每座塔由下而上的立方體。choose 是 {第幾個: 塔}，指定某一步放到哪一座，其餘照貪心。"""
    towers = []
    for i, k in enumerate(ks):
        tops = [t[-1] for t in towers]
        j = min((j for j, t in enumerate(tops) if t > k), key=lambda j: tops[j], default=len(towers))
        if choose and i in choose:
            j = choose[i]
            assert tops[j] > k
        if j == len(towers):
            towers.append([])
        towers[j].append(k)
    return towers


def choose():
    s = Scene('範例的立方體 2 有兩種放法：放在頂端 3 上會留下頂端 8，之後的 5 放得上去，共 2 座塔；'
              '放在頂端 8 上只留下頂端 3，之後的 5 放不上去，共 3 座塔')
    base = 212
    panels = [('2 放在較小的頂端 3 上', _stack(K), 8, True), ('2 放在較大的頂端 8 上', _stack(K, {2: 1}), 3, False)]
    assert [len(p[1]) for p in panels] == [2, 3]
    for q, (title, towers, left, ok) in enumerate(panels):
        x = 20 + q * 330
        w = [max(_side(k) for k in t) for t in towers]
        gap = 40 if ok else 24
        s.label(x, 14, title, fs=16, fw=700, anchor='start')
        s.line(x, base, x + sum(w) + gap * (len(w) - 1) + 24, base, stroke=C.LINE2, sw=2)
        cx = x + 12
        for t, tw_ in zip(towers, w):
            y, mid = base, cx + tw_ / 2
            for k in t:
                st = 'on' if k == 2 else 'teal' if k == left else ('okfill' if ok else 'badfill') if k == 5 else 'idle'
                _cube(s, mid, y, k, st)
                y -= _side(k)
            if left in t:
                s.label(mid, base + 17, f'留下頂端 {left}', fs=14, fill=C.T, fw=600)
            if t == [5]:
                s.label(mid, base + 17, '新的塔', fs=14, fill=C.R, fw=600)
            cx += tw_ + gap
        s.mark(x + 11, base + 48, ok, r=11)
        s.label(x + 30, base + 48, '之後的 5 放得上 8，共 2 座塔' if ok else '之後的 5 放不上 3，共 3 座塔', fs=15,
                anchor='start', fill=C.G if ok else C.R, fw=600)
        if q:
            s.line(x - 26, 6, x - 26, base + 58, stroke=C.LINE, dash='4 5')
    return s


def order():
    tops = [1, 3, 6, 7]
    s = Scene('頂端 1、3、6、7 由小到大排列：k = 4 時第一個大於 4 的 6 換成 4，仍然由小到大；k = 8 時沒有更大的頂端，8 加在尾端')
    side = lambda v: 12 + 9 * v
    base, gap, x = 172, 14, 20

    def cube(cx, v, style, low=False):
        a = side(v)
        c = s.cell(cx - a / 2, base - a, a, a, v, style, fs=16, rx=4)
        if low:  # 虛線會經過這個立方體，數字往下移
            c.t.set(y=a * 0.7)

    for k, title in ((4, '找得到：換掉第一個大於 k 的頂端'), (8, '找不到：加在尾端')):
        p = bisect_right(tops, k)
        new = tops[:p] + [k] + tops[p + 1:]
        assert new == sorted(new)
        found = p < len(tops)
        s.label(x, 14, title, fs=15, fw=700, anchor='start')
        pos, cx = [], x + 12
        for t in tops + ([] if found else [k]):
            pos.append(cx + side(t) / 2)
            cx += side(t) + gap
        right, y = cx - gap + 12, base - side(k)
        for j, t in enumerate(tops):
            if j != p:
                cube(pos[j], t, 'idle', low=t > k)
        if found:  # 被換掉的頂端只留下虛線外框
            a = side(tops[p])
            s.rect(pos[p] - a / 2, base - a, a, a, fill='none', stroke=C.O, sw=1.8, dash='5 4', rx=4)
            s.mono(pos[p], base - a - 12, tops[p], fs=16, fill=C.O, fw=700)
        s.line(x, y, right, y, stroke=C.V, sw=2.2, dash='7 5')
        s.mono(x, y - 14, f'k = {k}', fs=16, fill=C.V, anchor='start', fw=700)
        cube(pos[p], k, 'soft')
        s.line(x, base, right, base, stroke=C.LINE2, sw=2)
        s.brace(pos[0] - side(tops[0]) / 2, pos[p - 1] + side(tops[p - 1]) / 2, base + 7, f'不大於 {k}', fs=14, color=C.INK3)
        s.label(pos[p], base + 27, f'{tops[p]} 換成 {k}' if found else '新的塔', fs=14, fill=C.O if found else C.V, fw=600)
        if found:
            a = side(tops[-1])
            s.brace(pos[-1] - a / 2, pos[-1] + a / 2, base + 7, f'大於 {k}', fs=14, color=C.INK3)
            s.line(right + 26, 6, right + 26, base + 34, stroke=C.LINE, dash='4 5')
        x = right + 50
    return s


def equal():
    s = Scene('立方體 2、2：upper_bound 找不到大於 2 的頂端而新建一座塔，共 2 座；lower_bound 會找到相等的 2，把一樣大的立方體疊上去')
    a, base = 48, 134
    for q, (fn, ok) in enumerate((('upper_bound', True), ('lower_bound', False))):
        x = 20 + q * 330
        s.label(x, 14, '以', fs=15, fw=700, anchor='start')
        s.mono(x + 20, 14, fn, fs=16, fw=700, anchor='start', fill=C.G if ok else C.R)
        s.label(x + 20 + tw(fn, 16) + 5, 14, '找頂端', fs=15, fw=700, anchor='start')
        s.line(x, base, x + 172, base, stroke=C.LINE2, sw=2)
        s.cell(x + 18, base - a, a, a, 2, 'idle' if ok else 'bad', fs=19, rx=4)
        if ok:
            s.cell(x + 98, base - a, a, a, 2, 'ok', fs=19, rx=4)
            s.label(x + 122, base + 17, '新的塔', fs=14, fill=C.G, fw=600)
        else:
            s.cell(x + 18, base - 2 * a, a, a, 2, 'badfill', fs=19, rx=4)
        s.mark(x + 11, base + 46, ok, r=11)
        s.label(x + 30, base + 46, '沒有大於 2 的頂端，共 2 座塔' if ok else '一樣大也疊上去，算成 1 座塔', fs=15, anchor='start',
                fill=C.G if ok else C.R, fw=600)
        if q:
            s.line(x - 26, 6, x - 26, base + 56, stroke=C.LINE, dash='4 5')
    return s


def run():
    s = Scene('範例 3 8 2 1 5 依序疊成塔：每個立方體放到第一個比它大的頂端上，沒有才新建一座塔，最後有 2 座塔')
    base = 196
    s.label(20, 16, '依序到來的立方體', fs=14, fill=C.MUTED, anchor='start')
    s.label(386, 16, '塔', fs=14, fill=C.MUTED, anchor='start')
    s.line(10, base, 354, base, stroke=C.LINE2, sw=2)
    s.line(386, base, 636, base, stroke=C.LINE2, sw=2)
    X, home = [446, 566], []
    x = 20
    for k in K:
        a = _side(k)
        s.rect(x, base - a, a, a, fill='none', stroke=C.LINE2, sw=1.2, dash='4 4', rx=4)
        home.append(x + a / 2)
        x += a + 16
    s.mono(X[0] - 38, base + 38, 'tops', fs=15, fill=C.MUTED, anchor='end')
    tops = [s.cell(cx - 23, base + 15, 46, 46, '', 'idle', fs=19).hide() for cx in X]
    index = [s.mono(cx, base + 74, i, fs=13, fill=C.MUTED).hide() for i, cx in enumerate(X)]
    note = [s.label(cx, base + 97, '', fs=14, fw=600) for cx in X]
    cubes = [_cube(s, cx, base, k) for cx, k in zip(home, K)]
    ptr = s.pointer(home[0], base + 7, 'k').hide()
    s.step('左邊是依序到來的 5 個立方體，數字是大小。每個立方體不是疊到右邊某座塔的頂端，就是新建一座塔，目標是塔越少越好。`tops` 記錄每座塔的頂端。')
    towers = []
    for i, k in enumerate(K):
        a, c = _side(k), cubes[i]
        for n in note:
            n.set(text='')
        for t in towers:
            for b in t:
                cubes[b].style('idle')
        for j in range(len(towers)):
            tops[j].style('idle')
        ptr.move(home[i]).show()
        c.style('soft')
        s.phase(420)
        height = lambda t: sum(_side(K[b]) for b in t)
        cur = [K[t[-1]] for t in towers]
        assert cur == sorted(cur)
        j = bisect_right(cur, k)
        # 由左到右比較頂端，直到第一個大於 k 的為止
        for q in range(min(j + 1, len(cur))):
            c.move(X[q] - a / 2, base - height(towers[q]) - a - 16)
            s.phase(520)
            fit = cur[q] > k
            tops[q].style('ok' if fit else 'bad')
            note[q].set(text=f'{cur[q]} > {k}' if fit else f'{cur[q]} ≤ {k}', fill=C.G if fit else C.R)
            s.phase(620)
        new = j == len(towers)
        if new:
            towers.append([])
            c.move(X[j] - a / 2, base - a - 16)
            s.phase(420)
        c.move(X[j] - a / 2, base - height(towers[j]) - a)
        towers[j].append(i)
        tops[j].text(k).style('soft').show()
        index[j].show()
        note[j].set(text='新增' if new else f'{cur[j]} 換成 {k}', fill=C.V)
        for q in range(j + 1, len(cur)):
            note[q].set(text=f'{cur[q]} > {k}', fill=C.MUTED)
        if not cur:
            cap = f'第 1 個立方體是 {k}。目前沒有塔，新建一座，`tops` 加入 {k}。'
        elif new:
            cap = f'{k} 比頂端 {"、".join(map(str, cur))} 大，疊不上去。沒有頂端大於 {k}，所以在右邊新建一座塔，{k} 加到 `tops` 的尾端。'
        elif j == 0:
            cap = f'頂端 {" 與 ".join(map(str, cur))} 都大於 {k}，兩座塔都放得上去。選第一個大於 {k} 的 {cur[j]}，疊上去之後頂端由 {cur[j]} 換成 {k}。'
        else:
            cap = f'頂端 {cur[0]} 比 {k} 小，疊不上去。第一個大於 {k} 的頂端是 {cur[j]}，疊上去之後頂端由 {cur[j]} 換成 {k}。'
        s.step(cap)
    stacks = [[K[b] for b in t] for t in towers]
    assert stacks == [[3, 2, 1], [8, 5]] and stacks == _stack(K)
    ptr.hide()
    for n in note:
        n.set(text='')
    for j, t in enumerate(towers):
        tops[j].style('ok')
        for b in t:
            cubes[b].style('ok')
    s.brace(X[0] - 23, X[1] + 23, base + 88, '`tops` 有 2 個元素，共 2 座塔'.replace('`', ''), color=C.G, fs=15, fw=600)
    s.step('5 個立方體都放完，`tops` 有 2 個元素，答案是 2 座塔。由下而上分別是 3、2、1 與 8、5。')
    return s
