from fractions import Fraction
from viz import *

LO, HI = 9, 10          # 範例的 a、b
DP = [{0: Fraction(1)}]  # DP[i][s]：擲 i 次之後總和為 s 的機率，轉移與程式相同
for _ in range(3):
    p = DP[-1]
    DP.append({t: sum(p.get(t - f, 0) for f in range(1, 7)) / 6 for t in range(min(p) + 1, max(p) + 7)})
assert sum(DP[2].values()) == 1 and DP[2][LO] + DP[2][HI] == Fraction(7, 36)


def last():
    s = Scene('擲 2 次之後總和 4 到 9 的六根柱子，各自配上第 3 次擲出 6 到 1 點，匯入擲 3 次之後的總和 10，機率是 27/216')
    goal = 10
    v = {t: int(DP[2][t] * 36) for t in DP[2]}
    b = s.bars(84, 132, [v[t] for t in range(2, 13)], unit=16, w=40, gap=11, first=2, style='dim', fs=15)
    s.label(66, 104, '擲 2 次', fs=15, fw=700, anchor='end')
    s.label(66, 146, '總和', fs=13, fill=C.MUTED, anchor='end')
    bus = 212
    tx = b.cx(goal)
    for t in range(2, 13):
        b[t].value(v[t], f'{v[t]}/36')
        b[t].t.set(fs=14)
    for f in range(1, 7):
        t = goal - f
        b[t].style('soft')
        s.pill(b.cx(t), 176, f'{f} 點', 'warm', fs=14, w=44, h=26)
        s.line(b.cx(t), 189, b.cx(t), bus, stroke=C.V, sw=2)
    s.label(66, 176, '第 3 次', fs=15, fw=700, anchor='end', fill=C.O)
    s.path(f'M{b.cx(4)} {bus} H{tx} V{bus + 26} M{tx - 5} {bus + 18} L{tx} {bus + 26} L{tx + 5} {bus + 18}', stroke=C.V, sw=2, cap='round', join='round')
    tot = sum(v[goal - f] for f in range(1, 7))
    assert tot == 27 and DP[3][goal] == Fraction(tot, 216) == Fraction(tot, 36) / 6
    s.cell(tx - 38, bus + 30, 76, 40, f'{tot}/216', 'okfill', 17)
    s.label(tx, bus + 86, '總和 10', fs=14, fill=C.G, fw=600)
    s.label(66, bus + 50, '擲 3 次', fs=15, fw=700, anchor='end')
    s.mono(84, bus + 50, f'({" + ".join(str(v[goal - f]) for f in range(6, 0, -1))}) / 36 ÷ 6 =', fs=16, anchor='start', fw=600)
    return s


def run():
    s = Scene('把擲 1 次的六根柱子各平分成 6 塊，依兩次點數相加的結果重新堆成擲 2 次的柱子，總和 9 有 4 塊、總和 10 有 3 塊，共 7/36')
    x0, pitch, w, h, step = 70, 50, 44, 19, 20
    y1, y2 = 150, 350
    X = lambda t: x0 + (t - 1) * pitch
    mid = lambda t: X(t) + w / 2
    low = []
    for y, name, arr in ((y1, '擲 1 次', 'dp[1]'), (y2, '擲 2 次', 'dp[2]')):
        s.line(x0 - 8, y, X(12) + w + 8, y, stroke=C.LINE2, sw=2)
        s.label(56, y - 66, name, fs=15, fw=700, anchor='end')
        s.mono(56, y - 44, arr, fs=14, fill=C.MUTED, anchor='end')
        s.label(56, y + 15, '總和', fs=13, fill=C.MUTED, anchor='end')
        for t in range(1, 13):
            n = s.mono(mid(t), y + 15, t, fs=14, fill=C.MUTED)
            if y == y2:
                low.append(n)
    for t in range(7, 13):
        s.mono(mid(t), y1 - 12, 0, fs=14, fill=C.FAINT)
    s.mono(mid(1), y2 - 12, 0, fs=14, fill=C.FAINT)
    slot = lambda j, f: (X(j), y1 - f * step)
    for j in range(1, 7):
        assert DP[1][j] == Fraction(6, 36)
        s.mono(mid(j), y1 - 6 * step - 18, '6/36', fs=14, fw=600)
    hole = {(j, f): s.rect(*slot(j, f), w, h, fill=C.PAPER2, stroke=C.PAPER3, sw=1.2, rx=3) for j in range(1, 7) for f in range(1, 7)}
    block = {(j, f): s.cell(*slot(j, f), w, h, '', 'plain', 14, 3) for j in range(1, 7) for f in range(1, 7)}
    top = {t: s.mono(mid(t), y2 - 12, '', fs=14, fw=600) for t in range(2, 13)}
    fr = s.rect(X(1) - 4, y1 - 6 * step - 5, w + 8, 6 * step + 32, fill='none', stroke=C.V, sw=2.6, rx=8, op=0)
    ar = s.arrow(X(1) + w, y1 + 31, mid(2), y2 - 48, stroke=C.V, sw=2.2, bend=6).hide()
    s.step('上排是擲 1 次之後的機率：總和 1 到 6 各是 1/6，也就是 6/36，畫成 6 塊，每塊 1/36。下排要算擲 2 次之後的機率，目前還是空的。')
    for (j, f), c in block.items():
        c.text(f'{j}+{f}')
    s.step('第 2 次擲出 1 到 6 點的機率也各是 1/6，所以每根柱子平分成 6 塊。塊上寫的是兩次的點數，例如 3+6 是先擲出 3 點，再擲出 6 點。')
    got = {}

    def take(t):
        """算總和 t：框住比 t 少 1 到 6 的總和，各取出一塊堆到下排。"""
        for q, n in enumerate(low, 1):
            n.set(fill=C.V if q == t else C.MUTED, fw=700 if q == t else 500)
        for q in got:
            for k in got[q]:
                block[k].style('pale')
                hole[k].set(fill=C.PAPER2, stroke=C.PAPER3)
        a, b = max(1, t - 6), t - 1
        pick = [(t - f, f) for f in range(1, 7) if (t - f, f) in block]
        fr.set(x=X(a) - 4, width=X(b) + w - X(a) + 8).show()
        ar.to(X(b) + w, y1 + 31, mid(t), y2 - len(pick) * step - 28, bend=6).show()
        s.phase(520)
        for k in pick:
            block[k].style('on')
        s.phase(460)
        for r, k in enumerate(pick):
            hole[k].set(fill=C.VL, stroke=C.V)
            block[k].move(X(t), y2 - (r + 1) * step)
        got[t] = pick
        assert Fraction(len(pick), 36) == DP[2][t] == sum(DP[1].get(q, 0) for q in range(a, b + 1)) / 6
        top[t].set(text=f'{len(pick)}/36', y=y2 - len(pick) * step - 12)
        s.phase(560)

    take(2)
    s.step('先算總和 2。前一次的總和必須比 2 少 1 到 6，也就是紫框的範圍，這裡只有總和 1。框內只有兩次都擲出 1 的這一塊相加是 2，把它放到下排，機率是 1/36。')
    take(3)
    s.step('總和 3：紫框多了總和 2 這根柱子。每根柱子各取一塊，2+1 與 1+2 共 2 塊，機率是 2/36。')
    for t in (4, 5, 6):
        take(t)
    s.step('總和 4、5、6：紫框每次多框到一根柱子，取出的塊數依序是 3、4、5。')
    take(7)
    s.step('總和 7：紫框裡有全部 6 根柱子，各取一塊，機率 6/36 是最高的。')
    take(8)
    s.step('總和 8：紫框右移，離開了總和 1。新框到的總和 7 機率是 0，沒有塊可以取，所以只有 5 塊。')
    take(9)
    s.step('總和 9：紫框是 3 到 8，7 與 8 的機率是 0，只從 3、4、5、6 各取一塊，機率是 4/36。')
    take(10)
    s.step('總和 10：紫框是 4 到 9，只從 4、5、6 各取一塊，機率是 3/36。')
    for t in (11, 12):
        take(t)
    s.step('總和 11 與 12 剩下 2 塊與 1 塊。36 塊全部分完，下排就是擲 2 次之後每個總和的機率。')
    assert sum(len(q) for q in got.values()) == 36
    fr.hide()
    ar.hide()
    for t, pick in got.items():
        for k in pick:
            hole[k].set(fill=C.PAPER2, stroke=C.PAPER3)
            block[k].style('okfill' if LO <= t <= HI else 'dim')
        top[t].set(fill=C.G if LO <= t <= HI else C.MUTED)
        low[t - 1].set(fill=C.G if LO <= t <= HI else C.MUTED, fw=700 if LO <= t <= HI else 500)
    total = sum(DP[2][t] for t in range(LO, HI + 1))
    assert f'{float(total):.6f}' == '0.194444'
    s.step('範例問的是總和 9 到 10，把綠色的兩根柱子相加：4/36 + 3/36 = 7/36 ≈ 0.194444，與範例的輸出相同。')
    return s
