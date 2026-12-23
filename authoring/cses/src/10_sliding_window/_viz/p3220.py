from viz import *

N, K = 8, 5
X, MUL, ADD, MOD = 3, 7, 1, 11


def _gen():
    v = [X]
    while len(v) < N:
        v.append((MUL * v[-1] + ADD) % MOD)
    return v


V = _gen()
assert V == [3, 0, 1, 8, 2, 4, 7, 6]


def gen():
    s = Scene('產生器的運作方式：第一個元素是 x = 3，之後每個元素都由前一個元素乘以 7 再加 1，除以 11 取餘數得到')
    a = s.arr(40, 96, V, size=54, gap=26, first=0, style='pale', fs=22)
    a[0].style('soft')
    s.label(a.cx(0), 72, 'x = 3', fs=15, fill=C.V, fw=600)
    for i in range(1, N):
        t = MUL * V[i - 1] + ADD
        assert t % MOD == V[i]
        s.arrow(a[i - 1].x + 57, a[i].cy, a[i].x - 4, a[i].cy, stroke=C.O, sw=2)
        y = 40 if i % 2 else 66
        s.mono((a.cx(i - 1) + a.cx(i)) / 2, y, f'{MUL}·{V[i - 1]}+{ADD}={t}', fs=14, fill=C.O, fw=600)
        s.line((a.cx(i - 1) + a.cx(i)) / 2, y + 10, (a.cx(i - 1) + a.cx(i)) / 2, a[i].cy - 9, stroke=C.OM, sw=1.2, dash='3 3')
    s.label(a.cx(3) + 40, 200, '橙色的算式除以 11 取餘數，就是箭頭右邊的元素', fs=15, fill=C.INK3)
    return s


def shift():
    s = Scene('相鄰兩個視窗：上排的視窗是 3 0 1 8 2，下排右移一格是 0 1 8 2 4，中間的 0 1 8 2 完全相同，總和只差離開的 3 與加入的 4')
    same = sum(V[1:5])
    for k, y in enumerate((40, 168)):
        a = s.arr(30, y, V, size=50, gap=8, first=0, style='dim')
        a.style(1, 4, 'pale')
        a.frame(k, k + K - 1)
        if k == 0:
            a[0].style('bad')
            s.label(a.cx(0), y - 18, '離開', fs=14, fill=C.R, fw=600)
            top = a
        else:
            a[5].style('warm')
            s.label(a.cx(5), y - 18, '加入', fs=14, fill=C.O, fw=600)
        x = 520
        total = sum(V[k:k + K])
        s.label(x, y + 8, '視窗總和', fs=13, fill=C.MUTED, anchor='start')
        s.mono(x, y + 36, f'{V[0]} + {same} = {total}' if k == 0 else f'{same} + {V[5]} = {total}', fs=19, anchor='start', fw=700)
    a0, a1 = top.cx(1) - 25, top.cx(4) + 25
    for x in (a0, a1):
        s.line(x, 118, x, 160, stroke=C.VM, sw=1.4, dash='4 4')
    s.label((a0 + a1) / 2, 139, f'共用的 4 個元素，加起來都是 {same}', fs=14, fill=C.V, fw=600)
    assert sum(V[1:6]) == sum(V[:5]) - V[0] + V[5] == 15
    return s


def run():
    s = Scene('範例 3 0 1 8 2 4 7 6、k = 5 的滑動視窗：每一步先加入右邊的新元素，再減去左邊離開的元素，四個視窗總和 14、15、22、27 依序 XOR 得到 12')
    a = s.arr(60, 54, V, size=54, gap=10, first=0, name='v', style='dim', fs=22)
    p = a.pointer(0, 'i').hide()
    f = a.frame(0, 0).hide()
    vs = s.var(60, 192, 'sum', 0, w=64, h=38, namew=50)
    va = s.var(220, 192, 'ans', 0, w=64, h=38, namew=50, style='idle')
    s.label(392, 180, '每個視窗的總和', fs=13, fill=C.MUTED, anchor='start')
    t = s.cells(392, 192, [''] * (N - K + 1), size=46, gap=8, style='ghost', h=38, fs=18)
    s.step('上排是產生出來的 8 個元素，格子下方是索引。紫框是目前的視窗，最多包含 5 個元素，`sum` 是框內元素的總和。')
    tot = ans = 0
    for i, v in enumerate(V):
        a.point(p, i).show()
        a[i].style('warm')
        old = tot
        tot += v
        vs.set(tot, 'warm')
        a.fit(f, max(0, i - K), i)
        if i >= K:
            s.phase(620)
            a[i - K].style('bad')
            tot -= V[i - K]
            s.phase(520)
            vs.set(tot, 'warm')
            a.fit(f, i - K + 1, i)
        assert tot == sum(V[max(0, i - K + 1):i + 1])
        if i:
            a[i - 1].style('soft')
        if i == 0:
            s.step('i = 0：加入 `v[0]` = 3，`sum` 變成 3。視窗只有 1 個元素，還沒湊滿 5 個。')
        elif i < K - 2:
            s.phase(480)
        elif i == K - 2:
            s.step('i = 1 到 3：依序加入 0、1、8，`sum` 變成 12。視窗還沒湊滿 5 個，只加入、不減去，也還不能計入答案。')
        if i < K - 1:
            continue
        w = i - K + 1
        s.phase(420)
        vs.set(tot, 'soft')
        t[w].text(tot).style('soft')
        o2 = ans
        ans ^= tot
        s.phase(420)
        va.set(ans, 'warm')
        if i == K - 1:
            cap = f'i = {i}：加入 {v}，視窗第一次湊滿 5 個元素，`sum` = {tot}。把 {tot} XOR 進 `ans`，得到 {ans}。'
        else:
            cap = f'i = {i}：加入橙色的 {v}，減去紅色的 `v[{i - K}]` = {V[i - K]}，`sum` = {old} + {v} - {V[i - K]} = {tot}。`ans` = {o2} XOR {tot} = {ans}。'
        s.step(cap)
        a[i].style('soft')
        t[w].style('pale')
        va.set(style='idle')
        if i >= K:
            a[i - K].style('dim')
    assert ans == 12
    p.hide()
    f.hide()
    for c in a:
        c.style('dim')
    for c in t:
        c.style('soft')
    va.set(ans, 'ok')
    s.step('四個視窗的總和是 14、15、22、27，依序 XOR 之後是 12，與範例的輸出相同。')
    return s
