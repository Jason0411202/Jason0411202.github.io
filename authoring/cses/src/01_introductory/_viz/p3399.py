from viz import *


def nosol():
    s = Scene('每一回合的牌面差距加總必須是 0：只有一方獲勝時總和不會是 0，雙方都有獲勝才可能')
    U, w, gap = 17, 44, 12
    for k, (title, first, second, ok) in enumerate([
            ('只有第一位玩家獲勝', [3, 2, 4, 4], [1, 2, 3, 4], False),
            ('兩位玩家都有獲勝', [1, 2, 3, 4], [2, 3, 1, 4], True)]):
        x0 = 30 + k * 350
        d = [a - b for a, b in zip(first, second)]
        base = 96
        s.label(x0 + 2 * w + 1.5 * gap, 14, title, fs=16, fw=700, fill=C.G if ok else C.R)
        s.line(x0 - 10, base, x0 + 4 * w + 3 * gap + 10, base, stroke=C.INK3, sw=1.6)
        for i, v in enumerate(d):
            x = x0 + i * (w + gap)
            if v:
                s.rect(x, base - max(v, 0) * U, w, abs(v) * U, fill=C.VL if v > 0 else C.TL, stroke=C.V if v > 0 else C.T, sw=1.6, rx=3)
            s.mono(x + w / 2, base - v * U - 12 if v >= 0 else base - v * U + 14, f'+{v}' if v > 0 else v, fs=15, fw=700,
                   fill=C.V if v > 0 else C.T if v < 0 else C.MUTED)
        t = sum(d)
        s.pill(x0 + 2 * w + 1.5 * gap, 176, f'差距的總和 = {"+" if t > 0 else ""}{t}', 'ok' if ok else 'bad', fs=15, h=30)
    s.line(334, 6, 334, 192, stroke=C.LINE, dash='4 5')
    return s


def rotate():
    n, a, b = 6, 2, 3
    k = a + b
    s = Scene('n = 6、a = 2、b = 3：第二位玩家的前 5 張牌往前錯開 2 位，得到 3 勝 2 敗 1 平手')
    x0, w, gap = 130, 58, 22
    X = lambda i: x0 + i * (w + gap)
    y1, y2 = 40, 128
    for i in range(n):
        s.label(X(i) + w / 2, 12, f'第 {i + 1} 回合', fs=13, fill=C.MUTED)
    s.label(x0 - 18, y1 + 25, '第一位玩家', fs=15, anchor='end', fw=600, fill=C.V)
    s.label(x0 - 18, y2 + 25, '第二位玩家', fs=15, anchor='end', fw=600, fill=C.T)
    p1 = [s.cell(X(i), y1, w, 50, i + 1, 'soft', fs=22) for i in range(n)]
    p2 = [s.cell(X(i), y2, w, 50, i + 1, 'teal', fs=22) for i in range(n)]
    res = [s.label(X(i) + w / 2, y2 + 74, '平手', fs=15, fill=C.MUTED, fw=600) for i in range(n)]
    s.step(f'n = {n}、a = {a}、b = {b}，分出勝負的回合有 k = a+b = {k} 回合。先讓兩人都依 1 到 {n} 出牌，每一回合都平手。')
    for i in range(k):
        res[i].set(text='')
    for i in range(a):
        p2[i].style('warm').move(y=y2 + 58)
    s.phase(500)
    for i in range(k):
        p2[i].move(X((i - a) % k))
    s.phase(800)
    for i in range(a):
        p2[i].move(y=y2)
    s.step(f'只調整第二位玩家的前 {k} 張：把最前面的 a = {a} 張（橙色）移到這一段的最後面，其餘的牌往前遞補。')
    order = [(i + a) % k + 1 for i in range(k)] + list(range(k + 1, n + 1))
    assert order == [3, 4, 5, 1, 2, 6]
    for i in range(b):
        res[i].set(text=f'大 {order[i] - (i + 1)}', fill=C.T)
        p2[order[i] - 1].style('tealfill')
        p1[i].style('dim')
    s.step(f'前 b = {b} 回合，第二位玩家的牌都比對手大 {a}，獲勝 {b} 次，得到 {b} 分。')
    for i in range(b, k):
        assert i + 1 - order[i] == b
        res[i].set(text=f'小 {b}', fill=C.V)
        p2[order[i] - 1].style('dim')
        p1[i].style('on')
    s.step(f'接下來的 a = {a} 回合，第二位玩家的牌都比對手小 {b}，由第一位玩家獲勝，得到 {a} 分。')
    s.step(f'第 {n} 回合的牌沒有移動，維持平手。最後的比分恰好是 {a} 比 {b}。')
    return s


def sample():
    n, a, b = 4, 1, 2
    k = a + b
    s = Scene('範例第一筆 n = 4、a = 1、b = 2 的構造結果：第一位玩家 1 2 3 4，第二位玩家 2 3 1 4')
    x0, w, gap = 130, 58, 22
    second = [(i + a) % k + 1 for i in range(k)] + list(range(k + 1, n + 1))
    s.label(x0 - 18, 35, '第一位玩家', fs=15, anchor='end', fw=600, fill=C.V)
    s.label(x0 - 18, 101, '第二位玩家', fs=15, anchor='end', fw=600, fill=C.T)
    for i in range(n):
        x, p, q = x0 + i * (w + gap), i + 1, second[i]
        s.cell(x, 12, w, 46, p, 'on' if p > q else 'dim' if p < q else 'soft', fs=21)
        s.cell(x, 78, w, 46, q, 'tealfill' if q > p else 'dim' if q < p else 'teal', fs=21)
        s.label(x + w / 2, 144, '第二位獲勝' if q > p else '第一位獲勝' if p > q else '平手', fs=14, fw=600,
                fill=C.T if q > p else C.V if p > q else C.MUTED)
    return s
