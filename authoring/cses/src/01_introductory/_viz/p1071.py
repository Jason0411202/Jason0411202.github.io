from viz import *


def _val(y, x):
    z = max(y, x)
    if z % 2 == 0:
        return (z - 1) ** 2 + y if x == z else z * z - (x - 1)
    return (z - 1) ** 2 + x if y == z else z * z - (y - 1)


def _walk(z):
    """第 z 層的格子 (y, x)，依數字由小到大。"""
    c = [(y, x) for y in range(1, z + 1) for x in range(1, z + 1) if max(y, x) == z]
    return sorted(c, key=lambda p: _val(*p))


def _board(s, x0, y0, n, sz, fs=17):
    g = s.grid(x0 + 1.5, y0 + 1.5, n, n, sz - 3, gap=3, fs=fs, rx=4)
    for i in range(n):
        s.mono(x0 + i * sz + sz / 2, y0 - 14, i + 1, fs=13, fill=C.MUTED)
        s.mono(x0 - 14, y0 + i * sz + sz / 2, i + 1, fs=13, fill=C.MUTED)
    s.label(x0 + n * sz / 2, y0 - 34, '行 x', fs=13, fill=C.MUTED)
    s.label(x0 - 44, y0 + n * sz / 2, '列 y', fs=13, fill=C.MUTED)
    return lambda y, x: g[y - 1][x - 1]


def layers():
    n = 5
    s = Scene('5×5 的數字螺旋，由第 1 層到第 5 層依序填入數字')
    at = _board(s, 70, 50, n, 48)
    rows = []
    for z in range(1, n + 1):
        r = s.g(370, 74 + (z - 1) * 48)
        r.label(0, 0, f'第 {z} 層', fs=15, fw=700, anchor='start')
        a, b = (z - 1) ** 2 + 1, z * z
        r.mono(74, 0, f'{a}' if a == b else f'{a} … {b}', fs=16, anchor='start', fw=600)
        r.hide()
        rows.append(r)
    for y, x in _walk(3):
        at(y, x).style('soft')
    s.step('把 max(y, x) 相同的格子看成同一層。紫色是第 3 層：第 3 列的前 3 格，加上第 3 行的前 2 格，共 5 格。')
    for z in range(1, n + 1):
        for y in range(1, n + 1):
            for x in range(1, n + 1):
                at(y, x).style('idle')
        if z == 1:
            s.phase(300)
        for y, x in _walk(z):
            at(y, x).style('soft').text(_val(y, x))
            s.phase(170)
        rows[z - 1].show()
        a, b = (z - 1) ** 2 + 1, z * z
        if z == 1:
            s.step('第 1 層只有一格，填入 1。')
        elif z % 2 == 0:
            s.step(f'第 {z} 層是偶數層：從第 1 列往下走，到角落再往左走，填入 {a} 到 {b}。')
        else:
            s.step(f'第 {z} 層是奇數層：從第 1 行往右走，到角落再往上走，填入 {a} 到 {b}。')
    for z in range(1, n + 1):
        for y, x in _walk(z):
            at(y, x).style('okfill' if _val(y, x) == z * z else 'idle')
    s.step('每一層的最後一個數依序是 1、4、9、16、25，也就是層數的平方。')
    return s


def bounds():
    s = Scene('第 4 層的範圍：前 3 層填滿 3×3 的正方形，第 4 層從 10 到 16')
    at = _board(s, 60, 50, 4, 46)
    for y in range(1, 5):
        for x in range(1, 5):
            at(y, x).text(_val(y, x)).style('soft' if max(y, x) == 4 else 'dim')
    at(1, 4).style('on')
    at(4, 1).style('okfill')
    s.rect(60, 50, 138, 138, fill='none', stroke=C.INK3, sw=2.4)
    x = 300
    s.label(x, 66, '前 3 層填滿黑框的 3×3 正方形', fs=15, anchor='start')
    s.label(x, 90, '已經用掉 1 到 9', fs=15, anchor='start', fill=C.MUTED)
    s.pill(x, 134, 'first = 3 × 3 + 1 = 10', style='on', fs=15, h=30, anchor='start', mono=True)
    s.label(x + 246, 134, '一般式 (z-1)² + 1', fs=15, anchor='start')
    s.pill(x, 176, 'last = 4 × 4 = 16', style='okfill', fs=15, h=30, anchor='start', mono=True)
    s.label(x + 246, 176, '一般式 z²', fs=15, anchor='start')
    s.label(x, 218, '第 4 層填完時，剛好填滿 4×4 的正方形', fs=15, anchor='start')
    return s


def arms():
    s = Scene('偶數層與奇數層的填寫方向，每一格標出距離起點或終點幾格')
    sz = 44
    for z, x0 in ((4, 60), (5, 390)):
        y0 = 60
        at = _board(s, x0, y0, z, sz, fs=16)
        for y in range(1, z + 1):
            for x in range(1, z + 1):
                c = at(y, x)
                if max(y, x) < z:
                    c.style('dim')
                    continue
                first_arm = x == z if z % 2 == 0 else y == z
                k = (y if x == z else x) - 1
                c.style('soft' if first_arm else 'teal').text(f'+{k}' if first_arm else f'-{k}')
        w = z * sz
        if z % 2 == 0:
            s.arrow(x0 + w + 12, y0 + 6, x0 + w + 12, y0 + w - 6, stroke=C.V, sw=2)
            s.arrow(x0 + w - sz - 6, y0 + w + 12, x0 + 6, y0 + w + 12, stroke=C.T, sw=2)
            s.mono(x0 + w + 22, y0 + sz / 2, 'first', fs=15, fill=C.V, anchor='start', fw=700)
            s.mono(x0 + sz / 2, y0 + w + 30, 'last', fs=15, fill=C.T, fw=700)
        else:
            s.arrow(x0 + 6, y0 + w + 12, x0 + w - 6, y0 + w + 12, stroke=C.V, sw=2)
            s.arrow(x0 + w + 12, y0 + w - sz - 6, x0 + w + 12, y0 + 6, stroke=C.T, sw=2)
            s.mono(x0 + sz / 2, y0 + w + 30, 'first', fs=15, fill=C.V, fw=700)
            s.mono(x0 + w + 22, y0 + sz / 2, 'last', fs=15, fill=C.T, anchor='start', fw=700)
        s.label(x0 + w / 2, y0 - 56, f'{"偶數" if z % 2 == 0 else "奇數"}層，例如第 {z} 層', fs=16, fw=700)
    return s


def query():
    n = 5
    s = Scene('範例的三筆查詢加上一筆補充：先找到所在的層，再從起點或終點數過去')
    at = _board(s, 70, 50, n, 48)
    q = s.label(370, 58, '', fs=17, fw=700, anchor='start')
    vz = s.var(370, 84, 'z', '', w=64, namew=62)
    vf = s.var(370, 130, 'first', '', w=64, namew=62)
    vl = s.var(370, 176, 'last', '', w=64, namew=62, style='teal')
    va = s.var(370, 232, '答案', '', w=64, namew=62, style='ok')
    s.step('程式不會真的填出整張表，只知道 y 和 x。做法是先找出這一格在第幾層，再從這一層的頭或尾數過去。')
    for i, (y, x) in enumerate([(2, 3), (1, 1), (4, 2), (3, 4)]):
        z = max(y, x)
        first, last = (z - 1) ** 2 + 1, z * z
        for a in range(1, n + 1):
            for b in range(1, n + 1):
                at(a, b).style('soft' if max(a, b) == z else 'idle').text('')
        at(y, x).style('on').text('?')
        q.set(f'y = {y}，x = {x}')
        vz.set(z)
        vf.set(first)
        vl.set(last)
        va.set('')
        head = ['第一筆', '第二筆', '第三筆', '補充一筆從頭數的例子'][i]
        s.step(f'{head}：y = {y}、x = {x}。z = max({y}, {x}) = {z}，所以在第 {z} 層，數字是 '
               + (f'{first} 到 {last}。' if first < last else f'{first}。'))
        walk = _walk(z)
        k = walk.index((y, x))
        first_arm = (x == z) if z % 2 == 0 else (y == z)
        seq = walk[:k + 1] if first_arm else walk[:k - 1 if k else None:-1]
        ans = _val(y, x)
        assert ans == (first + len(seq) - 1 if first_arm else last - len(seq) + 1)
        for a, b in seq:
            at(a, b).text(_val(a, b)).style('okfill' if (a, b) == (y, x) else 'pale' if first_arm else 'teal')
            s.phase(420)
        va.set(ans)
        d = len(seq) - 1
        if z == 1:
            s.step('第 1 層只有一格，起點就是這一格，答案是 1。')
        elif first_arm:
            s.step(f'{z} 是{"偶" if z % 2 == 0 else "奇"}數層，這一格在前半段，從起點 {first} 往後數 {d} 格，答案是 {first} + {d} = {ans}。')
        else:
            s.step(f'{z} 是{"偶" if z % 2 == 0 else "奇"}數層，這一格在後半段，從終點 {last} 往回數 {d} 格，答案是 {last} - {d} = {ans}。')
    return s
