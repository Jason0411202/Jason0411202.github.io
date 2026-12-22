from viz import *

P = [3, 2, 7, 4, 1]
N, TOTAL = len(P), sum(P)
U = 25


def _cols(s, x0, y):
    """由左到右是第 4 到第 0 顆，與二進位的寫法同向。"""
    X = lambda i: x0 + (N - 1 - i) * 54
    s.label(x0 - 14, y + 11, '第 i 顆', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, y + 42, '重量', fs=14, fill=C.MUTED, anchor='end')
    s.mono(x0 - 14, y + 84, 'mask', fs=14, fill=C.MUTED, anchor='end')
    for i in range(N):
        s.mono(X(i) + 23, y + 11, i, fs=14, fill=C.MUTED)
        s.mono(X(i) + 23, y + 42, P[i], fs=18, fw=700)
    return [s.cell(X(i), y + 64, 46, 40, 0, 'teal', fs=19) for i in range(N)]


def masks():
    s = Scene('位元枚舉範例的 5 顆蘋果，每個 mask 決定兩組各有哪些蘋果，並記錄最小差距')
    bits = _cols(s, 96, 8)
    vm = s.var(430, 16, 'mask', 0, w=70, namew=62)
    va = s.var(430, 66, 'ans', '', w=70, namew=62, style='warm')
    x0, y1, y2 = 96, 146, 196
    s.label(x0 - 14, y1 + 17, '第一組', fs=14, anchor='end', fill=C.V, fw=600)
    s.label(x0 - 14, y2 + 17, '第二組', fs=14, anchor='end', fill=C.T, fw=600)
    s.line(x0, y1 - 8, x0, y2 + 42, stroke=C.INK3, sw=2)
    ap = [s.cell(x0, y2, P[i] * U, 34, P[i], 'teal', fs=16, rx=4) for i in range(N)]
    gap = s.rect(x0, y1, TOTAL * U, 34, fill=C.OL, stroke=C.O, sw=1.5, dash='5 4', rx=4)
    gt = s.label(x0 + TOTAL * U / 2, y1 + 17, '', fs=15, fill=C.O, fw=700)
    ans = None

    def put(mask):
        nonlocal ans
        a = b = 0
        for i in range(N):
            on = mask >> i & 1
            bits[i].text(on).style('on' if on else 'teal')
            ap[i].style('soft' if on else 'teal')
            if on:
                ap[i].move(x0 + a * U, y1)
                a += P[i]
            else:
                ap[i].move(x0 + b * U, y2)
                b += P[i]
        lo, hi = min(a, b), max(a, b)
        gap.set(x=x0 + lo * U, width=(hi - lo) * U, y=y1 if a < b else y2)
        # 差距只有 1 時框太窄，文字放在框的右邊
        gt.set(text=f'差距 {hi - lo}', x=x0 + (lo + hi) / 2 * U if hi - lo > 2 else x0 + hi * U + 34, y=(y1 if a < b else y2) + 17)
        vm.set(mask)
        old = ans
        ans = hi - lo if ans is None else min(ans, hi - lo)
        va.set(ans)
        return a, b, hi - lo, old

    put(0)
    s.step('每顆蘋果對應 `mask` 的一個位元：1 放第一組（紫色），0 放第二組（青色）。`mask` = 0 時全部在第二組，差距是 17。')
    for m in range(1, 7):
        a, b, d, old = put(m)
        who = '、'.join(str(i) for i in range(N) if m >> i & 1)
        s.step(f'`mask` = {m}，二進位 {m:05b}：第 {who} 顆在第一組，兩組的總重是 {a} 與 {b}，差距 {d}。'
               + (f'`ans` 更新成 {d}。' if d < old else f'`ans` 維持 {ans}。'))
    for m in range(7, 2 ** N):
        put(m)
        if m < 2 ** N - 1:
            s.phase(230)
    assert ans == 1
    s.step('`mask` 繼續加到 31，32 種分法全部試過一次。`ans` 停在 1，就是最小的差距。')
    return s


def fold():
    m = 0b01011
    a = [P[i] for i in range(N) if m >> i & 1]
    b = [P[i] for i in range(N) if not m >> i & 1]
    s = Scene('mask = 11 的分法：第一組 3、2、4 總重 9，第二組 7、1 總重 8，差距 1')
    bits = _cols(s, 96, 8)
    for i in range(N):
        bits[i].text(m >> i & 1).style('on' if m >> i & 1 else 'teal')
    s.label(400, 92, '1 放第一組，0 放第二組', fs=15, anchor='start')
    x0, ys = 96, (134, 178)
    for vals, y, st, name, col, total in ((a, ys[0], 'soft', '第一組', C.V, 'sum = 9'), (b, ys[1], 'teal', '第二組', C.T, 'total - sum = 17 - 9 = 8')):
        s.label(x0 - 14, y + 17, name, fs=14, anchor='end', fill=col, fw=600)
        x = x0
        for v in vals:
            s.cell(x, y, v * U, 34, v, st, fs=16, rx=4)
            x += v * U
        s.mono(x0 + 9 * U + 18, y + 17, total, fs=15, anchor='start', fill=col, fw=600)
    s.rect(x0 + 8 * U, ys[1], U, 34, fill=C.OL, stroke=C.O, sw=1.5, dash='4 3', rx=4)
    s.label(x0 + 8.5 * U, ys[1] + 47, '差距 1', fs=14, fill=C.O, fw=700)
    s.label(x0, 256, '差距 = |(total - sum) - sum| = |total - 2·sum| = |17 - 18| = 1', fs=15, anchor='start', fw=500)
    return s
