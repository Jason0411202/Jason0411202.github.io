from itertools import permutations

from viz import *

N, K, TARGET = 5, 42, [2, 4, 5, 3, 1]
FACT = [math.factorial(i) for i in range(21)]
join = '、'.join


def groups():
    s = Scene('1 到 4 的 24 個排列依字典序由上往下、由左往右列出：第一個數字相同的 6 個連在一起，其中第二個數字相同的 2 個又連在一起')
    P = list(permutations(range(1, 5)))
    assert P == sorted(P) and len(P) == 24
    assert [P[0], P[1]] == [(1, 2, 3, 4), (1, 2, 4, 3)]
    w, gap, pitch = 28, 3, 34
    full = 4 * w + 3 * gap
    for q in range(4):
        x = 44 + q * 174
        s.label(x + full / 2, 2, f'以 {q + 1} 開頭', fs=15, fw=700, fill=C.V)
        for j in range(6):
            k = q * 6 + j
            p = P[k]
            assert p[0] == q + 1 and p[1] == P[q * 6 + j // 2 * 2][1]
            y = 26 + j * pitch + j // 2 * 14
            if j % 2 == 0:
                s.rect(x - 6, y - 6, full + 12, pitch + w + 12, fill=C.PAPER2, stroke='none', sw=0, rx=9)
            s.mono(x - 13, y + w / 2, k + 1, fs=14, fill=C.G if k < 2 else C.MUTED, anchor='end', fw=700 if k < 2 else 500)
            for t, v in enumerate(p):
                s.cell(x + t * (w + gap), y, w, w, v, 'soft' if t == 0 else 'teal' if t == 1 else 'plain', fs=16, rx=5)
            if k < 2:
                s.rect(x - 3, y - 3, full + 6, w + 6, fill='none', stroke=C.G, sw=2.6, rx=7)
        s.brace(x, x + full, 26 + 5 * pitch + 28 + w + 12, '3! = 6 個', color=C.V, fs=15, fw=600)
    return s


def unrank():
    s = Scene('把 120 個排列畫成一條橫條，依第一個數字切成 5 組，放大第 42 個排列所在的組，再依下一個數字切開，直到只剩一個排列 2 4 5 3 1')
    X0, WID, TOP, PITCH, SH, BH = 96, 548, 84, 88, 22, 34
    r, rest, ans = K - 1, list(range(1, N + 1)), []
    s.label(X0, 6, f'第 {K} 個排列', fs=16, fw=700, anchor='start')
    out = [s.cell(X0 + 116 + i * 46, -14, 40, 40, '', 'ghost', fs=19) for i in range(N)]
    # 每一層決定一個位置，還沒輪到的層先畫出淡色的外框
    names = []
    for i in range(N):
        s.rect(X0, TOP + i * PITCH + SH + 4, WID, BH, fill='none', stroke=C.PAPER3, sw=1.4, rx=5)
        names.append(s.label(X0 - 16, TOP + i * PITCH + SH / 2, f'位置 {i}', fs=15, anchor='end', fw=700, fill=C.LINE2))

    def strip(x, y, u, r, first=False):
        """目標前面的 r 個排列（橙）與目標（綠），u 是一個排列的寬度。"""
        o = s.cell(x, y, max(r * u, 1), SH, f'前面 {r} 個', 'warm', 14, 3) if r else None
        t = s.cell(x + r * u, y, u, SH, '目標' if u > 50 or r == 0 else '', 'okfill', 14, 2 if u < 10 else 3)
        return o, t

    y = TOP
    total = FACT[N]
    tot = s.label(X0 - 16, y + SH + 4 + BH / 2, f'共 {total} 個', fs=14, anchor='end', fill=C.MUTED)
    u = WID / total
    o, t = strip(X0, y, u, r)
    whole = s.cell(X0, y + SH + 4, WID, BH, '1 到 5 的全部排列，依字典序由左排到右', 'idle', 15, 5)
    s.label(X0 + (r + 0.5) * u, y - 11, '目標', fs=14, fill=C.G, fw=700)
    s.step(f'橫條代表 1 到 5 的全部 5! = {total} 個排列，依字典序由左排到右。綠色是目標，也就是第 {K} 個排列；橙色是排在它前面的 r = {K} − 1 = {r} 個。')
    src = None
    for i in range(N):
        y = TOP + i * PITCH
        block, m = FACT[N - 1 - i], len(rest)
        w = WID / m
        assert m * block == FACT[N - i]
        if i:
            # 複製上一層的目標那一組，再放大成這一層的橫條
            sx, sw, sy = src
            su = sw / (m * block)
            o, t = strip(sx, sy - SH - 4, su, r)
            segs = [s.cell(sx + k * sw / m, sy, sw / m, BH, v, 'idle', 18, 4) for k, v in enumerate(rest)]
            new = [c for c in [o, t] + segs if c]
            for c in new:
                c.hide()
            s.phase(30)
            for c in new:
                c.show()
            u = WID / (m * block)
            if o:
                o.move(X0, y).resize(w=r * u)
            t.move(X0 + r * u, y).resize(w=u)
            if u > 50:
                t.text('目標')
            for k, c in enumerate(segs):
                c.move(X0 + k * w, y + SH + 4).resize(w=w)
            s.phase(900)
            for a, b in ((sx, X0), (sx + sw, X0 + WID)):
                s.line(a, sy + BH + 1, b, y - 2, stroke=C.VM, sw=1.6, dash='5 4')
        else:
            whole.hide()
            tot.hide()
            segs = [s.cell(X0 + k * w, y + SH + 4, w, BH, v, 'idle', 18, 4) for k, v in enumerate(rest)]
            u = WID / total
        names[i].set(fill=C.V)
        s.label(X0 - 16, y + SH + 4 + BH / 2, f'每組 {block} 個', fs=14, anchor='end', fill=C.MUTED)
        if i == 0:
            s.step(f'依位置 0 的數字切成 5 組，每組 4! = {block} 個。最左邊一組以 1 開頭，接著依序以 2、3、4、5 開頭。')
        elif i < N - 1:
            s.step(f'只放大以 {join(map(str, ans))} 開頭的 {m * block} 個排列，目標前面剩 {r} 個。尚未使用的數字是 {join(map(str, rest))}，切成 {m} 組，每組 {m - 1}! = {block} 個。')
        idx, rem = divmod(r, block)
        if idx:
            f = s.cell(X0, y, r * u, SH, f'{idx} 組 × {block}', 'teal', 14, 3).hide()
            s.phase(30)
            o.text(f'剩 {rem} 個')
            f.show().resize(w=idx * block * u)
            if rem:
                o.move(X0 + idx * w).resize(w=rem * u)
            else:
                o.hide()
            for k in range(idx):
                segs[k].style('teal')
            s.phase(720)
        for k in range(idx + 1, m):
            segs[k].style('dim')
        segs[idx].style('on')
        s.phase(420)
        v = rest.pop(idx)
        ans.append(v)
        fly = s.cell(X0 + idx * w + w / 2 - 20, y + SH + 1, 40, 40, v, 'on', 19).hide()
        s.phase(30)
        fly.show()
        fly.move(out[i].x, out[i].y)
        s.phase(640)
        fly.style('ok')
        out[i] = fly
        if i < N - 1:
            full = f'能蓋滿 {idx} 個完整的組（青色），' + (f'還多出 {rem} 個' if rem else '沒有多出')
            s.step(f'{r} / {block} = {idx} 餘 {rem}：橙色{full}。目標落在索引 {idx} 的組，位置 {i} 的數字是 {v}。')
        src = (X0 + idx * w, w, y + SH + 4)
        r = rem
    assert ans == TARGET and r == 0
    for c in out:
        c.style('okfill')
    s.step(f'這一組只剩 1 個排列，就是目標本身。位置 4 放最後剩下的 1，得到 {" ".join(map(str, ans))}，與範例的輸出相同。')
    return s


def rank():
    s = Scene('排在 2 4 5 3 1 前面的排列依第一個不同的位置分類：1 開頭 24 個，21、23 開頭各 6 個，241、243 開頭各 2 個，2451 開頭 1 個，共 41 個')
    W1, G1, X, Y0, PITCH, H = 40, 6, 104, 98, 37, 31
    before = [p for p in permutations(range(1, N + 1)) if list(p) < TARGET]
    s.label(X - 14, 20, '給定的排列', fs=15, anchor='end', fw=600)
    head = s.arr(X, 0, TARGET, size=W1, gap=G1, first=0, fs=19)
    s.label(X - 14, 52, '位置', fs=13, anchor='end', fill=C.MUTED)
    RX = 440
    s.label(RX - 14, 20, '尚未使用', fs=15, anchor='end', fw=600)
    pool = {v: s.cell(RX + (v - 1) * 46, 0, 40, 40, v, 'plain', fs=19) for v in range(1, N + 1)}
    s.label(X - 14, Y0 - 16, '排名', fs=13, anchor='end', fill=C.MUTED)
    s.label(X, Y0 - 16, '排在前面的排列，空白格可以任意排', fs=13, anchor='start', fill=C.MUTED)
    vr = s.var(560, Y0 + 86, 'r', 0, w=64, h=40, fs=18, namew=24)
    # 目標一開始就放在最下方，前面的排列再逐列填入上方的空位
    rows = sum(sum(w < v for w in TARGET[i + 1:]) for i, v in enumerate(TARGET))
    yt = Y0 + rows * PITCH
    goal = [s.cell(X + j * (W1 + G1), yt, W1, H, v, 'ok', fs=17) for j, v in enumerate(TARGET)]
    rank_ = s.mono(X - 14, yt + H / 2, '?', fs=15, anchor='end', fill=C.G, fw=700)
    s.step('第二種測試給定排列 2 4 5 3 1，也就是最下方綠色的目標。要算出它前面有幾個排列，累加在 `r`。右上角是尚未使用的數字，由小到大排列。')
    rest, r, line, terms, seen = list(range(1, N + 1)), 0, 0, [], 0
    for i, x in enumerate(TARGET):
        idx = rest.index(x)
        f = FACT[N - 1 - i]
        head[i].style('on')
        pool[x].style('on')
        s.phase(420)
        for d in rest[:idx]:
            pool[d].style('warm')
        if idx:
            s.phase(520)
        for d in rest[:idx]:
            y = Y0 + line * PITCH
            pre = TARGET[:i] + [d]
            hit = before[seen:seen + f]
            assert len(hit) == f and all(list(p[:i + 1]) == pre for p in hit)   # 這一列恰好是字典序中連續的 f 個排列
            s.mono(X - 14, y + H / 2, f'{seen + 1}–{seen + f}' if f > 1 else seen + 1, fs=14, anchor='end', fill=C.MUTED)
            for j in range(N):
                st = 'dim' if j < i else 'warm' if j == i else 'ghost'
                c = s.cell(X + j * (W1 + G1), y, W1, H, pre[j] if j <= i else '', st, fs=17)
                if j < i:
                    c.t.set(fill=C.INK3)
            s.label(X + 5 * (W1 + G1) + 8, y + H / 2, f'{f} 個', fs=15, anchor='start', fill=C.INK3)
            seen += f
            line += 1
            s.phase(420)
        bx = X + 5 * (W1 + G1) + 60
        y2 = Y0 + line * PITCH - (PITCH - H)
        if idx:
            y1 = Y0 + (line - idx) * PITCH
            s.path(f'M{bx} {y1 + 2} h8 V{y2 - 2} h-8', stroke=C.O, sw=1.8, join='round')
            ym = (y1 + y2) / 2
        else:
            ym = Y0 + line * PITCH + H / 2
        s.mono(bx + 18, ym, f'{idx} × {N - 1 - i}! = {idx * f}', fs=16, anchor='start', fw=700, fill=C.O if idx else C.MUTED)
        r += idx * f
        terms.append(idx * f)
        vr.set(r, 'warm' if idx else 'soft')
        small = join(map(str, rest[:idx]))
        n1 = N - 1 - i
        same = ['', '位置 0 相同時比較位置 1：', '前兩個位置相同時比較位置 2：', '前三個位置相同時比較位置 3：', '前四個位置都相同時只剩位置 4：'][i]
        if i == 0:
            cap = f'位置 0 是 {x}，更小的數字只有 {small}。以 1 開頭的排列都排在前面，後面 {n1} 格可以任意排，共 {idx} × {n1}! = {idx * f} 個。'
        elif idx > 1:
            cap = f'{same}數字是 {x}，尚未使用而且更小的有 {small}。放其中一個，後面 {n1} 格任意排，共 {idx} × {n1}! = {idx * f} 個。'
        elif idx:
            cap = f'{same}數字是 {x}，尚未使用而且更小的只有 {small}，後面 {n1} 格只有 1 種排法，共 {idx} × {n1}! = {idx * f} 個。'
        else:
            cap = f'{same}尚未使用的數字只有 {x}，沒有更小的可以放，共 {idx} × {n1}! = {idx * f} 個，`r` 維持 {r}。'
        s.step(cap)
        rest.pop(idx)
        head[i].style('soft')
        pool[x].style('dim')
        for d in rest:
            pool[d].style('plain')
        vr.set(style='soft')
    assert r == len(before) == K - 1 and terms == [24, 12, 4, 1, 0]
    assert line == rows == 6
    rank_.set(text=str(K))
    for c in goal:
        c.style('okfill')
    for c in head:
        c.style('ok')
    vr.set(style='ok')
    s.step(f'由上往下就是字典序。前面共有 {" + ".join(map(str, terms))} = {r} 個排列，所以 2 4 5 3 1 是第 {K} 個，與範例的輸出相同。')
    return s
