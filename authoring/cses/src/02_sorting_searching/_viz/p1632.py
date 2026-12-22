from itertools import product

from viz import *

M, K = [(1, 5), (8, 10), (3, 6), (2, 5), (6, 9)], 2         # 範例的開始與結束時間、成員數
by_end = lambda m: (m[1], m[0])


def _watch(movies, k, latest=True):
    """依結束時間處理每部電影，回傳由哪位成員觀看（None 代表跳過）。latest=False 改成交給最早空閒的成員。"""
    free, who = [0] * k, []
    for a, b in sorted(movies, key=by_end):
        ready = [i for i in range(k) if free[i] <= a]
        if not ready:
            who.append(None)
            continue
        i = max(ready, key=lambda i: (free[i], -i)) if latest else min(ready, key=lambda i: (free[i], i))
        free[i] = b
        who.append(i)
    return who


def _best(movies, k):
    """窮舉每部電影由誰觀看，回傳最多能看幾部。"""
    best = 0
    for who in product(range(k + 1), repeat=len(movies)):
        rows = [sorted(m for m, w in zip(movies, who) if w == i) for i in range(k)]
        if all(x[1] <= y[0] for r in rows for x, y in zip(r, r[1:])):
            best = max(best, sum(w < k for w in who))
    return best


def choose():
    names, movies = 'ABCD', [(1, 2), (1, 4), (5, 6), (3, 7)]
    assert movies == sorted(movies, key=by_end) and _best(movies, 2) == 4
    s = Scene('四部電影 A 到 D，C 開始時兩位成員都有空：交給較晚空閒的成員 2，D 仍有人能看，共 4 部；交給較早空閒的成員 1，D 無人能看，只有 3 部')
    for q, latest in enumerate((True, False)):
        who = _watch(movies, 2, latest)
        assert who == ([0, 1, 1, 0] if latest else [0, 1, 0, None])
        total = sum(w is not None for w in who)
        ok = total == 4
        x, color = 6 + q * 366, C.G if ok else C.R
        s.label(x, 8, 'C 交給較晚空閒的成員 2' if latest else 'C 交給較早空閒的成員 1', fs=16, fw=700, anchor='start')
        ax = s.axis(x + 66, x + 318, 172, 0, 7, color=C.LINE2)
        for r in range(3):
            y = 30 + r * 46
            s.label(x, y + 19, f'成員 {r + 1}' if r < 2 else '無人能看', fs=15, anchor='start', fw=500, fill=C.INK if r < 2 else C.MUTED)
            s.rect(ax.at(0), y, ax.at(7) - ax.at(0), 38, fill=C.PAPER2 if r < 2 else 'none', stroke='none' if r < 2 else C.LINE,
                   sw=0 if r < 2 else 1.2, rx=4, dash=None if r < 2 else '4 4')
        if not ok:
            d1, d2 = movies[3]
            assert all(any(c < d2 and d1 < e for (c, e), w in zip(movies, who) if w == r) for r in range(2))    # D 與兩人的行程都重疊
            s.rect(ax.at(d1), 30, ax.at(d2) - ax.at(d1), 46 + 38, fill=C.RL, stroke='none', sw=0)
        for name, (a, b), w in zip(names, movies, who):
            style = {'A': 'black', 'B': 'black', 'C': 'on', 'D': 'ok' if ok else 'bad'}[name]
            ax.bar(a, b, 30 + (2 if w is None else w) * 46 + 5, name, style, h=28, fs=17, rx=5)
        for r in range(2):      # 輪到 C 時兩人的空閒時間
            s.rect(ax.at(movies[r][1]) - 2.5, 30 + r * 46 - 2, 5, 42, fill=C.O, stroke='none', sw=0, rx=2)
        s.mark(x + 11, 214, ok, r=11)
        s.label(x + 30, 214, f'D 放得進成員 1 的行程，共看 {total} 部' if ok else f'D 與兩人的行程都重疊，只看 {total} 部', fs=15,
                anchor='start', fill=color, fw=600)
    s.line(348, 0, 348, 226, stroke=C.LINE, dash='4 5')
    return s


def exchange():
    s = Scene('原本交給較早空閒的成員 1，把兩人之後的行程整段對調，就變成交給較晚空閒的成員 2：每一段仍然接得上，總數相同')
    t1, t2, a, b, q0, end = 2, 4.2, 5.4, 8, 4.7, 12
    assert t1 <= t2 <= a < b and q0 >= t2 >= t1                  # Q 接在 t2 之後，換到成員 1 也接得上；這部電影換到成員 2 也接得上
    U, X0, h, dy = 40, 84, 34, 44
    X = lambda v: X0 + v * U
    for q, (top, title) in enumerate(((0, '原本：交給較早空閒的成員 1'), (178, '對調後：交給較晚空閒的成員 2'))):
        s.label(4, top + 8, title, fs=16, fw=700, anchor='start')
        for v, text, color in ((t1, 't₁', C.O), (t2, 't₂', C.O), (a, 'a', C.V), (b, 'b', C.V)):
            s.mono(X(v), top + 35, text, fs=17, fill=color, fw=700)
            s.line(X(v), top + 47, X(v), top + 52 + dy + h + 6, stroke=color, sw=2, dash='5 5')
        for r, t in enumerate((t1, t2)):
            y = top + 52 + r * dy
            s.label(4, y + h / 2, f'成員 {r + 1}', fs=15, anchor='start', fw=500)
            s.cell(X(0), y, X(t) - X(0), h, '已看過', 'black', fs=14)
            if r == q:      # 看這部電影的成員，之後接 P
                s.cell(X(a), y, X(b) - X(a), h, '這部電影', 'on', fs=15)
                s.cell(X(b + 0.4), y, X(end) - X(b + 0.4), h, '行程 P', 'soft', fs=15)
            else:
                s.cell(X(q0), y, X(end) - X(q0), h, '行程 Q', 'teal', fs=15)
        if q:               # 對調之後兩個接合的位置都仍然成立
            s.mark((X(t1) + X(t2)) / 2, top + 52 + h / 2, True, r=11)
            s.mark((X(t2) + X(a)) / 2, top + 52 + dy + h / 2, True, r=11)
    s.arrow(X(7), 150, X(7), 176, stroke=C.INK3, sw=2.2, head=8)
    s.arrow(X(7.5), 176, X(7.5), 150, stroke=C.INK3, sw=2.2, head=8)
    s.label(X(7.9), 163, '之後的行程整段對調', fs=15, anchor='start', fw=600, fill=C.INK3)
    return s


def run():
    order = sorted(M, key=by_end)
    who = _watch(M, K)
    assert sum(w is not None for w in who) == _best(M, K) == 4
    s = Scene('範例五部電影依結束時間處理：1 到 5 與 6 到 9 交給成員 1，2 到 5 與 8 到 10 交給成員 2，3 到 6 無人有空而跳過，共 4 部')
    y0, dy, h = 6, 32, 26
    row = lambda i: y0 + i * dy
    ym = lambda r: 190 + r * 48
    ya = ym(K) + 2
    ax = s.axis(74, 534, ya, 0, 10, name='')
    s.label(0, row(2) + h / 2, '電影', fs=15, anchor='start', fw=600)
    s.line(0, 174, 534, 174, stroke=C.LINE2, sw=1.6)
    ghost, tag = {}, {}
    for r in range(K):
        s.label(0, ym(r) + 21, f'成員 {r + 1}', fs=15, anchor='start', fw=600)
        s.rect(ax.at(0), ym(r), ax.at(10) - ax.at(0), 42, fill=C.PAPER2, stroke='none', sw=0, rx=4)
    for i, (a, b) in enumerate(order):
        ghost[a, b] = s.rect(ax.at(a), row(i), ax.at(b) - ax.at(a), h, fill='none', stroke=C.LINE2, sw=1.2, dash='4 4', rx=5).hide()
    now = s.g(ax.at(0), 0).hide()
    now.line(0, -6, 0, ya + 6, stroke=C.V, sw=2.4, dash='6 4')
    begin = now.mono(0, -16, 'a = 1', fs=16, fill=C.V, fw=700)
    film = {(a, b): ax.bar(a, b, row(i), f'{a} 到 {b}', 'plain', h=h, fs=15, rx=5) for i, (a, b) in enumerate(M)}
    head = s.label(558, ym(0) - 32, '空閒時間', fs=14, fill=C.O, anchor='start', fw=600).hide()
    free, flag, cell, say = [0] * K, [], [], []
    for r in range(K):
        flag.append(s.rect(ax.at(0) - 2.5, ym(r) - 3, 5, 48, fill=C.O, stroke='none', sw=0, rx=2).hide())
        cell.append(s.cell(562, ym(r) + 4, 46, 34, 0, 'warm', fs=18).hide())
        say.append(s.label(620, ym(r) + 21, '', fs=15, anchor='start', fw=600))
    vc = s.var(556, 14, 'counter', 0, w=48, h=36, fs=16, namew=80, style='idle')
    s.step('上半部是五部電影，左端開始、右端結束。下半部每一列是一位成員，把橫條放進該列代表由這位成員觀看，同一列的橫條不能重疊。')
    for i, m in enumerate(order):
        film[m].move(y=row(i))
    s.phase(700)
    for m in order:
        ghost[m].show()
    for n in (head, *flag, *cell):
        n.show()
    s.step('依結束時間由早到晚排好，由上往下處理。橙線是每位成員的空閒時間，也就是看完上一部電影的時刻，一開始都是 0。')
    counter = 0
    for i, (a, b) in enumerate(order):
        c = film[a, b]
        for f in film.values():
            if f.st != 'dim':
                f.style('plain')
        for r in range(K):
            cell[r].style('warm')
            say[r].set(text='')
        vc.set(style='idle')
        begin.set(text=f'a = {a}')
        now.move(ax.at(a))
        now.show()
        c.style('soft')
        s.phase(620)
        ready = [r for r in range(K) if free[r] <= a]
        for r in range(K):
            ok = r in ready
            say[r].set(text='有空' if ok else '沒空', fill=C.G if ok else C.R)
            cell[r].style('ok' if ok else 'bad')
        if not ready:
            c.style('bad')
            assert len(set(free)) == 1
            s.step(f'處理 {a} 到 {b}，紫色虛線是開始時間 a = {a}。兩人的橙線都在虛線右邊，到 {free[0]} 才有空，沒有人能看，跳過。')
            c.style('dim')
            continue
        r = who[i]
        tie = len(ready) > 1
        if tie:
            assert len({free[q] for q in ready}) == 1           # 範例中兩人都有空時，空閒時間都相同
            s.phase(700)
        else:
            q = 1 - r
            s.step(f'處理 {a} 到 {b}，紫色虛線是開始時間 a = {a}。成員 {q + 1} 的橙線在虛線右邊，到 {free[q]} 才有空；'
                   f'成員 {r + 1} 從 {free[r]} 起有空。')
        before = free[r]
        c.move(y=ym(r) + 8)
        s.phase(620)
        for q in range(K):
            say[q].set(text='')
            cell[q].style('warm')
        free[r] = b
        counter += 1
        flag[r].set(x=ax.at(b) - 2.5)
        cell[r].text(b)
        vc.set(counter, 'soft')
        if tie:
            s.step(f'處理 {a} 到 {b}，紫色虛線是開始時間 a = {a}。兩人的空閒時間都是 {before}，不晚於 a 而且一樣晚，交給成員 {r + 1}，'
                   f'空閒時間變成 {b}。')
        else:
            s.step(f'交給成員 {r + 1}，橙線移到這部電影的結束時間 {b}，`counter` 變成 {counter}。')
    assert counter == 4 and sorted(free) == [9, 10]
    now.hide()
    for r in range(K):
        cell[r].style('idle')
    for m, w in zip(order, who):
        film[m].style('dim' if w is None else 'ok')
    vc.set(style='ok')
    s.step(f'五部電影都處理完，綠色的 {counter} 部有人觀看，灰色的 3 到 6 無人觀看，答案是 {counter}。')
    return s


def bound():
    vals, a = [2, 4, 6, 9], 6
    s = Scene('空閒時間 2、4、6、9，開始時間 6：upper_bound 找到 9，前一格是 6；lower_bound 找到 6，前一格是 4，漏掉恰好有空的 6')
    size, gap = 50, 12
    for q, (fn, first) in enumerate((('upper_bound', lambda v: v > a), ('lower_bound', lambda v: v >= a))):
        x, ok = 6 + q * 366, q == 0
        color = C.G if ok else C.R
        it = next(i for i, v in enumerate(vals) if first(v))
        assert vals[it - 1] == (6 if ok else 4) and (vals[it - 1] == max(v for v in vals if v <= a)) == ok
        s.mono(x, 8, f'{fn}({a})', fs=17, fw=700, anchor='start')
        arr = s.arr(x + 56, 62, vals, size=size, gap=gap, first=0, style='plain', index=False)
        s.mono(x, 62 + size / 2, 'ends', fs=15, anchor='start', fill=C.MUTED)
        arr[it - 1].style('ok' if ok else 'bad')
        s.pointer(arr.cx(it), 56, '', up=False, color=C.INK3)
        s.label(arr.cx(it), 36, f'第一個大於 {a}' if ok else f'第一個大於等於 {a}', fs=14, fill=C.INK3, fw=600)
        s.arrow(arr.cx(it), 118, arr.cx(it - 1), 118, stroke=color, sw=2.2, bend=18, head=8)
        s.label((arr.cx(it) + arr.cx(it - 1)) / 2, 145, '前一格', fs=14, fill=color, fw=600)
        s.mark(x + 11, 174, ok, r=11)
        s.label(x + 30, 174, f'選到 {vals[it - 1]}，恰好在 {a} 有空的成員' if ok else f'選到 {vals[it - 1]}，漏掉恰好在 {a} 有空的成員', fs=15,
                anchor='start', fill=color, fw=600)
    s.line(348, 0, 348, 186, stroke=C.LINE, dash='4 5')
    return s
