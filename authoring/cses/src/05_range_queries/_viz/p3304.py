from viz import *

H = [4, 1, 2, 2, 3]
QS = [(1, 5), (2, 5), (3, 4)]
OUT = [1, 3, 1]


def _visible(a, b):
    """直接依定義列出 [a, b] 內看得見的建築，用來核對。"""
    return [j for j in range(a, b + 1) if all(H[i - 1] < H[j - 1] for i in range(a, j))]


def _stack(a):
    """依 AC 程式由右往左處理到 a 時的堆疊，尾端是頂端。"""
    st = []
    for i in range(len(H), a - 1, -1):
        while st and H[st[-1] - 1] <= H[i - 1]:
            st.pop()
        st.append(i)
    return st


def _count(st, b):
    """st.end() - lower_bound(st.begin(), st.end(), b, greater<int>())。"""
    p = next((k for k, v in enumerate(st) if v <= b), len(st))
    return p, len(st) - p


assert [len(_visible(a, b)) for a, b in QS] == OUT
for _a in range(1, 6):
    assert _stack(_a)[::-1] == _visible(_a, 5)
    assert all(_count(_stack(_a), b)[1] == len(_visible(_a, b)) for b in range(_a, 6))


def _eye(s, x, y):
    """觀察者的眼睛。"""
    s.path(f'M{x - 15} {y} Q{x} {y - 17} {x + 15} {y} Q{x} {y + 17} {x - 15} {y} Z', fill=C.WHITE, stroke=C.INK3, sw=1.8)
    s.circle(x + 3, y, 5, fill=C.INK3, stroke=C.INK3)


def see():
    a, b = 2, 5
    s = Scene('查詢 [2, 5] 的四棟建築高度是 1、2、2、3，三條水平視線分別停在建築 2、3、5，建築 4 被一樣高的建築 3 擋住')
    U, x0, base = 52, 176, 186
    q = s.bars(x0, base, H[a - 1:b], unit=U, w=62, gap=28, first=a, fs=17)
    see_ = _visible(a, b)
    assert see_ == [2, 3, 5]
    top = 0
    _eye(s, 26, base - 1.5 * U)
    s.label(26, base - 1.5 * U + 28, '觀察者', fs=13, fill=C.INK3)
    for j in range(a, b + 1):
        h = H[j - 1]
        if j in see_:
            q[j].style('soft')
            s.rect(q[j].x, base - h * U, q[j].w, (h - top) * U, fill=C.V, stroke=C.V, sw=1.6, rx=3)
            y = base - (h + top) / 2 * U
            s.arrow(56, y, q[j].x - 3, y, stroke=C.O, sw=2.4, head=9)
            top = h
        else:
            q[j].style('dim')
    y1, y2 = base + 56, base + 100
    s.label(x0 - 16, base + 14, '建築編號', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 16, y1, '看得見的建築', fs=14, anchor='end')
    s.label(x0 - 16, y2, '查詢 [2, b] 的答案', fs=14, anchor='end')
    for u, v in zip(see_, see_[1:]):
        s.arrow(q.cx(u) + 18, y1, q.cx(v) - 20, y1, stroke=C.V, sw=2.2)
    for j in see_:
        s.cell(q.cx(j) - 16, y1 - 16, 32, 32, j, 'on', fs=16, rx=16)
    for j in range(a, b + 1):
        k = len(_visible(a, j))
        assert k == sum(v <= j for v in see_)
        s.cell(q.cx(j) - 22, y2 - 15, 44, 30, k, 'ok', fs=16)
        s.mono(q.cx(j), y2 + 27, f'b = {j}', fs=13, fill=C.MUTED)
    return s


def count():
    st, b = _stack(2), 4
    p, k = _count(st, b)
    assert st == [5, 3, 2] and (p, k) == (1, 2) and _visible(2, 4) == [2, 3]
    s = Scene('a = 2 時的 st 是 5、3、2，由前往後遞減；第一個不超過 4 的位置是索引 1，到尾端共 2 個')
    t = s.arr(190, 40, st, size=64, gap=8, h=46, first=0, name='st', fs=20)
    for i, v in enumerate(st):
        t[i].style('ok' if v <= b else 'dim')
    s.label(t.cx(0), 20, '底部', fs=14, fill=C.MUTED)
    s.label(t.cx(2), 20, '頂端', fs=14, fill=C.MUTED)
    e = t.cx(3)
    s.rect(e - 32, 40, 64, 46, fill='none', stroke=C.LINE2, sw=1.4, rx=6, dash='5 5')
    s.mono(e, 98, 3, fs=13, fill=C.MUTED)
    y = t.low + 6
    s.pointer(t.cx(p), y, '', color=C.V)
    s.label(t.cx(p) + 4, y + 22, '第一個不超過 4 的位置', fs=14, fill=C.V, fw=600, anchor='end')
    s.pointer(e, y, '', color=C.INK3)
    s.label(e + 14, y + 22, '尾端的下一格', fs=14, fill=C.INK3, fw=600)
    s.mono(t.cx(p) + 4, y + 43, 'lower_bound', fs=14, fill=C.V, anchor='end')
    s.mono(e + 14, y + 43, 'st.end()', fs=14, fill=C.INK3)
    s.label(e + 58, 63, f'個數是 {len(st)} - {p} = {k}', fs=16, fill=C.G, fw=700, anchor='start')
    return s


def run():
    n = len(H)
    s = Scene('範例的 a 由 5 處理到 1：依序彈出被擋住的建築，再回答起點是 a 的查詢，三筆答案是 1、3、1')
    b = s.bars(46, 196, H, unit=36, w=46, gap=16, fs=17)
    s.label(b.x - 12, b.base + 14, '編號', fs=13, fill=C.MUTED, anchor='end')
    ptr = b.pointer(n, 'a').hide()
    box = s.rect(b[1].x - 7, 22, b[n].x + b.w + 14 - b[1].x, 197, fill='none', stroke=C.V, sw=2.2, rx=9, dash='7 5', op=1).hide()
    boxt = s.mono(b.cx(1), 10, '', fs=15, fill=C.V, fw=700).hide()
    tray = s.tray(396, 50, 3, w=92, h=36, gap=6, vertical=True, title='堆疊 st')
    tip = s.g(tray.x - 8, tray.slot(0)[1] + 18).hide()
    tip.label(0, 0, '頂端', fs=13, fill=C.MUTED, anchor='end')
    px = 552
    s.label(px, 14, '查詢', fs=13, fill=C.MUTED, anchor='start')
    rows = [(s.cell(px, 28 + i * 42, 84, 34, f'[{l}, {r}]', 'dim', 16),
             s.mono(px + 96, 28 + i * 42 + 17, '', fs=18, fw=700, anchor='start', fill=C.G)) for i, (l, r) in enumerate(QS)]
    s.step('柱子是 5 棟建築的高度，a 由 5 往 1 處理。堆疊存放從 a 出發看得見的建築，編號小的在頂端；在堆疊內的塗成青色，被擋住的變成灰色。右側的查詢等到處理完它的起點才回答。')
    st, item, ans = [], {}, [None] * len(QS)
    order = []

    def rest():
        """上一步的標示改回一般顏色：青色在堆疊內，灰色已被擋住。"""
        box.hide()
        boxt.hide()
        for j in range(1, n + 1):
            if j in st:
                b[j].style('teal')
                item[j].style('teal')
        for i, (c, _) in enumerate(rows):
            c.style('pale' if ans[i] is not None else 'dim')

    for a in range(n, 0, -1):
        rest()
        b.point(ptr, a).show()
        b[a].style('soft')
        s.phase(420)
        popped = []
        while st and H[st[-1] - 1] <= H[a - 1]:
            j = st.pop()
            popped.append(j)
            tip.hide()
            b[j].style('bad')
            item[j].style('bad')
            s.phase(620)
            item[j].move(tray.x + 116)
            item[j].hide()
            b[j].style('dim')
            s.phase(360)
        cap = f'a = {a}：'
        if popped:
            names = '、'.join(map(str, popped))
            if a == 3:
                assert popped == [4] and H[3] == H[2]
                cap += f'頂端的建築 {names} 高度 {H[3]}，沒有比建築 {a} 的 {H[a - 1]} 高，被擋住，因此彈出並變成灰色。建築 {st[-1]} 比較高，留在堆疊。'
            else:
                assert not st
                cap += f'建築 {a} 的高度是 {H[a - 1]}，堆疊中的建築 {names} 都沒有比它高，依序彈出，堆疊變成空的。'
        elif st:
            j = st[-1]
            cap += f'頂端的建築 {j} 高度 {H[j - 1]}，比建築 {a} 的 {H[a - 1]} 高，不必彈出。'
        else:
            cap += '堆疊是空的，不必彈出。'
        st.append(a)
        x, y = tray.slot(len(st) - 1)
        item[a] = s.cell(x + 116, y, 92, 36, f'建築 {a}', 'soft', 15).hide()
        s.phase(30)
        item[a].show()
        item[a].move(x)
        tip.move(y=y + 18).show()
        assert st == _stack(a)
        cap += f'放入建築 {a}。'
        if not any(l == a for l, _ in QS):
            cap += f'沒有起點是 {a} 的查詢。'
        s.step(cap)
        for i, (l, r) in enumerate(QS):
            if l != a:
                continue
            rest()
            rows[i][0].style('on')
            box.set(x=b[l].x - 7, width=b[r].x + b.w + 14 - b[l].x)
            boxt.set(text=f'[{l}, {r}]', x=(b.cx(l) + b.cx(r)) / 2)
            s.phase(30)
            box.show()
            boxt.show()
            s.phase(520)
            p, k = _count(st, r)
            hit = st[p:][::-1]
            for j in hit:
                b[j].style('okfill')
                item[j].style('okfill')
            ans[i] = k
            order.append(i)
            rows[i][1].set(text=k)
            out = [j for j in st if j > r]
            names = '、'.join(map(str, hit))
            if out:
                assert out == [5] and k == 1
                s.step(f'回答查詢 [{l}, {r}]：從頂端往下數，編號不超過 {r} 的只有建築 {names}，答案是 {k}。建築 {out[0]} 的編號超過 {r}，不在紫色虛線框內。')
            elif k > 1:
                s.step(f'回答查詢 [{l}, {r}]：堆疊中的建築 {names}，編號都不超過 {r}，所以答案是 {k}。灰色的建築 4 被擋住，不計入。')
            else:
                s.step(f'回答查詢 [{l}, {r}]：堆疊中只有建築 {names}，答案是 {k}。其餘建築都被它擋住。')
    assert ans == OUT and order == [2, 1, 0]
    rest()
    ptr.hide()
    for c, _ in rows:
        c.style('ok')
    s.step(f'三筆查詢回答的先後是 [3, 4]、[2, 5]、[1, 5]，輸出時改回輸入的順序，得到 {"、".join(map(str, ans))}。')
    return s
