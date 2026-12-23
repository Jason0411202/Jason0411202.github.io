from viz import *


def _ones(n):
    return sum(bin(v).count('1') for v in range(n + 1))


def _grid(s, x, y, n, bits, w=46, h=42, gap=11, gapy=13, style='plain'):
    """每一行是一個數，每一列是一個位元，由高位排到低位。t[b, v] 是數 v 的第 b 個位元。"""
    rows = list(range(bits - 1, -1, -1))
    t = s.table(x, y, [[v >> b & 1 for v in range(n + 1)] for b in rows], w=w, h=h, gap=gap, gapy=gapy, first=0,
                cols=range(n + 1), style=style, fs=19, headfs=17)
    cell = {(b, v): t.cells[r][v] for r, b in enumerate(rows) for v in range(n + 1)}
    return t, cell


def run():
    n, bits = 7, 3
    s = Scene('範例 n = 7：0 到 7 的二進位由上往下寫成直行，第 0、1、2 個位元分別以 2、4、8 個數為週期，各有 4 個 1，合計 12 個')
    t, c = _grid(s, 96, 40, n, bits)
    s.label(t.x - 14, 50, '整數', fs=14, fill=C.MUTED, anchor='end')
    names = {b: s.label(t.x - 14, c[b, 0].cy, f'第 {b} 位', fs=15, fill=C.MUTED, anchor='end', fw=500) for b in range(bits)}
    zero = [c[b, 0] for b in range(bits)] + [t.cols[0]]
    for z in zero:
        z.hide()
    for b in range(bits):
        for v in range(1, n + 1):
            c[b, v].style('pale' if v >> b & 1 else 'plain')
    vs = {}
    x = 24
    for k in ('half', 'period', 'full', 'rest'):
        vs[k] = s.var(x, 246, k, '', w=42, h=34, style='idle')
        x += vs[k].w + 14
    va = s.var(x + 8, 246, 'ans', 0, w=50, h=34, style='idle')
    fr = [s.rect(0, 0, 1, 1, fill='none', stroke=C.V, sw=2.6, rx=8, op=0) for _ in range(4)]
    s.step('每一直行是一個整數的二進位，最下面是第 0 個位元。紫色的格子是 1，目標是數出全部有幾個紫色格子。')
    for z in zero:
        z.show()
    s.step('左邊補上整數 0。0 的每個位元都是 0，不影響答案，而每一列從 0 開始看，就恰好是「先 0 後 1」的完整規律。')
    ans = 0
    for b in range(bits):
        half, period = 1 << b, 2 << b
        full, rest = divmod(n + 1, period)
        assert rest == 0 and (1 << b) <= n
        for q in range(bits):
            for v in range(n + 1):
                on = v >> q & 1
                c[q, v].style(('on' if on else 'plain') if q == b else ('pale' if on else 'plain'))
            names[q].set(fill=C.V if q == b else C.MUTED)
        for f in fr:
            f.hide()
        s.phase(360)
        for k in range(full):
            p, q = c[b, k * period], c[b, k * period + period - 1]
            assert [v >> b & 1 for v in range(k * period, (k + 1) * period)] == [0] * half + [1] * half
            fr[k].set(x=p.x - 4, y=p.y - 4, width=q.x + q.w - p.x + 8, height=p.h + 8).show()
        for k, v in (('half', half), ('period', period), ('full', full), ('rest', rest)):
            vs[k].set(v, 'soft')
        old = ans
        ans += full * half
        s.phase(620)
        va.set(ans, 'warm')
        s.step(f'第 {b} 個位元：每 {period} 個數為一個週期，前 {half} 個是 0，後 {half} 個是 1。8 個數切成 {full} 個週期，共 {full} × {half} = {full * half} 個 1，`ans` = {old} + {full * half} = {ans}。')
        va.set(style='idle')
    assert ans == _ones(n) == 12 and (1 << bits) > n
    for f in fr:
        f.hide()
    for b in range(bits):
        names[b].set(fill=C.MUTED)
        for v in range(n + 1):
            c[b, v].style('ok' if v >> b & 1 else 'plain')
    for v in vs.values():
        v.set('', 'idle')
    va.set(ans, 'ok')
    s.step('第 3 個位元代表 8，已經大於 n = 7，迴圈結束。三個位元各有 4 個 1，合計 12，與範例的輸出相同。')
    return s


def rest():
    n, bits = 6, 3
    s = Scene('n = 6 時 0 到 6 共 7 個數：實線框是完整的週期，虛線框是最後不完整的週期，只有超過前一半的部分才有 1')
    t, c = _grid(s, 80, 20, n, bits)
    s.label(t.right + 24, 32, '1 的個數', fs=15, fill=C.MUTED, anchor='start')
    tot = 0
    for r, b in enumerate(range(bits - 1, -1, -1)):
        half, period = 1 << b, 2 << b
        full, left = divmod(n + 1, period)
        more = max(0, left - half)
        got = full * half + more
        assert got == sum(v >> b & 1 for v in range(n + 1))
        tot += got
        y0 = c[b, 0].y
        for v in range(n + 1):
            if v >> b & 1:
                c[b, v].style('soft' if v < full * period else 'warm')
        for k in range(full):
            p, q = c[b, k * period], c[b, (k + 1) * period - 1]
            s.rect(p.x - 3.5, p.y - 3.5, q.x + q.w - p.x + 7, p.h + 7, fill='none', stroke=C.V, sw=2.4, rx=8)
        p, q = c[b, full * period], c[b, n]
        s.rect(p.x - 3.5, p.y - 3.5, q.x + q.w - p.x + 7, p.h + 7, fill='none', stroke=C.O, sw=2.2, rx=8, dash='6 4')
        s.label(t.x - 14, c[b, 0].cy, f'第 {b} 位', fs=15, fill=C.MUTED, anchor='end', fw=500)
        extra = f'({left} - {half})' if more else '0'
        s.mono(t.right + 24, c[b, 0].cy, f'{full}×{half} + {extra} = {got}', fs=16, anchor='start', fw=600)
    assert tot == _ones(n) == 9
    s.legend(t.x, t.bottom + 28, [('soft', '完整週期裡的 1'), ('warm', '不完整週期裡的 1')], fs=14)
    return s
