from viz import *

N, K = 8, 5
V = [3]
while len(V) < N:
    V.append((7 * V[-1] + 1) % 11)
assert V == [3, 0, 1, 8, 2, 4, 7, 6]
UNIT = 15


def _bars(s, x, base, w=46, gap=14):
    """柱高加上一小段底，讓數值 0 也看得到。"""
    b = s.bars(x, base, V, unit=UNIT, w=w, gap=gap, first=0, fs=17)
    for i, v in enumerate(V):
        b[i].value(v + 0.6, v)
    return b


def drop():
    s = Scene('索引 3 的 8 與索引 4 的 2：從 i = 4 開始，仍然包含索引 3 的四個視窗 0 到 4、1 到 5、2 到 6、3 到 7 都同時包含索引 4，所以 8 不會是任何一個視窗的最小值')
    b = _bars(s, 70, 170)
    for i in range(N):
        b[i].style('idle')
    b[3].style('bad')
    b[4].style('ok')
    s.label(b.cx(3), 170 - 8.6 * UNIT - 34, '較舊的 8', fs=14, fill=C.R, fw=600)
    s.label(b.cx(4) + 6, 170 - 2.6 * UNIT - 34, '較新的 2', fs=14, fill=C.G, fw=600)
    for x, color in ((b.cx(3), C.RM), (b.cx(4), C.GM)):
        s.line(x, 198, x, 362, stroke=color, sw=2, dash='4 4')
    for k in range(N - K + 1):
        l, r = k, k + K - 1
        assert l <= 3 <= r and 4 <= r and min(V[l:r + 1]) != V[3]
        y = 206 + k * 40
        x0, x1 = b.cx(l) - 23, b.cx(r) + 23
        s.rect(x0, y, x1 - x0, 28, fill=C.VL, stroke=C.V, sw=1.6, rx=7)
        s.label(b.cx(0) - 34, y + 14, f'視窗 [{l}, {r}]', fs=14, anchor='end', fill=C.V, fw=600)
        s.circle(b.cx(3), y + 14, 6, fill=C.R, stroke=C.WHITE, sw=1.5)
        s.circle(b.cx(4), y + 14, 6, fill=C.G, stroke=C.WHITE, sw=1.5)
    return s


def run():
    s = Scene('範例 3 0 1 8 2 4 7 6、k = 5 的單調佇列：新元素把後端不小於它的候選元素彈出，最前端的元素離開視窗時移除，最前端始終是視窗最小值，四個視窗的最小值是 0、0、1、2')
    b = _bars(s, 90, 168)
    f = s.rect(b.cx(0) - 31, 4, 62, 194, fill='none', stroke=C.V, sw=2.6, rx=10, op=0)
    p = b.pointer(0, 'i').hide()
    q = s.queue(90, 262, 5, w=66, h=40, gap=8, title='dq：候選元素，寫成「值@索引」，左邊是前端', fs=17)
    va = s.var(520, 269, 'ans', 0, w=52, h=36, namew=44, style='idle')
    s.step('柱子是 8 個元素，柱頂是數值，下方是索引。下排的 `dq` 只保留之後還可能成為最小值的候選元素，目前是空的。')
    ans, mins, last = 0, [], None
    for i, v in enumerate(V):
        b.point(p, i).show()
        va.set(style='idle')
        l = max(0, i - K + 1)
        f.set(x=b.cx(max(0, i - K)) - 31, width=b.cx(i) - b.cx(max(0, i - K)) + 62).show()
        b[i].style('warm')
        s.phase(520)
        out = []
        while q.values() and V[q.values()[-1]] >= v:
            j = q.values()[-1]
            b[j].style('bad')
            q[len(q) - 1].style('bad')
            s.phase(560)
            q.pop(-1)
            b[j].style('dim')
            out.append(j)
            s.phase(300)
        q.push(i, f'{v}@{i}', 'warm')
        gone = None
        if q.values()[0] <= i - K:
            gone = q.values()[0]
            s.phase(420)
            q[0].style('bad')
            b[gone].style('bad')
            s.phase(560)
            q.pop()
            b[gone].style('dim')
        f.set(x=b.cx(l) - 31, width=b.cx(i) - b.cx(l) + 62)
        vals = [V[j] for j in q.values()]
        assert vals == sorted(set(vals)) and vals[0] == min(V[l:i + 1])
        for k, j in enumerate(q.values()[:-1]):
            q[k].style('soft')
            b[j].style('soft')
        if i >= K - 1:
            s.phase(380)
            q[0].style('ok')
            b[q.values()[0]].style('ok')
            old, m = ans, vals[0]
            ans ^= m
            mins.append(m)
            va.set(ans, 'warm')
        parts = []
        if out:
            parts.append(f'{"、".join(str(V[j]) for j in out)} 不小於 {v}，從後端彈出，再放入 {v}')
        elif len(q) > 1 or gone is not None:
            parts.append(f'後端的 {V[q.values()[-2]]} 小於 {v}，不必彈出，直接放入 {v}')
        else:
            parts.append(f'`dq` 是空的，直接放入 {v}')
        if gone is not None:
            parts.append(f'最前端的 {V[gone]}@{gone} 已在視窗之外，移除')
        cap = f'i = {i}：' + '。'.join(parts) + '。'
        if i >= K - 1:
            cap += f'最前端的 {vals[0]} 是視窗 [{l}, {i}] 的最小值，`ans` = {old} XOR {vals[0]} = {ans}。'
        elif i == 0:
            cap += '視窗還沒湊滿 5 個元素。'
        s.step(cap)
        for k, j in enumerate(q.values()):
            q[k].style('soft')
            b[j].style('soft')
    assert mins == [0, 0, 1, 2] and ans == 3
    f.hide()
    p.hide()
    va.set(ans, 'ok')
    s.step('四個視窗的最小值依序是 0、0、1、2，XOR 之後是 3，與範例的輸出相同。整個過程中，`dq` 的值由前往後始終遞增。')
    return s
