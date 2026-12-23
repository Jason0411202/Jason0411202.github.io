from viz import *

X, K = [2, 4, 3, 5, 8, 1, 2, 1], 3
ANS = [2, 2, 5, 7, 7, 1]


def slope():
    win = sorted(X[2:5])
    assert win == [3, 5, 8]
    f = lambda t: sum(abs(v - t) for v in win)
    s = Scene('視窗 3 5 8 全部改成 t 的總成本：t 往右一格時，變遠的個數減去變近的個數依序是負 3、負 1、正 1、正 3，最低點在中位數 t = 5，成本 5')
    ax = s.axis(118, 640, 190, 1, 10, name='t')
    U = 11
    pt = lambda t: (ax.at(t), ax.y - f(t) * U)
    top = 0
    seg = [(1, 3), (3, 5), (5, 8), (8, 10)]
    rows = [('變遠', 222, 'warm'), ('變近', 254, 'ok'), ('總成本變化', 290, 'idle')]
    for t in win:
        # 虛線在刻度的數字處斷開
        for y1, y2 in ((pt(t)[1] + 10, ax.y - 10), (ax.y + 28, 316)):
            s.line(ax.at(t), y1, ax.at(t), y2, stroke=C.LINE2, sw=1.4, dash='4 5')
    s.path('M' + ' L'.join(f'{num(pt(t)[0])} {num(pt(t)[1])}' for t in range(1, 11)), stroke=C.V, sw=2.6, join='round')
    for t in range(1, 11):
        x, y = pt(t)
        best = t == 5
        s.circle(x, y, 7 if best else 4, fill=C.G if best else C.V, stroke=C.WHITE, sw=1.5)
        s.mono(x, y - 17, f(t), fs=16, fw=700, fill=C.G if best else C.INK)
    assert min(range(1, 11), key=f) == 5 and f(5) == 5
    s.label(ax.at(5), pt(5)[1] - 40, '中位數', fs=15, fill=C.G, fw=700)
    s.label(ax.at(1) - 26, pt(1)[1], '總成本', fs=14, anchor='end', fill=C.MUTED)
    for t in win:
        s.circle(ax.at(t), ax.y, 8, fill=C.V, stroke=C.WHITE, sw=1.5)
    for name, y, st in rows:
        s.label(ax.at(1) - 26, y + 13, name, fs=14, anchor='end', fill=C.INK3)
    for a, b in seg:
        far = sum(v <= a for v in win)
        near = len(win) - far
        assert all(f(t + 1) - f(t) == far - near for t in range(a, b))
        for (name, y, st), v in zip(rows, (f'{far} 個', f'{near} 個', f'{far - near:+d}'.replace('-', '−'))):
            c = s.cell(ax.at(a) + 5, y, ax.at(b) - ax.at(a) - 10, 26, v, st, fs=15, rx=5)
            if name == '總成本變化':
                c.t.set(fill=C.O if far > near else C.G)
    return s


def area():
    low, high = [1, 3, 5], [6, 8]
    med = max(low)
    cost = med * len(low) - sum(low), sum(high) - med * len(high)
    assert cost == (6, 4) and sum(cost) == sum(abs(v - med) for v in low + high)
    s = Scene('low 的 1、3、5 與 high 的 6、8 畫成單位方格，med = 5：low 的缺口是 15 減 9 等於 6 格，high 超出的部分是 14 減 10 等於 4 格')
    U, w, gap, base = 24, 46, 8, 214
    for x0, vals, st, name, color in ((70, low, 'soft', 'low', C.V), (400, high, 'teal', 'high', C.T)):
        n = len(vals)
        right = x0 + n * (w + gap) - gap
        for i, v in enumerate(vals):
            x = x0 + i * (w + gap)
            for h in range(1, max(v, med) + 1):
                gapcell = min(v, med) < h
                s.rect(x, base - h * U + 1, w, U - 2, fill=C.OL if gapcell else STYLES[st][0], stroke=C.O if gapcell else color, sw=1.4, rx=3)
            s.mono(x + w / 2, base + 16, v, fs=17, fw=700)
        s.rect(x0 - 8, base - med * U, right - x0 + 16, med * U + 3, fill='none', stroke=C.G, sw=2.2, dash='7 5', rx=4)
        s.brace(x0, right, base + 32, f'{name}：{n} 個', color=color, fs=15, fw=600)
        cx = (x0 + right) / 2
        box = f'虛線框 {med} × {n} = {med * n} 格'
        if name == 'low':
            lines = [(box, C.G), (f'紫色 {" + ".join(map(str, vals))} = {sum(vals)} 格', C.V), (f'橙色 {med * n} − {sum(vals)} = {cost[0]} 格', C.O)]
        else:
            lines = [(f'整根柱子 {" + ".join(map(str, vals))} = {sum(vals)} 格', C.T), (box, C.G), (f'橙色 {sum(vals)} − {med * n} = {cost[1]} 格', C.O)]
        for k, (t, c) in enumerate(lines):
            s.label(cx, base + 78 + k * 26, t, fs=16, fill=c, fw=600)
    y = base - med * U
    s.line(46, y, 540, y, stroke=C.G, sw=3)
    s.mono(550, y, f'med = {med}', fs=17, fill=C.G, anchor='start', fw=700)
    return s


class _Pole:
    """一根柱子：數值寫在底線下方，橙色是與綠線的差距。"""

    def __init__(self, s, x, base, w, v, U):
        self.x, self.base, self.w, self.v, self.U = x, base, w, v, U
        self.r = s.rect(x, base - v * U, w, v * U, rx=3)
        self.g = s.rect(x, base - v * U, w, 0, fill=C.OL, stroke=C.O, sw=1.6, rx=3, op=1).hide()
        self.t = s.mono(x + w / 2, base, '', fs=15, fill=C.O, fw=700, op=1).hide()
        self.n = s.mono(x + w / 2, base + 15, v, fs=17, fw=700)
        self.style('dim')

    def style(self, name):
        fill, stroke, _, sw = STYLES[name]
        self.r.set(fill=fill, stroke=stroke, sw=sw)
        self.n.set(fill={'dim': C.FAINT, 'bad': C.R}.get(name, C.INK))
        return self

    def fold(self):
        self.g.hide()
        self.t.hide()

    def ready(self, med):
        """差距先縮成一條線，準備由柱頂或綠線展開。"""
        y = self.base - min(self.v, med) * self.U
        self.g.set(y=y, height=0)
        self.t.set(text=abs(self.v - med), y=self.base - (self.v + med) / 2 * self.U)

    def unfold(self, med):
        if self.v == med:
            return
        self.g.set(y=self.base - max(self.v, med) * self.U, height=abs(self.v - med) * self.U).show()
        self.t.show()


def run():
    s = Scene('範例 2 4 3 5 8 1 2 1、k = 3 的最小成本：low 的柱子離中位數的缺口加上 high 的柱子超出中位數的部分，六個視窗依序是 2 2 5 7 7 1')
    n = len(X)
    x0, w, gap, base, U = 24, 38, 10, 172, 18
    b = [_Pole(s, x0 + i * (w + gap), base, w, v, U) for i, v in enumerate(X)]
    cx = lambda i: b[i].x + w / 2
    right = b[-1].x + w
    s.line(x0 - 8, base, right + 8, base, stroke=C.LINE2, sw=2)
    for i in range(n):
        s.mono(cx(i), base + 37, i, fs=13, fill=C.MUTED)
    frame = s.rect(b[0].x - 5, 12, w + 10, base + 36, fill='none', stroke=C.V, sw=2.6, rx=9, op=0)

    def fit(l, r):
        frame.set(x=b[l].x - 5, width=b[r].x - b[l].x + w + 10).show()

    line = s.g(0, base, op=0)
    line.line(x0 - 8, 0, right + 8, 0, stroke=C.G, sw=3)
    lt = line.mono(right + 15, 0, 'med = 0', fs=15, fill=C.G, anchor='start', fw=700)
    px = 512
    vl = s.var(px, 30, 'sumLow', 0, w=46, h=34, namew=68)
    vh = s.var(px, 84, 'sumHigh', 0, w=46, h=34, namew=68, style='teal')
    vc = s.var(px, 138, 'cost', '', w=46, h=34, namew=68, style='idle')
    fl = s.mono(px + 122, 47, '', fs=15, fill=C.V, anchor='start', fw=600, op=1)
    fh = s.mono(px + 122, 101, '', fs=15, fill=C.T, anchor='start', fw=600, op=1)
    fc = s.mono(px + 122, 155, '', fs=15, fill=C.O, anchor='start', fw=600, op=1)
    OY = 232
    out = {i: s.cell(b[i].x, OY, w, 36, '', 'ghost', fs=17) for i in range(K - 1, n)}
    s.label((cx(0) + cx(1)) / 2, OY + 18, '最小成本', fs=14, fill=C.MUTED)
    s.step('柱子是範例的元素，高度就是數值，k = 3。紫色的柱子在 `low`，青色的在 `high`，綠線的高度是中位數 `med`，橙色是柱子與綠線的差距。')
    low, high, ans = [], [], []
    S = lambda side: sum(X[j] for j in side)

    def paint():
        for j in low:
            b[j].style('soft')
        for j in high:
            b[j].style('teal')
        vl.set(S(low), 'soft')
        vh.set(S(high), 'teal')

    def clear():
        """收起上一個視窗的橙色差距、綠線與算式。"""
        for p in b:
            p.fold()
        line.hide()
        for t in (fl, fh, fc):
            t.hide()
        vc.set('', 'idle')

    def cost(i):
        """畫出綠線與差距，回傳 (med, 左項, 右項)。"""
        med = X[low[-1]]
        lt.set(text=f'med = {med}')
        line.move(y=base - med * U)
        for j in low + high:
            b[j].ready(med)
        s.phase(30)
        line.show()
        s.phase(520)
        for j in low + high:
            b[j].unfold(med)
        s.phase(520)
        a, c = med * len(low) - S(low), S(high) - med * len(high)
        fl.set(text=f'{med}×{len(low)}−{S(low)}={a}').show()
        fh.set(text=f'{S(high)}−{med}×{len(high)}={c}').show()
        s.phase(420)
        win = X[i - K + 1:i + 1]
        assert a + c == sum(abs(v - med) for v in win) == min(sum(abs(v - t) for v in win) for t in range(1, 9))
        fc.set(text=f'{a}+{c}').show()
        vc.set(a + c, 'warm')
        out[i].text(a + c).style('ok')
        ans.append(a + c)
        return med, a, c

    for i, v in enumerate(X):
        detail = i == K
        if i == K or i > K:
            clear()
            s.phase(300)
        gone_prev = i - K - 1
        if gone_prev >= 0:
            b[gone_prev].style('dim')
        sl, sh = S(low), S(high)
        # 1. 插入
        to_low = not low or v <= X[low[-1]]
        side_ = low if to_low else high
        side_.insert(sum(X[j] <= v for j in side_), i)
        fit(max(0, i - K), i)
        paint()
        b[i].style('on' if to_low else 'tealfill')
        (vl if to_low else vh).set(style='on' if to_low else 'tealfill')
        if detail:
            s.step(f'i = {i}，插入：{v} 放進 `high`，`sumHigh` = {sh} + {v} = {S(high)}。')
        else:
            s.phase(520 if i >= K else 260)
        # 2. 刪除
        gone = None
        if i >= K:
            y, j = X[i - K], i - K
            from_low = y <= X[low[-1]]
            src = low if from_low else high
            assert j in src
            before = S(src)
            src.remove(j)
            paint()
            b[j].style('bad')
            fit(i - K + 1, i)
            (vl if from_low else vh).set(style='on' if from_low else 'tealfill')
            gone = (y, from_low)
            if detail:
                s.step(f'i = {i}，刪除：紅色的 {y} 從 `low` 離開，`sumLow` = {before} - {y} = {S(low)}。')
            else:
                s.phase(520)
        # 3. 平衡
        moved = None
        ml, mh = S(low), S(high)
        if len(low) > len(high) + 1:
            moved = (low.pop(), False)
            high.insert(0, moved[0])
        elif len(low) < len(high):
            moved = (high.pop(0), True)
            low.append(moved[0])
        if moved:
            paint()
            b[moved[0]].style('on' if moved[1] else 'tealfill')
            vl.set(style='on')
            vh.set(style='tealfill')
            m = X[moved[0]]
            if detail:
                s.step(f'i = {i}，平衡：{m} 由 `high` 移到 `low`，`sumHigh` = {mh} - {m} = {S(high)}，`sumLow` = {ml} + {m} = {S(low)}。')
            else:
                s.phase(520)
        assert 0 <= len(low) - len(high) <= 1
        assert not high or X[low[-1]] <= X[high[0]]
        if i < K - 1:
            continue
        paint()
        if i > K:  # 合併成一步的 i，仍以深色標出剛放入與剛換邊的元素
            for j in {i} | ({moved[0]} if moved else set()):
                b[j].style('on' if j in low else 'tealfill')
        if i == K - 1:
            lo_, hi_ = [X[j] for j in low], [X[j] for j in high]
            assert (lo_, hi_) == ([2, 3], [4])
            s.step(f'i = 0 到 2：湊滿第一個視窗 2 4 3。`low` 是 2、3，`sumLow` = 2 + 3 = {S(low)}；`high` 只有 4，`sumHigh` = {S(high)}。')
        med, a_, c_ = cost(i)
        p, q = S(low), S(high)
        if i == K - 1:
            s.step(f'綠線在 `med` = {med}。紫色柱子的缺口共 {med}×2 - {p} = {a_}，青色柱子超出 {q} - {med}×1 = {c_}，成本是 {a_} + {c_} = {a_ + c_}。')
        elif i == K:
            s.step(f'i = {i}：綠線升到 `med` = {med}。紫色的缺口是 {med}×2 - {p} = {a_}，青色超出 {q} - {med}×1 = {c_}，成本是 {a_} + {c_} = {a_ + c_}。')
        else:
            y, from_low = gone
            # 兩個總和依插入、刪除、平衡的先後寫成算式
            el, eh = [str(sl)], [str(sh)]
            (el if to_low else eh).append(f'+ {v}')
            (el if from_low else eh).append(f'- {y}')
            if moved:
                m = X[moved[0]]
                el.append(f'+ {m}' if moved[1] else f'- {m}')
                eh.append(f'- {m}' if moved[1] else f'+ {m}')
            show = lambda name, e, val: f'`{name}` = {" ".join(e)} = {val}' if len(e) > 1 else f'`{name}` 仍是 {val}'
            for e, val in ((el, p), (eh, q)):
                assert eval(' '.join(e)) == val
            old = sorted(X[i - K:i])[1]
            move = '綠線仍在' if med == old else '綠線升到' if med > old else '綠線降到'
            shift = f'，{m} 移到 `{"low" if moved[1] else "high"}`' if moved else ''
            s.step(f'i = {i}：加入 {v}，移除紅色的 {y}{shift}。{show("sumLow", el, p)}，{show("sumHigh", eh, q)}。{move} {med}，成本是 {a_} + {c_} = {a_ + c_}。')
        vc.set(style='idle')
    assert ans == ANS
    clear()
    frame.hide()
    for p in b:
        p.style('dim')
    vl.hide()
    vh.hide()
    vc.hide()
    for c in out.values():
        c.style('okfill')
    s.step('六個視窗的最小成本依序是 2 2 5 7 7 1，與範例的輸出相同。')
    return s
