from viz import *

U = 24  # 一個單位的高度


def scan():
    x = [3, 2, 5, 1, 7]
    s = Scene('長條圖：由左往右掃描 3 2 5 1 7，低於虛線 Max 的長條補到虛線的高度')
    base, x0, w, gap = 236, 48, 62, 28
    X = lambda i: x0 + i * (w + gap)
    s.line(x0 - 16, base, X(4) + w + 16, base, stroke=C.LINE2, sw=2)
    bars, tops = [], []
    for i, v in enumerate(x):
        bars.append(s.rect(X(i), base - v * U, w, v * U, fill=C.PAPER3, stroke=C.LINE2, rx=3))
        s.label(X(i) + w / 2, base + 18, f'x{sub(i + 1)} = {v}', fs=14, fill=C.MUTED, mono=True)
        tops.append(s.mono(X(i) + w / 2, base - v * U - 14, v, fs=17, fw=700))
    line = s.line(x0 - 16, base, X(4) + w + 16, base, stroke=C.V, sw=2, dash='7 5', op=0)
    s.label(524, 40, '程式變數', fs=13, fill=C.MUTED, anchor='start')
    vm = s.var(524, 58, 'Max', 0, w=62, namew=48)
    va = s.var(524, 104, 'ans', 0, w=62, namew=48, style='warm')
    s.step('每根柱子的高度是原本的值。目標是由左到右不能變矮，每一步可以讓一根柱子加高 1。')

    Max = ans = 0
    for i, v in enumerate(x):
        for j in range(i):
            if bars[j].a['fill'] == C.VL:
                bars[j].set(fill=C.GL, stroke=C.G)
        bars[i].set(fill=C.VL, stroke=C.V)
        old = Max
        if v < Max:
            s.phase()
            d = Max - v
            for k in range(d):
                b = s.rect(X(i), base - (v + k + 1) * U - 50, w, U, fill=C.OL, stroke=C.O, sw=1.4, op=0)
                b.set(op=1)
                b.set(y=base - (v + k + 1) * U)
                tops[i].set(text=v + k + 1, y=base - (v + k + 1) * U - 14)
                ans += 1
                va.set(ans)
                s.phase(260)
            s.step(f'x_{i + 1} = {v} 比虛線 `Max` = {Max} 矮 {d}，所以補 {d} 步，剛好補到虛線的高度。`ans` 加 {d}，變成 {ans}。')
        else:
            Max = v
            vm.set(Max)
            line.set(op=1, y1=base - Max * U, y2=base - Max * U)
            if i == 0:
                s.step(f'第一根柱子的左邊沒有其他柱子，不必補。`Max` 記下它的高度 {Max}，畫成紫色虛線：後面的柱子至少要有這麼高。')
            else:
                s.step(f'x_{i + 1} = {v} 比虛線 `Max` = {old} 高，不必補。虛線跟著升到 {Max}，之後的柱子要以新的高度為準。')
    bars[4].set(fill=C.GL, stroke=C.G)
    line.set(op=0)
    s.step(f'掃描結束。補完之後是 3 3 5 5 7，由左到右沒有變矮；橘色方塊共 {ans} 個，答案就是 {ans}。')
    return s


def overfill():
    s = Scene('比較兩種補法：3 2 3 的第二個元素補到 3 只需 1 步，補到 4 則總共需要 3 步')
    base, w, gap, U2 = 196, 56, 22, 26
    for k, (x0, title, final, style) in enumerate([(70, '補到剛好等於 Max', [3, 3, 3], 'ok'), (420, '多補 1 步', [3, 4, 4], 'bad')]):
        s.label(x0 + 106, 24, title, fs=16, fw=700, fill=C.G if style == 'ok' else C.R)
        s.line(x0 - 12, base, x0 + 3 * w + 2 * gap + 12, base, stroke=C.LINE2, sw=2)
        Max = 0
        for i, v in enumerate([3, 2, 3]):
            x = x0 + i * (w + gap)
            s.rect(x, base - v * U2, w, v * U2, fill=C.PAPER3, stroke=C.LINE2, rx=3)
            for j in range(v, final[i]):
                over = j >= max([3, 2, 3][:i + 1])
                s.rect(x, base - (j + 1) * U2, w, U2, fill=C.RL if over else C.OL, stroke=C.R if over else C.O, sw=1.4)
            s.mono(x + w / 2, base - final[i] * U2 - 14, final[i], fs=16, fw=700)
            s.mono(x + w / 2, base + 16, v, fs=14, fill=C.MUTED)
        total = sum(b - a for a, b in zip([3, 2, 3], final))
        s.pill(x0 + 106, base + 46, f'總共補 {total} 步', style=style, fs=14, h=28)
    s.line(360, 20, 360, 240, stroke=C.LINE, dash='4 5')
    return s
