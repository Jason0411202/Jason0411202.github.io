from viz import *

N, K, OUT = 7, 2, [3, 6, 2, 7, 5, 1, 4]


def _order(n, k):
    """在圓圈上逐一數過去，不使用名次公式，用來核對移除順序。"""
    ring, res = list(range(1, n + 1)), []
    while ring:
        for _ in range(k):
            ring.append(ring.pop(0))
        res.append(ring.pop(0))
    return res


assert _order(N, K) == OUT


def _hop(s, x1, x2, y, color=C.O, dash=None, land=4):
    """名次之間往後數一個的弧線箭頭。往回跳的弧線畫得高一點，落在目標左側 land 的位置，才不會與下一條弧線交叉。"""
    fwd = x2 > x1
    h = 34 if fwd else 44 + (x1 - x2) * 0.12
    a, b = x1 + 6, x2 - (6 if fwd else land)
    c = (b - a) * 0.22 if fwd else 0  # 往回跳時兩端垂直起落
    t = math.atan2(h, c)  # 終點的切線方向，箭頭沿著這個方向
    e = [(b - 8 * math.cos(t + q), y - 8 * math.sin(t + q)) for q in (0.45, -0.45)]
    return s.path(f'M{num(a)} {num(y)} C{num(a + c)} {num(y - h)} {num(b - c)} {num(y - h)} {num(b)} {num(y)} '
                  f'M{num(e[0][0])} {num(e[0][1])} L{num(b)} {num(y)} L{num(e[1][0])} {num(e[1][1])}',
                  stroke=color, sw=2.2, cap='round', join='round', dash=dash)


def shift():
    s = Scene('範例第一輪：從名次 0 跳過 1 與 2，移除名次 2 的小孩 3；之後 4、5、6、7 各往前一名，名次 2 換成 4，正是下一輪開始數的小孩')
    p, m = (0 + K) % N, N
    before = list(range(1, N + 1))
    after = before[:p] + before[p + 1:]
    assert before[p] == OUT[0] and after[p] == before[p + 1]
    x0, size, gap, ya, yb = 96, 50, 12, 66, 164
    cx = lambda i: x0 + i * (size + gap) + size / 2
    s.rect(cx(p) - size / 2 - 7, ya - 34, size + 14, yb + size + 10 - (ya - 34), fill=C.VL, stroke=C.VM, sw=1.2, rx=10)
    s.label(x0 - 16, ya - 18, '名次', fs=14, fill=C.MUTED, anchor='end')
    for i in range(m):
        s.mono(cx(i), ya - 18, i, fs=15, fw=700, fill=C.V if i == p else C.MUTED)
    for i in range(p):
        _hop(s, cx(i), cx(i + 1), ya - 32)
    s.label(cx(p) + 34, ya - 54, f'跳過 {K} 個，停在名次 (0 + {K}) % {m} = {p}', fs=15, fw=500, fill=C.O, anchor='start')
    s.label(x0 - 16, ya + size / 2, '移除前', fs=15, anchor='end', fw=500)
    s.label(x0 - 16, yb + size / 2, '移除後', fs=15, anchor='end', fw=500)
    for i, v in enumerate(before):
        s.cell(cx(i) - size / 2, ya, size, size, v, 'bad' if i == p else 'warm' if i < p else 'plain', fs=20)
    for i, v in enumerate(after):
        s.cell(cx(i) - size / 2, yb, size, size, v, 'on' if i == p else 'plain', fs=20)
    s.cell(cx(m - 1) - size / 2, yb, size, size, '', 'ghost')
    for i in range(p + 1, m):
        s.arrow(cx(i) - 6, ya + size + 5, cx(i - 1) + 6, yb - 6, stroke=C.V if i == p + 1 else C.MUTED, sw=2.2 if i == p + 1 else 1.6)
    s.label(cx(m - 1) + 8, (ya + size + yb) / 2, '各往前一名', fs=14, fill=C.INK3, anchor='start')
    s.pointer(cx(p), yb + size + 16, '', color=C.V)
    s.label(cx(p), yb + size + 40, f'下一輪從 {after[p]} 開始數，名次仍是 {p}', fs=15, fw=700, fill=C.V)
    return s


def run():
    s = Scene('範例 n = 7、k = 2：名次固定在下方，每一輪以 (p + k) % m 找出要移除的名次，後面的小孩往前遞補，移除順序是 3 6 2 7 5 1 4')
    x0, size, gap, y = 44, 50, 12, 76
    cx = lambda i: x0 + i * (size + gap) + size / 2
    for i in range(N):
        s.cell(cx(i) - size / 2, y, size, size, '', 'ghost')
        s.mono(cx(i), y + size + 13, i, fs=15, fill=C.MUTED)
    s.label(x0 - 12, y + size + 13, '名次', fs=14, fill=C.MUTED, anchor='end')
    cell = {v: s.cell(cx(v - 1) - size / 2, y, size, size, v, 'plain', fs=20) for v in range(1, N + 1)}
    pp = s.pointer(cx(0), y + size + 26, 'p')
    vm = s.var(506, 84, 'm', N, w=48, h=36, namew=26, style='idle')
    calc = s.mono(516, 146, '', fs=16, fw=700, anchor='start', fill=C.V)
    y1 = 216
    s.label(x0 - 12, y1 + 22, '輸出', fs=14, fill=C.MUTED, anchor='end')
    for i in range(N):
        s.cell(cx(i) - 22, y1, 44, 44, '', 'ghost')
    kids, out, p = list(range(1, N + 1)), [], 0
    cell[1].style('on')
    s.step('格子是還在圈中的小孩，依編號由小到大排好；下方是名次，從 0 開始，位置固定不動。箭頭 `p` 指著開始數的名次，紫色是開始數的小孩，m 是目前的人數。')
    arcs = []

    def leave():
        """紅色的小孩離開並移到輸出，後面的各往前遞補一名。p 不更動。"""
        nonlocal arcs
        for q in arcs:
            q.hide()
        arcs = []
        calc.set(text='')
        for w in kids:
            if w != kids[p]:
                cell[w].style('plain')
        if out:
            cell[out[-1]].style('ok')
        v = kids.pop(p)
        cell[v].move(cx(len(out)) - 22, y1).resize(44, 44).style('okfill')
        out.append(v)
        vm.set(len(kids), 'idle')
        s.phase(560)
        for i, w in enumerate(kids):
            cell[w].move(cx(i) - size / 2)
            cell[w].style('on' if i == p else 'plain')
        return v

    def aim():
        """從名次 p 往後數 k 個，把要移除的小孩標成紅色，回傳 (開始的名次, 人數, 跳過的小孩)。"""
        nonlocal p
        m, old = len(kids), p
        at = old % m
        if old >= m:  # 沒有人遞補，這個名次已經不存在，先繞回開頭
            arcs.append(_hop(s, cx(old), cx(at), y - 6, C.MUTED, '5 4', land=15))
            cell[kids[at]].style('on')
            pp.move(cx(at))
            s.phase(620)
        skipped = []
        for _ in range(K):
            if m > 1:
                nxt = (at + 1) % m
                arcs.append(_hop(s, cx(at), cx(nxt), y - 6))
                cell[kids[at]].style('warm')
                skipped.append(kids[at])
                at = nxt
                pp.move(cx(at))
                s.phase(520)
        p = (old + K) % m
        assert at == p
        cell[kids[p]].style('bad')
        calc.set(text=f'p = ({old} + {K}) % {m} = {p}')
        return old, m, skipped

    s.phase(360)
    old, m, sk = aim()
    s.step(f'第 1 輪：從名次 {old} 開始數，跳過橙色的 {sk[0]} 與 {sk[1]}，停在名次 ({old} + {K}) % {m} = {p}，要移除的是紅色的 {kids[p]}。')
    back = kids[p + 1:]
    v = leave()
    s.step(f'移除 {v} 之後，後面的 {"、".join(map(str, back))} 各往前遞補一名。名次 {p} 換成 {kids[p]}，正是下一輪開始數的小孩，所以 `p` 不需要更動。')
    empty = 0
    while True:
        t = len(out) + 1
        old, m, sk = aim()
        stop = f'停在名次 ({old} + {K}) % {m} = {p}'
        if old >= m:
            empty += 1
        if t == 2:
            cap = f'第 {t} 輪：從 {sk[0]} 開始數，跳過橙色的 {sk[0]} 與 {sk[1]}，{stop}，移除紅色的 {kids[p]}。'
        elif m == 1:
            cap = f'{v} 離開後，{kids[p]} 遞補到名次 {old}。第 {t} 輪只剩一個小孩，不論跳過幾個都會數到自己，{stop}，移除 {kids[p]}。'
        elif old == m - 1:
            cap = f'{v} 離開後，{sk[0]} 遞補到名次 {old}。第 {t} 輪從最後一名的 {sk[0]} 開始數，下一個繞回名次 0，跳過橙色的 {sk[0]} 與 {sk[1]}，{stop}，移除紅色的 {kids[p]}。'
        elif old >= m and empty == 1:
            cap = f'{v} 是最後一名，離開後沒有人遞補，`p` = {old} 指著空位。第 {t} 輪先沿灰色虛線繞回名次 0，再跳過橙色的 {sk[0]} 與 {sk[1]}，{stop}，移除紅色的 {kids[p]}。'
        elif old >= m:
            assert kids[p] == sk[0]
            cap = f'{v} 也是最後一名，`p` = {old} 又指著空位。第 {t} 輪先繞回名次 0，跳過 {sk[0]} 與 {sk[1]}，再繞一次，{stop}，移除紅色的 {kids[p]}。'
        else:
            cap = f'{v} 離開後，{sk[0]} 遞補到名次 {old}。第 {t} 輪從 {sk[0]} 開始數，跳過橙色的 {sk[0]} 與 {sk[1]}，{stop}，移除紅色的 {kids[p]}。'
        s.step(cap)
        v = leave()
        if not kids:
            break
        s.phase(460)
    assert out == OUT
    cell[out[-1]].style('ok')
    pp.hide()
    s.step('所有小孩都已移除。輸出由左到右是 3 6 2 7 5 1 4，與範例相同。')
    return s
