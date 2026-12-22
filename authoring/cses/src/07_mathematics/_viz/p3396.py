from viz import *

N0 = 1337


def _primes(n):
    return [p for p in range(2, n + 1) if all(p % q for q in range(2, p))]


def _trial(x, primes):
    """依程式的方式試除，回傳（試除過的質數, 整除的質數或 None）。"""
    used = []
    for p in primes:
        if p * p > x:
            break
        used.append(p)
        if x % p == 0:
            return used, p
    return used, None


def pairs():
    s = Scene('1353 的因數兩兩相乘等於 1353，每一對都是一個在平方根左側、一個在右側；1361 是質數，只有 1 與 1361 一對')
    x0, w, gap, mid = 20, 62, 14, 60
    c0 = x0 + 4 * (w + gap) - gap + mid
    m = c0 - mid / 2
    for x, ok, top, yy in ((1353, False, 8, 72), (1361, True, 216, 240)):
        d = [v for v in range(1, x + 1) if x % v == 0]
        left = [v for v in d if v * v <= x]
        right = [v for v in d if v * v > x]
        assert len(left) == len(right) and all(a * b == x for a, b in zip(left, reversed(right)))
        assert (len(d) == 2) == ok
        L = {v: x0 + i * (w + gap) for i, v in enumerate(left)}
        R = {v: c0 + (4 - len(right) + i) * (w + gap) for i, v in enumerate(right)}
        s.label(x0, top, f'{x} 是{"質數" if ok else "合數"}', fs=16, fw=700, anchor='start', fill=C.G if ok else C.R)
        s.mono(m, top, f'√{x} ≈ {x ** .5:.1f}', fs=15, fill=C.O, fw=700)
        s.line(m, top + 14, m, yy + (100 if not ok else 58), stroke=C.O, sw=2.2, dash='6 5')
        if not ok:
            s.brace(L[1], L[left[-1]] + w, yy - 6, '不超過平方根', down=False, fs=14)
            s.brace(R[right[0]], R[x] + w, yy - 6, '大於平方根', down=False, fs=14)
        for v, xx in L.items():
            s.cell(xx, yy, w, 40, v, 'plain' if v == 1 else 'ok', fs=18)
        for v, xx in R.items():
            s.cell(xx, yy, w, 40, v, 'plain' if v == x else 'idle', fs=18)
        for i, (a, b) in enumerate(zip(reversed(left), right)):
            xa, xb = L[a] + w / 2, R[b] + w / 2
            deep = 16 + (i if not ok else 1) * 20
            s.path(f'M{num(xa)} {yy + 44} v{deep - 8} q0 8 8 8 H{num(xb - 8)} q8 0 8 -8 v{-(deep - 8)}', stroke=C.LINE2 if a == 1 else C.G, sw=1.8)
    return s


def run():
    P = _primes(60)
    s = Scene('n = 1337 的 24 個候選數各成一行，由上往下以 2、3、5 等質數試除：合數停在整除它的質數，只有 1361 通過 2 到 31 全部 11 個質數')
    cand, x = [], N0 + 1
    while True:
        cand.append((x, *_trial(x, P)))
        if cand[-1][2] is None:
            break
        x += 1
    assert x == 1361 and len(cand) == 24
    rows = cand[-1][1]
    stop = P[len(rows)]
    assert stop * stop > x and rows[-1] == 31
    w, gx, h, gy, x0, y0 = 24, 4, 20, 4, 44, 48
    s.label(30, 26, '質數', fs=14, fill=C.MUTED, anchor='end')
    for r, p in enumerate(rows):
        s.mono(28, y0 + r * (h + gy) + h / 2, p, fs=15, fill=C.INK3, anchor='end', fw=600)
    lab, col = {}, {}
    for k, (v, used, hit) in enumerate(cand):
        cx = x0 + k * (w + gx) + w / 2
        lab[v] = s.mono(cx, 10 if v % 2 == 0 else 28, v, fs=13, fill=C.MUTED, fw=600)
        s.rect(x0 + k * (w + gx), y0, w, len(rows) * (h + gy) - gy, fill=C.PAPER2, stroke='none', sw=0, rx=4)
    bottom = y0 + len(rows) * (h + gy) + 6
    right = x0 + len(cand) * (w + gx) - gx
    s.line(x0 - 40, bottom, right + 4, bottom, stroke=C.O, sw=2.2, dash='7 5')
    s.label((x0 + right) / 2, bottom + 18, f'{stop} × {stop} = {stop * stop}，超過所有候選數，從 {stop} 開始的質數都不必試', fs=14, fill=C.O, fw=500)
    for k, (v, used, hit) in enumerate(cand):
        col[v] = [s.rect(x0 + k * (w + gx), y0 + r * (h + gy), w, h, fill=C.VL, stroke=C.V, sw=1.2, rx=4, op=0) for r in range(len(used))]
    s.step('每一直行是一個候選數，由 1338 到 1361。由上往下依序用左邊的質數試除，遇到能整除的質數就標成紅色並停止，代表這個數是合數。')
    groups = [[1338], [1339], range(1340, 1344), range(1344, 1350), range(1350, 1356), range(1356, 1361), [1361]]
    info = {v: (used, hit) for v, used, hit in cand}
    assert sum(len(g) for g in groups) == 24
    for g in groups:
        for v in g:
            used, hit = info[v]
            lab[v].set(fill=C.V)
            for r, c in enumerate(col[v]):
                last = r == len(used) - 1
                c.show()
                if last and hit:
                    c.set(fill=C.R, stroke=C.R)
                if len(g) == 1 and not last:
                    s.phase(150)
            if v != g[-1]:
                s.phase(240)
                lab[v].set(fill=C.R)
                for c in col[v][:-1]:
                    c.set(fill=C.PAPER3, stroke=C.LINE2)
        even = [v for v in g if v % 2 == 0]
        odd = [v for v in g if v % 2]
        if g == [1338]:
            s.step('1338 是偶數，用第一個質數 2 試除就停止，只需要 1 次。')
        elif g == [1361]:
            for c in col[1361]:
                c.set(fill=C.GL, stroke=C.G)
            lab[1361].set(fill=C.G)
            s.step(f'1361：2 到 31 的 {len(rows)} 個質數都不能整除它，下一個質數 {stop} 的平方已經超過 1361，所以 1361 是質數。')
        else:
            parts = []
            if even:
                parts.append('、'.join(map(str, even)) + ' 是偶數，各試 1 次就停止。')
            for v in odd:
                used, hit = info[v]
                q = v // hit
                assert hit * q == v
                parts.append(f'{v} = {hit} × {q}，' + (f'前面 {len(used) - 1} 個質數都不能整除，試到 {hit} 才停止' if len(g) == 1 else f'停在 {hit}'))
            cap = parts[0] + '；'.join(parts[1:]) + '。' if even else '；'.join(parts) + '。'
            s.step(cap)
        v = g[-1]
        if v != 1361:
            lab[v].set(fill=C.R)
            for c in col[v][:-1]:
                c.set(fill=C.PAPER3, stroke=C.LINE2)
    total = sum(len(u) for _, u, _ in cand)
    assert total == 71 and max(len(u) for _, u, h in cand if h) == 9
    for c in col[1361]:
        c.set(fill=C.G, stroke=C.G)
    s.step(f'第一個到達橙色虛線的 1361 就是答案，與範例的輸出相同。24 個候選數共試除 {total} 次，其中 1361 自己就用了 {len(rows)} 次。')
    return s
