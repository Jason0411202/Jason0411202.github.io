from viz import *

A, OPS, OUT = [4, 2, 1, 5, 3], [(2, 3), (1, 5), (2, 3)], [2, 3, 4]
N = len(A)


def _pos(x):
    """x 是從索引 1 開始的陣列，回傳 pos[v]。"""
    p = [0] * (len(x) + 1)
    for i in range(1, len(x)):
        p[x[i]] = i
    return p


def _broken(pos, v):
    return 2 <= v < len(pos) - 1 and pos[v] < pos[v - 1]


def pairs():
    x, (a, b) = [0, 5, 3, 8, 1, 6, 2, 7, 4], (2, 5)
    n, u, w = 8, x[a], x[b]
    s = Scene('陣列 5 3 8 1 6 2 7 4 交換 3 與 6：依數值排開 1 到 8，相鄰的數對中只有包含 3 或 6 的四對可能改變')
    # 沒有包含 u 或 w 的數對，交換前後的先後完全相同
    y = x[:]
    y[a], y[b] = y[b], y[a]
    p, q = _pos(x), _pos(y)
    hit = [v for v in range(2, n + 1) if {v - 1, v} & {u, w}]
    assert hit == [u, u + 1, w, w + 1] == [3, 4, 6, 7]
    assert all((p[v] < p[v - 1]) == (q[v] < q[v - 1]) for v in range(2, n + 1) if v not in hit)

    s.label(20, 69, '陣列', fs=15, fw=600, anchor='start')
    arr = s.arr(128, 46, x[1:], size=46, gap=10, style='dim')
    for i in (a, b):
        arr[i].style('on')
    x1, x2 = arr.cx(a), arr.cx(b)
    mid = (x1 + x2) / 2
    s.arrow(mid, 20, x1, 40, stroke=C.V, sw=2.2, bend=-16, head=9)
    s.arrow(mid, 20, x2, 40, stroke=C.V, sw=2.2, bend=16, head=9)
    s.label(mid, 6, '交換', fs=15, fill=C.V, fw=700)

    size, gap, x0, top = 46, 32, 80, 166
    s.label(20, top + 23, '數字', fs=15, fw=600, anchor='start')
    left = lambda v: x0 + (v - 1) * (size + gap)
    for v in range(1, n + 1):
        s.cell(left(v), top, size, size, v, 'on' if v in (u, w) else 'plain', fs=19)
        if v == 1:
            continue
        on = v in hit
        l, r = left(v) - gap + 3, left(v) - 3
        s.line(l, top + 23, r, top + 23, stroke=C.O if on else C.LINE2, sw=4 if on else 2)
        if on:
            s.mono((l + r) / 2, top + 64, f'v={v}', fs=15, fill=C.O, fw=700)
    s.label((left(3) + left(4) + size) / 2 - 39, top + 90, '包含 3 的兩對', fs=14, fill=C.O, fw=500)
    s.label((left(6) + left(7) + size) / 2 - 39, top + 90, '包含 6 的兩對', fs=14, fill=C.O, fw=500)
    s.label(x0, top + 122, '灰線兩端的數字都沒有移動，誰在左邊、誰在右邊不會改變', fs=15, fill=C.INK3, anchor='start')
    return s


def dup():
    x = [0] + A
    pos, (a, b) = _pos(x), OPS[0]
    u, w = x[a], x[b]
    vs = [u, u + 1, w, w + 1]
    counter = sum(_broken(pos, v) for v in range(2, N + 1))
    x[a], x[b] = x[b], x[a]
    new = _pos(x)
    s = Scene('第一次操作交換 2 與 1，四個 v 是 2、3、1、2：不去重會把 v = 2 的斷點扣兩次，輸出 1；去重後只扣一次，輸出 2')
    size, gap, x0 = 50, 10, 116
    for q, (title, lst) in enumerate((('不去重', vs), ('去重', sorted(set(vs))))):
        y = 52 + q * 134
        ok = q == 1
        color = C.G if ok else C.R
        s.label(20, y + size / 2, title, fs=16, fw=700, anchor='start', fill=color)
        minus = 0
        for i, v in enumerate(lst):
            cx = x0 + i * (size + gap)
            broken = _broken(pos, v)
            minus += broken
            s.cell(cx, y, size, size, v, ('ok' if ok else 'bad') if v == 2 else 'plain', fs=20)
            if broken:
                s.mono(cx + size / 2, y + size + 14, '-1', fs=17, fill=color, fw=700)
        if not ok:
            for i, (name, val) in enumerate((('s', u), ('t', w))):
                l = x0 + i * 2 * (size + gap)
                s.brace(l, l + size * 2 + gap, y - 6, f'{name} = {val} 得到', down=False, fs=14, color=C.INK3)
        plus = sum(_broken(new, v) for v in lst)
        res = counter - minus + plus
        s.mark(x0 + 268, y + 12, ok, r=11)
        s.label(x0 + 288, y + 12, f'counter = {counter} - {minus} + {plus} = {res}', fs=16, anchor='start', fill=color, fw=600, mono=True)
        s.label(x0 + 288, y + 38, f'輸出 {res + 1}' + ('' if ok else f'，正確答案是 {OUT[0]}'), fs=15, anchor='start', fill=color, fw=600)
        assert (res + 1 == OUT[0]) == ok
    s.line(20, 146, x0 + 520, 146, stroke=C.LINE, dash='4 5')
    return s


def run():
    s = Scene('範例的三次交換：扣掉受影響數對的舊斷點、交換並更新 pos、加回新斷點，輸出依序是 2、3、4')
    x = [0] + A
    pos = _pos(x)
    s.label(20, 73, '陣列', fs=15, fw=600, anchor='start')
    arr = s.arr(92, 48, A, size=50, gap=10, style='plain')
    item = {v: arr[i] for i, v in enumerate(A, 1)}
    top, size, gap = 178, 50, 64
    s.mono(20, top + 25, 'pos', fs=16, anchor='start', fw=600)
    s.label(20, top + size + 14, '數字 v', fs=13, fill=C.MUTED, anchor='start')
    row = s.arr(92, top, pos[1:N + 1], size=size, gap=gap, style='plain')
    arrow, tag, frame, name, sign = {}, {}, {}, {}, {}
    for v in range(2, N + 1):
        l, r = row[v - 1].x + size, row[v].x
        m = (l + r) / 2
        frame[v] = s.rect(l + 3, top - 8, r - l - 6, size + 16, fill=C.WHITE, stroke=C.O, sw=2.4, rx=8).hide()
        arrow[v] = s.arrow(l + 9, top + 36, r - 9, top + 36, stroke=C.LINE2, sw=2.2)
        tag[v] = s.pill(m, top + 13, '斷點', 'badfill', fs=14, w=48, h=24)
        name[v] = s.mono(m, top + size + 22, f'v={v}', fs=14, fill=C.O, fw=700).hide()
        sign[v] = s.mono(m, top - 22, '', fs=18, fill=C.R, fw=700)

    def check():
        """畫面上實心的紅色標籤數量，必須等於 counter。"""
        solid = [v for v in tag if tag[v].st == 'badfill' and tag[v].g.a.get('opacity', 1) == 1]
        assert len(solid) == counter, (solid, counter)

    def show(v, counted):
        """依目前的 pos 更新數對 v 的箭頭與標籤；實心標籤代表已經算進 counter。"""
        b = _broken(pos, v)
        arrow[v].set(stroke=C.R if b else C.LINE2)
        tag[v].style('badfill' if counted else 'bad')
        tag[v].show() if b else tag[v].hide()

    vc = s.var(446, 40, 'counter', 0, w=54, h=40, fs=16, namew=78, style='idle')
    s.label(524 - 8, 116, '輸出', fs=15, fill=C.MUTED, anchor='end')
    out = [s.cell(524 + i * 42, 100, 36, 34, '', 'ghost', fs=17) for i in range(3)]
    calc = s.mono(590, 60, '', fs=16, fill=C.O, anchor='start', fw=700)
    counter = 0
    for v in range(2, N + 1):
        show(v, True)
        counter += _broken(pos, v)
    vc.set(counter)
    check()
    s.step(f'上排是陣列，位置從 1 開始。下排是 `pos`，也就是數字 1 到 5 各在哪個位置，往右變小就是斷點。'
           f'紅色標籤有 {counter} 個，`counter` = {counter}。')
    for k, (a, b) in enumerate(OPS):
        u, w = x[a], x[b]
        vs = sorted({u, u + 1, w, w + 1})
        real = [v for v in vs if 2 <= v <= N]
        rest = [v for v in range(2, N + 1) if v not in vs]
        before = {v: _broken(pos, v) for v in rest}
        for v in range(2, N + 1):
            frame[v].hide()
            name[v].hide()
            sign[v].set(text='')
        for v in range(1, N + 1):
            row[v].style('plain')
            item[v].style('plain')
        calc.set(text='')
        vc.set(style='idle')
        for c in (item[u], item[w], row[u], row[w]):
            c.style('soft')
        s.phase(520)
        for v in real:
            frame[v].show()
            name[v].show()
        s.phase(620)
        old = [v for v in vs if _broken(pos, v)]
        for v in old:
            tag[v].style('bad')
            sign[v].set(text='-1', fill=C.R)
        c0, counter = counter, counter - len(old)
        vc.set(counter, 'warm')
        calc.set(text=f'{c0} - {len(old)}')
        check()
        s.step(f'第 {k + 1} 次交換位置 {a} 與 {b} 的數字 {u} 與 {w}。橙框是包含 {u} 或 {w} 的數對，其中 {"、".join(f"v = {v}" for v in old)} 是斷點，'
               f'先扣掉，標籤變成淡紅色，`counter` = {c0} - {len(old)} = {counter}。')
        # 交換兩個數字
        vc.set(style='idle')
        calc.set(text='')
        for v in real:
            sign[v].set(text='')
        ca, cb = item[u], item[w]
        xa, xb = ca.x, cb.x
        ca.move(y=2)
        s.phase(320)
        ca.move(x=xb)
        cb.move(x=xa)
        s.phase(520)
        ca.move(y=48)
        x[a], x[b] = w, u
        pos[u], pos[w] = b, a
        s.phase(320)
        row[u].text(b)
        row[w].text(a)
        for v in real:
            show(v, False)
        assert pos == _pos(x) and before == {v: _broken(pos, v) for v in rest}
        check()
        s.step(f'交換 {u} 與 {w}。`pos[{u}]` 由 {a} 變成 {b}，`pos[{w}]` 由 {b} 變成 {a}，橙框內的先後要重新判斷。橙框外的數對都不變。')
        new = [v for v in vs if _broken(pos, v)]
        for v in new:
            tag[v].style('badfill')
            sign[v].set(text='+1', fill=C.O)
        c0, counter = counter, counter + len(new)
        assert counter == sum(_broken(pos, v) for v in range(2, N + 1)) and counter + 1 == OUT[k]
        vc.set(counter, 'warm')
        calc.set(text=f'{c0} + {len(new)}')
        s.phase(520)
        out[k].text(counter + 1).style('ok')
        check()
        s.step((f'橙框內 {"、".join(f"v = {v}" for v in new)} 是斷點，加回 {len(new)} 個，' if new else '橙框內沒有斷點，不必加回，')
               + f'`counter` = {c0} + {len(new)} = {counter}。輪數是 1 + {counter}，輸出 {counter + 1}。')
    for v in range(2, N + 1):
        frame[v].hide()
        name[v].hide()
        sign[v].set(text='')
    for v in range(1, N + 1):
        row[v].style('plain')
        item[v].style('plain')
    calc.set(text='')
    vc.set(style='idle')
    s.step('三次操作的輸出依序是 2、3、4，與範例相同。每次只檢查橙框內的數對，不必重算全部。')
    return s
