from viz import *

X, K = [1, 2, 3, 2, 5, 2, 4, 4], 3
N = len(X)
ANS = [1, 2, 2, 2, 2, 4]
VALS = sorted(set(X))
assert VALS == [1, 2, 3, 4, 5]


def _life():
    """執行一次計數，回傳每筆紀錄 (值, 次數, 放入的 i, 次數維持不變的最後一個 i)。"""
    cnt, recs, cur = {v: 0 for v in VALS}, [], {}
    for i, v in enumerate(X):
        for u, d in [(v, 1)] + ([(X[i - K], -1)] if i >= K else []):
            if u in cur:
                recs[cur.pop(u)][3] = i - 1
            cnt[u] += d
            if cnt[u] > 0:
                cur[u] = len(recs)
                recs.append([u, cnt[u], i, N - 1])
    return recs


def order():
    s = Scene('範例前兩個視窗中每個值的紀錄：視窗 1 2 3 的次數都是 1，比較 second，負 1 最大，值 1 排在最前面；視窗 2 3 2 比較 first，次數 2 較大，值 2 排在最前面')
    for q, (win, key, note) in enumerate([([1, 2, 3], 1, 'first 都是 1，改比 second：-1 最大'), ([2, 3, 2], 0, '比較 first：2 較大')]):
        x = 20 + q * 356
        s.label(x + 64, 18, '視窗', fs=15, anchor='end', fw=600)
        for j, v in enumerate(win):
            s.cell(x + 76 + j * 42, 0, 36, 36, v, 'pale', fs=18)
        recs = sorted({(win.count(v), -v) for v in win}, reverse=True)
        assert -recs[0][1] == ANS[q] and len({r[key] for r in recs}) == len(recs)
        s.mono(x + 98, 62, 'first', fs=15, fill=C.MUTED)
        s.mono(x + 164, 62, 'second', fs=15, fill=C.MUTED)
        s.label(x + 98, 82, '次數', fs=14, fill=C.MUTED)
        s.label(x + 164, 82, '-值', fs=14, fill=C.MUTED)
        for r, rec in enumerate(recs):
            y = 106 + r * 52
            for c in range(2):
                s.cell(x + 69 + c * 66, y, 58, 38, rec[c], 'warm' if c == key else 'plain', fs=18)
            s.label(x + 212, y + 19, f'值 {-rec[1]}', fs=16, anchor='start', fw=700, fill=C.G if r == 0 else C.MUTED)
            if r == 0:
                s.rect(x + 62, y - 6, 138, 50, fill='none', stroke=C.G, sw=2.6, rx=9)
                s.label(x + 54, y + 19, '堆頂', fs=14, anchor='end', fw=700, fill=C.G)
        s.label(x + 20, 276, note, fs=15, anchor='start', fw=600, fill=C.O)
    s.line(352, 0, 352, 284, stroke=C.LINE, dash='4 5')
    return s


def life():
    s = Scene('範例的 10 筆紀錄各自維持有效的期間：橫條從放入的那一步開始，到這個值的次數改變之前為止。i = 4 的直行穿過值 2、3、5 各一條，正好是視窗 3 2 5 的內容')
    recs = _life()
    assert len(recs) == 10
    x0, w, T = 104, 68, 4
    col = lambda i: x0 + i * w
    top, rh = 116, 42
    win = X[T - K + 1:T + 1]
    s.rect(col(T) + 1, 0, w - 2, top + 5 * rh + 6, fill=C.GL, stroke=C.G, sw=1.8, rx=9, op=0.55)
    s.mono(x0 - 14, 16, 'i', fs=15, anchor='end', fill=C.MUTED)
    s.label(x0 - 14, 46, '加入', fs=15, anchor='end', fw=600, fill=C.O)
    s.label(x0 - 14, 76, '移除', fs=15, anchor='end', fw=600, fill=C.R)
    for i in range(N):
        s.mono(col(i) + w / 2, 16, i, fs=15, fill=C.G if i == T else C.MUTED, fw=700 if i == T else 500)
        s.mono(col(i) + w / 2, 46, X[i], fs=17, fw=700, fill=C.O)
        if i >= K:
            s.mono(col(i) + w / 2, 76, X[i - K], fs=17, fw=700, fill=C.R)
    s.line(x0 - 64, 98, col(N), 98, stroke=C.LINE2, sw=1.6)
    hit = []
    for r, v in enumerate(VALS):
        y = top + r * rh
        s.label(x0 - 14, y + 16, f'值 {v}', fs=16, anchor='end', fw=700)
        if r:
            s.line(x0 - 64, y - 5, col(N), y - 5, stroke=C.LINE, sw=1)
        for u, c, a, b in recs:
            if u == v:
                on = a <= T <= b
                if on:
                    hit.append((u, c))
                s.cell(col(a) + 5, y, (b - a + 1) * w - 10, 32, f'{c} 次', 'ok' if on else 'pale', fs=15)
    assert sorted(hit) == sorted({(v, win.count(v)) for v in win}) and min(hit, key=lambda t: (-t[1], t[0]))[0] == ANS[T - K + 1]
    # 每一直行都恰好是視窗內每個值各一條
    for i in range(N):
        w_ = X[max(0, i - K + 1):i + 1]
        assert sorted((u, c) for u, c, a, b in recs if a <= i <= b) == sorted({(v, w_.count(v)) for v in w_})
    s.label(col(T) + w / 2, top + 5 * rh + 24, '視窗 3 2 5', fs=15, fw=700, fill=C.G)
    return s


OLD = (C.PAPER3, C.LINE2, C.MUTED, 1.2)  # 過期的紀錄


class _Rec:
    """priority_queue 的一筆紀錄：上行是次數，下行是值。"""

    def __init__(self, s, x, y, c, v, style='warm'):
        self.c, self.v = c, v
        self.cell = s.cell(x, y, 60, 48, '', style)
        self.t1 = self.cell.g.label(30, 16, f'{c} 次', fs=16, fw=700)
        self.t2 = self.cell.g.label(30, 35, f'值 {v}', fs=15, fw=500)
        self.style(style)

    def style(self, name):
        if name == 'old':
            self.cell.r.set(fill=OLD[0], stroke=OLD[1], sw=OLD[3])
        else:
            self.cell.style(name)
        for t in (self.t1, self.t2):
            t.set(fill=OLD[2] if name == 'old' else STYLES[name][2])
        return self


def run():
    s = Scene('範例 1 2 3 2 5 2 4 4、k = 3 的眾數：次數改變就把新紀錄放進 priority_queue，查詢時丟掉與目前次數不符的堆頂，第一筆相符的紀錄就是眾數，答案依序是 1 2 2 2 2 4')
    a = s.arr(76, 36, X, size=50, gap=8, first=0, name='x', style='dim', fs=21)
    p = a.pointer(0, 'i', up=False, dy=2).hide()
    f = a.frame(0, 0).hide()
    out = s.arr(76, 118, [''] * N, size=50, gap=8, h=34, first=0, style='ghost', fs=18, index=False)
    s.label(64, 135, '輸出', fs=14, anchor='end', fill=C.MUTED)
    for i in range(K - 1):
        out[i].hide()
    # 每個值在視窗內的次數
    base, U, W = 258, 30, 54
    sx = {v: 96 + r * 86 for r, v in enumerate(VALS)}
    s.line(82, base, sx[5] + W + 14, base, stroke=C.LINE2, sw=2)
    s.mono(74, base - 14, 'counter', fs=14, anchor='end', fill=C.MUTED)
    blk = {v: [s.rect(sx[v], base - (u + 1) * U + 2, W, U - 4, fill=C.VL, stroke=C.VM, sw=1.6, rx=4, op=0) for u in range(K)] for v in VALS}
    num_ = {v: s.mono(sx[v] + W / 2, base - 13, 0, fs=17, fw=700, fill=C.FAINT) for v in VALS}
    name = {v: s.label(sx[v] + W / 2, base + 18, f'值 {v}', fs=16, fw=700, fill=C.FAINT) for v in VALS}
    # priority_queue 與丟掉的紀錄
    tray = s.tray(60, 328, 7, w=60, h=48, gap=6)
    s.mono(60, 312, 'priority_queue', fs=15, anchor='start', fw=600, fill=C.INK3)
    s.label(196, 312, '最左邊是堆頂', fs=14, anchor='start', fill=C.MUTED)
    s.legend(370, 312, [('soft', '有效'), ('black', '過期')], fs=14)
    s.label(52, 428, '丟掉', fs=14, anchor='end', fill=C.MUTED)
    cnt = {v: 0 for v in VALS}
    pq, dropped, res = [], [], []

    def draw(v, kind=''):
        """重畫值 v 的那一疊。kind：new 剛加入、out 即將移除、gone 剛移除、bad／ok 是比對堆頂的結果。"""
        c = cnt[v]
        for u, r in enumerate(blk[v]):
            fill, stroke = C.VL, C.VM
            if kind == 'new' and u == c - 1:
                fill, stroke = C.OL, C.O
            if kind == 'out' and u == 0:
                fill, stroke = C.RL, C.R
            if kind == 'ok':
                fill, stroke = C.GL, C.G
            r.set(fill=fill, stroke=stroke, opacity=1 if u < c else 0)
        color = {'new': C.O, 'out': C.R, 'gone': C.R, 'bad': C.R, 'ok': C.G}.get(kind, C.INK if c else C.FAINT)
        t = {'new': f'{c - 1}→{c}', 'gone': f'{c + 1}→{c}'}.get(kind, c)
        num_[v].set(text=t, y=base - c * U - 13, fill=color)
        name[v].set(fill={'bad': C.R, 'ok': C.G}.get(kind, C.V if c else C.FAINT))

    def valid(r):
        return r.c == cnt[r.v]

    def place():
        for k, r in enumerate(pq):
            r.cell.move(*tray.slot(k))

    def push(v):
        """放入 {次數, 值}：從那一疊的位置飛進 priority_queue。"""
        r = _Rec(s, sx[v] - 3, base - 40, cnt[v], v)
        r.cell.hide()
        s.phase(30)
        r.cell.show()
        s.phase(260)
        k = sum((-q.c, q.v) <= (-r.c, r.v) for q in pq)
        pq.insert(k, r)
        place()
        return r

    def refresh(new=()):
        for r in pq:
            r.style('warm' if r in new else 'soft' if valid(r) else 'old')

    def drop():
        """丟掉過期的堆頂，移到下方並寫出目前的次數。"""
        r = pq.pop(0)
        assert not valid(r)
        r.style('bad')
        draw(r.v, 'bad')
        s.phase(700)
        x = 67 + len(dropped) * 200
        r.cell.move(x, 404)
        t = s.label(x + 70, 428, f'目前 {cnt[r.v]} 次，不符', fs=14, anchor='start', fw=600, fill=C.R, op=0)
        s.phase(320)
        t.show()
        place()
        dropped.append((r, t))
        return r

    def answer(i):
        r = pq[0]
        assert valid(r)
        s.phase(520)
        r.style('ok')
        draw(r.v, 'ok')
        out[i].text(r.v).style('ok')
        res.append(r.v)

    s.step('上排是範例的元素，之後以紫框標出視窗。中間每一疊是一種值，方塊的個數就是 `counter`。最下面存放紀錄，次數多的在左邊，次數相同時值小的在左邊。')
    for i, v in enumerate(X):
        if i:
            for r, t in dropped:
                r.cell.hide()
                t.hide()
            dropped.clear()
            for u in VALS:
                draw(u)
            refresh()
            a[i - 1].style('soft')
            if i > K:
                a[i - 1 - K].style('dim')
            if i >= K:
                out[i - 1].style('pale')
            s.phase(260)
        a.point(p, i).show()
        a[i].style('warm')
        a.fit(f, max(0, i - K), i)
        cnt[v] += 1
        draw(v, 'new')
        new = [push(v)]
        refresh(new)
        if i >= K:
            s.phase(620)
            y = X[i - K]
            assert y != v
            a[i - K].style('bad')
            draw(y, 'out')
            s.phase(560)
            cnt[y] -= 1
            draw(y, 'gone')
            a.fit(f, i - K + 1, i)
            if cnt[y]:
                new.append(push(y))
            refresh(new)
        win = X[max(0, i - K + 1):i + 1]
        assert all(cnt[u] == win.count(u) for u in VALS)
        assert [(-r.c, r.v) for r in pq] == sorted((-r.c, r.v) for r in pq) and len(pq) <= 7
        assert {(r.c, r.v) for r in pq if valid(r)} == {(win.count(u), u) for u in win}  # 有效紀錄恰好是視窗內每個值
        rec = lambda c, u: f'「{c} 次、值 {u}」'
        if i < K - 1:
            if i == 0:
                s.step(f'i = 0：加入 1，次數由 0 變成 1，放入橙色的紀錄{rec(1, 1)}。視窗還沒湊滿 3 個元素，不必查詢。')
            else:
                assert pq[0].v == 1
                s.step(f'i = 1：加入 2，次數由 0 變成 1，放入{rec(1, 2)}。兩筆的次數都是 1，值 1 較小，仍然是堆頂。')
            continue
        need = 0  # 要丟掉幾筆
        while not valid(pq[need]):
            need += 1
        if need == 0:
            answer(i)
            if i == K - 1:
                s.step(f'i = 2：加入 3，放入{rec(1, 3)}。視窗湊滿 3 個元素，堆頂{rec(1, 1)}與目前的次數相符，眾數是 1。')
            else:
                s.step(f'i = {i}：加入 {v}，次數變成 {cnt[v]}，放入{rec(cnt[v], v)}。移除 {y}，次數變成 0，不放入紀錄。堆頂相符，眾數是 {pq[0].v}。')
            continue
        s.step(f'i = {i}：加入 {v}、移除 {y}，兩個值的次數都變成 1，各放入一筆紀錄。{rec(2, y)}因此過期，先前的{rec(1, y)}則再度有效。')
        if i == 4:
            r = drop()
            refresh()
            s.step(f'開始查詢。堆頂是{rec(r.c, r.v)}，但是值 {r.v} 目前只有 {cnt[r.v]} 次，這筆紀錄已經過期，丟掉。')
            draw(r.v)
            r = drop()
            s.step(f'新的堆頂是{rec(r.c, r.v)}，但是值 {r.v} 已經離開視窗，目前是 {cnt[r.v]} 次，同樣丟掉。')
            draw(r.v)
            answer(i)
            s.step(f'新的堆頂是{rec(pq[0].c, pq[0].v)}，與目前的次數相符，眾數是 {pq[0].v}。')
        else:
            r = drop()
            draw(r.v)
            refresh()
            answer(i)
            s.step(f'開始查詢。堆頂{rec(r.c, r.v)}與目前的次數不符，丟掉。下一筆{rec(pq[0].c, pq[0].v)}相符，眾數是 {pq[0].v}。')
    assert res == ANS
    p.hide()
    f.hide()
    for c in a:
        c.style('dim')
    for u in VALS:
        draw(u)
    refresh()
    for i in range(K - 1, N):
        out[i].style('ok')
    s.step('六個視窗的眾數依序是 1、2、2、2、2、4，與範例的輸出相同。沒有成為堆頂的過期紀錄一直留著，不影響答案。')
    return s
