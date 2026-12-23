from viz import *

X, K = [2, 4, 3, 5, 8, 1, 2, 1], 3
ANS = [3, 4, 5, 5, 2, 1]


def split():
    s = Scene('視窗排序後切成 low 與 high 兩半：k = 3 的視窗 4 3 5 切成 3 4 與 5，k = 4 的視窗 2 4 3 5 切成 2 3 與 4 5，中位數都是 low 的最大值')
    w, gap = 50, 8
    for x0, k, l in ((16, 3, 1), (366, 4, 0)):
        win = X[l:l + k]
        srt, half = sorted(win), (k + 1) // 2
        assert half == 2 and srt[half - 1] == sorted(win)[(k - 1) // 2]
        wide = k * (w + gap) - gap
        s.mono(x0, 10, f'k = {k}', fs=16, anchor='start', fw=700)
        s.label(x0 + 62, 10, '的視窗', fs=14, anchor='start', fill=C.MUTED)
        for i, v in enumerate(win):
            s.cell(x0 + 14 + i * (w + gap), 34, w, w, v, 'idle', fs=20)
        s.rect(x0 + 9, 29, wide + 10, w + 10, fill='none', stroke=C.V, sw=2.6, rx=9)
        s.arrow(x0 + 14 + wide / 2, 96, x0 + 14 + wide / 2, 124, stroke=C.INK3, sw=2)
        s.label(x0 + 14 + wide / 2 + 12, 109, '由小到大排好', fs=14, anchor='start', fill=C.INK3)
        cut = 48  # 兩半之間的距離
        px = lambda r: x0 + r * (w + gap) + (cut - gap if r >= half else 0)
        for r, v in enumerate(srt):
            s.cell(px(r), 140, w, w, v, 'okfill' if r == half - 1 else 'soft' if r < half else 'teal', fs=20)
        c = px(half) - cut / 2
        s.line(c, 130, c, 238, stroke=C.INK3, sw=1.8, dash='6 5')
        s.brace(px(0), px(half - 1) + w, 198, f'low：{half} 個', color=C.V, fs=14, fw=600)
        s.brace(px(half), px(k - 1) + w, 198, f'high：{k - half} 個', color=C.T, fs=14, fw=600)
        s.label(x0, 262, f'中位數是第 {half} 小的 {srt[half - 1]}', fs=15, anchor='start', fill=C.G, fw=600)
    return s


def side():
    low, high = [2, 3, 5], [5, 7]
    M = max(low)
    assert max(low) <= min(high) and len(low) - len(high) == 1
    s = Scene('把 low 的 2、3、5 與 high 的 5、7 畫在同一條數線上：5 的左側只有 low 的元素，右側只有 high 的元素，5 本身在 low 裡一定找得到')
    ax = s.axis(130, 640, 196, 1, 8)
    X0, X1 = ax.at(0.62), ax.at(8.38)
    s.rect(X0, 34, ax.at(M) - X0, 162, fill=C.VL, stroke='none', sw=0)
    s.rect(ax.at(M), 34, X1 - ax.at(M), 162, fill=C.TL, stroke='none', sw=0)
    s.line(ax.at(M), 26, ax.at(M), 192, stroke=C.V, sw=2.4)
    s.label(ax.at(M), 12, f'low 的最大值 {M}', fs=15, fill=C.V, fw=700)
    for name, vals, y, st in (('low', low, 48, 'soft'), ('high', high, 118, 'teal')):
        s.mono(X0 - 14, y + 24, name, fs=16, anchor='end', fill=C.V if name == 'low' else C.T, fw=700)
        for v in vals:
            s.cell(ax.at(v) - 24, y, 48, 48, v, 'on' if (name, v) == ('low', M) else st, fs=20)
    s.label((X0 + ax.at(M)) / 2, 236, f'y 不大於 {M}：從 low 刪除', fs=15, fill=C.V, fw=600)
    s.label((X1 + ax.at(M)) / 2, 236, f'y 大於 {M}：從 high 刪除', fs=15, fill=C.T, fw=600)
    return s


def balance():
    s = Scene('插入與刪除之後，low 比 high 多的個數介於負 2 到 3；負 2、負 1 移動一個元素到 low，2、3 移動一個元素到 high，差都改變 2，剛好回到 0 或 1')
    lo, hi = -2, 3
    w, gap, x0, y = 64, 34, 150, 96
    cx = lambda d: x0 + (d - lo) * (w + gap) + w / 2
    for d in range(lo, hi + 1):
        s.cell(cx(d) - w / 2, y, w, 46, str(d).replace('-', '−'), 'okfill' if d in (0, 1) else 'bad', fs=20)
    s.label(x0 - 18, y + 23, 'low 比 high 多', fs=14, anchor='end', fill=C.INK3)
    for a, color, up in ((-2, C.V, True), (-1, C.V, True), (3, C.T, False), (2, C.T, False)):
        b = a + 2 if a < 0 else a - 2
        assert b in (0, 1)
        y0, k = (y - 6, -1) if up else (y + 52, 1)
        dx = 8 if a < b else -8
        xa, xb = cx(a), cx(b) - dx * (1 if abs(a) == 2 or a == 3 else 1)
        s.path(f'M{xa} {y0} C{xa} {y0 + 46 * k} {xb} {y0 + 46 * k} {xb} {y0 + 2 * k}', stroke=color, sw=2.2)
        s.path(f'M{xb - 5} {y0 + 9 * k} L{xb} {y0 + 1 * k} L{xb + 5} {y0 + 9 * k}', stroke=color, sw=2.2, cap='round', join='round')
    s.label((cx(-2) + cx(1)) / 2, 30, 'high 的最小值移到 low，差加 2', fs=15, fill=C.V, fw=600)
    s.label((cx(0) + cx(3)) / 2, 210, 'low 的最大值移到 high，差減 2', fs=15, fill=C.T, fw=600)
    return s


def run():
    s = Scene('範例 2 4 3 5 8 1 2 1、k = 3：每一步把新元素放進 low 或 high、刪除離開的元素、再視需要移動交界的一個元素，六個視窗的中位數是 3 4 5 5 2 1')
    n = len(X)
    a = s.arr(92, 26, X, size=54, gap=10, first=0, name='x', style='dim', fs=22)
    f = a.frame(0, 0).hide()
    p = a.pointer(0, 'i').hide()
    W, H, G, CAP, TY = 54, 48, 8, 3, 176
    tl = s.tray(92, TY, CAP, w=W, h=H, gap=G)
    th = s.tray(92 + tl.width + 36, TY, CAP, w=W, h=H, gap=G)
    mid = 92 + tl.width + 18
    s.line(mid, TY - 26, mid, TY + tl.height + 26, stroke=C.INK3, sw=1.8, dash='6 5')
    s.label(tl.x + tl.width, TY - 14, 'low：較小的一半', fs=14, fill=C.V, anchor='end', fw=600)
    s.label(th.x, TY - 14, 'high：較大的一半', fs=14, fill=C.T, anchor='start', fw=600)
    AY = TY + tl.height + 14
    cross = {'low': s.arrow(mid + 44, AY, mid - 44, AY, stroke=C.O, sw=2.4).hide(),
             'high': s.arrow(mid - 44, AY, mid + 44, AY, stroke=C.O, sw=2.4).hide()}
    OY = 282
    out = {i: s.cell(a[i].x, OY, 54, 40, '', 'ghost', fs=19) for i in range(K - 1, n)}
    s.label(80, OY + 20, '中位數', fs=14, fill=C.MUTED, anchor='end')
    s.step('上排是範例的元素，k = 3。下方兩個容器都由小到大排列：紫色的 `low` 放較小的一半，青色的 `high` 放較大的一半。虛線左邊緊鄰的那一格就是中位數。')
    low, high, item, ans = [], [], {}, []
    val = lambda j: X[j]

    def place():
        """依目前的內容排好位置：low 靠右、high 靠左，都貼著虛線。"""
        for r, j in enumerate(low):
            item[j].move(*tl.slot(CAP - len(low) + r))
        for r, j in enumerate(high):
            item[j].move(*th.slot(r))

    def paint(skip=()):
        for j in low:
            if j not in skip:
                item[j].style('soft')
                a[j].style('soft')
        for j in high:
            if j not in skip:
                item[j].style('teal')
                a[j].style('teal')

    for i, v in enumerate(X):
        # 上一步的標示還原
        if i > K:
            a[i - K - 1].style('dim')
        for w_ in cross.values():
            w_.hide()
        paint()
        a.point(p, i).show()
        a[i].style('warm')
        a.fit(f, max(0, i - K), i)
        c = s.cell(a[i].x, a.y + (a.h - H) / 2, W, H, v, 'warm', fs=20).hide()
        s.phase(420)
        c.show()
        s.phase(30)
        # 1. 插入：與 low 的最大值比較
        to_low = not low or v <= val(low[-1])
        old = low[-1] if low else None
        if old is not None:
            item[old].style('on')
            s.phase(560)
        side_ = low if to_low else high
        k = sum(val(j) <= v for j in side_)
        side_.insert(k, i)
        item[i] = c
        place()
        s.phase(620)
        if old is not None:
            item[old].style('soft')
        split_ = i == K
        if split_:
            s.step(f'i = {i}，插入：橙色的 {v} 大於 `low` 的最大值 {val(old)}，放進 `high`。紫框內暫時有 4 個元素。')
        # 2. 刪除離開的元素
        gone = None
        if i >= K:
            y = X[i - K]
            top = val(low[-1])
            a[i - K].style('bad')
            j = i - K
            src = low if y <= top else high
            assert j in src  # 範例中要刪除的那一格就是離開的元素
            item[j].style('bad')
            s.phase(620)
            src.remove(j)
            item[j].hide()
            a.fit(f, i - K + 1, i)
            place()
            gone = (y, 'low' if src is low else 'high', top)
            if split_:
                s.step(f'i = {i}，刪除：離開的是紅色的 `x[{j}]` = {y}，它不大於 `low` 的最大值 {top}，從 `low` 刪除。')
            else:
                s.phase(420)
        # 3. 平衡
        moved = None
        nl, nh = len(low), len(high)
        if len(low) > len(high) + 1:
            moved = (low[-1], 'high')
        elif len(low) < len(high):
            moved = (high[0], 'low')
        if moved:
            j, to = moved
            item[j].style('on' if to == 'high' else 'tealfill')
            s.phase(520)
            cross[to].show()
            if to == 'high':
                high.insert(0, low.pop())
            else:
                low.append(high.pop(0))
            place()
            s.phase(520)
            item[j].style('soft' if to == 'low' else 'teal')
            a[j].style('soft' if to == 'low' else 'teal')
        if not (moved and moved[0] == i):
            item[i].style('warm')
        a[i].style('warm')
        assert all(val(p_) <= val(q_) for p_ in low for q_ in high) and 0 <= len(low) - len(high) <= 1
        assert [val(j) for j in low] == sorted(val(j) for j in low) and [val(j) for j in high] == sorted(val(j) for j in high)
        if split_:
            s.step(f'i = {i}，平衡：`low` 剩 {nl} 個、`high` 有 {nh} 個。把 `high` 的最小值 {val(moved[0])} 移過虛線，兩邊變成 2 個與 1 個。')
            for w_ in cross.values():  # 越過虛線的動作在上一步已經完成
                w_.hide()
        # 4. 輸出
        if i >= K - 1:
            m = val(low[-1])
            assert m == sorted(X[i - K + 1:i + 1])[(K + 1) // 2 - 1]
            s.phase(300)
            item[low[-1]].style('okfill')
            out[i].text(m).style('ok')
            ans.append(m)
        cap = {
            0: f'i = 0：`low` 是空的，第一個元素 2 直接放進 `low`。視窗還沒湊滿 3 個元素，不輸出。',
            1: f'i = 1：4 大於 `low` 的最大值 2，放進 `high`。兩邊各 1 個，不必移動。',
            2: f'i = 2：3 大於 2，放進 `high`。`high` 比 `low` 多，把 `high` 的最小值 3 移到 `low`。視窗湊滿了，輸出綠色的 3。',
            3: f'i = 3，輸出：虛線左邊緊鄰的是 4，它就是視窗 4 3 5 的中位數。',
            4: f'i = 4：8 大於 4，放進 `high`。離開的 4 等於 `low` 的最大值，從 `low` 刪除。`low` 比 `high` 少，把 5 移到 `low`，輸出 5。',
            5: f'i = 5：1 不大於 5，放進 `low`。離開的 3 也不大於 5，從 `low` 刪除。兩邊是 2 個與 1 個，不必移動，輸出 5。',
            6: f'i = 6：2 不大於 5，放進 `low`。離開的 5 等於 `low` 的最大值，從 `low` 刪除。兩邊是 2 個與 1 個，輸出 2。',
            7: f'i = 7：1 不大於 2，放進 `low`。離開的 8 大於 2，從 `high` 刪除。`low` 有 3 個、`high` 沒有，把 2 移到 `high`，輸出 1。',
        }[i]
        s.step(cap)
        if i >= K - 1:
            item[low[-1]].style('soft')
            out[i].style('ok')
    assert ans == ANS
    p.hide()
    f.hide()
    for w_ in cross.values():
        w_.hide()
    paint()
    a.style(0, n - 1, 'dim')
    for i in out:
        out[i].style('okfill')
    s.step('六個視窗的中位數依序是 3 4 5 5 2 1，與範例的輸出相同。每一步最多只有一個元素越過虛線。')
    return s
